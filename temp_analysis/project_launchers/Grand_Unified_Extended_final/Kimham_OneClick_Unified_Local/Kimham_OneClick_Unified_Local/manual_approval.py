
import sys, json, hashlib, os, time
if len(sys.argv) < 2:
    print("Usage: python manual_approval.py <learning_pipeline/meta_suggestion.json>")
    sys.exit(1)
suggestion_file = sys.argv[1]
with open(suggestion_file) as f:
    suggestion = json.load(f)
pr_id = hashlib.sha256(json.dumps(suggestion, sort_keys=True).encode()).hexdigest()
os.makedirs('approvals/pr_approvals', exist_ok=True)
with open(f'approvals/pr_approvals/{pr_id}.approved', 'w') as f:
    f.write(f"approved_by=manual_user\n")
    f.write(f"timestamp={time.time()}\n")
print("Approved", pr_id)
