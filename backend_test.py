#!/usr/bin/env python3
"""
Mother AI Backend API Testing Suite
Tests all API endpoints for the Mother AI Central Cognitive Organism
"""
import requests
import sys
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional

class MotherAITester:
    def __init__(self, base_url="https://unique-telecharge.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.session_id = f"test_session_{int(time.time())}"
        self.created_resources = {
            'projects': [],
            'societies': [],
            'agents': []
        }

    def run_test(self, name: str, method: str, endpoint: str, expected_status: int, 
                 data: Optional[Dict] = None, params: Optional[Dict] = None) -> tuple[bool, Dict]:
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   {method} {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Response: {response.text[:200]}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_health_endpoints(self):
        """Test basic health and status endpoints"""
        print("\n" + "="*50)
        print("🏥 TESTING HEALTH & STATUS ENDPOINTS")
        print("="*50)
        
        # Health check
        self.run_test("Health Check", "GET", "health", 200)
        
        # Root endpoint
        self.run_test("Root Endpoint", "GET", "", 200)

    def test_universe_endpoints(self):
        """Test universe control and monitoring endpoints"""
        print("\n" + "="*50)
        print("🌌 TESTING UNIVERSE ENDPOINTS")
        print("="*50)
        
        # Get metrics
        success, metrics = self.run_test("Universe Metrics", "GET", "universe/metrics", 200)
        if success:
            print(f"   Metrics: {json.dumps(metrics, indent=2)}")
        
        # Get snapshot
        success, snapshot = self.run_test("Universe Snapshot", "GET", "universe/snapshot", 200, params={"limit": 10})
        if success:
            print(f"   Agents in snapshot: {len(snapshot.get('agents', []))}")
        
        # Test universe controls
        self.run_test("Start Universe", "POST", "universe/start", 200)
        time.sleep(1)  # Let it run briefly
        
        self.run_test("Stop Universe", "POST", "universe/stop", 200)
        
        # Manual step
        self.run_test("Manual Step", "POST", "universe/step", 200)
        
        # Reset universe
        self.run_test("Reset Universe", "POST", "universe/reset", 200, params={"count": 15})

    def test_agents_endpoints(self):
        """Test agent management endpoints"""
        print("\n" + "="*50)
        print("🤖 TESTING AGENTS ENDPOINTS")
        print("="*50)
        
        # List agents
        success, agents_data = self.run_test("List Agents", "GET", "agents", 200, params={"limit": 20})
        agent_id = None
        if success and agents_data.get('agents'):
            agent_id = agents_data['agents'][0].get('id')
            print(f"   Found {len(agents_data['agents'])} agents")
        
        # Create new agent
        agent_data = {
            "position": {"x": 0.5, "y": 0.5, "z": 0.5},
            "traits": {"aggressiveness": 0.7, "cooperativeness": 0.3, "intelligence": 0.8},
            "energy": 2.0
        }
        success, new_agent = self.run_test("Create Agent", "POST", "agents", 200, data=agent_data)
        if success:
            created_agent_id = new_agent.get('id')
            self.created_resources['agents'].append(created_agent_id)
            print(f"   Created agent: {created_agent_id}")
            
            # Get specific agent
            self.run_test("Get Agent by ID", "GET", f"agents/{created_agent_id}", 200)
            
            # Update agent
            update_data = {"energy": 1.5, "traits": {"aggressiveness": 0.5}}
            self.run_test("Update Agent", "PATCH", f"agents/{created_agent_id}", 200, data=update_data)
        
        # Test with existing agent if available
        if agent_id:
            self.run_test("Get Existing Agent", "GET", f"agents/{agent_id}", 200)

    def test_chat_endpoints(self):
        """Test Mother AI chat functionality"""
        print("\n" + "="*50)
        print("🧠 TESTING MOTHER AI CHAT ENDPOINTS")
        print("="*50)
        
        # Test various chat commands
        test_messages = [
            "help",
            "metrics",
            "list agents",
            "status",
            "Bonjour Mother AI, comment allez-vous?",
            "start",
            "stop"
        ]
        
        for message in test_messages:
            chat_data = {"message": message, "session_id": self.session_id}
            success, response = self.run_test(f"Chat: '{message}'", "POST", "chat", 200, data=chat_data)
            if success:
                print(f"   Reply: {response.get('reply', '')[:100]}...")
                if response.get('command_type'):
                    print(f"   Command Type: {response.get('command_type')}")
            
            # Small delay between messages to avoid overwhelming
            time.sleep(0.5)
        
        # Get chat history
        self.run_test("Get Chat History", "GET", "chat/history", 200, params={"session_id": self.session_id, "limit": 10})
        
        # Clear chat history
        self.run_test("Clear Chat History", "DELETE", "chat/history", 200, params={"session_id": self.session_id})

    def test_projects_endpoints(self):
        """Test project management endpoints"""
        print("\n" + "="*50)
        print("📁 TESTING PROJECTS ENDPOINTS")
        print("="*50)
        
        # List projects
        self.run_test("List Projects", "GET", "projects", 200)
        
        # Create project
        project_data = {
            "name": f"Test Project {int(time.time())}",
            "description": "Automated test project for Mother AI system",
            "owner": "test_system"
        }
        success, project = self.run_test("Create Project", "POST", "projects", 200, data=project_data)
        if success:
            project_id = project.get('id')
            self.created_resources['projects'].append(project_id)
            print(f"   Created project: {project_id}")
            
            # Get specific project
            self.run_test("Get Project by ID", "GET", f"projects/{project_id}", 200)

    def test_societies_endpoints(self):
        """Test society management endpoints"""
        print("\n" + "="*50)
        print("🏛️ TESTING SOCIETIES ENDPOINTS")
        print("="*50)
        
        # List societies
        self.run_test("List Societies", "GET", "societies", 200)
        
        # Create society
        society_data = {
            "name": f"Test Society {int(time.time())}",
            "ethics": "cooperative",
            "description": "Automated test society for Mother AI system"
        }
        success, society = self.run_test("Create Society", "POST", "societies", 200, data=society_data)
        if success:
            society_id = society.get('id')
            self.created_resources['societies'].append(society_id)
            print(f"   Created society: {society_id}")
            
            # Get specific society
            self.run_test("Get Society by ID", "GET", f"societies/{society_id}", 200)
            
            # Add member to society (if we have agents)
            if self.created_resources['agents']:
                agent_id = self.created_resources['agents'][0]
                self.run_test("Add Society Member", "POST", f"societies/{society_id}/members", 200, 
                            params={"agent_id": agent_id})

    def test_events_endpoints(self):
        """Test event/logs endpoints"""
        print("\n" + "="*50)
        print("📋 TESTING EVENTS/LOGS ENDPOINTS")
        print("="*50)
        
        # Get events
        self.run_test("Get Events", "GET", "events", 200, params={"limit": 20})
        
        # Get events by type
        self.run_test("Get Agent Events", "GET", "events", 200, 
                     params={"event_type": "agent_born", "limit": 10})

    def test_memory_endpoints(self):
        """Test memory and timeline endpoints"""
        print("\n" + "="*50)
        print("🧠 TESTING MEMORY & TIMELINE ENDPOINTS")
        print("="*50)
        
        # Memory stats
        self.run_test("Memory Stats", "GET", "memory/stats", 200)
        
        # Create snapshot
        success, snapshot = self.run_test("Create Snapshot", "POST", "memory/snapshot", 200, 
                                        params={"label": "Test Snapshot", "notes": "Automated test"})
        
        # List snapshots
        self.run_test("List Snapshots", "GET", "memory/snapshots", 200, params={"limit": 10})
        
        # Get timeline
        self.run_test("Get Timeline", "GET", "memory/timeline", 200, params={"limit": 20})
        
        # Get epochs
        self.run_test("Get Epochs", "GET", "memory/epochs", 200, params={"limit": 10})
        
        # Get current epoch
        self.run_test("Get Current Epoch", "GET", "memory/epochs/current", 200)
        
        # Search memory
        self.run_test("Search Memory", "GET", "memory/search", 200, 
                     params={"query": "test", "limit": 10})
        
        # Store memory
        memory_data = {
            "memory_type": "observation",
            "title": "Test Memory",
            "content": "This is a test memory entry",
            "importance": 0.7,
            "tags": "test,automated"
        }
        self.run_test("Store Memory", "POST", "memory/store", 200, params=memory_data)

    def test_intelligence_endpoints(self):
        """Test intelligence analysis endpoints"""
        print("\n" + "="*50)
        print("🔬 TESTING INTELLIGENCE ENDPOINTS")
        print("="*50)
        
        # Analyze population
        success, analysis = self.run_test("Analyze Population", "POST", "intelligence/analyze/population", 200)
        if success:
            print(f"   Population analysis completed")
        
        # Detect patterns
        self.run_test("Detect Patterns", "POST", "intelligence/patterns", 200)
        
        # Predict future
        self.run_test("Predict Future", "POST", "intelligence/predict", 200, params={"ticks_ahead": 50})
        
        # Generate report
        self.run_test("Generate Intelligence Report", "POST", "intelligence/report", 200)
        
        # Ask intelligence question
        self.run_test("Ask Intelligence", "POST", "intelligence/ask", 200, 
                     params={"question": "What is the current state of the population?"})

    def test_orchestration_endpoints(self):
        """Test multi-AI orchestration endpoints"""
        print("\n" + "="*50)
        print("🎭 TESTING ORCHESTRATION ENDPOINTS")
        print("="*50)
        
        # Get orchestration stats
        success, stats = self.run_test("Orchestration Stats", "GET", "orchestration/stats", 200)
        if success:
            print(f"   Orchestration stats retrieved")
            if 'agents' in stats:
                for role, agent in stats['agents'].items():
                    print(f"   {role}: {agent.get('provider', 'unknown')}/{agent.get('model', 'unknown')} - {'ACTIVE' if agent.get('initialized') else 'OFFLINE'}")
        
        # Route task
        task_data = {
            "task_type": "summary",
            "prompt": "Summarize the current universe state",
        }
        self.run_test("Route Task", "POST", "orchestration/route", 200, params=task_data)
        
        # Get consensus
        consensus_data = {
            "prompt": "What is the best strategy for population growth?",
            "require_auditor": False
        }
        self.run_test("Get Consensus", "POST", "orchestration/consensus", 200, params=consensus_data)
        
        # Get auto reports
        self.run_test("Get Auto Reports", "GET", "orchestration/auto-reports", 200, params={"limit": 10})

    def test_governance_endpoints(self):
        """Test governance and intervention endpoints"""
        print("\n" + "="*50)
        print("🏛️ TESTING GOVERNANCE ENDPOINTS")
        print("="*50)
        
        # Test event injections
        events_to_test = [
            {"event_type": "energy_boost", "params": {"amount": 0.3}},
            {"event_type": "spawn_agents", "params": {"count": 3}},
            {"event_type": "mutation_wave", "params": {}},
        ]
        
        for event in events_to_test:
            success, result = self.run_test(f"Inject Event: {event['event_type']}", "POST", "governance/inject", 200, data=event)
            if success:
                print(f"   Event result: {result.get('message', 'No message')}")
            time.sleep(1)  # Small delay between events
        
        # Get interventions history
        self.run_test("Get Interventions", "GET", "governance/interventions", 200, params={"limit": 20})
        
        # Get scenarios
        self.run_test("Get Scenarios", "GET", "governance/scenarios", 200)
        
        # Get AI recommendation
        self.run_test("Get AI Recommendation", "POST", "governance/recommend", 200, 
                     params={"context": "Population is declining, need intervention strategy"})

    def test_replay_endpoints(self):
        """Test replay system endpoints"""
        print("\n" + "="*50)
        print("⏮️ TESTING REPLAY ENDPOINTS")
        print("="*50)
        
        # Get replay range
        success, range_data = self.run_test("Get Replay Range", "GET", "replay/range", 200)
        
        if success and range_data:
            # Get replay frame
            current_tick = range_data.get('current_tick', 0)
            if current_tick > 0:
                self.run_test("Get Replay Frame", "GET", f"replay/frame/{current_tick}", 200)
            
            # Create replay session
            start_tick = max(0, current_tick - 10)
            self.run_test("Create Replay Session", "POST", "replay/session", 200, 
                         params={"start_tick": start_tick, "end_tick": current_tick})

    def test_alerts_endpoints(self):
        """Test alerts system endpoints"""
        print("\n" + "="*50)
        print("🚨 TESTING ALERTS ENDPOINTS")
        print("="*50)
        
        # Get alerts
        self.run_test("Get Alerts", "GET", "alerts", 200, params={"unresolved_only": True, "limit": 20})

    def cleanup_resources(self):
        """Clean up created test resources"""
        print("\n" + "="*50)
        print("🧹 CLEANING UP TEST RESOURCES")
        print("="*50)
        
        # Delete created agents
        for agent_id in self.created_resources['agents']:
            self.run_test(f"Delete Agent {agent_id}", "DELETE", f"agents/{agent_id}", 200)
        
        # Delete created projects
        for project_id in self.created_resources['projects']:
            self.run_test(f"Delete Project {project_id}", "DELETE", f"projects/{project_id}", 200)
        
        # Note: Societies don't have delete endpoint in the current API

    def run_all_tests(self):
        """Run complete test suite"""
        print("🧠 MOTHER AI - BACKEND API TEST SUITE")
        print("="*60)
        print(f"Base URL: {self.base_url}")
        print(f"Session ID: {self.session_id}")
        print(f"Started at: {datetime.now().isoformat()}")
        
        try:
            # Run all test categories
            self.test_health_endpoints()
            self.test_universe_endpoints()
            self.test_agents_endpoints()
            self.test_chat_endpoints()
            self.test_projects_endpoints()
            self.test_societies_endpoints()
            self.test_events_endpoints()
            
            # Test Phase 1-6 features
            self.test_memory_endpoints()
            self.test_intelligence_endpoints()
            self.test_orchestration_endpoints()
            self.test_governance_endpoints()
            self.test_replay_endpoints()
            self.test_alerts_endpoints()
            
            # Cleanup
            self.cleanup_resources()
            
        except KeyboardInterrupt:
            print("\n⚠️ Tests interrupted by user")
        except Exception as e:
            print(f"\n💥 Unexpected error: {e}")
        
        # Final results
        print("\n" + "="*60)
        print("📊 FINAL TEST RESULTS")
        print("="*60)
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed / self.tests_run * 100):.1f}%" if self.tests_run > 0 else "0%")
        
        return self.tests_passed == self.tests_run

def main():
    """Main test runner"""
    tester = MotherAITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())