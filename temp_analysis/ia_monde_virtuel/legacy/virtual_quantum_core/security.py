
import hmac
import hashlib
import os
import json

SECRET_FILE = os.getenv('QUANTUM_UPDATE_SECRET_FILE', 'quantum_update_secret.key')

def load_secret():
    if os.path.exists(SECRET_FILE):
        with open(SECRET_FILE, 'rb') as f:
            return f.read().strip()
    raise FileNotFoundError(f"Secret file {SECRET_FILE} not found.")

def sign_update(payload: dict):
    secret = load_secret()
    msg = json.dumps(payload, sort_keys=True).encode()
    signature = hmac.new(secret, msg, hashlib.sha256).hexdigest()
    return signature

def verify_update(payload: dict, signature: str):
    secret = load_secret()
    msg = json.dumps(payload, sort_keys=True).encode()
    expected = hmac.new(secret, msg, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)
