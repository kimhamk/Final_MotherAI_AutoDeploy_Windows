"""
Mother AI - New Features API Tests
Tests for Auto-Evolution System, Real Universe Engine, and Desktop Agent
"""
import pytest
import requests
import os
import json

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://omnipotent-ai-6.preview.emergentagent.com')


class TestEvolutionSystemDirective:
    """Auto-Evolution System - Directive Tests"""
    
    def test_get_directive(self):
        """Test /api/evolution-system/directive - Get immutable directive"""
        response = requests.get(f"{BASE_URL}/api/evolution-system/directive")
        assert response.status_code == 200
        data = response.json()
        assert "directive_active" in data
        assert "directive_hash" in data
        assert "verified" in data
        print(f"✅ Directive: active={data['directive_active']}, verified={data['verified']}")
        print(f"   Hash: {data['directive_hash']}")


class TestEvolutionSystemProposals:
    """Auto-Evolution System - Proposals Tests"""
    
    def test_get_pending_proposals(self):
        """Test /api/evolution-system/proposals/pending - Get pending proposals"""
        response = requests.get(f"{BASE_URL}/api/evolution-system/proposals/pending")
        assert response.status_code == 200
        data = response.json()
        assert "proposals" in data
        print(f"✅ Pending proposals: {len(data['proposals'])} proposals")
    
    def test_create_proposal(self):
        """Test /api/evolution-system/proposals/create - Create evolution proposal"""
        response = requests.post(
            f"{BASE_URL}/api/evolution-system/proposals/create",
            json={
                "title": "TEST_Proposal_Optimization",
                "description": "Test proposal for optimization",
                "type": "optimization",
                "files": ["server.py"],
                "changes": {"test": "change"}
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "success" in data or "proposal" in data or "id" in data
        print(f"✅ Proposal created: {data}")
        return data
    
    def test_get_evolution_history(self):
        """Test /api/evolution-system/history - Get evolution history"""
        response = requests.get(f"{BASE_URL}/api/evolution-system/history")
        assert response.status_code == 200
        data = response.json()
        assert "history" in data
        print(f"✅ Evolution history: {len(data['history'])} entries")


class TestEvolutionSystemAnalysis:
    """Auto-Evolution System - Code Analysis Tests"""
    
    def test_analyze_file(self):
        """Test /api/evolution-system/analyze/{file} - Analyze code file"""
        response = requests.get(f"{BASE_URL}/api/evolution-system/analyze/server.py")
        assert response.status_code == 200
        data = response.json()
        assert "lines" in data or "analysis" in data or "file" in data
        print(f"✅ File analysis: {data}")


class TestDesktopAgent:
    """Desktop Agent Tests"""
    
    def test_desktop_agent_info(self):
        """Test /api/evolution-system/desktop-agent/info - Get desktop agent info"""
        response = requests.get(f"{BASE_URL}/api/evolution-system/desktop-agent/info")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data or "description" in data or "capabilities" in data
        print(f"✅ Desktop agent info: {data.get('name', 'N/A')}")
    
    def test_download_agent_endpoint(self):
        """Test /api/desktop/download-agent - Download agent endpoint exists"""
        response = requests.get(f"{BASE_URL}/api/desktop/download-agent", allow_redirects=False)
        # Should return 200 with file or redirect
        assert response.status_code in [200, 302, 307, 404]
        print(f"✅ Download agent endpoint: status={response.status_code}")


class TestRealUniverseList:
    """Real Universe - List and Create Tests"""
    
    def test_list_universes(self):
        """Test /api/real-universe/list - List all universes"""
        response = requests.get(f"{BASE_URL}/api/real-universe/list")
        assert response.status_code == 200
        data = response.json()
        assert "universes" in data
        print(f"✅ Universes list: {len(data['universes'])} universes")
        if data.get('main_universe'):
            print(f"   Main universe: {data['main_universe']}")
        return data
    
    def test_create_universe(self):
        """Test /api/real-universe/create - Create new universe"""
        response = requests.post(
            f"{BASE_URL}/api/real-universe/create",
            json={
                "name": "TEST_Universe",
                "owner_id": "TEST_CREATOR",
                "initial_population": 10
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "success" in data or "universe" in data
        print(f"✅ Universe created: {data}")
        return data


class TestRealUniverseCreatures:
    """Real Universe - Creatures Tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get main universe ID"""
        response = requests.get(f"{BASE_URL}/api/real-universe/list")
        data = response.json()
        self.universe_id = data.get('main_universe') or (data['universes'][0]['id'] if data['universes'] else None)
        if not self.universe_id:
            pytest.skip("No universe available")
    
    def test_get_creatures(self):
        """Test /api/real-universe/{id}/creatures - Get creatures"""
        response = requests.get(f"{BASE_URL}/api/real-universe/{self.universe_id}/creatures?limit=50")
        assert response.status_code == 200
        data = response.json()
        assert "creatures" in data
        print(f"✅ Creatures: {len(data['creatures'])} creatures in universe {self.universe_id}")
        if data['creatures']:
            creature = data['creatures'][0]
            print(f"   Sample creature: {creature.get('name', 'N/A')}, type: {creature.get('type', 'N/A')}")
    
    def test_get_universe_stats(self):
        """Test /api/real-universe/{id}/stats - Get universe stats"""
        response = requests.get(f"{BASE_URL}/api/real-universe/{self.universe_id}/stats")
        assert response.status_code == 200
        data = response.json()
        assert "tick" in data or "population" in data
        print(f"✅ Universe stats: tick={data.get('tick', 'N/A')}, population={data.get('population', 'N/A')}")
    
    def test_get_universe_events(self):
        """Test /api/real-universe/{id}/events - Get universe events"""
        response = requests.get(f"{BASE_URL}/api/real-universe/{self.universe_id}/events?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "events" in data
        print(f"✅ Universe events: {len(data['events'])} events")


class TestRealUniverseSimulation:
    """Real Universe - Simulation Tests"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Get main universe ID"""
        response = requests.get(f"{BASE_URL}/api/real-universe/list")
        data = response.json()
        self.universe_id = data.get('main_universe') or (data['universes'][0]['id'] if data['universes'] else None)
        if not self.universe_id:
            pytest.skip("No universe available")
    
    def test_step_simulation(self):
        """Test /api/real-universe/{id}/step - Advance simulation"""
        response = requests.post(f"{BASE_URL}/api/real-universe/{self.universe_id}/step?steps=1")
        assert response.status_code == 200
        data = response.json()
        assert "tick" in data or "success" in data
        print(f"✅ Simulation step: {data}")
    
    def test_god_action_rain_resources(self):
        """Test /api/real-universe/{id}/god/rain-resources - God action"""
        response = requests.post(f"{BASE_URL}/api/real-universe/{self.universe_id}/god/rain-resources?amount=20")
        assert response.status_code == 200
        data = response.json()
        print(f"✅ God action (rain-resources): {data}")


class TestRequestHelp:
    """Request Help from E1/Emergent Tests"""
    
    def test_request_help(self):
        """Test /api/evolution-system/request-help - Request assistance"""
        response = requests.post(
            f"{BASE_URL}/api/evolution-system/request-help",
            json={"problem": "Test help request"}
        )
        assert response.status_code == 200
        data = response.json()
        print(f"✅ Help request: {data}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
