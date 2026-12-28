import sys,json; sys.path.insert(0,'/tmp')
from alz import *
raw={}
for v in range(120,127):
    d=json.load(open(glob.glob(W+'b*_V%d.*'%v)[0])); n=0
    for s in d:
        for ch in s['c']:
            for it in ch['i']:
                if isinstance(it['b'],list): raw[v,n]=' '.join(x[1] for x in it['b'] if x[0]=='p'); n+=1
def sents(h):
    h=re.sub(r'<small>\(תרגום מילולי[^<]*</small>\s*','',h)
    P=re.split(r'(?<=[.?!:])\s+(?=[^<])',h); return [p for p in P if p.strip()]
def asents(w_raw):
    return re.split(r'(?<=[.?!:])\s+',re.sub(r'\([^)]*\)','',re.sub('[\u0591-\u05c7]','',re.sub('<[^>]+>',' ',w_raw))))
def segs(v,k,w):
    p,g=solve(k,w); out=[]
    for i0,i1,q,ins,m in p:
        x=T[q][1]; sm=difflib.SequenceMatcher(None,w[i0:i1],x,autojunk=False); B=[b for b in sm.get_matching_blocks() if b.size>=2]
        j0,j1=B[0].b,B[-1].b+B[-1].size
        out.append([i0,i1,q,j0,j1,len(x)])
    for a,b in g:
        if b-a>4: out.append([a,b,None,0,0,0])
    out.sort(key=lambda r:r[0]); return out
def cutidx(q,j,L):
    # sentence boundary in Hebrew nearest word position j/L (by cumulative word share)
    S=sents(T[q][2]); n=[len(words(s)) for s in S]; tot=sum(n); acc=0; best=(9e9,0)
    for i in range(len(S)+1):
        e=abs(acc/tot-j/L)
        if e<best[0]: best=(e,i)
        if i<len(S): acc+=n[i]
    return S,best[1]
if __name__=='__main__':
    v=int(sys.argv[1]); a,b=int(sys.argv[2]),int(sys.argv[3]); o,he=load(v); c=0
    for k,w,sh,ct in o:
        if he.get(k): continue
        for r in segs(v,k,w):
            i0,i1,q,j0,j1,L=r
            if q is None:
                if a<=c<b: print('GAP',k,i0,i1,len(w),' '.join(w[i0:i1]))
                c+=1; continue
            if not T[q][2]:
                if a<=c<b: print('NOHE',k,i0,i1,T[q][0],q[0],' '.join(T[q][1])[:200]); 
                c+=1; continue
            if j0>4 and j0>.08*L:
                S,i=cutidx(q,j0,L)
                if a<=c<b: print('S',k,i0,'%d/%s'%(q[0],T[q][0]),'|',' '.join(T[q][1][max(0,j0-5):j0]),'>>>',' '.join(T[q][1][j0:j0+7]),'|',i,len(S),'|',S[i-1][-45:] if i else '^','>>>',S[i][:60] if i<len(S) else '$')
                c+=1
            if L-j1>4 and L-j1>.08*L:
                S,i=cutidx(q,j1,L)
                if a<=c<b: print('E',k,i1,'%d/%s'%(q[0],T[q][0]),'|',' '.join(T[q][1][j1-6:j1]),'<<<',' '.join(T[q][1][j1:j1+5]),'|',i,len(S),'|',S[i-1][-50:] if i else '^','<<<',S[i][:50] if i<len(S) else '$')
                c+=1
    print('TOTAL',c)
