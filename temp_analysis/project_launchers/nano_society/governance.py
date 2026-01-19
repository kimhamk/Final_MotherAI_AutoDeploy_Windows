
class Governance:
    def __init__(self, name, ethics):
        self.name=name
        self.ethics=ethics
        self.members=[]
    def add_member(self, agent_marker):
        if agent_marker not in self.members:
            self.members.append(agent_marker)
    def summary(self):
        return {'name':self.name,'ethics':self.ethics,'members':self.members}
