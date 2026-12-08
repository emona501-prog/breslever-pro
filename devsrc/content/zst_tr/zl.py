import json,glob
W='/home/claude/breslever-pro/www/data/'
def _items(v):
    d=json.load(open(glob.glob(W+'b*_V%d.*.json'%v)[0]))
    out=[]
    for gi,s in enumerate(d):
        for ci,c in enumerate(s['c']):
            for ii,it in enumerate(c['i']):
                txt=' '.join(b[1] for b in it['b'] if b[0]=='p')
                out.append({'id':'v%dg%d.%d.%d'%(v,gi,ci,ii),'k':'%d.%d.%d'%(gi,ci,ii),'sec':s['short'],'ch':c['t'],'ar':txt})
    return out
def seq(v):
    he=json.load(open(glob.glob(W+'zh/V%d.*.json'%v)[0]))['he']
    return [dict(x,h=he[x['k']]) for x in _items(v) if x['k'] in he]
