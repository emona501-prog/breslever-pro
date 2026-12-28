import sys; sys.path.insert(0,'/tmp')
from dupz import *
ix=collections.defaultdict(list); T={}; N={}
for v in range(120,127):
    o,he=load(v); N[v]=len(o)
    for n,(k,w,sh,t) in enumerate(o):
        T[v,n]=(k,w,he.get(k),t)
        for a in range(len(w)-2): ix[tuple(w[a:a+3])].append((v,n))
def ali(w):
    # votes per body item (rare grams weigh more), then greedy chain
    vote=collections.Counter()
    g=[tuple(w[a:a+3]) for a in range(len(w)-2)]
    for x in g:
        L=ix.get(x,())
        if 0<len(L)<=6:
            for q in L: vote[q]+=1/len(L)
    left=set(range(len(w))); runs=[]
    for q,_ in vote.most_common(60):
        v,n=q; x=T[q][1]
        X=collections.defaultdict(list)
        for a in range(len(x)-2): X[tuple(x[a:a+3])].append(a)
        pos=[a for a in range(len(g)) if g[a] in X and a in left]
        if len(pos)<max(3,.0): continue
        sm=difflib.SequenceMatcher(None,w,x,autojunk=False); B=[b for b in sm.get_matching_blocks() if b.size>=2]
        if not B: continue
        i0,i1=B[0].a,B[-1].a+B[-1].size; m=sum(b.size for b in B)
        inside=m/len(x)
        runs.append((i0,i1,q,round(inside,2),m))
    return runs
def solve(k,w):
    R=[r for r in ali(w) if r[3]>=.5 or r[4]>=12]
    R.sort(key=lambda r:-r[4]); used=[None]*len(w); pick=[]
    for r in R:
        i0,i1,q,ins,m=r
        free=sum(1 for i in range(i0,i1) if used[i] is None)
        if free<.6*(i1-i0): continue
        pick.append(r)
        for i in range(i0,i1):
            if used[i] is None: used[i]=q
    pick.sort()
    gaps=[];s=None
    for i in range(len(w)+1):
        if i<len(w) and used[i] is None:
            if s is None: s=i
        elif s is not None: gaps.append((s,i)); s=None
    return pick,gaps
if __name__=='__main__':
    tot=0
    for v in map(int,sys.argv[1:]):
        o,he=load(v); ok=0; L=[]
        for k,w,sh,ct in o:
            if he.get(k) or len(w)<1: continue
            p,g=solve(k,w); big=[x for x in g if x[1]-x[0]>8]; bad=[r for r in p if r[3]<.6]; noh=[r for r in p if not T[r[2]][2]]
            L.append((k,len(w),len(p),[b-a for a,b in big],[(r[3],T[r[2]][0]) for r in bad],len(noh)))
        good=[x for x in L if not x[3] and not x[4] and not x[5]]
        print(v,'items',len(L),'clean',len(good),'words clean',sum(x[1] for x in good),'of',sum(x[1] for x in L),'gapwords',sum(sum(x[3]) for x in L),'noh',sum(x[5] for x in L))
        for x in L[:14]: print('  ',x)
