# "אלשיך / חסידות / קבלה / מוסר / רמח"ל על הפסוק": אינדקס לכל כרך תנ"ך עם מפרשים + קבצי טקסט ישירים (מספריא) לכל קבוצה.
# שימוש: python3 gen_cmx.py /tmp/cm   (קבצי merged.json מספריא). להריץ אחרי הוספת ספרי חסידות/מוסר/קבלה/רמח"ל.
import json,re,glob,os,sys,hashlib,collections
SRC=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/data/'; SH=HERE+'/../shell.html'
s=open(SH,encoding='utf-8').read(); m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2)); B=c['books']
nq=lambda t: re.sub('[֑-ׇ]','',t)
G=dict(zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400])); gem=lambda t: sum(G.get(x,0) for x in t)
FIN=str.maketrans('ךםןףץ','כמנפצ')
def wd(t):
    t=nq(re.sub('<[^>]+>',' ',t).replace('־',' ')).replace('-',' ')
    t=re.sub(r"(?<![א-ת])ה['׳](?![א-ת])",' יהוה ',t); t=re.sub(r"(?<![א-ת])ד['׳](?![א-ת])",' יהוה ',t)
    r=[]
    for w in re.findall(r"[א-ת]+(?:[\"״'׳][א-ת]+)*",t):
        w=re.sub("[\"״'׳]",'',w).translate(FIN).replace('אלקי','אלהי').replace('אלוק','אלוה').replace('ידוד','יהוה')
        r.append(w if w=='יהוה' else (re.sub('(?<=.)[וי]','',w) or w))
    return r
# פסוקים
VM={}; VW={}; PAR={}; VB={}
for vi,b in enumerate(B):
    if not(b and b.get('cat')=='tanach' and b.get('mg')): continue
    book=re.sub(r'\s*·?\s*(מקראות גדולות|עם מפרשים)\s*$','',b['title']).strip(); VB[book]=vi
    for si,sc in enumerate(json.load(open(glob.glob(W+'b*_V%d.*.json'%vi)[0]))):
        pn=re.sub('^פרשת ','',nq(sc.get('short') or '')).strip()
        for ci,ch in enumerate(sc['c']):
            mm=re.match(r'פרק ([א-ת]+)',nq(ch['t']))
            if not mm: continue
            for ii,it in enumerate(ch['i']):
                n=nq(it.get('n') or '')
                if not n: continue
                k=(book,gem(mm.group(1)),gem(n))
                if k in VM: continue
                VM[k]=(vi,'%d.%d.%d'%(si,ci,ii)); VW[k]=wd(' '.join(x[1] for x in it['b'] if x[0]=='p')); PAR.setdefault(pn,[]).append(k)
CH=collections.defaultdict(list)
for k in VM: CH[k[:2]].append(k)
def run(ws,keys,mn,start=None):
    # הרצף הארוך ביותר של מילים משותפות בין ws לפסוק; start=מספר התחלות מותר מתחילת ws
    best=(0,None)
    for k in keys:
        v=VW[k]; pos=collections.defaultdict(list)
        for j,w in enumerate(v): pos[w].append(j)
        for i in range(len(ws) if start is None else min(start,len(ws))):
            for j in pos.get(ws[i],()):
                r=0
                while i+r<len(ws) and j+r<len(v) and ws[i+r]==v[j+r]: r+=1
                if r>best[0]: best=(r,k)
    return best if best[0]>=mn else (0,None)
AB={'שה"ש':'שיר השירים','דה"א':'דברי הימים א','דה"ב':'דברי הימים ב','ש"א':'שמואל א','ש"ב':'שמואל ב','מ"א':'מלכים א','מ"ב':'מלכים ב','ישעיהו':'ישעיה','ירמיהו':'ירמיה','ישעי':'ישעיה','ירמי':'ירמיה','תהילים':'תהלים','תילים':'תהלים','תלים':'תהלים','קהלת':'קהלת','זכרי':'זכריה','יחזקא':'יחזקאל','מגילת אסתר':'אסתר'}
def norm(t): return re.sub(r'\s+',' ',re.sub("[\u200e\"״׳'’]",'',nq(t)).replace('“','').replace('”','')).strip()
ABN={norm(k):v for k,v in AB.items()}; BKN={norm(b):b for b in VB}; NUM='[א-ת]{1,3}'
def parse(t,last):
    t=norm(t); t=re.sub(r'^(ראה|עיין|ע|עי|כמו|פי|ועיין|וראה) ','',t).replace('פרק ','').replace('פסוק ','')
    mm=re.match('^(.+?) ('+NUM+r')(?:\s*[,:. ]\s*('+NUM+r'))?(?:$|[ \-–,.;])',t)
    if mm:
        bk=mm.group(1).strip(); bk=(last and last[0]) if bk=='שם' else (ABN.get(bk) or BKN.get(bk))
        return (bk,gem(mm.group(2)),gem(mm.group(3)) if mm.group(3) else None) if bk else None
    mm=re.match('^שם(?: ('+NUM+'))?$',t)
    if mm and last: return (last[0],last[1],gem(mm.group(1)) if mm.group(1) else None)
    return None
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
BR={'rn':0,'rnt':1,'tcherin':2,'anash':3}   # ספרי ברסלב – ראשונים, לפי הסדר הזה
GR={'rn':'b','rnt':'b','tcherin':'b','anash':'b','chasidut':'h','musar':'m','kabbalah':'k','ramchal':'r','hida':'d'}
HD='/home/claude/hidasrc'   # ספרי החיד"א מספריא (ראו gen_hida.py)
HDIR={'Hida '+x for x in ('Nachal Kedumim','Penei David','Nachal Sorek','Tzaverei Shalal','Nachal Eshkol')}   # משובצים בטקסט מלא
IDX=collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))   # vi → key → grp → refs
st=collections.Counter(); TWO=[]
PK={re.sub('[וי]','',p):p for p in PAR if p}
SPL={'אחרי':'אחרי מות','קדשים':'קדושים','וישב':'וישב','תשא':'כי תשא','תבוא':'כי תבוא','תבא':'כי תבוא','תצא':'כי תצא','ברכה':'וזאת הברכה','וזאת הברכה':'וזאת הברכה','שלח לך':'שלח','לך':'לך לך','מסעי':'מסעי','בהר סיני':'בהר','חוקת':'חקת','נצבים':'נצבים'}
def parsha(*ts):
    for t in ts:
        t=re.sub(r'^(פרשת|פרשה|לפרשת|פ׳)\s+','',nq(t or '')).strip(' .:'); t=SPL.get(t,t)
        q=PK.get(re.sub('[וי]','',t))
        if q: return q
        for a,b2 in SPL.items():
            if t==a and PK.get(re.sub('[וי]','',b2)): return PK[re.sub('[וי]','',b2)]
    return None
CIT=re.compile(r'[(\[]([^()\[\]<>]{3,45})[)\]]'); LEAD=set(wd('בפסוק פסוק או עוד במדרש גם על ובפסוק וזהו זהו וזה מאמר ענין הכתוב כתיב פרשת'))
def lead(tx,keys):
    mb=re.match(r'\s*<b>(.*?)</b>',tx,re.S); full=wd(mb.group(1)) if mb else []
    ws=wd(tx[:400])[:16]; sk=0
    while sk<3 and sk<len(ws) and ws[sk] in LEAD: sk+=1
    ws=ws[sk:]
    r,k=run(ws[:12],keys,2,1)
    if r>=3: return k
    if r==2 and mb and 2<=len(full)-sk<=4 and sum(1 for q in keys if any(VW[q][j:j+2]==ws[:2] for j in range(len(VW[q]))))==1: return k
    return None
def add(g,k,ref):
    t=VM.get(k)
    if not t: return
    L=IDX[t[0]][t[1]][g]; pre=':'.join(ref.split(':')[:2])+':'
    if any(x.startswith(pre) for x in L) or len(L)>=(60 if g=='b' else 25): return
    L.append(ref); st[g]+=1
for vi,b in sorted(enumerate(B),key=lambda q:BR.get((q[1] or {}).get('cat'),9)):
    g=b and GR.get(b.get('cat'))
    if not g or b.get('mkey') in HDIR: continue
    for si,sc in enumerate(json.load(open(glob.glob(W+'b*_V%d.*.json'%vi)[0]))):
        for ci,ch in enumerate(sc['c']):
            last=None; P=parsha(ch['t'],sc.get('short')) if g=='h' else None
            for ii,it in enumerate(ch.get('i',[])):
                po=0; FNT=fnotes(it) if g=='b' else []
                for bl in it['b']:
                    if not bl or bl[0]!='p' or len(bl)<2: continue
                    tx=bl[1]; first=po==0; po+=1; ref='%d:%d.%d.%d:'%(vi,si,ci,ii)
                    if P and first:
                        k=lead(tx,PAR[P])
                        if k: add(g,k,ref+'0'); st['lead']+=1
                    if not first and g!='b': continue          # התצוגה לוקחת את הפסקה הראשונה של הסעיף
                    SF=':%d'%(po-1) if g=='b' and po>1 else ''
                    for m_s,m_e,m_t in sorted([(q.start(),q.end(),q.group(1)) for q in CIT.finditer(tx)]+[q[1:] for q in FNT if q[0]==po-1]):
                        r=parse(m_t,last)
                        if not r: continue
                        last=r
                        if r[2]: 
                            if r in VM: add(g,r,ref+str(m_s)+SF)
                            continue
                        ks=CH.get(r[:2])
                        if not ks: continue
                        a=wd(tx[max(0,m_s-(320 if g=='b' else 170)):m_s])[-14:]; z=wd(tx[m_e:m_e+(320 if g=='b' else 170)])[:12]
                        x=max(run(a,ks,3),run(z,ks,3),key=lambda q:q[0])
                        if not x[1] and g=='b' and len(z)>1:   # פרק מפורש + שתי מילים צמודות למראה המקום, שנמצאות רק בפסוק אחד בפרק
                            for q in (z[:2],a[-2:]):
                                u=[k for k in ks if any(VW[k][j:j+2]==q for j in range(len(VW[k])-1))]
                                if len(q)==2 and len(u)==1: x=(2,u[0]); st['two']+=1; TWO.append((u[0],re.sub('<[^>]+>','',nq(tx[max(0,m_s-60):m_e+70])))); break
                        if x[1]: add(g,x[1],ref+str(m_s)+SF); st['ch']+=1
print('refs',dict(st)); import random; random.seed(4); print(*random.sample(TWO,min(12,len(TWO))),sep='\n')
# טקסט ישיר
EN={'Genesis':'בראשית','Exodus':'שמות','Leviticus':'ויקרא','Numbers':'במדבר','Deuteronomy':'דברים','Bereshit':'בראשית','Shemot':'שמות','Vayikra':'ויקרא','Bamidbar':'במדבר','Devarim':'דברים','Joshua':'יהושע','Judges':'שופטים','I_Samuel':'שמואל א','II_Samuel':'שמואל ב','I_Kings':'מלכים א','II_Kings':'מלכים ב','Isaiah':'ישעיה','Jeremiah':'ירמיה','Ezekiel':'יחזקאל','Hosea':'הושע','Joel':'יואל','Amos':'עמוס','Obadiah':'עובדיה','Jonah':'יונה','Micah':'מיכה','Nahum':'נחום','Habakkuk':'חבקוק','Zephaniah':'צפניה','Haggai':'חגי','Zechariah':'זכריה','Malachi':'מלאכי','Psalms':'תהלים','Proverbs':'משלי','Job':'איוב','Song_of_Songs':'שיר השירים','Ruth':'רות','Lamentations':'איכה','Ecclesiastes':'קהלת','Esther':'אסתר','Daniel':'דניאל','Ezra':'עזרא','Nehemiah':'נחמיה','I_Chronicles':'דברי הימים א','II_Chronicles':'דברי הימים ב'}
DIR=collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list))); NM=collections.defaultdict(list); cnt=collections.Counter()
def fl(x):
    if isinstance(x,str):
        if x.strip(): yield x.strip()
    elif isinstance(x,list):
        for y in x: yield from fl(y)
def cl(t):
    t=re.sub(r'<(/?)(strong|big)>',lambda q:'<%sb>'%q.group(1),t); t=re.sub(r'<(?!/?(?:b|small|br|i)\b)[^>]*>','',t); return re.sub(r'\s+',' ',t).strip()
def put(g,nm,k,txts):
    t=VM.get(k)
    if not t or not txts: return
    if nm not in NM[g]: NM[g].append(nm)
    L=DIR[t[0]][g][t[1]]; h='<br><br>'.join(cl(x) for x in txts); cnt[nm]+=1
    if L and L[-1][0]==nm: L[-1]=(nm,L[-1][1]+'<br><br>'+h)
    else: L.append((nm,h))
def verses(g,nm,book,T):
    if isinstance(T,dict): T=T.get('',None) or T.get('default') or next((v for q,v in T.items() if isinstance(v,list) and v and any(isinstance(z,list) for z in v)),[])
    for ci,ch in enumerate(T):
        if isinstance(ch,list):
            for vi_,v in enumerate(ch):
                x=list(fl(v))
                if x: put(g,nm,(book,ci+1,vi_+1),x)
J=lambda f: json.load(open(SRC+'/'+f+'.json'))['text']
def torah(g,nm,f):
    for q,v in J(f).items():
        if q in EN: verses(g,nm,EN[q],v)
torah('a','אלשיך הקדוש','Alshekh_on_Torah')
for f in sorted(os.listdir(SRC)):
    f=f[:-5]
    for p,nm in (('Marot_HaTzoveot_on_','אלשיך – מראות הצובאות'),('Romemot_El_on_','אלשיך – רוממות אל'),('Rav_Peninim_on_','אלשיך – רב פנינים'),('Chelkat_Mechokek_on_Job','אלשיך – חלקת מחוקק'),('Devarim_Nichumim_on_','אלשיך – דברים ניחומים'),('Devarim_Tovim_on_','אלשיך – דברים טובים'),('Einei_Moshe_on_','אלשיך – עיני משה'),('Masat_Moshe_on_','אלשיך – משאת משה'),('Shoshanat_HaAmakim_on_','אלשיך – שושנת העמקים'),('Chavatzelet_HaSharon_on_','אלשיך – חבצלת השרון')):
        if f.startswith(p):
            bk=EN[f.split('_on_')[1]]; verses('a',nm,bk,J(f))
    if f.startswith('Chomat_Anakh_on_') and not f.endswith('Torah'): verses('d','חומת אנך',EN[f[16:]],J(f))
torah('h','באר מים חיים','Be_er_Mayim_Chaim'); torah('k','רבינו בחיי','Rabbeinu_Bahya'); torah('k','צרור המור','Tzror_HaMor_on_Torah'); torah('k','שפתי כהן','Siftei_Kohen_on_Torah'); torah('d','חומת אנך','Chomat_Anakh_on_Torah')
# ספרים לפי פרשה: הפסקה משויכת לפסוק שבו היא פותחת; פסקאות המשך מצטרפות אליה
PE={'Bereshit':'בראשית','Noach':'נח','Lech Lecha':'לך לך','Vayera':'וירא','Chayei Sara':'חיי שרה','Toldot':'תולדות','Vayetzei':'ויצא','Vayishlach':'וישלח','Vayeshev':'וישב','Miketz':'מקץ','Vayigash':'ויגש','Vayechi':'ויחי','Shemot':'שמות','Vaera':'וארא','Bo':'בא','Beshalach':'בשלח','Yitro':'יתרו','Mishpatim':'משפטים','Terumah':'תרומה','Tetzaveh':'תצוה','Ki Tisa':'כי תשא','Vayakhel':'ויקהל','Pekudei':'פקודי','Vayikra':'ויקרא','Tzav':'צו','Shmini':'שמיני','Tazria':'תזריע','Metzora':'מצורע','Achrei Mot':'אחרי מות','Kedoshim':'קדושים','Emor':'אמור','Behar':'בהר','Bechukotai':'בחוקותי','Bamidbar':'במדבר','Nasso':'נשא',"Beha'alotcha":'בהעלותך',"Sh'lach":'שלח','Korach':'קרח','Chukat':'חקת','Balak':'בלק','Pinchas':'פנחס','Matot':'מטות','Masei':'מסעי','Devarim':'דברים','Vaetchanan':'ואתחנן','Eikev':'עקב',"Re'eh":'ראה','Shoftim':'שופטים','Ki Teitzei':'כי תצא','Ki Tavo':'כי תבוא','Nitzavim':'נצבים','Vayeilech':'וילך',"Ha'Azinu":'האזינו',"V'Zot HaBerachah":'וזאת הברכה'}
miss=set()
for g,nm,f in (('k','ריקאנטי','Recanati_on_the_Torah'),('k','שער הפסוקים (האר"י)','Sha_ar_HaPesukim'),('k','מגלה עמוקות','Megalleh_Amukkot_on_Torah'),('h','מאור ושמש','Maor_VaShemesh'),('h','ערבי נחל','Arvei_Nachal'),('h','אוהב ישראל','Ohev_Yisrael'),('h','ישמח משה','Yismach_Moshe')):
    tp=lk=0
    for q,v in J(f).items():
        P=parsha(PE.get(q.replace('Parashat ',''),''))
        if not P:
            miss.add((nm,q)); continue
        cur=None; buf=[]
        def fin():
            if cur and buf: put(g,nm,cur,buf[:14])
        for x in fl(v):
            if re.fullmatch(r"\s*(<b>)?\s*(סימן|פרשת|דרוש|אופן)\b.{0,25}",x): continue
            tp+=1; k=lead(x,PAR[P])
            if k: fin(); cur=k; buf=[x]; lk+=1
            elif cur and len(buf)<14 and sum(map(len,buf))<9000: buf.append(x)
        fin()
    print(nm,'paras',tp,'linked',lk)
# ספרי החיד"א: נחל קדומים, נחל אשכול – לפי פסוק; פני דוד – הפסוק פותח כל סימן; נחל שורק וצוארי שלל – על ההפטרות
JH=lambda f: json.load(open(HD+'/'+f+'.json'))
for q,v in JH('Nachal_Kedumim_on_Torah')['text'].items():
    if q in EN: verses('d','נחל קדומים',EN[q],v)
for q,bk in (('Song_of_Songs','שיר השירים'),('Ruth','רות'),('Lamentations','איכה'),('Ecclesiastes','קהלת'),('Esther','אסתר')): verses('d','נחל אשכול',bk,JH('Nachal_Eshkol_on_'+q)['text'])
def pks(q):
    q=re.sub(r'\s+',' ',q); r=[]
    for a,h in sorted(PE.items(),key=lambda z:-len(z[0])):
        if re.search(r'(^| )'+re.escape(a)+r'( |$)',q): r+=PAR.get(parsha(h),[]); q=q.replace(a,'')
    return r
tp=lk=0; bad=[]
for q,v in JH('Penei_David')['text'].items():
    if not isinstance(v,dict): continue
    for p,cs in v.items():
        KS=pks(p); assert KS,p; cur=None
        for c0 in cs:
            x=list(fl(c0))
            if not x: continue
            tp+=1; r,k=run(wd(x[0])[:14],KS,2,2)
            if not k or (r<3 and len(wd(x[0]))>3): k=lead(x[1],KS) if len(x)>1 else None
            if k: lk+=1; put('d','פני דוד',k,x)
            else: bad.append((p,x[0][:60]))
print('פני דוד',tp,lk,bad[:8])
NV=[k for k in VM if 82<VM[k][0] and k[0] not in ('בראשית','שמות','ויקרא','במדבר','דברים')]; _ix=collections.defaultdict(set)
for k in NV:
    for i in range(len(VW[k])-1): _ix[tuple(VW[k][i:i+2])].add(k)
def hopen(x):
    mb=re.match(r'\s*(?:[א-ת]{1,3}\.\s*)?<b>(.*?)</b>',x,re.S); return wd(mb.group(1))[:12] if mb else wd(re.sub(r'^[א-ת]{1,3}\.\s*','',x))[:10]
for f,nm in (('Nachal_Sorek','נחל שורק'),('Tzaverei_Shalal','צוארי שלל')):
    tp=lk=0; bad=[]
    for q,v in JH(f)['text'].items():
        if 'Title' in q: continue
        IT=[list(fl(x)) for x in v]; IT=[x for x in IT if x]; vote=collections.Counter(); W1=[]
        for x in IT:
            ws=hopen(x[0]); cand=set().union(*[_ix.get(tuple(ws[i:i+2]),()) for i in range(min(3,max(0,len(ws)-1)))]) if len(ws)>1 else set(); W1.append((ws,cand))
            z=sorted(((run(ws,[k],2,3)[0],k) for k in cand),key=lambda t:-t[0])
            if z:
                for r,k in z:
                    if r==z[0][0]: vote[k[0]]+=r/(len([1 for t in z if t[0]==z[0][0]]))
        if not vote: bad.append((q,IT[0][0][:60])); tp+=len(IT); continue
        bk=vote.most_common(1)[0][0]; cur=None
        for x,(ws,cand) in zip(IT,W1):
            tp+=1; r,k=run(ws,sorted(k for k in cand if k[0]==bk),2,3)
            if not k:
                r,k=run(ws,sorted(cand),3,3)
            if k: lk+=1; put('d',nm,k,[re.sub(r'^\s*[א-ת]{1,3}\.\s*(?=<b>)','',x[0])]+x[1:])
            else: bad.append((q,x[0][:60]))
    print(nm,tp,lk,bad[:8])
print('direct',dict(cnt)); print('unmapped',sorted(miss)[:60])
os.makedirs(W+'cmx',exist_ok=True)
for x in glob.glob(W+'cmx/*.json'): os.remove(x)
tot=0
for vi in sorted(set(IDX)|set(DIR)):
    ix={}; fs={}
    for g in 'bahdkmr':
        D=DIR[vi].get(g) if vi in DIR else None
        if D:
            js=json.dumps({'n':NM[g],'c':{k:[[NM[g].index(a),t] for a,t in v] for k,v in D.items()}},ensure_ascii=False,separators=(',',':')); fn='cmx/V%d%s.%s.json'%(vi,g,hashlib.md5(js.encode()).hexdigest()[:8]); open(W+fn,'w',encoding='utf-8').write(js); fs[g]=fn; tot+=len(js.encode())
            for k,v in D.items(): ix.setdefault(k,{}).setdefault(g,[0,''])[0]=len(v)
        for k,x in (IDX[vi] if vi in IDX else {}).items():
            if x.get(g): ix.setdefault(k,{}).setdefault(g,[0,''])[1]='|'.join(x[g])
    js=json.dumps({'f':fs,'x':ix},ensure_ascii=False,separators=(',',':')); fn='cmx/V%d.%s.json'%(vi,hashlib.md5(js.encode()).hexdigest()[:8]); open(W+fn,'w',encoding='utf-8').write(js); B[vi]['cmx']=fn; tot+=len(js.encode())
print('volumes',len(set(IDX)|set(DIR)),'MB',round(tot/1e6,1))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; open(SH,'w',encoding='utf-8').write(s)
