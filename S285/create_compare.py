import json,os
pre='results/results_pre.json'
post='results/results_post.json'
pre_data=json.load(open(pre)) if os.path.exists(pre) else []
post_data=json.load(open(post)) if os.path.exists(post) else []
pre_ok=sum(1 for r in pre_data if r.get('passed'))
post_ok=sum(1 for r in post_data if r.get('passed'))
pre_total=len(pre_data)
post_total=len(post_data)
metrics={'accuracy_pre': pre_ok/pre_total if pre_total else None,'accuracy_post': post_ok/post_total if post_total else None}
open('results/metrics.json','w').write(json.dumps({'metrics':metrics},indent=2))
lines=['# Comparison Report\n']
for p in pre_data:
    pid=p['id']
    p_pass=p.get('passed')
    po='PASS' if p_pass else 'FAIL'
    qnext = next((x for x in post_data if x['id']==pid),None)
    qpass=qnext.get('passed') if qnext else None
    lines.append(f"* {pid}: pre={po} post={'PASS' if qpass else 'FAIL'}\n")
open('compare_report.md','w').write('\n'.join(lines))
print('Created compare_report.md and results/metrics.json')
