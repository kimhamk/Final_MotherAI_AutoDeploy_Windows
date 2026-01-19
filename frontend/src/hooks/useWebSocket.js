import { useEffect, useRef, useState, useCallback } from 'react';
import { universeApi } from '../services/api';

const WS_URL = process.env.REACT_APP_BACKEND_URL?.replace('https://', 'wss://').replace('http://', 'ws://');

export function useWebSocket() {
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState(null);
  const [universeData, setUniverseData] = useState({
    tick: 0,
    metrics: {},
    agents: [],
    isRunning: false,
  });
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const pollingRef = useRef(null);

  // Polling fallback
  const startPolling = useCallback(() => {
    if (pollingRef.current) return;
    
    const poll = async () => {
      try {
        const [metricsRes, snapshotRes] = await Promise.all([
          universeApi.getMetrics(),
          universeApi.getSnapshot(100),
        ]);
        
        const metrics = metricsRes.data;
        const agents = snapshotRes.data.agents || [];
        
        setUniverseData({
          tick: metrics.tick || 0,
          metrics: metrics,
          agents: agents,
          isRunning: metrics.is_running || false,
        });
        setIsConnected(true);
      } catch (err) {
        console.error('Polling error:', err);
      }
    };

    poll(); // Initial call
    pollingRef.current = setInterval(poll, 500); // Poll every 500ms
  }, []);

  const stopPolling = useCallback(() => {
    if (pollingRef.current) {
      clearInterval(pollingRef.current);
      pollingRef.current = null;
    }
  }, []);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    try {
      const ws = new WebSocket(`${WS_URL}/ws`);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
        stopPolling(); // Stop polling if WS connects
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          setLastMessage(data);

          if (data.type === 'initial' || data.type === 'universe_update') {
            setUniverseData({
              tick: data.data?.tick || data.data?.metrics?.tick || 0,
              metrics: data.data?.metrics || {},
              agents: data.data?.agents || [],
              isRunning: data.data?.is_running ?? data.data?.metrics?.is_running ?? false,
            });
          }
        } catch (err) {
          console.error('WebSocket message parse error:', err);
        }
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        // Start polling as fallback
        startPolling();
        
        // Try to reconnect WS after delay
        reconnectTimeoutRef.current = setTimeout(() => {
          connect();
        }, 5000);
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        // Start polling immediately on error
        startPolling();
      };
    } catch (err) {
      console.error('WebSocket connection error:', err);
      startPolling();
    }
  }, [startPolling, stopPolling]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    stopPolling();
    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }
  }, [stopPolling]);

  const sendMessage = useCallback((message) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    }
  }, []);

  const sendCommand = useCallback((command) => {
    sendMessage({ type: 'command', command });
  }, [sendMessage]);

  useEffect(() => {
    // Start polling immediately, then try WebSocket
    startPolling();
    
    // Try WebSocket connection
    const wsTimeout = setTimeout(() => {
      connect();
    }, 1000);
    
    return () => {
      clearTimeout(wsTimeout);
      disconnect();
    };
  }, [connect, disconnect, startPolling]);

  return {
    isConnected,
    lastMessage,
    universeData,
    sendMessage,
    sendCommand,
    connect,
    disconnect,
  };
}

export default useWebSocket;
