
import random, re
class MotherAI:
    def __init__(self, universe):
        self.universe = universe
    def respond(self, query):
        q = query.lower().strip()
        if q.startswith('list agents'):
            agents=[a.snapshot() for a in self.universe.agents]
            return {'reply': f'{len(agents)} agents', 'data': agents}
        if q.startswith('show agent'):
            parts=q.split()
            if len(parts)>=3:
                marker=parts[2]
                a=self.universe.find_by_marker(marker)
                if a:
                    return {'reply':'found agent', 'data':a.snapshot()}
                else:
                    return {'reply':'agent not found'}
        if q.startswith('modify agent'):
            # format: modify agent <marker> <field>=<value>
            m=re.match(r"modify agent ([\w_]+) (\w+)=(\d*\.?\d+)", q)
            if m:
                marker, field, val = m.group(1), m.group(2), float(m.group(3))
                success=self.universe.modify_agent(marker, **{field:val})
                return {'reply': 'modified' if success else 'failed', 'target': marker, 'field': field, 'value': val}
        if q.startswith('list societies'):
            return {'reply':'societies', 'data': self.universe.society_info()}
        if q.startswith('create society'):
            # create society <name> ethics:<comma separated>
            m=re.match(r"create society (\w+) ethics:(.+)", q)
            if m:
                name=m.group(1)
                ethics=[e.strip() for e in m.group(2).split(',')]
                self.universe.create_society(name, ethics)
                return {'reply':f'society {name} created','data': self.universe.society_info()[name]}
        if q.startswith('create project'):
            m=re.match(r"create project (\w+) owner:(\w+) desc:(.+)", q)
            if m:
                name=m.group(1); owner=m.group(2); desc=m.group(3)
                self.universe.create_project(name, owner, desc)
                return {'reply':f'project {name} created','data': self.universe.project_status()[name]}
        return {'reply':"Je ne comprends pas. Essaye 'list agents', 'show agent <marker>', 'modify agent <marker> aggressiveness=0.5'"}
