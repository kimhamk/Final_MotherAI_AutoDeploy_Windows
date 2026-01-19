
#!/usr/bin/env python3
import os, sys, json
from virtual_quantum_core.security import sign_update

def ensure_secret_file(path='quantum_update_secret.key'):
    if not os.path.exists(path):
        # generate 32 bytes secret
        import secrets
        secret = secrets.token_bytes(32)
        with open(path, 'wb') as f:
            f.write(secret)
        os.chmod(path, 0o600)
        print(f"Secret generated at {path}")
    else:
        print(f"Secret already exists at {path}")

def main():
    ensure_secret_file()
    # Example payload to sign
    payload = {
        "performance_metric": 2.5
    }
    signature = sign_update(payload)
    print("Payload:", json.dumps(payload))
    print("Signature:", signature)

if __name__ == '__main__':
    main()
