import json,re
d=json.load(open('/home/claude/xst/otz.json'));t=d['text'];sc=d['schema']
HE={}
for n in sc['nodes']:
    HE[(n['enTitle'],'')]=n['heTitle']
    for c in n.get('nodes',[]): HE[(n['enTitle'],c['enTitle'])]=c['heTitle']
def flat(x):
    if isinstance(x,str): return [x]
    if isinstance(x,list): return sum((flat(y) for y in x),[])
    if isinstance(x,dict): return sum((flat(v) for k,v in x.items() if k!='Introduction'),[])
    return []
def ent(top,sub=''):
    v=t[top]; v=v[sub] if isinstance(v,dict) else v
    return [p for p in flat(v) if p.strip()]
