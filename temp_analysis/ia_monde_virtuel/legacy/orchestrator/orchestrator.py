
from device_automation.phone_agent import PhoneAgent
from device_automation.desktop_agent import DesktopAgent

class UniversalOrchestrator:
    def __init__(self):
        self.phone = PhoneAgent()
        self.desktop = DesktopAgent()

    def run_feature(self, feature_spec):
        # Decide which device to run on
        target = feature_spec.get('target')
        if target == 'phone':
            return self.phone.run_adb(feature_spec.get('args', []))
        elif target == 'desktop':
            return self.desktop.run_command(feature_spec.get('cmd', ''))
        else:
            return {'error':'Unknown target'}
