# ליקוטי מוהר"ן בעיון: מפתח קישורים לכל תורה (כרגע: תורה א). פלט: www/data/iyun.json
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
def resolve_refs(T):
    out=[]; seen=set(); refs=[]; last=None
    for m in re.finditer(r"\(([^()]{3,40})\)",T):
        raw=m.group(0); inner=norm(m.group(1)); 
        if raw in seen: continue
        ctx=T[max(0,m.start()-160):m.end()+160]
        toks=inner.split(' ')
        # תנ"ך: שם ספר + פרק
        hit=None
        for k in (2,1):
            if len(toks)>k:
                bk=' '.join(toks[:k]); bk=ALT.get(bk,bk); bk={"מו''ק":'מועד קטן'}.get(bk,bk)
                if bk=='שם' and last: bk=last
                chs=toks[k].replace("'",'').replace('"','')
                if re.fullmatch('[א-ת]{1,3}',chs) and heb(gem(chs))==chs:
                    ch=gem(chs)
                    if bk in TN and ch in TN[bk]:
                        b=best_verse(bk,ch,ctx); hit={'w':norm(raw),'in':[b[1],b[2],b[3] if b[0]>=5 else -1],'t':bk+' '+heb(ch)}
                    elif bk in SEF: hit={'w':norm(raw),'u':'https://www.sefaria.org.il/%s.%d?lang=he'%(SEF[bk],ch),'t':bk+' '+heb(ch)}
                    elif bk in MAS or bk.replace("''",'"') in MAS:
                        amud='b' if raw.rstrip(')').rstrip().endswith(':') else 'a'
                        hit={'w':norm(raw),'u':'https://www.sefaria.org.il/%s.%d%s?lang=he'%(MAS[bk],ch,amud),'t':bk+' '+heb(ch)+(' ע"ב' if amud=='b' else ' ע"א')}
                    if hit: last=bk; break
        if not hit:
            mz=re.match(r"^(?:עין )?(?:זהר|זוהר) (.+?) ([א-ת'\"]{1,6})$",inner)
            if mz:
                p=mz.group(1); d=gem(mz.group(2))
                if p in ZO and d in ZO[p]: hit={'w':norm(raw),'in':[ZO[p][d][0],ZO[p][d][1],-1],'t':'זוהר '+p+' דף '+heb(d)}
        if hit:
            seen.add(raw); out.append(hit)
            r={'t':hit['t']}
            if 'in' in hit and hit['in'][2]>=0 and (hit['in'][0],hit['in'][1]) in RAW:
                nn,vv=RAW[(hit['in'][0],hit['in'][1])][hit['in'][2]]
                r['t']=hit['t']+', '+nn; r['v']=re.sub(r'\s*\((פ|ס)\)\s*$','',vv)
            refs.append(r)
        else:
            print('  unresolved',raw,file=sys.stderr)
            inner0=strip(m.group(1))
            if re.search(r"זהר|זוהר|תקון|תיקון|רש''י|ב''ר|מ''ר|מדרש",inner0): refs.append({'t':re.sub(r'^(עין|עיין) ','',inner0)})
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
def find_ch(v,pred):
    for s in L(v):
        for ci,c in enumerate(s['c']):
            if pred(s,strip(c['t'])): return s['id'],ci,c
    return None
OUT={}
def build(lm_sid,lm_ci,num_heb,title_kw,lh):
    lm=[s for s in L(0) if s['id']==lm_sid][0]; c=lm['c'][lm_ci]
    T=' '.join(strip(b[1]) for it in c['i'] for b in it['b'] if len(b)>1 and isinstance(b[1],str))
    tabs=[]; marks=[]
    kz=find_ch(1,lambda s,t:s['id']=='v1g1' and re.match(r'^תורה %s\b'%num_heb,t))
    if kz: tabs.append({'k':'kz','t':'קיצור','r':[kz[0],kz[1]]})
    tf=find_ch(12,lambda s,t:s['id']=='v12g0' and t=='תפלה '+num_heb)
    if tf: tabs.append({'k':'tf','t':'תפילה','r':[tf[0],tf[1]]})
    bi=find_ch(19,lambda s,t:s['id']=='v19g1' and title_kw in t)
    if bi: tabs.append({'k':'bi','t':'ביאור הליקוטים','r':[bi[0],bi[1]]}); marks+=marks_for(T,bi[2],'bi')
    pp=find_ch(18,lambda s,t:s['id']=='v18g1' and re.match(r'^סימן %s\b'%num_heb,t))
    if pp: tabs.append({'k':'pp','t':'פרפראות לחכמה','r':[pp[0],pp[1]]}); marks+=marks_for(T,pp[2],'pp')
    if lh: tabs.append({'k':'lh','t':'ליקוטי הלכות','list':lh})
    # סימון אחד לכל מקום: ביאור הליקוטים קודם
    seen=set(); mk=[]
    for m in marks:
        if m['w'] in seen: continue
        seen.add(m['w']); mk.append(m)
    lk,rf=resolve_refs(T)
    OUT['%s:%d'%(lm_sid,lm_ci)]={'tabs':tabs,'marks':mk,'links':lk,'refs':rf}
build('v0g0',2,'א','אשרי תמימי דרך',[['v4g135',3,'הלכות פקדון · הלכה ד'],['v4g142',2,'הלכות גנבה · הלכה ג']])
json.dump(OUT,open(W+'iyun.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
E=OUT['v0g0:2']
print(json.dumps(E['tabs'],ensure_ascii=False))
for m in E['marks']: print('MARK',m)
for l in E['refs']: print('REF',l)
