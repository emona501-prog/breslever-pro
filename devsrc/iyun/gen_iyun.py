# ליקוטי מוהר"ן בעיון: מפתח קישורים לכל התורות (חלק א ותנינא). פלט: www/data/iyun.json
import json,glob,re,sys
W='/home/claude/breslever-pro/www/data/'
NK=re.compile(r'[֑-ׇ]')
def strip(s): return re.sub(r'\s+',' ',NK.sub('',re.sub(r'<[^>]+>','',s or ''))).strip()
def norm(s): return re.sub(r' +',' ',re.sub(r'[\s,.:;\-־]',' ',NK.sub('',s))).strip()
VOL={}
for f in glob.glob(W+'b*_V*.json'):
    VOL[int(re.search(r'_V(\d+)\.',f).group(1))]=f
_c={}
def L(v):
    if v not in _c: _c[v]=json.load(open(VOL[v]))
    return _c[v]
def items_raw(c):
    return [(strip2(it.get('n','')),' '.join(re.sub(r'<[^>]+>','',b[1]).strip() for b in it['b'] if isinstance(b,list) and len(b)>1 and isinstance(b[1],str) and b[0]=='p')) for it in c['i'] if isinstance(it.get('b'),list)]
def strip2(s): return re.sub(r'<[^>]+>','',s or '').strip()
def items_text(c):
    return [' '.join(strip(b[1]) for b in it['b'] if isinstance(b,list) and len(b)>1 and isinstance(b[1],str) and b[0]=='p') for it in c['i'] if isinstance(it.get('b'),list)]
GM=dict(zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400])); GM.update({'ך':20,'ם':40,'ן':50,'ף':80,'ץ':90})
def gem(s): return sum(GM.get(ch,0) for ch in s)
def heb(n):
    out=''
    for v,ch in [(400,'ת'),(300,'ש'),(200,'ר'),(100,'ק'),(90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')]:
        while n>=v: out+=ch; n-=v
    return out.replace('יה','טו').replace('יו','טז')
# ---- תנ"ך: שם ספר -> {פרק: [(sid,rawci,[פסוקים])]}
PAR={'בראשית':'בראשית נח לך לך וירא חיי שרה תולדות ויצא וישלח וישב מקץ ויגש ויחי','שמות':'שמות וארא בא בשלח יתרו משפטים תרומה תצוה כי תשא ויקהל פקודי','ויקרא':'ויקרא צו שמיני תזריע מצורע אחרי מות קדושים אמור בהר בחוקותי','במדבר':'במדבר נשא בהעלתך שלח קרח חקת בלק פינחס מטות מסעי','דברים':'דברים ואתחנן עקב ראה שופטים כי תצא כי תבוא נצבים וילך האזינו וזאת הברכה'}
TN={}; RAW={}
def add(book,ch,sid,ci,c):
    TN.setdefault(book,{}).setdefault(ch,[]).append((sid,ci,items_text(c)))
    RAW[(sid,ci)]=items_raw(c)
NACH='יהושע שופטים שמואל א|שמואל ב|מלכים א|מלכים ב|ישעיה|עמוס|עובדיה|מיכה|נחום|חבקוק|צפניה|חגי|זכריה|מלאכי|משלי|רות|קהלת|עזרא|נחמיה|שיר השירים'.replace('יהושע שופטים ','יהושע|שופטים|').split('|')
for v in sorted(VOL):
    if not(78<=v<=110): continue
    d=L(v)
    for s in d:
        sh=strip(s.get('short',''))
        book=None
        if sh in NACH: book=sh
        elif sh.startswith('פרשת ') and v in(82,78,79,80,81):
            book={82:'בראשית',78:'שמות',79:'ויקרא',80:'במדבר',81:'דברים'}[v]
        elif v==103 and sh.startswith('ספר '): book='תהלים'
        if not book: continue
        for ci,c in enumerate(s['c']):
            m=re.match(r'^פרק ([א-ת]+)',strip(c['t']))
            if m: add(book,gem(m.group(1)),s['id'],ci,c)
print('tanach books',sorted(TN), file=sys.stderr)
ZO={}
for v in sorted(VOL):
    if v<120: continue
    for s in L(v):
        sh=strip(s.get('short','')).replace('פרשת ','')
        for ci,c in enumerate(s['c']):
            m=re.match(r'^דף ([א-ת]+)',strip(c['t']))
            if m: ZO.setdefault(sh,{})[gem(m.group(1))]=(s['id'],ci)
MAS={'ברכות':'Berakhot','שבת':'Shabbat','ערובין':'Eruvin','עירובין':'Eruvin','פסחים':'Pesachim','יומא':'Yoma','סוכה':'Sukkah','סכה':'Sukkah','ביצה':'Beitzah','ראש השנה':'Rosh_Hashanah','תענית':'Taanit','מגילה':'Megillah','מגלה':'Megillah','מועד קטן':'Moed_Katan',"מו''ק":'Moed_Katan','חגיגה':'Chagigah','יבמות':'Yevamot','כתובות':'Ketubot','נדרים':'Nedarim','נזיר':'Nazir','סוטה':'Sotah','גיטין':'Gittin','גטין':'Gittin','קדושין':'Kiddushin','קידושין':'Kiddushin','בבא קמא':'Bava_Kamma','בבא מציעא':'Bava_Metzia','בבא בתרא':'Bava_Batra','סנהדרין':'Sanhedrin','מכות':'Makkot','שבועות':'Shevuot','עבודה זרה':'Avodah_Zarah','הוריות':'Horayot','זבחים':'Zevachim','מנחות':'Menachot','חולין':'Chullin','חלין':'Chullin','בכורות':'Bekhorot','ערכין':'Arakhin','תמורה':'Temurah','כריתות':'Keritot','מעילה':'Meilah','תמיד':'Tamid','נדה':'Niddah','נידה':'Niddah'}
SEF={'איוב':'Job','דניאל':'Daniel','אסתר':'Esther','איכה':'Lamentations','ירמיהו':'Jeremiah','ירמיה':'Jeremiah','יחזקאל':'Ezekiel','הושע':'Hosea','יואל':'Joel','יונה':'Jonah','דברי הימים א':'I_Chronicles','דברי הימים ב':'II_Chronicles'}
ALT={'ישעיהו':'ישעיה','תהילים':'תהלים'}
def words(s): return [w for w in norm(s).replace("'",'').replace('"','').split(' ') if w]
def best_verse(book,ch,ctx):
    cw=words(ctx); best=None
    for sid,ci,vs in TN.get(book,{}).get(ch,[]):
        for vi,v in enumerate(vs):
            vw=words(v); 
            # ריצה רצופה ארוכה ביותר של מילים משותפות
            m=0
            for i in range(len(cw)):
                for j in range(len(vw)):
                    k=0
                    while i+k<len(cw) and j+k<len(vw) and cw[i+k]==vw[j+k]: k+=1
                    sc=sum(len(x) for x in cw[i:i+k]) if k>=2 else 0
                    if sc>m: m=sc
            if not best or m>best[0]: best=(m,sid,ci,vi)
    return best
UN=[]
MAS.update({'כתבות':'Ketubot','מגילה':'Megillah','תענית':'Taanit','בכורות':'Bekhorot','סנהדרין':'Sanhedrin'})
ABB={"ב''מ":'בבא מציעא',"ב''ב":'בבא בתרא',"ב''ק":'בבא קמא',"ר''ה":'ראש השנה',"ע''ז":'עבודה זרה',"מו''ק":'מועד קטן',"שה''ש":'שיר השירים','ישעיהו':'ישעיה','תהילים':'תהלים','ירמיה':'ירמיהו'}
SEF.update({'ירמיהו':'Jeremiah','אבות':'Pirkei_Avot'})
RAB={'בראשית רבה':'Bereishit_Rabbah','שמות רבה':'Shemot_Rabbah','ויקרא רבה':'Vayikra_Rabbah','במדבר רבה':'Bamidbar_Rabbah','דברים רבה':'Devarim_Rabbah'}
ZAL={'פינחס':'פנחס','שלח':'שלח לך','אחרי':'אחרי מות','ויגש':'ויגש אליו','תצוה':'ואתה תצוה','כי תבוא':'כי תבא','בהעלתך':'בהעלותך','בחוקותי':'בחקותי','חוקת':'חקת','לך':'לך לך'}
TIK={}
for s_ in L(60):
    for ci_,c_ in enumerate(s_['c']):
        m_=re.match(r'^תיקון ([א-ת]+)(?:–([א-ת]+))?',strip(c_['t']))
        if m_:
            for g_ in m_.groups():
                if g_: TIK.setdefault(gem(g_),(s_['id'],ci_))
def numtok(x):
    x=x.replace("'",'').replace('"','')
    return gem(x) if re.fullmatch('[א-ת]{1,3}',x) and heb(gem(x))==x else None
def amud(inner0,tok):
    m=re.search(re.escape(tok)+r"\s*([:.])",inner0)
    return 'b' if m and m.group(1)==':' else 'a'
def resolve_refs(T):
    out=[]; seen=set(); refs=[]; last=None
    for m in re.finditer(r"\(([^()]{3,70})\)",T):
        raw=m.group(0); inner0=strip(m.group(1)); inner=norm(m.group(1))
        if raw in seen: continue
        ctx=T[max(0,m.start()-160):m.end()+160]
        toks=inner.split(' ')
        hit=None
        # מדרש רבה
        mr=re.search(r"(בראשית|שמות|ויקרא|במדבר|דברים) רבה(?: [א-ת ]{2,12}?)?(?: פרשה| פ)? ([א-ת'\"]{1,5})(?: |$)",inner)
        if mr and numtok(mr.group(2)):
            hit={'w':norm(raw),'u':'https://www.sefaria.org.il/%s.%d?lang=he'%(RAB[mr.group(1)+' רבה'],numtok(mr.group(2))),'t':mr.group(1)+' רבה, פרשה '+heb(numtok(mr.group(2)))}
        if not hit:
            ma=re.search(r"(?:^| )אבות (?:פרק |פ''|פ )?([א-ו])(?: |$)",inner)
            if ma: hit={'w':norm(raw),'u':'https://www.sefaria.org.il/Pirkei_Avot.%d?lang=he'%gem(ma.group(1)),'t':'אבות, פרק '+ma.group(1)}
            elif re.search(r"(?:^| )אבות ",inner): ST['un']+=1; UN.append(raw); continue
        # זוהר / תיקונים
        if not hit:
            for i,tk in enumerate(toks):
                if tk in('זהר','זוהר','בזהר','בזוהר'):
                    for k in (2,1):
                        if len(toks)>i+k+1:
                            p=' '.join(toks[i+1:i+1+k]); p=ZAL.get(p,p); d=numtok(toks[i+1+k])
                            if d and p in ZO and d in ZO[p]:
                                hit={'w':norm(raw),'in':[ZO[p][d][0],ZO[p][d][1],-1],'t':'זוהר '+p+' דף '+heb(d)}; break
                    break
                if tk in('תקון','תיקון','בתקון','בתיקון') and len(toks)>i+1:
                    d=numtok(toks[i+1])
                    if d and d in TIK: hit={'w':norm(raw),'in':[TIK[d][0],TIK[d][1],-1],'t':'תיקוני זוהר, תיקון '+heb(d)}
                    break
        # תנ"ך / גמרא: שם ספר + מספר, גם אחרי מילות פתיחה (עיין, כמו שאמרו וכו')
        if not hit:
            for i in range(min(len(toks),9)):
                for k in (2,1):
                    if len(toks)>i+k:
                        bk=' '.join(toks[i:i+k]); bk=ABB.get(bk,bk)
                        if bk=='שם':
                            if i==0 and last: bk=last
                            else: continue
                        ch=numtok(toks[i+k])
                        if not ch: continue
                        if bk in TN and ch in TN[bk]:
                            b=best_verse(bk,ch,ctx); hit={'w':norm(raw),'in':[b[1],b[2],b[3] if b[0]>=5 else -1],'t':bk+' '+heb(ch)}
                        elif bk in MAS:
                            am=amud(inner0,toks[i+k])
                            hit={'w':norm(raw),'u':'https://www.sefaria.org.il/%s.%d%s?lang=he'%(MAS[bk],ch,am),'t':bk+' '+heb(ch)+(' ע"ב' if am=='b' else ' ע"א')}
                        elif bk in SEF: hit={'w':norm(raw),'u':'https://www.sefaria.org.il/%s.%d?lang=he'%(SEF[bk],ch),'t':bk+' '+heb(ch)}
                        if hit: last=bk; break
                if hit: break
        if hit:
            seen.add(raw); out.append(hit)
            r={'t':hit['t']}
            if 'in' in hit and hit['in'][2]>=0 and (hit['in'][0],hit['in'][1]) in RAW:
                nn,vv=RAW[(hit['in'][0],hit['in'][1])][hit['in'][2]]
                r['t']=hit['t']+', '+nn; r['v']=re.sub(r'\s*\((פ|ס)\)\s*$','',vv)
            refs.append(r)
        else:
            ST['un']+=1; UN.append(raw)
            if re.search(r"זהר|זוהר|תקון|תיקון|רש''י|ב''ר|מ''ר|מדרש|ירושלמי|ספרי|מכילתא|תנחומא",inner0): refs.append({'t':re.sub(r'^(עין|עיין|ועין|ועיין) ','',inner0)})
    return out,refs
def marks_for(T,chap,key):
    Tw=words(T); out=[]
    for ii,it in enumerate(chap['i']):
        if not isinstance(it.get('b'),list): continue
        txt=' '.join(strip(b[1]) for b in it['b'] if len(b)>1 and isinstance(b[1],str))
        iw=words(txt)[:14]
        if 'וכו' in iw[:10]: iw=iw[:iw.index('וכו')]
        while iw and iw[0] in('שם','בסימן','וזהו','א'): iw=iw[1:]
        best=0
        for i in range(len(Tw)):
            k=0
            while k<len(iw) and i+k<len(Tw) and Tw[i+k]==iw[k]: k+=1
            if k>best: best=k
        if best>=3: out.append({'w':' '.join(iw[:best]),'k':key,'ii':ii})
    return out


STOP=set('את של על כי זה הוא היא הם וזה וכו כנ"ל כנל שהוא דהינו הינו בחינת ועל ידי עלידי כן אז גם לא אם כל עם אל מה שם וזהו'.split())
def toks_of(t):
    return [w for w in norm(t).split(' ') if w]
def align(T,srcs):
    tw=toks_of(T); n=len(tw)
    ok=[bool(re.fullmatch('[א-ת]+',w)) for w in tw]
    G={}
    for i in range(n-2): G.setdefault(tuple(tw[i:i+3]),[]).append(i)
    cand=[]
    for k,lab,sid,ci,ch,minw in srcs:
        for ii,it in enumerate(ch['i']):
            if not isinstance(it.get('b'),list): continue
            cw=toks_of(' '.join(strip(b[1]) for b in it['b'] if len(b)>1 and isinstance(b[1],str)))
            best=(0,0,0)
            for j in range(len(cw)-2):
                for i in G.get(tuple(cw[j:j+3]),()):
                    L_=3
                    while i+L_<n and j+L_<len(cw) and tw[i+L_]==cw[j+L_]: L_+=1
                    sc=sum(len(x) for x in tw[i:i+L_] if x not in STOP)
                    if L_>=minw and sc>best[0]: best=(sc,i,L_)
            if best[0]>=10: cand.append((best[1],best[2],best[0],[lab,sid,ci,ii]))
    # קיבוץ לפי מקום בתורה: מקורות שנוגעים באותו קטע מתאחדים לסימון אחד
    cand.sort()
    groups=[]
    for i,L_,sc,src in cand:
        if groups and i<groups[-1]['e']+2:
            g=groups[-1]; g['e']=max(g['e'],i+L_)
            if src not in g['s']: g['s'].append(src)
        else: groups.append({'b':i,'e':i+L_,'s':[src]})
    out=[]
    for g in groups:
        b=g['b']
        while b<g['e'] and not ok[b]: b+=1
        e=b
        while e<g['e'] and ok[e] and e-b<8: e+=1
        if e-b<3: continue
        # להאריך עד שהביטוי יחיד בתורה (כדי שיסומן במקום הנכון)
        Ts=' '+' '.join(tw)+' '
        while e<n and ok[e] and e-b<12 and Ts.count(' '+' '.join(tw[b:e])+' ')>1: e+=1
        w=' '.join(tw[b:min(e,b+6) if Ts.count(' '+' '.join(tw[b:min(e,b+6)])+' ')==1 else e])
        if Ts.count(' '+w+' ')!=1: continue
        out.append({'w':w,'s':g['s'][:12]})
    return out
def num_of(t,pat):
    m=re.search(pat,t)
    if not m: return None
    x=re.sub(r"[^א-ת]",'',m.group(1))
    return gem(x) if x and heb(gem(x))==x else None
def index(v,sid,pat):
    d={}
    for s in L(v):
        if s['id']!=sid: continue
        for ci,c in enumerate(s['c']):
            n=num_of(strip(c.get('t','')),pat)
            if n and n not in d: d[n]=(s['id'],ci,c)
    return d
# ליקוטי הלכות: הלכה -> התורה שעליה היא בנויה (ההפניה הראשונה בפתיחה)
LHX={}
SA=re.compile(r"שלחן ערוך|ארח חיים|אורח חיים|יורה דעה|חשן משפט|חושן משפט|אבן העזר|סעיף")
for s in L(4):
    sh=strip(s.get('short',''))
    for ci,c in enumerate(s.get('c',[])):
        if 'i' not in c: continue
        t=' '.join(strip(b[1]) for it in c['i'][:3] for b in it['b'] if len(b)>1 and isinstance(b[1],str))
        if 'יתבאר' in t[:40] and ':' in t[:400]: t=t[t.index(':')+1:]
        t=t[:420]
        for m in re.finditer(r"סימן ([א-ת'\"״׳]{1,7})(?=[\s,.)\]:]|$)",t):
            pre=t[max(0,m.start()-45):m.start()]
            if SA.search(pre) or SA.search(t[m.end():m.end()+12]): continue
            if re.search(r"שיחות|הלכות|הלכה|חיי מוהר|ספורי|סיפורי|מדות|מידות",pre[-30:]): continue
            if not re.search(r"על[- ]?פי|המאמר|התורה|רבינו|רבנו|אדמו\"ר|לקוטי|ליקוטי|בליקו|לקו\"",t[max(0,m.start()-110):m.start()]): continue
            x=re.sub(r"[^א-ת]",'',m.group(1))
            if not x or heb(gem(x))!=x: continue
            part=1 if re.search(r"תנינא|ליקו\"ת|לקו\"ת|חלק ב|ח\"ב|בתרא",t[max(0,m.start()-60):m.start()]) else 0
            LHX.setdefault((part,gem(x)),[]).append([s['id'],ci,sh+' · '+strip(c['t'])])
            break
print('lh halachot mapped',sum(len(v) for v in LHX.values()),'torahs',len(LHX),file=sys.stderr)
TFX={}
for part,sid in ((0,'v12g4'),(1,'v12g5')):
    for s in L(12):
        if s['id']!=sid: continue
        for c in s['c']:
            n=num_of(strip(c.get('t','')),r'^תורה ([א-ת]+)')
            if n and c.get('refs'): TFX[(part,n)]=c['refs'][0][:2]
OUT={}; ST={'t':0,'links':0,'verse':0,'un':0,'marks':0}
def build(part,lm_sid,lm_ci,n,IX):
    lm=[s for s in L(0) if s['id']==lm_sid][0]; c=lm['c'][lm_ci]
    T=' '.join(strip(b[1]) for it in c['i'] for b in it['b'] if len(b)>1 and isinstance(b[1],str))
    tabs=[]; marks=[]
    kz=IX['kz'].get(n)
    if kz: tabs.append({'k':'kz','t':'קיצור','r':[kz[0],kz[1]]})
    tf=TFX.get((part,n))
    if tf: tabs.append({'k':'tf','t':'תפילה','r':tf})
    bi=IX['bi'].get(n)
    if bi: tabs.append({'k':'bi','t':'ביאור הליקוטים','r':[bi[0],bi[1]]}); marks+=marks_for(T,bi[2],'bi')
    pp=IX['pp'].get(n)
    if pp: tabs.append({'k':'pp','t':'פרפראות לחכמה','r':[pp[0],pp[1]]}); marks+=marks_for(T,pp[2],'pp')
    lh=LHX.get((part,n))
    if lh: tabs.append({'k':'lh','t':'ליקוטי הלכות','list':lh})
    srcs=[]
    for k,lab,ref in (('bi','ביאור הליקוטים',bi),('pp','פרפראות לחכמה',pp),('kz','קיצור ליקוטי מוהר"ן',kz)):
        if ref: srcs.append((k,lab,ref[0],ref[1],ref[2],3 if k!='kz' else 4))
    for sid_,ci_,lab_ in (lh or []):
        c_=[x for x in L(4) if x['id']==sid_][0]['c'][ci_]
        srcs.append(('lh','ליקוטי הלכות · '+lab_,sid_,ci_,c_,4))
    mk=align(T,srcs)
    lk,rf=resolve_refs(T)
    ST['t']+=1; ST['links']+=len(lk); ST['verse']+=sum(1 for l in lk if 'in' in l and l['in'][2]>=0); ST['marks']+=len(mk); ST['msrc']=ST.get('msrc',0)+sum(len(m['s']) for m in mk)
    if tabs or lk: OUT['%s:%d'%(lm_sid,lm_ci)]={'tabs':tabs,'marks':mk,'links':lk,'refs':rf}
PARTS=[(0,'v0g0',{'kz':index(1,'v1g1',r'^תורה ([א-ת]+)'),'bi':index(19,'v19g1',r"(?:מאמר|סימן) ([א-ת'\"״׳]+)\s*$"),'pp':index(18,'v18g1',r"^סימן ([א-ת'\"״׳]+)")}),
       (1,'v0g1',{'kz':index(1,'v1g2',r'^תורה ([א-ת]+)'),'bi':index(19,'v19g2',r"(?:מאמר|סימן) ([א-ת'\"״׳]+)\s*$"),'pp':index(18,'v18g2',r"^סימן ([א-ת'\"״׳]+)")})]
ONLY=sys.argv[1] if len(sys.argv)>1 else None
for part,sid,IX in PARTS:
    print(sid,{k:len(v) for k,v in IX.items()},file=sys.stderr)
    lm=[s for s in L(0) if s['id']==sid][0]
    for ci,c in enumerate(lm['c']):
        n=num_of(strip(c['t']),r'^תורה ([א-ת]+)')
        if not n: continue
        if ONLY and '%s:%d'%(sid,n)!=ONLY: continue
        build(part,sid,ci,n,IX)
if not ONLY:
    json.dump(OUT,open(W+'iyun.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(ST,len(OUT),file=sys.stderr)
if ONLY:
    for k,E in OUT.items():
        print(json.dumps(E['tabs'],ensure_ascii=False))
        for m in E['marks']: print('MARK',m)
        for l in E['links']: print('LINK',l)
        for l in E['refs']: print('REF',l)
if not ONLY:
    import collections
    cc=collections.Counter(norm(u.strip('()')).split(' ')[0] for u in UN)
    print(cc.most_common(45),file=sys.stderr)
    print(UN[100:130],file=sys.stderr)
