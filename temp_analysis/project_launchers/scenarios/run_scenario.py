from physics_models.chemistry import gibbs_free_energy
from physics_models.quantum import QuantumState
from physics_models.human_physics import circadian_factor, stress_modifier

import yaml
import json
import time
import os
from agent_evolution.agent_manager import EvolutionManager
from cortex_center.probability_hub import ProbabilityHub
from virtual_quantum_core.virtual_quantum_core import VirtualQuantumCore

ARCHIVE_DIR = 'scenarios/archive'
PLANET_REGISTRY = 'scenarios/planet_registry.json'
EXPEDITIONS_FILE = 'scenarios/expeditions.json'
ARTIFACTS_FILE = 'scenarios/artifacts.json'

def ensure_files():
    os.makedirs(ARCHIVE_DIR, exist_ok=True)
    if not os.path.exists(PLANET_REGISTRY):
        with open(PLANET_REGISTRY,'w') as f:
            json.dump({
                "Zeta": {"type":"planet", "status":"unexplored", "last_mission":None, "energy_flow":0.0},
                "Luna": {"type":"colony", "status":"waiting", "last_mission":None, "energy_flow":0.0}
            }, f, indent=2)
    if not os.path.exists(EXPEDITIONS_FILE):
        with open(EXPEDITIONS_FILE,'w') as f:
            json.dump({}, f)
    if not os.path.exists(ARTIFACTS_FILE):
        with open(ARTIFACTS_FILE,'w') as f:
            json.dump([], f)

def load_yaml(path):
    with open(path) as f:
        return yaml.safe_load(f)

def save_json(path, data):
    with open(path,'w') as f:
        json.dump(data,f, indent=2)

def load_json(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}

def update_planet(planet, updates):
    data = load_json(PLANET_REGISTRY)
    if planet in data:
        data[planet].update(updates)
        save_json(PLANET_REGISTRY, data)

def register_expedition(scenario_id, status, details):
    expeditions = load_json(EXPEDITIONS_FILE)
    expeditions[scenario_id] = {"status": status, "details": details, "last_updated": time.time()}
    save_json(EXPEDITIONS_FILE, expeditions)

def add_artifact(artifact):
    artifacts = load_json(ARTIFACTS_FILE)
    artifacts.append(artifact)
    save_json(ARTIFACTS_FILE, artifacts)

def run_scenario(path):
    ensure_files()
    scenario = load_yaml(path)
    em = EvolutionManager()
    prob_hub = ProbabilityHub()
    vqc = VirtualQuantumCore()
    vqc.start()

    scenario_id = scenario.get('scenario_id','unknown')
    print(f"Running scenario {scenario_id}")
    register_expedition(scenario_id,'running', {'scenario': scenario})

    # Example: handle gravity_energy_mission
    if scenario_id == 'gravity_energy_mission':
        # Exploration phase
        em.step()
        update_planet("Zeta", {"status":"explored", "last_mission": scenario_id})
        # Simulate getting data (placeholder for real data)
        grav_data = {"fluctuation_strength": 0.9}
        energy_model = scenario['parameters']['energy_model']
        # Simulate energy output
        base = grav_data["fluctuation_strength"] * energy_model["coupling_coefficient"]
        optimizer_agent = next((a for a in em.agents.values() if a.specialty=='optimizer'), None)
        analyst_agent = next((a for a in em.agents.values() if a.specialty=='data_analyst'), None)
        defender_agent = next((a for a in em.agents.values() if a.specialty=='defender'), None)
        if not optimizer_agent or not analyst_agent:
            print("Required agents missing.")
        ratio = base * (1 + (optimizer_agent.genes.get('optimization',0)*0.1 if optimizer_agent else 1)) 
        ratio = ratio # cost factor assumed 1
        print(f"Simulated profitability ratio: {ratio:.3f}")
        success_threshold = scenario['phases'][1]['success_threshold']['energy_output_ratio']
        if ratio >= success_threshold:
            # fusion
            new_agent = analyst_agent.reproduce_with(optimizer_agent)
            new_agent.specialty = 'synthesizer'
            new_agent.agent_id = 'Synthétiseur_Gravite_Energie'
            em.agents[new_agent.agent_id] = new_agent
            em.log_event("fusion_success", {"child": new_agent.agent_id, "parents":[analyst_agent.agent_id, optimizer_agent.agent_id]})
            em.save_agents()
            # update belief
            hypothesis = 'gravity_energy_model_viable'
            try:
                current = prob_hub.get_belief(hypothesis)
            except AttributeError:
                # fallback store in internal dict
                prob_hub.beliefs = getattr(prob_hub, 'beliefs', {})
                current = prob_hub.beliefs.get(hypothesis,0.5)
                prob_hub.beliefs[hypothesis] = current
            updated = min(1.0, current + 0.3)
            if hasattr(prob_hub, 'set_belief'):
                prob_hub.set_belief(hypothesis, updated)
            else:
                prob_hub.beliefs[hypothesis] = updated
            # propose extension: create new goal entry
            goals_path = 'digital_brain/goals.json'
            if os.path.exists(goals_path):
                with open(goals_path,'r') as gf:
                    goals = json.load(gf)
            else:
                goals = []
            goals.append({
                "title":"Étendre modèle gravitationnel à la colonie lunaire",
                "ambition_level":0.9,
                "status":"proposed",
                "origin":f"scenario:{scenario_id}",
                "opportunity_score":0.8
            })
            with open(goals_path,'w') as gf:
                json.dump(goals,gf, indent=2)
            # Archive artifact
            artifact = {
                "id": f"artifact_{scenario_id}_{int(time.time())}",
                "type":"energy_model",
                "name":"Gravity Energy Composite",
                "generated_by": new_agent.agent_id,
                "profitability": ratio,
                "belief_update": updated,
                "timestamp": time.time()
            }
            add_artifact(artifact)
            # Update planet registry
            update_planet("Zeta", {"energy_flow": ratio})
            register_expedition(scenario_id,'succeeded', {"profitability_ratio": ratio})
        else:
            register_expedition(scenario_id,'failed', {"profitability_ratio": ratio})
    # other scenarios could be implemented similarly...
    # Save final snapshots
    em.save_agents()
    print("Scenario run complete.")
