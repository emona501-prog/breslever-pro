import sys,json; sys.path.insert(0,'/tmp')
A=sys.argv; from cut import *
G={}
OWNK=set()
for f in glob.glob('/home/claude/breslever-pro/devsrc/content/zohar_he/V12[0-6].txt'):
    vv=int(re.search(r'V(\d+)',f)[1])
    for l in open(f,encoding='utf-8'):
        if '|' in l: a=l.split('|',1)[0]; OWNK.add((vv,a if a.count('.')>1 else '0.'+a))
for l in open('/tmp/gaps.txt',encoding='utf-8'):
    l=l.rstrip('\n')
    if '|' in l and l[0]!='#': a,t=l.split('|',1); G[tuple(a.split())]=t
R={}; left=[]
hebr=lambda ws: sum(1 for x in ws if x in SETH)
for v in range(130,136):
    o,he=load(v); R[v]={}
    for k,w,sh,ct in o:
        if he.get(k) or not w: continue
        parts=[]; cov=0; own=0
        for i0,i1,q,j0,j1,L in segs(v,k,w):
            g=G.get((str(v),k,str(i0)))
            if q is None:
                if g is None: left.append((v,k,i0,i1,len(w)))
                elif g!='-': parts.append(g); cov+=i1-i0; own=1
                else: cov+=i1-i0
                continue
            h=T[q][2]; own|=(q[0],T[q][0]) in OWNK
            if not h:
                if g: parts.append(g); cov+=i1-i0
                continue
            S=sents(h); a,b=0,len(S)
            if j0>4 and j0>.08*L: S,a=cutidx(q,j0,L)
            if L-j1>4 and L-j1>.08*L: S,b=cutidx(q,j1,L)
            if a>=b: a,b=(max(0,min(a,len(S)-1)),max(0,min(a,len(S)-1))+1)
            parts.append(' '.join(S[a:b]).strip()); cov+=i1-i0
        ov=G.get((str(v),k,'*'))
        TG='<small>(התרגום לפי המקבילה בגוף הזוהר, וחלקו תרגום שלנו)</small> '
        if ov: R[v][k]=TG+ov; continue
        if parts and cov>=.75*len(w): R[v][k]=(TG if own else '')+'<br>'.join(p for p in parts if p)
        elif len(w)>4: left.append((v,k,'COV',round(cov/len(w),2),len(w)))
if __name__=='__main__':
    json.dump(R,open('/tmp/z13.json','w'),ensure_ascii=False)
    print({v:len(x) for v,x in R.items()})
    for x in left:
        if x[2]=='COV': 
            o=dict((k,w) for k,w,_,_ in load(x[0])[0]); print(x,' '.join(o[x[1]])[:700])
