
import json
import time
import threading
import queue

class MotorController:
    def __init__(self):
        self.command_queue = queue.Queue()
        self.running = True
        threading.Thread(target=self._execution_loop, daemon=True).start()

    def send_high_level(self, cmd):
        self.command_queue.put(cmd)

    def _execution_loop(self):
        while self.running:
            try:
                cmd = self.command_queue.get(timeout=1)
            except:
                continue
            print(f"[MotorController] Executing: {cmd}")
            time.sleep(0.1)

    def stop(self):
        self.running = False
