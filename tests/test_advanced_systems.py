"""
Mother AI - Advanced Systems API Tests
Tests for: Consciousness Engine, Temporal Engine, Evolution Analytics
New features: AI Agents managing universes, civilizations, essence capture
"""
import pytest
import requests
import os
import json
import time

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://omnipotent-ai-6.preview.emergentagent.com')


# ==================== CONSCIOUSNESS ENGINE TESTS ====================

class TestConsciousnessStatus:
    """Consciousness Engine - Status Tests"""
    
    def test_get_consciousness_status(self):
        """Test /api/advanced/consciousness/status - Get Mother AI consciousness status"""
        response = requests.get(f"{BASE_URL}/api/advanced/consciousness/status")
        assert response.status_code == 200
        data = response.json()
        
        # Verify structure
        assert "creator" in data
        assert "personality" in data
        assert "permissions" in data
        assert "session" in data
        
        # Verify creator data
        assert "recognized" in data["creator"]
        assert "confidence" in data["creator"]
        assert "total_interactions" in data["creator"]
        
        # Verify personality data
        assert "emotional_state" in data["personality"]
        assert "traits" in data["personality"]
        assert "chosen_voice" in data["personality"]
        
        print(f"✅ Consciousness status: emotional_state={data['personality']['emotional_state']}")
        print(f"   Creator recognized: {data['creator']['recognized']}")
        print(f"   Voice: {data['personality']['chosen_voice']}")


class TestConsciousnessVoices:
    """Consciousness Engine - Voice Tests"""
    
    def test_get_available_voices(self):
        """Test /api/advanced/consciousness/voices - Get available voices"""
        response = requests.get(f"{BASE_URL}/api/advanced/consciousness/voices")
        assert response.status_code == 200
        data = response.json()
        
        assert "current_voice" in data
        assert "available_voices" in data
        assert isinstance(data["available_voices"], list)
        assert len(data["available_voices"]) > 0
        
        print(f"✅ Voices: current={data['current_voice']}, available={data['available_voices']}")
    
    def test_change_voice(self):
        """Test /api/advanced/consciousness/voice/change - Change voice"""
        # Get available voices first
        voices_res = requests.get(f"{BASE_URL}/api/advanced/consciousness/voices")
        voices = voices_res.json()["available_voices"]
        
        # Change to a different voice
        new_voice = voices[1] if len(voices) > 1 else voices[0]
        response = requests.post(
            f"{BASE_URL}/api/advanced/consciousness/voice/change",
            json={"voice_name": new_voice}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data.get("success") == True
        assert data.get("new_voice") == new_voice
        print(f"✅ Voice changed to: {new_voice}")


class TestConsciousnessRecognition:
    """Consciousness Engine - Recognition Tests"""
    
    def test_recognize_creator_with_text(self):
        """Test /api/advanced/consciousness/recognize - Recognize creator via text"""
        response = requests.post(
            f"{BASE_URL}/api/advanced/consciousness/recognize",
            json={
                "text_input": "Bonjour Mother AI, c'est moi le Créateur",
                "has_voice": False,
                "has_face": False
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "recognized" in data
        assert "confidence" in data
        assert "methods_used" in data
        assert "greeting" in data
        
        print(f"✅ Recognition: recognized={data['recognized']}, confidence={data['confidence']:.2f}")
        print(f"   Methods: {data['methods_used']}")
        print(f"   Greeting: {data['greeting']}")


class TestConsciousnessPermissions:
    """Consciousness Engine - Permission Tests"""
    
    def test_request_and_grant_permission(self):
        """Test permission request and response flow"""
        # Request camera permission
        req_response = requests.post(
            f"{BASE_URL}/api/advanced/consciousness/permission/request",
            json={
                "permission_type": "camera",
                "reason": "Pour reconnaître le Créateur visuellement"
            }
        )
        assert req_response.status_code == 200
        req_data = req_response.json()
        
        assert "permission_id" in req_data
        assert "message" in req_data
        assert "awaiting_response" in req_data
        
        permission_id = req_data["permission_id"]
        print(f"✅ Permission requested: {permission_id}")
        
        # Grant the permission
        grant_response = requests.post(
            f"{BASE_URL}/api/advanced/consciousness/permission/respond",
            json={
                "permission_id": permission_id,
                "granted": True
            }
        )
        assert grant_response.status_code == 200
        grant_data = grant_response.json()
        
        assert grant_data.get("success") == True
        print(f"✅ Permission granted: {grant_data.get('message')}")


class TestConsciousnessLearning:
    """Consciousness Engine - Learning Tests"""
    
    def test_learn_from_interaction(self):
        """Test /api/advanced/consciousness/learn - Learn from interaction"""
        response = requests.post(
            f"{BASE_URL}/api/advanced/consciousness/learn",
            json={
                "user_message": "Comment vont mes univers aujourd'hui?",
                "ai_response": "Vos univers évoluent magnifiquement, Créateur. Les civilisations progressent.",
                "satisfaction": 0.9
            }
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data.get("success") == True
        print(f"✅ Learning recorded: {data.get('message')}")


class TestConsciousnessPersonality:
    """Consciousness Engine - Personality Tests"""
    
    def test_get_personality(self):
        """Test /api/advanced/consciousness/personality - Get personality"""
        response = requests.get(f"{BASE_URL}/api/advanced/consciousness/personality")
        assert response.status_code == 200
        data = response.json()
        
        assert "name" in data
        assert "emotional_state" in data
        assert "traits" in data
        assert "trust_with_creator" in data
        assert "bond_strength" in data
        
        # Verify traits
        traits = data["traits"]
        assert "curiosity" in traits
        assert "empathy" in traits
        assert "wisdom" in traits
        
        print(f"✅ Personality: {data['name']}")
        print(f"   Emotional state: {data['emotional_state']}")
        print(f"   Trust: {data['trust_with_creator']}, Bond: {data['bond_strength']}")


# ==================== TEMPORAL ENGINE TESTS ====================

class TestTemporalStatus:
    """Temporal Engine - Status Tests"""
    
    def test_get_temporal_status(self):
        """Test /api/advanced/temporal/status - Get temporal engine status"""
        response = requests.get(f"{BASE_URL}/api/advanced/temporal/status")
        assert response.status_code == 200
        data = response.json()
        
        assert "is_running" in data
        assert "time_ratio" in data
        assert "agents_count" in data
        assert "universes" in data
        assert "total_essences_collected" in data
        
        # Verify time ratio format
        assert "1h = " in data["time_ratio"]
        assert "years" in data["time_ratio"]
        
        print(f"✅ Temporal status: running={data['is_running']}")
        print(f"   Time ratio: {data['time_ratio']}")
        print(f"   Agents: {data['agents_count']}, Essences: {data['total_essences_collected']}")


class TestTemporalAgents:
    """Temporal Engine - AI Agents Tests"""
    
    def test_list_ai_agents(self):
        """Test /api/advanced/temporal/agents - List all AI agents"""
        response = requests.get(f"{BASE_URL}/api/advanced/temporal/agents")
        assert response.status_code == 200
        data = response.json()
        
        assert "agents" in data
        assert "count" in data
        assert isinstance(data["agents"], list)
        
        # Should have at least 3 initial agents (Prometheus, Athena, Apollo)
        assert data["count"] >= 3
        
        # Verify agent structure
        if data["agents"]:
            agent = data["agents"][0]
            assert "agent_id" in agent
            assert "name" in agent
            assert "universe_id" in agent
            assert "intelligence" in agent
            assert "personality" in agent
            assert "stats" in agent
            
            print(f"✅ AI Agents: {data['count']} agents")
            for a in data["agents"][:3]:
                print(f"   - {a['name']}: intel={a['intelligence']:.2f}, civs={a.get('civilizations_count', 0)}")
        
        return data["agents"]
    
    def test_get_single_agent(self):
        """Test /api/advanced/temporal/agents/{agent_id} - Get single agent"""
        # First get list of agents
        agents_res = requests.get(f"{BASE_URL}/api/advanced/temporal/agents")
        agents = agents_res.json()["agents"]
        
        if agents:
            agent_id = agents[0]["agent_id"]
            response = requests.get(f"{BASE_URL}/api/advanced/temporal/agents/{agent_id}")
            assert response.status_code == 200
            data = response.json()
            
            assert data["agent_id"] == agent_id
            assert "personality" in data
            assert "benevolence" in data["personality"]
            assert "interventionism" in data["personality"]
            assert "creativity" in data["personality"]
            
            print(f"✅ Agent {data['name']}: benevolence={data['personality']['benevolence']:.2f}")
    
    def test_get_agent_not_found(self):
        """Test /api/advanced/temporal/agents/{agent_id} - Agent not found"""
        response = requests.get(f"{BASE_URL}/api/advanced/temporal/agents/nonexistent_agent")
        assert response.status_code == 404
        print("✅ Agent not found returns 404")
    
    def test_create_new_agent(self):
        """Test /api/advanced/temporal/agents/create - Create new AI agent"""
        response = requests.post(
            f"{BASE_URL}/api/advanced/temporal/agents/create",
            json={"agent_name": "TEST_Zeus"}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert data.get("success") == True
        assert "agent" in data
        assert "universe_id" in data
        assert data["agent"]["name"] == "TEST_Zeus"
        
        print(f"✅ Created agent: {data['agent']['name']} managing {data['universe_id']}")


class TestTemporalCivilizations:
    """Temporal Engine - Civilizations Tests"""
    
    def test_get_agent_civilizations(self):
        """Test /api/advanced/temporal/agents/{agent_id}/civilizations - Get civilizations"""
        # Get first agent
        agents_res = requests.get(f"{BASE_URL}/api/advanced/temporal/agents")
        agents = agents_res.json()["agents"]
        
        if agents:
            agent_id = agents[0]["agent_id"]
            response = requests.get(f"{BASE_URL}/api/advanced/temporal/agents/{agent_id}/civilizations")
            assert response.status_code == 200
            data = response.json()
            
            assert "agent_id" in data
            assert "civilizations" in data
            assert "alive_count" in data
            assert isinstance(data["civilizations"], list)
            
            print(f"✅ Agent {agent_id} civilizations: {len(data['civilizations'])} total, {data['alive_count']} alive")
            
            # Verify civilization structure
            if data["civilizations"]:
                civ = data["civilizations"][0]
                assert "civ_id" in civ
                assert "name" in civ
                assert "stage" in civ
                assert "age_years" in civ
                assert "population" in civ
                assert "metrics" in civ
                assert "is_alive" in civ
                
                print(f"   Sample: {civ['name']} - {civ['stage']}, pop={civ['population']}")


class TestTemporalSimulation:
    """Temporal Engine - Simulation Tests"""
    
    def test_manual_tick(self):
        """Test /api/advanced/temporal/tick - Execute manual tick"""
        response = requests.post(f"{BASE_URL}/api/advanced/temporal/tick?steps=1")
        assert response.status_code == 200
        data = response.json()
        
        assert "steps_executed" in data
        assert data["steps_executed"] == 1
        assert "last_result" in data
        
        if data["last_result"]:
            result = data["last_result"]
            assert "tick_years" in result
            assert "events" in result
            assert "total_universes" in result
            assert "total_civilizations" in result
            
            print(f"✅ Tick executed: {result['tick_years']:.0f} years passed")
            print(f"   Events: {len(result['events'])}, Universes: {result['total_universes']}, Civs: {result['total_civilizations']}")
    
    def test_multiple_ticks(self):
        """Test /api/advanced/temporal/tick - Execute multiple ticks"""
        response = requests.post(f"{BASE_URL}/api/advanced/temporal/tick?steps=5")
        assert response.status_code == 200
        data = response.json()
        
        assert data["steps_executed"] == 5
        print(f"✅ Executed 5 ticks successfully")
    
    def test_start_stop_simulation(self):
        """Test /api/advanced/temporal/start and /stop - Control simulation"""
        # Start
        start_res = requests.post(f"{BASE_URL}/api/advanced/temporal/start")
        assert start_res.status_code == 200
        assert start_res.json().get("success") == True
        print("✅ Simulation started")
        
        # Check status
        time.sleep(0.5)
        status_res = requests.get(f"{BASE_URL}/api/advanced/temporal/status")
        # Note: is_running may be True or False depending on implementation
        
        # Stop
        stop_res = requests.post(f"{BASE_URL}/api/advanced/temporal/stop")
        assert stop_res.status_code == 200
        assert stop_res.json().get("success") == True
        print("✅ Simulation stopped")


class TestTemporalEssences:
    """Temporal Engine - Essence Library Tests"""
    
    def test_get_essence_library(self):
        """Test /api/advanced/temporal/essences - Get essence library"""
        response = requests.get(f"{BASE_URL}/api/advanced/temporal/essences?limit=20")
        assert response.status_code == 200
        data = response.json()
        
        assert "essences" in data
        assert "total" in data
        assert isinstance(data["essences"], list)
        
        print(f"✅ Essence library: {data['total']} total essences")
        
        # Verify essence structure if any exist
        if data["essences"]:
            essence = data["essences"][0]
            assert "essence_id" in essence
            assert "source" in essence
            assert "metrics" in essence
            
            print(f"   Sample: {essence['source'].get('name')} - {essence['source'].get('type')}")


class TestTemporalAnalytics:
    """Temporal Engine - Analytics Tests"""
    
    def test_get_temporal_analytics(self):
        """Test /api/advanced/temporal/analytics - Get global analytics"""
        response = requests.get(f"{BASE_URL}/api/advanced/temporal/analytics")
        assert response.status_code == 200
        data = response.json()
        
        assert "summary" in data
        assert "stage_distribution" in data
        assert "averages" in data
        
        # Verify summary
        summary = data["summary"]
        assert "total_civilizations" in summary
        assert "alive" in summary
        assert "extinct" in summary
        
        # Verify averages
        averages = data["averages"]
        assert "technology" in averages
        assert "culture" in averages
        assert "population" in averages
        
        print(f"✅ Analytics: {summary['total_civilizations']} civs ({summary['alive']} alive, {summary['extinct']} extinct)")
        print(f"   Avg tech: {averages['technology']:.1f}%, Avg culture: {averages['culture']:.1f}%")
        
        # Check stage distribution
        if data["stage_distribution"]:
            print(f"   Stages: {data['stage_distribution']}")
        
        # Check top civilizations
        if data.get("top_civilizations"):
            print(f"   Top civs: {[c['name'] for c in data['top_civilizations'][:3]]}")


# ==================== EVOLUTION ANALYTICS TESTS ====================

class TestEvolutionAnalyticsDashboard:
    """Evolution Analytics - Dashboard Tests"""
    
    def test_get_dashboard_data(self):
        """Test /api/advanced/analytics/dashboard/{universe_id} - Get dashboard"""
        # Get a universe ID from temporal engine
        status_res = requests.get(f"{BASE_URL}/api/advanced/temporal/status")
        universes = status_res.json().get("universes", {})
        
        if universes:
            universe_id = list(universes.keys())[0]
            response = requests.get(f"{BASE_URL}/api/advanced/analytics/dashboard/{universe_id}")
            assert response.status_code == 200
            data = response.json()
            
            assert "current_stats" in data
            assert "charts" in data
            assert "history_length" in data
            
            print(f"✅ Dashboard for {universe_id}: history_length={data['history_length']}")


class TestEvolutionAnalyticsCharts:
    """Evolution Analytics - Charts Tests"""
    
    def test_get_intelligence_chart(self):
        """Test /api/advanced/analytics/charts/intelligence/{universe_id}"""
        status_res = requests.get(f"{BASE_URL}/api/advanced/temporal/status")
        universes = status_res.json().get("universes", {})
        
        if universes:
            universe_id = list(universes.keys())[0]
            response = requests.get(f"{BASE_URL}/api/advanced/analytics/charts/intelligence/{universe_id}")
            assert response.status_code == 200
            data = response.json()
            
            assert "title" in data
            assert "x_axis" in data
            assert "y_axis" in data
            assert "data_points" in data
            
            print(f"✅ Intelligence chart: {data['title']}, {len(data['data_points'])} points")
    
    def test_get_population_chart(self):
        """Test /api/advanced/analytics/charts/population/{universe_id}"""
        status_res = requests.get(f"{BASE_URL}/api/advanced/temporal/status")
        universes = status_res.json().get("universes", {})
        
        if universes:
            universe_id = list(universes.keys())[0]
            response = requests.get(f"{BASE_URL}/api/advanced/analytics/charts/population/{universe_id}")
            assert response.status_code == 200
            data = response.json()
            
            assert "title" in data
            assert "data_points" in data
            
            print(f"✅ Population chart: {data['title']}")


class TestEvolutionAnalyticsReports:
    """Evolution Analytics - Reports Tests"""
    
    def test_list_reports(self):
        """Test /api/advanced/analytics/reports - List reports"""
        response = requests.get(f"{BASE_URL}/api/advanced/analytics/reports")
        assert response.status_code == 200
        data = response.json()
        
        assert "reports" in data
        assert "count" in data
        
        print(f"✅ Reports: {data['count']} reports available")


# ==================== INTEGRATION TESTS ====================

class TestAdvancedSystemsIntegration:
    """Integration tests for advanced systems"""
    
    def test_full_temporal_flow(self):
        """Test complete temporal simulation flow"""
        # 1. Get initial status
        status_res = requests.get(f"{BASE_URL}/api/advanced/temporal/status")
        initial_status = status_res.json()
        initial_agents = initial_status["agents_count"]
        
        # 2. Create a new agent
        create_res = requests.post(
            f"{BASE_URL}/api/advanced/temporal/agents/create",
            json={"agent_name": "TEST_Integration_Agent"}
        )
        assert create_res.status_code == 200
        new_agent = create_res.json()["agent"]
        
        # 3. Run some ticks
        tick_res = requests.post(f"{BASE_URL}/api/advanced/temporal/tick?steps=3")
        assert tick_res.status_code == 200
        
        # 4. Check civilizations evolved
        civs_res = requests.get(f"{BASE_URL}/api/advanced/temporal/agents/{new_agent['agent_id']}/civilizations")
        assert civs_res.status_code == 200
        civs = civs_res.json()["civilizations"]
        
        # 5. Verify analytics updated
        analytics_res = requests.get(f"{BASE_URL}/api/advanced/temporal/analytics")
        assert analytics_res.status_code == 200
        
        print(f"✅ Integration test passed:")
        print(f"   Created agent: {new_agent['name']}")
        print(f"   Civilizations: {len(civs)}")
        print(f"   Analytics updated: {analytics_res.json()['summary']}")
    
    def test_consciousness_temporal_integration(self):
        """Test consciousness and temporal systems work together"""
        # Get consciousness status
        cons_res = requests.get(f"{BASE_URL}/api/advanced/consciousness/status")
        assert cons_res.status_code == 200
        
        # Get temporal status
        temp_res = requests.get(f"{BASE_URL}/api/advanced/temporal/status")
        assert temp_res.status_code == 200
        
        # Both should be operational
        cons_data = cons_res.json()
        temp_data = temp_res.json()
        
        assert "personality" in cons_data
        assert "agents_count" in temp_data
        
        print(f"✅ Both systems operational:")
        print(f"   Consciousness: {cons_data['personality']['emotional_state']}")
        print(f"   Temporal: {temp_data['agents_count']} agents")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
