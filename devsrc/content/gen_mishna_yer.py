# !!! לא להריץ: הכרכים האלה הוסתרו (1.5.218), ומפרשיהם עברו למשניות הרגילות – ראו gen_mishna_yer_mg.py
import sys; sys.exit('הוחלף ב-gen_mishna_yer_mg.py')
# משניות ירושלמי: המשניות כפי שהן בתלמוד הירושלמי, פרק = פרק, משנה = הלכה. נבנה מכרכי הירושלמי שכבר באפליקציה (טקסט + מפרשים על המשנה).
import json,re,glob,os,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/'; SH=HERE+'/../shell.html'
s=open(SH,encoding='utf-8').read(); m=re.search(r'(id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1)); B=c['books']
ex={b.get('mkey'):i for i,b in enumerate(B) if b and b.get('mkey')}
nk=lambda t: re.sub('[֑-ׇ]','',t); T0={}
G=dict(zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400])); gem=lambda t: sum(G.get(x,0) for x in t)
W1={"sections":"חלקים","section":"חלק","chapters":"פרקים","chapterOne":"פרק אחד","items":"משניות","item":"משנה","next":"הפרק הבא","prev":"הפרק הקודם"}
SD={'yzeraim':'סדר זרעים','ymoed':'סדר מועד','ynashim':'סדר נשים','ynezikin':'סדר נזיקין','ytahorot':'סדר טהרות'}
yer=[(i,b) for i,b in enumerate(B) if b and str(b.get('mkey','')).startswith('Yerushalmi ')]
seen={}; tot=0
for yi,b in yer:
    d=json.load(open(glob.glob(W+'data/b*_V%d.*.json'%yi)[0])); mg=json.load(open(W+'data/'+b['mg']))
    P=[]; cur=None; on=False; hd=0
    for ci,ch in enumerate(d[0]['c']):
        for gi,it in enumerate(ch['i']):
            here=False
            for x in it['b']:
                t=x[1]; h=re.match(r'<b class="yh">(.*?)</b>',t)
                if h:
                    q=re.match(r'פרק ([א-ת]+)(?: · הלכה ([א-ת]+))?',nk(h.group(1))); assert q,h.group(1)
                    pe=q.group(1); ha=q.group(2) or 'א'; hd+=1
                    if not P or P[-1][0]!=pe: P.append((pe,[]))
                    cur={'n':ha,'t':[],'k':[]}; P[-1][1].append(cur); on=False; continue
                p=re.search(r'<b>\s*(משנה|הלכה|גמרא)\s*:?\s*</b>\s*:?',nk(t))
                a=re.search(r'<b>\s*(משנה|מתני׳)\s*:?\s*</b>\s*:?\s*',t)
                if a: on=True; t=t[a.end():]
                z=re.search(r'<b>\s*(הלכה|גמרא)\s*:?\s*</b>',t)
                if z:
                    if on and t[:z.start()].strip(): cur['t'].append(t[:z.start()].strip()); here=True
                    on=False; continue
                if on and cur is not None and t.strip(): cur['t'].append(t.strip()); here=True
            if here and cur is not None: cur['k'].append('0.%d.%d'%(ci,gi))
    P=[(p,[h for h in H if h['t']]) for p,H in P]; P=[x for x in P if x[1]]
    n=sum(len(H) for _,H in P); name=b['title'].replace('ירושלמי ','')
    mkey='MishnaYer '+name; vi=ex.get(mkey)
    if vi is None: vi=len(B); B.append(None); c['groups'].append('')
    chs=[]; C={}
    for pi,(p,H) in enumerate(P):
        its=[]
        for hi,h in enumerate(H):
            its.append({'n':h['n'],'b':[['p',' '.join(h['t'])]]}); acc={}
            for k in h['k']:
                for x in mg['c'].get(k,[]): acc.setdefault(x[0],[]).append(x[1])
            if acc: C['0.%d.%d'%(pi,hi)]=[[a,'<br>'.join(v)] for a,v in sorted(acc.items())]
        chs.append({'t':'פֶּרֶק '+(p+'׳' if len(p)==1 else p[:-1]+'״'+p[-1]),'i':its})
    used=sorted({r[0] for v in C.values() for r in v}); mp={k:j for j,k in enumerate(used)}; C={k:[[mp[r[0]],r[1]] for r in v] for k,v in C.items()}
    title='משניות ירושלמי · '+name
    js=json.dumps([{'id':'v%dg0'%vi,'short':title,'g':'V%d'%vi,'c':chs}],ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi)+glob.glob(W+'data/mg/V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    mj=json.dumps({'n':[mg['n'][k] for k in used],'c':C},ensure_ascii=False,separators=(',',':')); mfn='mg/V%d.%s.json'%(vi,hashlib.md5(mj.encode()).hexdigest()[:8]); open(W+'data/'+mfn,'w',encoding='utf-8').write(mj)
    B[vi]={"title":title,"titleNiqud":"מסכת "+name,"author":"מִשְׁנַת הַיְּרוּשַׁלְמִי","tag":SD[b['sub']]+" · עם מפרשי הירושלמי","pre2":"","heroSize":38,"bg":"sky","heroArt":"torah","planWord":"פרקים","cat":"mishna","sub":b['sub'],"mg":mfn,"credit":b['credit'].replace('חלוקת הדפים לפי דפוס וילנא.','כאן רק המשניות, כנוסחן בתלמוד הירושלמי, מחולקות לפי ההלכות.'),"words":W1,"ord":2100+yi-296,"mkey":mkey}
    c['groups'][vi]=title; urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]; tot+=n
    print(vi,title,len(P),'פרקים',n,'משניות (כותרות',hd,') מפרשים',len(used),len(C))
subs=c['libSubs']['mishna']
for i,t in SD.items():
    if not any(x['id']==i for x in subs): subs.append({'id':i,'t':'ירושלמי · '+t})
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]; open(SH,'w',encoding='utf-8').write(s); print('total',tot,'vols',len(B))
