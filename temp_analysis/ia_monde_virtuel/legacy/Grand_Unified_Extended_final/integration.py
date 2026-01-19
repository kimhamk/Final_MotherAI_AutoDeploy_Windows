
# Integration helper to connect nano-universe agents to societies and projects
from mother_ai.oversight import MotherAI

mother = MotherAI()

def onboard_agent(agent_id, society_name, role='citizen'):
    mother.register_agent(agent_id, society_name, role)

def launch_agent_project(society_name, project_name, goal, lead_id):
    return mother.propose_project(society_name, project_name, goal, lead_id)
