# ספרי ברסלב / חסידות / קבלה / מוסר / רמח"ל / חיד"א על המשניות: מראי מקומות בתוך הספרים → אינדקס לכל מסכת (data/cmm).
# שימוש: python3 gen_cmx_mishna.py    (להריץ אחרי הוספת ספרים בקטגוריות האלה)
# מקשר רק כשיש מראה מקום מפורש (מסכת, או מסכת ופרק, או מסכת ודף) וגם רצף מילים מלשון המשנה לידו.
import json,re,glob,os,hashlib,collections,html,sys
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/data/'; SH=HERE+'/../shell.html'
_g=open(HERE+'/gen_hida_mg.py',encoding='utf-8').read(); exec(_g[_g.index("s=open(SH"):_g.index("OPN=set(")]); exec(_g[_g.index("def sim("):_g.index("def best(")])
_h=open(HERE+'/gen_cmx_shas.py',encoding='utf-8').read(); exec(_h[_h.index("def fnotes("):_h.index("NM={}")])
TI=lambda t:t.replace('מסכת ','').replace('משניות ירושלמי · ','')
MI={TI(B[i]['title']):i for k,i in V.items() if k.startswith('Mishnah ')}; MI['אבות']=V['Pirkei Avot']; YE={TI(B[i]['title']):i for k,i in V.items() if k.startswith('MishnaYer ') and not B[i].get('hidden')}; BV={TI(B[i]['title']):i for k,i in V.items() if k.startswith('Bavli ')}
NM=dict.fromkeys(list(MI)+list(BV)); NM={k:k for k in NM if k in MI}
AL=eval(re.search(r'^AL=(\{.*?\})\s*$',_h,re.M).group(1)); AL.update({'פרקי אבות':'אבות','פ"א דאבות':'אבות','עדויות':'עדיות','בכורים':'ביכורים','מידות':'מדות','אוהלות':'אהלות','מקוואות':'מקואות','ידיים':'ידים','עוקצין':'עוקצים','מעש"ר שני':'מעשר שני','מע"ש':'מעשר שני'}); AL.pop('פ"א דאבות')
for a,b in AL.items():
    if b in NM: NM[a]=NM[b]
print('חסר שם:',[b for b in set(AL.values()) if b not in NM])
TR='|'.join(sorted(map(re.escape,NM),key=len,reverse=True)); N_=r"([א-ת](?:[\"']?[א-ת])?)"
PRE=r"(?<![א-ת\"'])(?:ב?משנה |ב?משניות |ב?מסכת |ריש |סוף |ב|ד|מ)?"
CP=re.compile(PRE+"("+TR+r")\s*,?\s*(?:ב?פרק |פ[\"'׳]\s?|ב?פ(?=[א-ת]{1,2}[\"']))\s*"+N_+r"'?(?![א-ת\"])(?:\s*,?\s*(?:משנה |מ[\"']\s?|מ(?=[א-ת]{1,2}[\"']))\s*"+N_+r"(?![א-ת\"]))?")
CP2=re.compile(r"(?<![א-ת\"'])(?:פרק |פ[\"'])\s*"+N_+r"'?\s+(?:ד|של |מ)("+TR+r")(?![א-ת\"])")
CC=re.compile(PRE+"("+TR+r")\s+([א-ת])'?\s*[,:\s]\s*([א-ת]{1,2}|[א-ת]\"[א-ת])'?\s*$")
C0=re.compile(PRE+"("+TR+r")(?![א-ת\"])")
D=r'([א-ת]{1,2}["\'׳]?[א-ת]?|[א-ת]["\'׳]?[א-ת]["\'׳]?[א-ת]?)'
CT=re.compile(PRE+"("+TR+r")(?:\s*,|\s+פ(?:רק|'|\"[א-ת])\s*[א-ת\"' ]{0,14})?\s*(?:ב?דף|ד')?\s*"+D+r"(?:\s*[,.]?\s*(?:ע(?:\"|'|מוד )\s*)?([אב])['׳]?(?![א-ת\"])|\s*([.:]))(?![א-ת])")
CTD=re.compile(PRE+"("+TR+r")\s*,?\s*(?:ב?דף)\s*"+D+r"(?![א-ת\"])")
SHM=re.compile(r"^\s*(?:ראה |עיין )?שם\s*,?\s*(?:ב?פרק |פ[\"'׳]\s?|פ(?=[א-ת]{1,2}[\"']))\s*"+N_+r"'?\s*(?:,?\s*(?:משנה |מ[\"'])\s*"+N_+r"'?)?\s*$")
SHD=re.compile(r"^\s*(?:ראה |עיין )?שם\s+(?:דף )?"+D+r"(?:\s*[,.]?\s*(?:ע(?:\"|'))?\s*([אב])['׳]?|\s*([.:]))\s*$")
U={}   # מסכת -> [(מפתח, פרק, משנה, מילים)]
for t,v in MI.items(): U[t]=[('0.%d.%d'%(ci,ii),ci+1,ii+1,wd(' '.join(b[1] for b in it['b']))) for ci,ch in enumerate(vol(v)[0]['c']) for ii,it in enumerate(ch['i'])]
cnt=collections.Counter(x for L in U.values() for q in L for x in q[3]); COM={x for x,n in cnt.items() if n>450}
GRM=lambda w,n:{tuple(w[i:i+n]) for i in range(len(w)-n+1)}
BG={t:[GRM(q[3],2) for q in L] for t,L in U.items()}
PG={}  # (מסכת, דף, עמוד) -> משניות שלשונן מופיעה בעמוד
for t,v in BV.items():
    if t not in U: continue
    S=[(i,GRM(q[3],min(5,max(3,len(q[3]))))) for i,q in enumerate(U[t])]
    for sc in vol(v):
        for ch in sc['c']:
            q=re.match(r'דף ([א-ת׳״]+) ע״([אב])',nq(ch['t']))
            if not q: continue
            w=wd(' '.join(b[1] for it in ch['i'] for b in it['b'])); g5=GRM(w,5)|GRM(w,4)|GRM(w,3)
            PG[(t,gem(re.sub('[׳״]','',q.group(1))),q.group(2))]=[i for i,s_ in S if s_&g5]
print('עמודים',len(PG),'מילים נפוצות',len(COM))
def run(ws,t,ids):
    b=(0,None,0); wb=GRM(ws,2)
    for i in ids:
        if not wb&BG[t][i]: continue
        u=U[t][i][3]
        for a in range(len(ws)):
            for j in range(len(u)):
                r=0
                while a+r<len(ws) and j+r<len(u) and sim(ws[a+r],u[j+r]): r+=1
                if r>=2:
                    r2=r-.7*sum(1 for x in ws[a:a+r] if x in COM)
                    if r2>b[0]: b=(r2,i,r)
    return b
gm=lambda x: gem(re.sub("[\"']",'',x)) if x else None
OTH=re.compile(r"ירושלמי|תוספתא|תוס'|הל'|הלכות|הלכה|רמב\"ם|זוהר|זהר|שו\"ע|או\"ח|יו\"ד|אבות דר|אדר\"נ|פרק קנין|רש\"י")
def parse(t,last):   # -> (מסכת, מזהי משניות אפשריות, סף)
    if OTH.search(t): return None
    m=CP.search(t); o=None
    if m and NM[m.group(1)] in BV and re.match(r"\s*,?\s*(?:ע[\"']|[.:](?!.*מ))",t[m.end():]): m=None
    if m: o=(NM[m.group(1)],gm(m.group(2)),gm(m.group(3)))
    if not o:
        m=CP2.search(t)
        if m: o=(NM[m.group(2)],gm(m.group(1)),None)
    if not o:
        m=CC.search(t)
        if m and (NM[m.group(1)]=='אבות' or NM[m.group(1)] not in BV): o=(NM[m.group(1)],gm(m.group(2)),gm(m.group(3)))
    if not o and last:
        m=SHM.match(t)
        if m: o=(last,gm(m.group(1)),gm(m.group(2)))
    if o:
        tr,p,mi=o; ids=[i for i,q in enumerate(U[tr]) if q[1]==p]
        if mi:
            nr=[i for i in ids if abs(U[tr][i][2]-mi)<=1]
            if nr: return tr,nr,1.6
        return tr,ids,2
    m=CT.search(t) or CTD.search(t)
    if m and NM[m.group(1)] in BV:
        g=m.groups(); am=(g[2] if len(g)>2 else None) or {'.':'א',':':'ב'}.get(g[3] if len(g)>3 else None); tr=NM[m.group(1)]
        return tr,sorted({i for y in ([am] if am else 'אב') for i in PG.get((tr,gm(m.group(2)),y),[])}),2.6
    if last and last in BV:
        m=SHD.match(t)
        if m:
            am=m.group(2) or {'.':'א',':':'ב'}.get(m.group(3)); return last,sorted({i for y in ([am] if am else 'אב') for i in PG.get((last,gm(m.group(1)),y),[])}),2.6
    m=C0.search(t)
    if m and len(t)<34 and (NM[m.group(1)] in('אבות',) or re.match(PRE+"("+TR+r")\s*$",t.strip())): return NM[m.group(1)],list(range(len(U[NM[m.group(1)]]))),3
    return None
IDX=collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list))); st=collections.Counter(); PAR=re.compile(r'[(\[]([^()\[\]<>]{3,70})[)\]]'); SEE=[]
for vi,b in sorted(enumerate(B),key=lambda q:(BR.get((q[1] or {}).get('cat'),9),(q[1] or {}).get('ord') or 0)):
    g=b and GR.get(b.get('cat'))
    if not g or b.get('mkey') in SKIP: continue
    wn=300 if g!='b' else 460
    for si,sc in enumerate(vol(vi)):
        for ci,ch in enumerate(sc['c']):
            last=None
            for ii,it in enumerate(ch.get('i',[])):
                P=[x[1] for x in it['b'] if x and x[0]=='p' and len(x)>1]; FNT=fnotes(it) if g=='b' else []
                for pi,tx in enumerate(P):
                    pz=sorted([q[1:] for q in FNT if q[0]==pi])+[(m.start(),m.end(),m.group(1)) for m in PAR.finditer(tx)]
                    for a,z,t in pz:
                        t=nq(re.sub('<[^>]+>','',t)).replace('״','"').replace('׳',"'").replace("''",'"').strip(' .;') if '.' not in t[-2:] else nq(t).replace('״','"').replace('׳',"'").replace("''",'"').strip()
                        r=parse(t,last)
                        if not r: continue
                        tr,ids,th=r; last=tr; st['cit']+=1
                        if not ids: continue
                        x=max(run(wd(tx[max(0,a-wn):a])[-32:],tr,ids),run(wd(tx[z:z+wn])[:32],tr,ids),key=lambda q:q[0])
                        if x[1] is None or x[0]<th: st['notext']+=1; continue
                        L=IDX[tr][U[tr][x[1]][0]][g]; pre='%d:%d.%d.%d:'%(vi,si,ci,ii)
                        if any(y[1].startswith(pre) for y in L): continue
                        L.append((x[0],pre+str(a)+(':%d'%pi if pi else ''),vi)); st[g]+=1; SEE.append((b['title'],t,tr,U[tr][x[1]][1:3],x[0],re.sub('<[^>]+>','',nq(tx[max(0,a-130):z+90])),g))
# "והיה ברכה" – ספר שלם על משניות ברכות: לפי דיבור המתחיל, בסדר המשניות
vb=V.get('Chasidut @והיה ברכה')
if vb:
    nn=collections.Counter()
    for ci,ch in enumerate(vol(vb)[0]['c']):
        q=re.search(r'פרק ([א-ט])',ch['t'])
        if not q: continue
        L=[(i,x) for i,x in enumerate(U['ברכות']) if x[1]==gem(q.group(1))]
        if not hasattr(vol,'pos') or vol.pos[0]!=q.group(1): vol.pos=[q.group(1),0]
        for ii,it in enumerate(ch['i']):
            w=wd(it['b'][0][1])[:9]; bs=(0,None)
            for k in range(vol.pos[1],len(L)):
                r=run(w,'ברכות',[L[k][0]])
                if r[0]>bs[0]+.5*(k-vol.pos[1]) and r[0]>=2: bs=(r[0],k)
            if bs[1] is None: continue
            vol.pos[1]=bs[1]; key=L[bs[1]][1][0]
            if nn[key]>=10: continue
            nn[key]+=1; IDX['ברכות'][key]['h'].insert(nn[key]-1,(50,'%d:0.%d.%d:0'%(vb,ci,ii),-nn[key]))
    print('והיה ברכה:',sum(nn.values()),'קטעים,',len(nn),'משניות')
print(dict(st))
import random; random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 5)
if len(sys.argv)>1 and sys.argv[1]=='-t':
    for g in 'bhmkrd':
        X=[x for x in SEE if x[6]==g]; print('=====',g,len(X),collections.Counter(x[2] for x in X).most_common(8))
        for r in random.sample(X,min(9,len(X))): print('•',r[0],'|',r[1],'|',r[2],r[3],round(r[4],1),'\n    ',r[5])
    sys.exit()
def cut(L,g):
    o=[];n=collections.Counter(); pick=set()
    for q in sorted(L,key=lambda q:-q[0]):
        if g!='b' and n[q[2]]>=6 or len(pick)>=(90 if g=='b' else 60): continue
        n[q[2]]+=1; pick.add(q[1])
    return '|'.join(q[1] for q in L if q[1] in pick)
os.makedirs(W+'cmm',exist_ok=True); tot=0
OLD={v:B[v].get('cmx') for v in list(MI.values())+list(YE.values())}; XF={v:(json.load(open(W+f,encoding='utf-8')) if f else {}) for v,f in OLD.items()}
def out(v,X):
    global tot
    p=XF[v]; f=p.get('f',{}); x={k:{g:q[g] for g in q if g=='p'} for k,q in p.get('x',{}).items()}
    for k,q in X.items(): x.setdefault(k,{}).update(q)
    x={k:q for k,q in x.items() if q}
    if not x: return
    js=json.dumps({'f':f,'x':x},ensure_ascii=False,separators=(',',':')); fn='cmm/V%d.%s.json'%(v,hashlib.md5(js.encode()).hexdigest()[:8])
    if OLD[v] and os.path.exists(W+OLD[v]): os.remove(W+OLD[v])
    open(W+fn,'w',encoding='utf-8').write(js); B[v]['cmx']=fn; tot+=len(js)
cov=0
for t,v in MI.items():
    X={k:{g:[0,cut(L,g)] for g,L in q.items()} for k,q in IDX[t].items()}; cov+=len(X); out(v,X)
    if t in YE:   # אותה משנה במשניות ירושלמי – לפי הלשון
        Y={}
        for ci,ch in enumerate(vol(YE[t])[0]['c']):
            for ii,it in enumerate(ch['i']):
                w=GRM(wd(' '.join(b[1] for b in it['b'])),3); y={}
                for i,q in enumerate(U[t]):
                    if q[0] in X:
                        z=GRM(q[3],3)
                        if z and w and len(z&w)>=.5*min(len(z),len(w)):
                            for g,r in X[q[0]].items(): y[g]=[0,'|'.join(dict.fromkeys(([y[g][1]] if g in y else [])+[r[1]]))]
                if y: Y['0.%d.%d'%(ci,ii)]=y
        out(YE[t],Y)
print('משניות עם מפרשים',cov,'מתוך',sum(map(len,U.values())),'KB',tot//1000)
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):] if (m:=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S)) else s
open(SH,'w',encoding='utf-8').write(s)
