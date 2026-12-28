# "חיד"א / חסידות / קבלה / מוסר / רמח"ל על הגמרא": מראי מקומות לדפי הש"ס שבתוך הספרים → אינדקס לכל מסכת (data/cms).
# שימוש: python3 gen_cmx_shas.py    (להריץ אחרי הוספת ספרים בקטגוריות האלה)
# מקשר רק כשיש מראה מקום מפורש (מסכת ודף) וגם לפחות שלוש מילים רצופות מלשון הגמרא ליד מראה המקום.
import json,re,glob,os,hashlib,collections,html
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/data/'; SH=HERE+'/../shell.html'
_g=open(HERE+'/gen_hida_mg.py',encoding='utf-8').read()
exec(_g[_g.index("s=open(SH"):_g.index("OPN=set(")])
exec(_g[_g.index("def sim("):_g.index("def best(")])
def fnotes(it):   # הערות שוליים עם אות: מראה המקום בהערה, והמקום שלו בפנים
    P=[x[1] for x in it['b'] if x and x[0]=='p' and len(x)>1]; o=[]
    for x in it['b']:
        if x and x[0]=='f' and len(x)>1:
            q=re.match(r'<span class="fm">(.*?)</span>(.*)$',x[1],re.S)
            if not q: continue
            t=re.sub('<[^>]+>','',q.group(2)).strip(' .')
            for pi,p in enumerate(P):
                a=p.find(q.group(1))
                if a>=0 and len(t)<60: o.append((pi,a,a+len(q.group(1)),t)); break
    return o
BR={'rn':0,'rnt':1,'tcherin':2,'anash':3}
GR={'rn':'b','rnt':'b','tcherin':'b','anash':'b','chasidut':'h','musar':'m','kabbalah':'k','ramchal':'r','hida':'d'}; SKIP={'Hida Petach Einayim','Hida Marit HaAyin'}
G=dict(zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400])); gem=lambda t: sum(G.get(x,0) for x in t)
NM={}
for k,i in V.items():
    if k.startswith('Bavli '): NM[B[i]['title'].replace('מסכת ','')]=i
AL={'ב"ק':'בבא קמא','בב"ק':'בבא קמא','ב"מ':'בבא מציעא','בב"מ':'בבא מציעא','ב"ב':'בבא בתרא','בב"ב':'בבא בתרא','ע"ז':'עבודה זרה','ר"ה':'ראש השנה','מו"ק':'מועד קטן','מ"ק':'מועד קטן','סנה\'':'סנהדרין','סנהד\'':'סנהדרין','קדושין':'קידושין','ביצא':'ביצה','נידה':'נדה','ערובין':'עירובין','גטין':'גיטין','תענ\'':'תענית','מגלה':'מגילה','ברכ\'':'ברכות','פסח\'':'פסחים','חול\'':'חולין','מציעא':'בבא מציעא','בתרא':'בבא בתרא','קמא':'בבא קמא','יבמ\'':'יבמות','כתוב\'':'כתובות','נדר\'':'נדרים','כריתות':'כריתות','עכו"ם':'עבודה זרה'}
for a,b in AL.items():
    if b in NM: NM[a]=NM[b]
TR='|'.join(sorted(map(re.escape,NM),key=len,reverse=True)); D=r'([א-ת]{1,2}["\'׳]?[א-ת]?|[א-ת]["\'׳]?[א-ת]["\'׳]?[א-ת]?)'
CT=re.compile(r"(?<![א-ת\"'])(?:ב?מסכת |ב|ד|וב|מ)?("+TR+r")(?:\s*,|\s+פ(?:רק|'|\"[א-ת])\s*[א-ת\"' ]{0,14})?\s*(?:ב?דף|ד')?\s*"+D+r"(?:\s*[,.]?\s*(?:ע(?:\"|'|מוד )\s*)?([אב])['׳]?(?![א-ת\"])|\s*([.:]))?(?![א-ת])")
SHM=re.compile(r"^\s*(?:ראה |עיין )?שם\s+(?:דף )?"+D+r"(?:\s*[,.]?\s*(?:ע(?:\"|'))?\s*([אב])['׳]?|\s*([.:]))\s*$")
PG={}
for v in {i for i in NM.values()}:
    for si,sc in enumerate(vol(v)):
        for ci,ch in enumerate(sc['c']):
            q=re.match(r'דף ([א-ת׳״]+) ע״([אב])',nq(ch['t']))
            if q: PG.setdefault((v,gem(re.sub('[׳״]','',q.group(1))),q.group(2)),[]).extend([('%d.%d.%d'%(si,ci,ii),wd(' '.join(b[1] for b in it['b']))) for ii,it in enumerate(ch['i'])])
print('pages',len(PG))
_w={}
for q in PG.values():
    for k,u in q: 
        for x in u: _w[x]=_w.get(x,0)+1
COM={x for x,n in _w.items() if n>2500}
def run(ws,U):
    b=(0,None)
    for k,u in U:
        for i in range(len(ws)):
            for j in range(len(u)):
                r=0
                while i+r<len(ws) and j+r<len(u) and sim(ws[i+r],u[j+r]): r+=1
                if r>=3:
                    r2=r-sum(1 for x in ws[i:i+r] if x in COM)*.7
                    if r2>b[0]: b=(r2,k)
    return b if b[0]>=2 else (0,None)
IDX=collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list))); st=collections.Counter(); PAR=re.compile(r'[(\[]([^()\[\]<>]{3,70})[)\]]')
SEE=[]; WN=(260,460)
for vi,b in sorted(enumerate(B),key=lambda q:BR.get((q[1] or {}).get('cat'),9)):
    g=b and GR.get(b.get('cat'))
    if not g or b.get('mkey') in SKIP: continue
    for si,sc in enumerate(vol(vi)):
        for ci,ch in enumerate(sc['c']):
            last=None
            for ii,it in enumerate(ch.get('i',[])):
              P=[x[1] for x in it['b'] if x and x[0]=='p' and len(x)>1]; FNT=fnotes(it) if g=='b' else []
              for pi,tx in enumerate(P if g=='b' else P[:1]):
                pz=sorted([q[1:] for q in FNT if q[0]==pi])+[(m.start(),m.end(),m.group(1)) for m in PAR.finditer(tx)]
                if g=='d':   # החיד"א כותב מראי מקומות בלי סוגריים
                    t2=nq(tx).replace('״','"').replace('׳',"'")
                    if len(nq(tx))==len(tx): pz+=[(m.start(),m.end(),m.group(0)) for m in CT.finditer(t2) if 'דף' in m.group(0)]
                for a,z,t in pz:
                    t=nq(t).replace('״','"').replace('׳',"'").replace("''",'"'); m=CT.search(t)
                    if m: v=NM[m.group(1)]; d=gem(re.sub("[\"']",'',m.group(2))); am=m.group(3) or {'.':'א',':':'ב'}.get(m.group(4))
                    else:
                        m=SHM.match(t)
                        if not m or not last: continue
                        v=last; d=gem(re.sub("[\"']",'',m.group(1))); am=m.group(2) or {'.':'א',':':'ב'}.get(m.group(3))
                    last=v; st['cit']+=1; U=[x for y in ([am] if am else 'אב') for x in PG.get((v,d,y),[])]
                    if not U: st['nopage']+=1; continue
                    x=max(run(wd(tx[max(0,a-WN[g=='b']):a])[-30:],U),run(wd(tx[z:z+WN[g=='b']])[:30],U),key=lambda q:q[0])
                    if not x[1]: st['notext']+=1; continue
                    L=IDX[v][x[1]][g]; pre='%d:%d.%d.%d:'%(vi,si,ci,ii)
                    if any(y.startswith(pre) for y in L) or len(L)>=(60 if g=='b' else 60) or (g!='b' and sum(1 for y in L if y.startswith('%d:'%vi))>=5): continue   # עד 5 מכל ספר, כדי שיהיה מקום לכולם
                    L.append(pre+str(a)+(':%d'%pi if pi else '')); st[g]+=1; SEE.append((b['title'],t,B[v]['title'],x,re.sub('<[^>]+>','',nq(tx[max(0,a-110):z+60])),g))
print(dict(st)); os.makedirs(W+'cms',exist_ok=True)
for x in glob.glob(W+'cms/*.json'): os.remove(x)
tot=0
for v,I in IDX.items():
    ix={k:{g:[0,'|'.join(L)] for g,L in q.items()} for k,q in I.items()}; js=json.dumps({'f':{},'x':ix},ensure_ascii=False,separators=(',',':')); fn='cms/V%d.%s.json'%(v,hashlib.md5(js.encode()).hexdigest()[:8]); open(W+fn,'w',encoding='utf-8').write(js); B[v]['cmx']=fn; tot+=len(js)
print('volumes',len(IDX),'KB',tot//1000)
s=s[:m0.start(2)]+json.dumps(c,ensure_ascii=False)+s[m0.end(2):] if (m0:=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S)) else s
open(SH,'w',encoding='utf-8').write(s)
import random; random.seed(5)
D2={}
for r in random.sample([x for x in SEE if x[5]=='b'],16):
    print('•',r[0],'|',r[1],'|',r[2],r[3],'\n   ',r[4]); 
