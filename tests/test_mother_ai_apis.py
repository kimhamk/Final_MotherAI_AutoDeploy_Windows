"""
Mother AI - Backend API Tests
Tests for Voice, Web Search, Chat, Universe, and Evolution APIs
"""
import pytest
import requests
import os
import json

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://omnipotent-ai-6.preview.emergentagent.com')

class TestHealthEndpoints:
    """Health and status endpoint tests"""
    
    def test_health_check(self):
        """Test /api/health endpoint"""
        response = requests.get(f"{BASE_URL}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "timestamp" in data
        print(f"✅ Health check passed: {data['service']}")
    
    def test_root_endpoint(self):
        """Test /api/ root endpoint"""
        response = requests.get(f"{BASE_URL}/api/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Mother AI" in data["message"]
        print(f"✅ Root endpoint passed")


class TestVoiceAPI:
    """Voice Engine (Jarvis) API tests"""
    
    def test_voice_config(self):
        """Test /api/voice/config - Get voice configuration"""
        response = requests.get(f"{BASE_URL}/api/voice/config")
        assert response.status_code == 200
        data = response.json()
        assert "current_voice" in data
        assert "available_voices" in data
        assert "speed" in data
        assert data["current_voice"] == "nova"  # Default voice
        print(f"✅ Voice config: {data['current_voice']}, voices: {len(data['available_voices'])}")
    
    def test_text_to_speech(self):
        """Test /api/voice/tts - Text to Speech"""
        response = requests.post(
            f"{BASE_URL}/api/voice/tts",
            json={"text": "Bonjour, je suis Mother AI", "voice": "nova", "speed": 1.0}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "audio_base64" in data
        assert len(data["audio_base64"]) > 100  # Should have audio data
        print(f"✅ TTS success: {data['text_length']} chars, voice: {data['voice']}")
    
    def test_set_voice(self):
        """Test /api/voice/set-voice - Change voice"""
        response = requests.post(f"{BASE_URL}/api/voice/set-voice?voice=echo")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["voice"] == "echo"
        print(f"✅ Voice changed to: {data['voice']}")
        
        # Reset to default
        requests.post(f"{BASE_URL}/api/voice/set-voice?voice=nova")
    
    def test_set_speed(self):
        """Test /api/voice/set-speed - Change speech speed"""
        response = requests.post(f"{BASE_URL}/api/voice/set-speed?speed=1.2")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["speed"] == 1.2
        print(f"✅ Speed changed to: {data['speed']}")
        
        # Reset to default
        requests.post(f"{BASE_URL}/api/voice/set-speed?speed=1.0")


class TestWebSearchAPI:
    """Web Search Engine API tests"""
    
    def test_web_search(self):
        """Test /api/web/search - Web search"""
        response = requests.post(
            f"{BASE_URL}/api/web/search",
            json={"query": "artificial intelligence", "num_results": 3}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "results" in data
        print(f"✅ Web search: {data['num_results']} results requested")
    
    def test_web_history(self):
        """Test /api/web/history - Get search history"""
        response = requests.get(f"{BASE_URL}/api/web/history?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "history" in data
        print(f"✅ Web history: {len(data['history'])} entries")


class TestChatAPI:
    """Mother AI Chat API tests"""
    
    def test_chat_help_command(self):
        """Test /api/chat - Help command"""
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json={"message": "help", "session_id": "test_session"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        assert "command_type" in data
        assert data["command_type"] == "help"
        print(f"✅ Chat help command: {data['command_type']}")
    
    def test_chat_metrics_command(self):
        """Test /api/chat - Metrics command"""
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json={"message": "metrics", "session_id": "test_session"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        assert "data" in data
        print(f"✅ Chat metrics command: {data['command_type']}")
    
    def test_chat_status_command(self):
        """Test /api/chat - Status command"""
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json={"message": "status", "session_id": "test_session"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        print(f"✅ Chat status command: {data['command_type']}")
    
    def test_chat_history(self):
        """Test /api/chat/history - Get chat history"""
        response = requests.get(f"{BASE_URL}/api/chat/history?session_id=test_session&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "messages" in data
        print(f"✅ Chat history: {len(data['messages'])} messages")


class TestUniverseAPI:
    """Universe Control API tests"""
    
    def test_universe_metrics(self):
        """Test /api/universe/metrics - Get universe metrics"""
        response = requests.get(f"{BASE_URL}/api/universe/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "total_agents" in data
        assert "alive_agents" in data
        assert "tick" in data
        assert "is_running" in data
        print(f"✅ Universe metrics: tick={data['tick']}, agents={data['alive_agents']}")
    
    def test_universe_snapshot(self):
        """Test /api/universe/snapshot - Get universe snapshot"""
        response = requests.get(f"{BASE_URL}/api/universe/snapshot?limit=50")
        assert response.status_code == 200
        data = response.json()
        assert "agents" in data
        assert "tick" in data
        assert "count" in data
        print(f"✅ Universe snapshot: {data['count']} agents")
    
    def test_universe_reset(self):
        """Test /api/universe/reset - Reset universe"""
        response = requests.post(f"{BASE_URL}/api/universe/reset?count=25")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "reset"
        assert data["agents_count"] == 25
        print(f"✅ Universe reset: {data['agents_count']} agents")


class TestEvolutionAPI:
    """Advanced Evolution (NanoAgents) API tests"""
    
    def test_create_nano_agent(self):
        """Test /api/evolution/create-agent - Create NanoAgent"""
        response = requests.post(f"{BASE_URL}/api/evolution/create-agent?specialty=explorer")
        assert response.status_code == 200
        data = response.json()
        assert "agent_id" in data
        assert "genes" in data
        assert "status" in data
        assert data["status"] == "active"
        print(f"✅ NanoAgent created: {data['agent_id']}, specialty: {data['specialty']}")
        return data["agent_id"]
    
    def test_get_evolution_agents(self):
        """Test /api/evolution/agents - Get all NanoAgents"""
        response = requests.get(f"{BASE_URL}/api/evolution/agents")
        assert response.status_code == 200
        data = response.json()
        assert "agents" in data
        assert "count" in data
        print(f"✅ Evolution agents: {data['count']} agents")
    
    def test_get_elite_group(self):
        """Test /api/evolution/elite - Get elite group"""
        response = requests.get(f"{BASE_URL}/api/evolution/elite")
        assert response.status_code == 200
        data = response.json()
        assert "elite_agents" in data
        assert "artifacts" in data
        print(f"✅ Elite group: {len(data['elite_agents'])} elite agents")
    
    def test_evolution_step(self):
        """Test /api/evolution/step - Run evolution step"""
        response = requests.post(f"{BASE_URL}/api/evolution/step")
        assert response.status_code == 200
        data = response.json()
        assert "tick" in data
        assert "active_agents" in data
        print(f"✅ Evolution step: {data['active_agents']} active agents")


class TestAgentsAPI:
    """Agent CRUD API tests"""
    
    def test_list_agents(self):
        """Test /api/agents - List agents"""
        response = requests.get(f"{BASE_URL}/api/agents?alive_only=true&limit=50")
        assert response.status_code == 200
        data = response.json()
        assert "agents" in data
        assert "count" in data
        print(f"✅ Agents list: {data['count']} agents")
    
    def test_create_agent(self):
        """Test /api/agents - Create agent"""
        response = requests.post(
            f"{BASE_URL}/api/agents",
            json={"energy": 1.5}
        )
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "marker" in data
        print(f"✅ Agent created: {data['marker']}")
        return data["id"]


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
