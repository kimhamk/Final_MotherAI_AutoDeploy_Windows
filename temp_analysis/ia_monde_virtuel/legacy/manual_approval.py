
import sys, os
pr_id=sys.argv[1] if len(sys.argv)>1 else 'suggestion1'
os.makedirs('approvals/pr_approvals', exist_ok=True)
with open(f'approvals/pr_approvals/{pr_id}.approved','w') as f:
    f.write('approved_by_owner')
print('Approved', pr_id)
