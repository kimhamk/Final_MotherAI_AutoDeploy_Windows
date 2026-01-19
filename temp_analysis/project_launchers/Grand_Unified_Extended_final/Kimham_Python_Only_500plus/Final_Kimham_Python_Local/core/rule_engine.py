# rule engine enforcing sovereign rules
import json, hashlib, hmac
SOVEREIGN_RULES_FILE='sovereign_rules.json'
def load_rules():
    try:
        with open(SOVEREIGN_RULES_FILE) as f:
            return json.load(f)
    except:
        return {}
def check_change(proposed, approval_token):
    # simplistic approval guard
    if approval_token!='approved':
        raise Exception("Change not approved")
    return True
