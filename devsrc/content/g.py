import json,re,sys
SH='/home/claude/out/shas/'
_c={}
def L(m):
    if m not in _c: _c[m]=json.load(open(SH+m+'.json'))
    return _c[m]
def pl(t): return re.sub(r'\s+',' ',re.sub(r'[֑-ׇ]','',re.sub(r'<[^>]+>','',t))).strip()
def ai(d): # '23a'
    return (int(d[:-1])-1)*2+(0 if d[-1]=='a' else 1)
def find(m,d,pat,n=1):
    g=L(m)['gemara']; a=ai(d)
    for x in range(a,min(a+n+1,len(g))):
        for i,s in enumerate(g[x]):
            if re.search(pat,pl(s)): return x,i
    return None
def rng(m,d,p1,p2):
    g=L(m)['gemara']; s=find(m,d,p1); 
    if not s: return None
    out=[];x,i=s
    while x<len(g):
        while i<len(g[x]):
            out.append((x,i)); 
            if re.search(p2,pl(g[x][i])): return out
            i+=1
            if len(out)>40: return out
        x+=1;i=0
    return out
if __name__=='__main__':
    m,d,p1,p2=sys.argv[1:5]
    r=rng(m,d,p1,p2)
    if not r: print('NOT FOUND'); sys.exit()
    g=L(m)['gemara']
    for k,(x,i) in enumerate(r): print(k,x,i,pl(g[x][i]))
