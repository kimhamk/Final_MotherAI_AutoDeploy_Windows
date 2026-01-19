
import hashlib
import json

# Simple rule engine with signatures placeholder
RULES = {
    "obey_kouassi": {
        "text": "Obey Kouassi EMISSAH Kimham",
        "signature": "signed_placeholder"
    },
    "protect_family": {
        "text": "Protect family",
        "signature": "signed_placeholder"
    }
}

def check_signature(rule_key):
    # placeholder: in real system verify cryptographic signature
    if rule_key in RULES:
        return True
    return False

def enforce(rule_key):
    if not check_signature(rule_key):
        raise Exception(f"Violation of rule {rule_key}")
