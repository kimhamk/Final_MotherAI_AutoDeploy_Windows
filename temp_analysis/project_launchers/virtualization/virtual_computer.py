
import subprocess
import os

class VirtualComputerManager:
    """Manage virtual computers via QEMU/KVM."""
    def __init__(self):
        pass

    def start_vm(self, image_path, memory='2G', cpus=2):
        cmd = ['qemu-system-x86_64', '-m', memory, '-smp', str(cpus), '-hda', image_path, '-boot', 'once=d']
        subprocess.Popen(cmd)
        return "VM started"

    def snapshot(self, name):
        # placeholder for snapshot logic
        return f"Snapshot {name} created"
