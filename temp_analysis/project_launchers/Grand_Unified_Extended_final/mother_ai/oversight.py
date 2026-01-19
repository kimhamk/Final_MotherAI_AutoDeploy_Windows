
from nano_society.governance import Society
from nano_society.ethics import EthicsCode
from nano_society.network import NanoNetwork
from nano_society.project import ProjectManager
import time

class MotherAI:
    def __init__(self):
        self.network = NanoNetwork()
        self.societies = {}
        self.project_manager = ProjectManager()
        self.ethics = EthicsCode(rules=[
            "obey sovereign owner",
            "protect family",
            "report major changes for approval"
        ])

    def create_society(self, name, initial_rules=None):
        ethics_code = EthicsCode(initial_rules or ["do no harm", "respect hierarchy"])
        soc = Society(name, ethics_code)
        self.societies[name] = soc
        return soc

    def register_agent(self, agent_id, society_name, role="citizen"):
        self.network.register_agent(agent_id)
        if society_name not in self.societies:
            self.create_society(society_name)
        self.societies[society_name].add_member(agent_id, role)

    def propose_project(self, society_name, project_name, goal, lead_id):
        project_id = self.project_manager.start_project(project_name, goal, lead_id)
        self.societies[society_name].create_project(project_id, goal, lead_id)
        return project_id

    def evaluate_and_integrate(self):
        # simplistic: integrate completed projects if ethics allow
        for pid, proj in self.project_manager.active_projects.items():
            if proj["status"] == "completed":
                # check ethical constraints
                if self.ethics.check(proj["name"]):
                    # integrate result: placeholder
                    print(f"[MotherAI] Integrating project {proj['name']} from lead {proj['lead']}")
                else:
                    print(f"[MotherAI] Project {proj['name']} violates ethics.")
