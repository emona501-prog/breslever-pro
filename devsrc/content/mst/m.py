import json,glob,re,sys
W='/home/claude/breslever-pro/www/data/'
_c={}
def V(v):
    if v not in _c: _c[v]=json.load(open(glob.glob(W+'b*_V%d.*.json'%v)[0]))
    return _c[v]
def pl(t): return re.sub(r'\s+',' ',re.sub('[֑-ׇ]','',re.sub(r'<[^>]+>','',t))).strip()
def find(pat,vols=range(260,285)):
    out=[]
    for v in vols:
        for si,s in enumerate(V(v)):
            for ci,c in enumerate(s['c']):
                for ii,it in enumerate(c['i']):
                    t=pl(it['b'][0][1]); m=re.search(pat,t)
                    if m: out.append((v,si,ci,ii,pl(c['t']),m.start(),len(t),t[max(0,m.start()-30):m.start()+110]))
    return out
if __name__=='__main__':
    vols=[int(sys.argv[2])] if len(sys.argv)>2 else range(260,285)
    for r in find(sys.argv[1],vols)[:12]: print(r)
