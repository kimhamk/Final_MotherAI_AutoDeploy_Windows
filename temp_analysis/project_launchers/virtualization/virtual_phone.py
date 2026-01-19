
import subprocess
import os

class VirtualPhoneManager:
    """Manage virtual phone environments (Android emulator)."""
    def __init__(self, sdk_path=None):
        self.sdk_path = sdk_path or os.environ.get('ANDROID_SDK_ROOT', '')
        self.emulator = os.path.join(self.sdk_path, 'emulator', 'emulator') if self.sdk_path else 'emulator'

    def list_avds(self):
        out = subprocess.run([self.emulator, '-list-avds'], capture_output=True, text=True)
        return out.stdout.strip().splitlines()

    def start_avd(self, avd_name, options=None):
        cmd = [self.emulator, '-avd', avd_name]
        if options:
            cmd += options
        subprocess.Popen(cmd)
        return f"Started AVD {avd_name}"

    def stop_emulator(self):
        # Stop via adb
        subprocess.run(['adb', 'emu', 'kill'])
