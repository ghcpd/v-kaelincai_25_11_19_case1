import json,os
pre='Project_A_BaselineOrderService/results/results_pre.json'
post='Project_B_RefactoredOrderService/results/results_post.json'
res={'metrics':{}}
if os.path.exists(pre):
    pre_data=json.load(open(pre))
else:
    pre_data=[]
if os.path.exists(post):
    post_data=json.load(open(post))
else:
    post_data=[]

# compute simple accuracies
pre_ok=sum(1 for r in pre_data if r.get('passed'))
post_ok=sum(1 for r in post_data if r.get('passed'))
pre_total=len(pre_data)
post_total=len(post_data)
res['metrics']['accuracy_pre']=(pre_ok/pre_total if pre_total else None)
res['metrics']['accuracy_post']=(post_ok/post_total if post_total else None)
open('results/metrics.json','w').write(json.dumps(res,indent=2))
print('metrics saved to results/metrics.json')
