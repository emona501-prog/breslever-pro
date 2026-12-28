import json,glob,re,collections,difflib,sys
W='/home/claude/breslever-pro/www/data/'
def words(t):
    t=re.sub(r'\([^)]*\)',' ',re.sub('[\u0591-\u05c7]','',re.sub('<[^>]+>',' ',t))); t=t.replace("''",'').replace('"','').replace("'",'')
    return re.sub('[^א-ת ]',' ',t).split()
def load(v):
    d=json.load(open(glob.glob(W+'b*_V%d.*'%v)[0])); h=glob.glob(W+'zh/V%d.*'%v); he=json.load(open(h[0]))['he'] if h else {}
    out=[]
    for si,s in enumerate(d):
        for ci,ch in enumerate(s['c']):
            for ii,it in enumerate(ch['i']):
                if isinstance(it['b'],list): out.append(('%d.%d.%d'%(si,ci,ii),words(' '.join(x[1] for x in it['b'] if x[0]=='p')),s.get('short'),ch['t']))
    return out,he
if __name__=='__main__':
    ix=collections.defaultdict(list); T={}
    for v in range(120,127):
        o,he=load(v)
        for n,(k,w,_,t) in enumerate(o):
            T[v,n]=(k,w,he.get(k),t)
            for a in range(len(w)-3): ix[tuple(w[a:a+4])].append((v,n))
    for v in range(130,136):
        o,he=load(v); S=collections.Counter(); rows=[]
        for k,w,sh,ct in o:
            if he.get(k) or not w: continue
            cov=sum(1 for a in range(len(w)-3) if tuple(w[a:a+4]) in ix)/max(1,len(w)-3)
            b=round(cov*10); S[b]+=len(w); rows.append((k,len(w),round(cov,2)))
        print(v,sum(S.values()),sorted(S.items())); print(rows[:12])
