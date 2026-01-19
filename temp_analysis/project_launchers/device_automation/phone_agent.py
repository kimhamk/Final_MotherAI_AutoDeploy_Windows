
import subprocess
import json
import os
import sys

class PhoneAgent:
    """Interface to control virtual or real phones for automation (Android via ADB)."""
    def __init__(self, adb_path='adb'):
        self.adb = adb_path

    def run_adb(self, args):
        cmd = [self.adb] + args
        proc = subprocess.run(cmd, capture_output=True, text=True)
        return proc.stdout.strip(), proc.stderr.strip()

    def install_app(self, apk_path):
        out, err = self.run_adb(['install', '-r', apk_path])
        return out, err

    def launch_app(self, package):
        return self.run_adb(['shell', 'monkey', '-p', package, '-c', 'android.intent.category.LAUNCHER', '1'])

    def capture_screen(self, output='screenshot.png'):
        self.run_adb(['exec-out', 'screencap', '-p', '>', output])  # Might require shell quoting

    def input_text(self, text):
        # send text input
        return self.run_adb(['shell', 'input', 'text', text])

    def tap(self, x, y):
        return self.run_adb(['shell', 'input', 'tap', str(x), str(y)])

    def swipe(self, x1, y1, x2, y2, duration=300):
        return self.run_adb(['shell', 'input', 'swipe', str(x1), str(y1), str(x2), str(y2), str(duration)])

    def list_apps(self):
        out, _ = self.run_adb(['shell', 'pm', 'list', 'packages'])
        return out.splitlines()

# iOS is heavily restricted; interactions need MDM or Shortcuts app; no general automation provided here.
