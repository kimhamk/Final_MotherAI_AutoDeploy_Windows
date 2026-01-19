import requests
import time

class OctoPrintController:
    def __init__(self, base_url, api_key):
        self.base_url = base_url.rstrip("/")
        self.headers = {"X-Api-Key": api_key}

    def get_printer_state(self):
        r = requests.get(f"{self.base_url}/api/job", headers=self.headers, timeout=5)
        return r.json()

    def upload_gcode(self, file_path, select=True, print_after_upload=False):
        files = {'file': open(file_path, 'rb')}
        params = {"select": "true" if select else "false", "print": "true" if print_after_upload else "false"}
        r = requests.post(f"{self.base_url}/api/files/local", headers=self.headers, files=files, params=params, timeout=10)
        return r.json()

    def start_print(self, file_name):
        # assumes file already uploaded
        data = {"command": "select", "print": True}
        r = requests.post(f"{self.base_url}/api/files/local/{file_name}", headers=self.headers, json=data, timeout=5)
        return r.json()

    def cancel_print(self):
        r = requests.post(f"{self.base_url}/api/job", headers=self.headers, json={"command": "cancel"}, timeout=5)
        return r.json()

    def pause_print(self):
        r = requests.post(f"{self.base_url}/api/job", headers=self.headers, json={"command": "pause"}, timeout=5)
        return r.json()

    def resume_print(self):
        r = requests.post(f"{self.base_url}/api/job", headers=self.headers, json={"command": "resume"}, timeout=5)
        return r.json()

# Example usage
if __name__ == '__main__':
    # Replace with your OctoPrint instance and API key
    controller = OctoPrintController('http://localhost:5000', 'REPLACE_WITH_API_KEY')
    print('Printer state:', controller.get_printer_state())
