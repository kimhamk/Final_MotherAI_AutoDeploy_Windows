
class Project:
    def __init__(self, name, owner, description):
        self.name=name
        self.owner=owner
        self.description=description
        self.status='active'
        self.created_at=None
    def update_status(self, status):
        self.status=status
