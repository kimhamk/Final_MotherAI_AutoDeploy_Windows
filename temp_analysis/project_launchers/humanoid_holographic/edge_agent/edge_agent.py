
import requests, time, cv2, threading

MOTHERAI_URL = "http://localhost:5000"

def send_camera_frame():
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        _, img_encoded = cv2.imencode('.jpg', frame)
        files = {'frame': ('frame.jpg', img_encoded.tobytes(), 'image/jpeg')}
        try:
            requests.post(f"{MOTHERAI_URL}/perception/video", files=files, timeout=1)
        except:
            pass
        time.sleep(0.5)

def send_state():
    while True:
        state = {"battery": 0.85, "temperature": 36.7}
        try:
            requests.post(f"{MOTHERAI_URL}/perception/state", json=state, timeout=1)
        except:
            pass
        time.sleep(2)

def main():
    threading.Thread(target=send_camera_frame, daemon=True).start()
    threading.Thread(target=send_state, daemon=True).start()
    while True:
        time.sleep(1)

if __name__ == "__main__":
    main()
