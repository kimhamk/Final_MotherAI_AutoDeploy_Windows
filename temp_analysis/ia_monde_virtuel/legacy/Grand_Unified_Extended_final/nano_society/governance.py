# governance for nano societies
class Governance:
    def __init__(self, name):
        self.name=name
        self.rules=[]
    def add_rule(self, r):
        self.rules.append(r)
    def get_rules(self):
        return self.rules
