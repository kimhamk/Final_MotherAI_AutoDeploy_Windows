
import hashlib, os, time

LOG_FILE='logs/application.log'
SIG_FILE='logs/application.sig'

def log(msg):
    os.makedirs('logs', exist_ok=True)
    timestamp = time.time()
    entry = f"{timestamp}: {msg}\n"
    with open(LOG_FILE,'a') as f:
        f.write(entry)
    update_signature(entry)

def update_signature(new_entry):
    prev = ''
    if os.path.exists(SIG_FILE):
        with open(SIG_FILE,'r') as f:
            prev=f.read().strip()
    # compute running hash chain
    combined = (prev + new_entry).encode('utf-8')
    h=hashlib.sha256(combined).hexdigest()
    with open(SIG_FILE,'w') as f:
        f.write(h)

if __name__=='__main__':
    for i in range(5):
        log(f"Test log {i}")
        time.sleep(1)
