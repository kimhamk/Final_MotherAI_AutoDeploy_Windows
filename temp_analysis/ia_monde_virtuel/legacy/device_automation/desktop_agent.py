
import platform
import subprocess
import pyautogui
import time

class DesktopAgent:
    """Cross-platform automation for desktop (Windows/macOS/Linux)."""
    def __init__(self):
        self.os = platform.system()

    def run_command(self, cmd):
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.stdout, result.stderr

    def click(self, x, y):
        pyautogui.click(x, y)

    def type_text(self, text):
        pyautogui.write(text, interval=0.05)

    def screenshot(self, path='desktop_capture.png'):
        screenshot = pyautogui.screenshot()
        screenshot.save(path)

    def hotkey(self, *keys):
        pyautogui.hotkey(*keys)

    def automate_sequence(self, steps):
        for step in steps:
            action = step.get('action')
            if action == 'click':
                self.click(*step.get('pos', (0,0)))
            elif action == 'type':
                self.type_text(step.get('text',''))
            elif action == 'sleep':
                time.sleep(step.get('duration',1))
