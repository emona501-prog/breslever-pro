# החיד"א במקומו: פתח עינים, מראית העין, זרוע ימין, כסא רחמים → קבצי המפרשים (mg) של הש"ס, המשנה, אבות ומסכתות קטנות.
# שימוש: python3 gen_hida_mg.py   (אחרי gen_hida.py; אפשר להריץ שוב – מחליף את עצמו)
import json,re,glob,os,hashlib,html,collections
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/data/'; SH=HERE+'/../shell.html'
s=open(SH,encoding='utf-8').read(); m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2)); B=c['books']
V={b['mkey']:i for i,b in enumerate(B) if b and b.get('mkey')}
vol=lambda v: json.load(open(glob.glob(W+'b*_V%d.*.json'%v)[0],encoding='utf-8'))
nq=lambda t: re.sub('[֑-ׇ]','',(t or '').replace('־',' '))
FIN=str.maketrans('ךםןףץ','כמנפצ')
def wd(t):
    t=re.sub('[״”“]','"',nq(html.unescape(re.sub('<[^>]+>',' ',t)))); t=EX.sub(lambda m:EXP[m.group(1)],t)
    return [re.sub('(?<=.)[וי](?=.)','',re.sub("[\"״'׳”“’]",'',w).translate(FIN)) for w in re.findall(r"[א-ת]+(?:[\"״'׳”“’]+[א-ת]*)*",t)]
EXP={'א"ר':'אמר רבי','וא"ר':'ואמר רבי','א"ל':'אמר ליה','ת"ר':'תנו רבנן','ר"מ':'רבי מאיר','ר"ש':'רבי שמעון','רשב"י':'רבי שמעון בן יוחי','ר"י':'רבי יהודה','ר"ע':'רבי עקיבא','ר"א':'רבי אליעזר','ר"ל':'ריש לקיש','ריב"ל':'רבי יהושע בן לוי','ר"ג':'רבן גמליאל','רשב"ג':'רבן שמעון בן גמליאל','רשב"ל':'רבי שמעון בן לקיש','ריב"ז':'רבן יוחנן בן זכאי','ר"נ':'רב נחמן','ר"פ':'רב פפא','ר"ה':'רב הונא','ר"ח':'רב חסדא','ע"מ':'על מנת','כ"ג':'כהן גדול','ת"ח':'תלמיד חכם','ע"ה':'עם הארץ','ב"ד':'בית דין','ת"ל':'תלמוד לומר','ת"ש':'תא שמע','מ"ד':'מאי דכתיב','מ"ט':'מאי טעמא','ב"ה':'בית הלל','ב"ש':'בית שמאי','מ"מ':'מכל מקום','א"כ':'אם כן','אע"פ':'אף על פי','אע"ג':'אף על גב','הקב"ה':'הקדוש ברוך הוא','ק"ש':'קריאת שמע','כ"ע':'כולי עלמא','ד"ת':'דברי תורה','א"י':'ארץ ישראל','ב"א':'בני אדם','ע"ש':'ערב שבת','לע"ש':'לערב שבת','מע"ש':'מערב שבת','ע"א':'עד אחד','א"ה':'אי הכי','ע"ז':'עבודה זרה','ס"ת':'ספר תורה','י"ט':'יום טוב','יו"ט':'יום טוב','יוה"כ':'יום הכפורים','ר"ח':'ראש חדש','הב"ע':'הכא במאי עסקינן','ה"ד':'היכי דמי','ש"מ':'שמע מינה','נ"מ':'נפקא מינה','א"א':'אי אפשר','ב"ח':'בעל חוב','ח"ו':'חס ושלום','כל"י':'כלי'}
EX=re.compile(r"(?<![א-ת\"])("+'|'.join(sorted(map(re.escape,EXP),key=len,reverse=True))+r")(?![א-ת\"])")
OPN=set(wd('משנה מתני מתניתין גמרא גמ שם רש״י רשי תוספות תוס ד״ה בד״ה דה פירש פירוש עוד ועוד וכו או אמרו אמר ובגמרא הגה ומ״ש ומה שאמרו והא דאמר'))
def head(t):
    q=re.match(r'\s*(?:[א-ת]{1,3}\.\s*)?<b>(.*?)</b>',t,re.S); w=wd(q.group(1)) if q else []
    if len(w)<2 or all(x in OPN for x in w): w=(w+wd(t[q.end():])[:8]) if q else wd(t)[:9]
    k=0
    while k<len(w)-1 and w[k] in OPN and k<4: k+=1
    return w[k:k+14] or w[:14]
def sim(a,b): return a==b or (len(a)>3 and len(b)>3 and (a[1:]==b or b[1:]==a or a[:-1]==b or b[:-1]==a))
def best(h,U,frm):   # U = [[מילים] לכל קטע]; ציון: הרצף המשותף הארוך + מילים נדירות משותפות
    S=[set(u) for u in U]; df=collections.Counter(x for q in S for x in q); hw={x for x in h if len(x)>2 and x not in OPN and 0<df[x]<=max(1,len(U)*.34)}
    bs=(0,-1,0)
    for ui,u in enumerate(U):
        b0=0
        for i in range(min(4,len(h))):
            for j in range(len(u)):
                r=0
                while i+r<len(h) and j+r<len(u) and sim(h[i+r],u[j+r]): r+=1
                if r: b0=max(b0,r-i*.3)
        rare=len(hw&S[ui]); sc=b0+.8*rare+(.3 if ui>=frm else 0)
        if sc>bs[0]: bs=(sc,ui,rare)
    if bs[0]>=2 or (len(h)==1 and bs[0]>=1) or bs[2]: return bs[1]
    return -1
TS=re.compile(r"^\s*(?:<b>)?\s*(?:בד\"ה\s+)?(תוס'|תוספות|תוס׳|תוס\"|רש\"י|פרש\"י|פירש\"י)\s*(?:ז\"ל\s*)?(?:ב?ד\"ה|ד״ה)")
MGV={}
def mg(v):
    if v not in MGV:
        f=B[v].get('mg'); MGV[v]=json.load(open(W+f,encoding='utf-8')) if f else {'n':[],'c':{}}
    return MGV[v]
NEW=['פתח עינים (החיד"א)','מראית העין (החיד"א)','זרוע ימין (החיד"א)','כסא רחמים (החיד"א)','פירוש החיד"א']
def clean(M):
    keep=[i for i,n in enumerate(M['n']) if n not in NEW]; rm={o:i for i,o in enumerate(keep)}
    M['n']=[M['n'][i] for i in keep]; M['c']={k:[[rm[a],t] for a,t in x if a in rm] for k,x in M['c'].items()}; M['c']={k:x for k,x in M['c'].items() if x}
done=set(); st=collections.Counter()
def put(v,nm,key,ps):
    M=mg(v)
    if v not in done: clean(M); done.add(v)
    if nm not in M['n']: M['n'].append(nm)
    ni=M['n'].index(nm); L=M['c'].setdefault(key,[]); h='<br>'.join(ps)
    for x in L:
        if x[0]==ni: x[1]+='<br><br>'+h; return
    L.append([ni,h])
norm=lambda t: re.sub('[^א-ת]','',nq(t))
TT={('m' if k.startswith('Mishnah ') or k=='Pirkei Avot' else 'b',B[i]['title']):i for k,i in V.items() if k.startswith(('Mishnah ','Bavli ')) or k=='Pirkei Avot'}
miss=[]
for mk,nm in (('Hida Petach Einayim',NEW[0]),('Hida Marit HaAyin',NEW[1]),('Hida Zeroa Yamin',NEW[2]),('Hida Kisse Rachamim',NEW[3])):
    for sc in vol(V[mk]):
        t=sc['short']
        if 'Kisse' in mk: v=V['Musar Masechtot Ktanot']; tgt=[(i,x) for i,x in enumerate(vol(v)) if x['short']==t]; nm_=NEW[4] if t=='מסכת גרים' else nm
        else:
            nm_=nm; v=V['Pirkei Avot'] if 'Zeroa' in mk else TT[('m',t[8:]) if t.startswith('משנה · ') and 0 else ('m',t.replace('משנה · ','')) if t.startswith('משנה · ') else ('b',t)]; tgt=list(enumerate(vol(v)))
        assert tgt,(mk,t); isb=('b',t)==next((k for k,x in TT.items() if x==v),None)
        CH={}
        for si,x in tgt:
            for ci,h in enumerate(x['c']): CH.setdefault(norm(re.sub(' · .*','',nq(h['t']))),[]).append((si,ci,h))
        for h in sc['c']:
            q=CH.get(norm(re.sub(' · .*','',nq(h['t']))))
            if not q: miss.append((t,h['t'],len(h['i']))); st['no page']+=len(h['i']); continue
            IT=[('%d.%d.%d'%(si,ci,ii),it) for si,ci,hh in q for ii,it in enumerate(hh['i'])]
            if not isb:
                N={}
                for k,it in IT: N.setdefault(norm(it.get('n')),k)
                last=IT[0][0]
                for it in h['i']:
                    k=N.get(norm(it['n']))
                    if not k: st['num?']+=1; k=IT[-1][0]
                    st['by number']+=1; put(v,nm_,k,[b[1] for b in it['b']])
                continue
            U=[wd(' '.join(b[1] for b in it['b'])) for k,it in IT]; frm=0
            for it in h['i']:
                ps=[b[1] for b in it['b']]; u=-1; z=TS.match(html.unescape(ps[0]).replace('״','"'))
                if z:   # על דיבור של רש"י או תוספות: מחפשים את הדיבור אצלם
                    M=mg(v); ci=[i for i,n in enumerate(M['n']) if n==('תוספות' if z.group(1).startswith('תוס') else 'רש"י')]
                    if ci: u=best(head(ps[0]),[wd(' '.join(t for a,t in M['c'].get(k,[]) if a==ci[0])) for k,_ in IT],frm); st['on rashi/tos']+=u>=0
                if u<0: u=best(head(ps[0]),U,frm)
                if u<0: st['page only']+=1; u=frm; miss.append((t,h['t'],nq(re.sub('<[^>]+>','',ps[0]))[:70]))
                else: st['matched']+=1; frm=u
                put(v,nm_,IT[u][0],ps)
print(dict(st)); import random; random.seed(3); print(*random.sample([x for x in miss if isinstance(x[2],str)],25),sep='\n'); print([x for x in miss if not isinstance(x[2],str)][:20])
CR=' פתח עינים ומראית העין לחיד"א: מתוך מאגר ספריא, נחלת הכלל.'
for v in sorted(done):
    M=MGV[v]; M['c']={k:sorted(x,key=lambda z:z[0]) for k,x in M['c'].items()}
    js=json.dumps(M,ensure_ascii=False,separators=(',',':')); fn='mg/V%d.%s.json'%(v,hashlib.md5(js.encode()).hexdigest()[:8])
    for x in glob.glob(W+'mg/V%d.*.json'%v): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js); B[v]['mg']=fn
    if 'לחיד"א' not in B[v].get('credit',''): B[v]['credit']=(B[v].get('credit') or '')+(CR if B[v]['mkey']!='Musar Masechtot Ktanot' else ' כסא רחמים לחיד"א: מתוך מאגר ספריא, נחלת הכלל.')
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; open(SH,'w',encoding='utf-8').write(s); print('volumes',len(done))
