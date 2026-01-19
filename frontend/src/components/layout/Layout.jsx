import React from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { useUniverse } from '../../context/UniverseContext';
import { Toaster } from 'sonner';

export function Layout({ isConnected }) {
  const { metrics } = useUniverse();

  return (
    <div className="min-h-screen bg-background grid-bg">
      <Sidebar isConnected={isConnected} />
      <Header metrics={metrics} isConnected={isConnected} />
      
      <main className="ml-64 pt-16 min-h-screen">
        <div className="p-6">
          <Outlet />
        </div>
      </main>
      
      <Toaster 
        position="bottom-right" 
        theme="dark"
        toastOptions={{
          className: 'glass border-cyan-500/20',
        }}
      />
    </div>
  );
}

export default Layout;
