# project management stub
class Project:
    def __init__(self, title):
        self.title=title
        self.status='pending'
    def complete(self):
        self.status='done'
