# מדרשים מספריא → לשונית "מדרשים": מדרש רבה (תורה + חמש מגילות) ומדרש תנחומא
# שימוש: python3 gen_midrash.py <תיקיית mid>
# אחרי הריצה: python3 regroup_yalkut.py <mid> <schemas> – חלוקת ילקוט שמעוני לפי פרשות (תורה) ולפי ספרים (נ"ך)
import json,re,glob,os,sys,hashlib,html
SRC=sys.argv[1]
W='/home/claude/breslever-pro/www/'; SH='/home/claude/src/shell.html'
def heb(n):
    s=''
    for v,c in ((400,'ת'),(300,'ש'),(200,'ר'),(100,'ק')):
        while n>=v: s+=c; n-=v
    if n==15: return s+'טו'
    if n==16: return s+'טז'
    for v,c in ((90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')):
        while n>=v: s+=c; n-=v
    return s
def gr(s): return s+'׳' if len(s)==1 else s[:-1]+'״'+s[-1]
OKT=re.compile(r'</?(b|small)>|<br\s*/?>',re.I)
def com(t):
    t=t.replace('‎','')
    t=re.sub(r'<sup[^>]*>.*?</sup>','',t,flags=re.S); t=re.sub(r'<i [^>]*>.*?</i>','',t,flags=re.S)
    t=re.sub(r'</?strong>',lambda m:m.group(0).replace('strong','b'),t); keep=[]
    def k(m): keep.append(m.group(0).lower().replace('<br/>','<br>').replace('<br />','<br>')); return '\x00%d\x00'%(len(keep)-1)
    t=OKT.sub(k,t); t=re.sub(r'<[^>]+>','',t)
    t=html.escape(html.unescape(t),quote=False)
    t=re.sub('\x00(\\d+)\x00',lambda m:keep[int(m.group(1))],t)
    return re.sub(r'\s+',' ',t).strip()
def flat(x):
    if isinstance(x,str): return [x] if x.strip() else []
    return [z for y in x for z in flat(y)]
CRED='הטקסט המנוקד: מתוך תוכנת "תורת אמת" (toratemetfreeware.com) דרך מאגר ספריא (Sefaria), רישיון CC BY-NC-SA 2.5 – לשימוש לא מסחרי בלבד.'
WR={"sections":"חלקים","section":"חלק","chapters":"פרשיות","chapterOne":"פרשה אחת","items":"קטעים","item":"קטע","next":"הפרשה הבאה","prev":"הפרשה הקודמת"}
WT={"sections":"פרשיות","section":"פרשה","chapters":"סימנים","chapterOne":"סימן אחד","items":"קטעים","item":"קטע","next":"הסימן הבא","prev":"הסימן הקודם"}
RAB=[('Bereshit Rabbah','בראשית רבה','בְּרֵאשִׁית רַבָּה'),('Shemot Rabbah','שמות רבה','שְׁמוֹת רַבָּה'),('Vayikra Rabbah','ויקרא רבה','וַיִּקְרָא רַבָּה'),('Bamidbar Rabbah','במדבר רבה','בְּמִדְבַּר רַבָּה'),('Devarim Rabbah','דברים רבה','דְּבָרִים רַבָּה'),
 ('Shir HaShirim Rabbah','שיר השירים רבה','שִׁיר הַשִּׁירִים רַבָּה'),('Ruth Rabbah','רות רבה','רוּת רַבָּה'),('Eikhah Rabbah','איכה רבה','אֵיכָה רַבָּה'),('Kohelet Rabbah','קהלת רבה','קֹהֶלֶת רַבָּה'),('Esther Rabbah','אסתר רבה','אֶסְתֵּר רַבָּה')]
def chap(title,units):
    # units: רשימת יחידות (סימן / פסוק), כל אחת מחרוזת או רשימת פסקאות
    its=[]
    for k,u in enumerate(units):
        ps=flat(u)
        if not ps: continue
        for j,p in enumerate(ps):
            c=com(p)
            if c: its.append({'n':heb(k+1) if j==0 else '','b':[['p',c]]})
    return {'t':title,'i':its} if its else None
def rabbah(en):
    D=json.load(open(os.path.join(SRC,en+'.json'),encoding='utf-8')); T=D['text']; secs=[]
    def main(L,name):
        chs=[c for c in (chap('פָּרָשָׁה '+gr(heb(i+1)),x) for i,x in enumerate(L)) if c]
        return {'short':name,'c':chs}
    if isinstance(T,dict):
        p=chap('פְּתִיחְתָּא',T['Petichta'])
        m=main(T[''],'המדרש')
        if p: m['c'].insert(0,p)
        return [m]
    return [main(T,'המדרש')]
def tanchuma():
    D=json.load(open(os.path.join(SRC,'Midrash Tanchuma.json'),encoding='utf-8')); T=D['text']
    he=dict(zip(T.keys(),[n['heTitle'] for n in D['schema']['nodes']]))
    secs=[]
    for k,v in T.items():
        chs=[]
        for i,sim in enumerate(v):
            ps=[com(p) for p in flat(sim)]; ps=[p for p in ps if p]
            if ps: chs.append({'t':'סִימָן '+gr(heb(i+1)),'i':[{'n':'','b':[['p',p]]} for p in ps]})
        if chs: secs.append({'short':'פרשת '+he.get(k,k),'c':chs})
    return secs
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
ex={((b or {}).get('mkey')):i for i,b in enumerate(c['books']) if b and b.get('mkey')}
def install(mkey,title,nq,tag,sub,words,plan,secs,ordn):
    global urls
    vi=ex.get(mkey)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    for gi,sc in enumerate(secs): sc['id']='v%dg%d'%(vi,gi); sc['g']='V%d'%vi
    secs=[{'id':x['id'],'short':x['short'],'g':x['g'],'c':x['c']} for x in secs]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':'))
    fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    c['books'][vi]={"title":title,"titleNiqud":nq,"author":"מִדְרְשֵׁי חֲזַ\"ל","tag":tag,"pre2":"","heroSize":38,"bg":"sky","heroArt":"torah","planWord":plan,"cat":"midrash","sub":sub,"credit":CRED,"words":words,"ord":ordn,"mkey":mkey}
    c['groups'][vi]=title
    urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    print(vi,title,'sections',len(secs),'chapters',sum(len(x['c']) for x in secs),'items',sum(len(ch['i']) for x in secs for ch in x['c']),len(js)//1024,'KB')
for k,(en,he_,nq) in enumerate(RAB):
    secs=rabbah(en); secs[0]['short']=he_
    install('Midrash '+en,he_,nq,'מִדְרָשׁ רַבָּה','rabba',WR,'פרשיות',secs,3001+k)
install('Midrash Tanchuma','מדרש תנחומא','מִדְרַשׁ תַּנְחוּמָא','מִדְרַשׁ תַּנְחוּמָא עַל הַתּוֹרָה','tanchuma',WT,'סימנים',tanchuma(),3101)
# ===== שלב ג: שאר המדרשים – מבנה כללי לפי הסכמה של ספריא =====
def W_(ch,one,nx,pv): return {"sections":"חלקים","section":"חלק","chapters":ch,"chapterOne":one,"items":"קטעים","item":"קטע","next":nx,"prev":pv}
def plain(t): return re.sub('[\u0591-\u05C7]','',t or '')
def cut(t,mx=1500):
    # פסקה ארוכה מאוד → כמה קטעים, בסוף משפט (לא בתוך תגית)
    if len(t)<=mx*1.3: return [t]
    out=[];cur=''
    for part in re.split(r'(?<=[.:])\s+(?![^<]*>)',t):
        if cur and len(cur)+len(part)>mx: out.append(cur);cur=part
        else: cur=(cur+' '+part) if cur else part
    if cur: out.append(cur)
    # איזון <b>/<small> שנחתכו
    res=[];carry=''
    for o_ in out:
        o_=carry+o_;carry=''
        for tg in ('b','small'):
            if o_.count('<%s>'%tg)>o_.count('</%s>'%tg): o_+='</%s>'%tg;carry+='<%s>'%tg
        res.append(o_)
    return res
def generic(en,unit,split=0):
    D=json.load(open(os.path.join(SRC,en+'.json'),encoding='utf-8')); T=D['text']; sch=D.get('schema') or {}
    def mk(title,x):
        ps=[q for p in flat(x) for q in cut(com(p))]; ps=[p for p in ps if p]
        return {'t':title,'i':[{'n':'','b':[['p',p]]} for p in ps]} if ps else None
    def lst(L):  # רשימה של יחידות
        if L and all(isinstance(y,str) for y in L): return [c_ for c_ in [mk(unit,L)] if c_]
        return [c_ for c_ in (mk(unit+' '+gr(heb(i+1)),x) for i,x in enumerate(L)) if c_]
    if isinstance(T,list):
        chs=lst(T)
        if split and len(chs)>split:
            out=[]
            for k in range(0,len(T),split):
                part=[c_ for c_ in (mk(unit+' '+gr(heb(i+1)),T[i]) for i in range(k,min(len(T),k+split))) if c_]
                if part: out.append({'short':plain(unit)+'ים '+gr(heb(k+1))+'–'+gr(heb(min(len(T),k+split))),'c':part})
            return out
        return [{'short':'','c':chs}]
    nodes={ (n.get('key') or n.get('title') or ''):n for n in sch.get('nodes',[])}
    hmap=dict(zip(T.keys(),[n.get('heTitle') or '' for n in sch.get('nodes',[])]))
    nmap=dict(zip(T.keys(),sch.get('nodes',[])))
    secs=[]
    for k,v in T.items():
        name=plain(hmap.get(k) or '') or 'המדרש'
        if isinstance(v,dict):
            sub=dict(zip(v.keys(),[n.get('heTitle') or '' for n in (nmap.get(k) or {}).get('nodes',[])]))
            chs=[c_ for c_ in (mk(sub.get(kk) or kk,vv) for kk,vv in v.items()) if c_]
        else: chs=lst(v)
        if chs: secs.append({'short':name,'c':chs})
    return secs
C_TE='הטקסט: מתוך תוכנת "תורת אמת" (toratemetfreeware.com) דרך מאגר ספריא (Sefaria), רישיון CC BY-NC – לשימוש לא מסחרי בלבד.'
C_SF=lambda x: 'הטקסט: '+x+', מתוך מאגר ספריא (Sefaria).'
MORE=[
 ('Yalkut Shimoni on Torah','ילקוט שמעוני על התורה','יַלְקוּט שִׁמְעוֹנִי עַל הַתּוֹרָה','yalkut','רֶמֶז',W_('רמזים','רמז אחד','הרמז הבא','הרמז הקודם'),'רמזים',100,C_TE),
 ('Yalkut Shimoni on Nach','ילקוט שמעוני על נביאים וכתובים','יַלְקוּט שִׁמְעוֹנִי עַל נְבִיאִים וּכְתוּבִים','yalkut','רֶמֶז',W_('רמזים','רמז אחד','הרמז הבא','הרמז הקודם'),'רמזים',100,C_SF('אתר "צל הרים" (tsel.org)')),
 ('Midrash Tehillim','מדרש תהלים (שוחר טוב)','מִדְרַשׁ תְּהִלִּים','agada','מִזְמוֹר',W_('מזמורים','מזמור אחד','המזמור הבא','המזמור הקודם'),'מזמורים',0,C_SF('נחלת הכלל')),
 ('Midrash Mishlei','מדרש משלי','מִדְרַשׁ מִשְׁלֵי','agada','פֶּרֶק',W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'),'פרקים',0,C_SF('מהדורת שלמה באבער, נחלת הכלל')),
 ('Midrash Shmuel','מדרש שמואל','מִדְרַשׁ שְׁמוּאֵל','agada','פָּרָשָׁה',W_('פרשיות','פרשה אחת','הפרשה הבאה','הפרשה הקודמת'),'פרשיות',0,C_SF('דפוס קראקא תרנ"ג, נחלת הכלל')),
 ('Pirkei DeRabbi Eliezer','פרקי דרבי אליעזר','פִּרְקֵי דְּרַבִּי אֱלִיעֶזֶר','agada','פֶּרֶק',W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'),'פרקים',0,C_SF('המהדורה המנוקדת של ספריא, נחלת הכלל')),
 ('Pesikta DeRav Kahana','פסיקתא דרב כהנא','פְּסִיקְתָּא דְּרַב כָּהֲנָא','agada','פִּסְקָא',W_('פסקאות','פסקא אחת','הפסקא הבאה','הפסקא הקודמת'),'פסקאות',0,C_SF('מהדורת דב מנדלבוים (ניו יורק תשמ"ז), רישיון CC BY')),
 ('Pesikta Rabbati','פסיקתא רבתי','פְּסִיקְתָּא רַבָּתִי','agada','פִּסְקָא',W_('פסקאות','פסקא אחת','הפסקא הבאה','הפסקא הקודמת'),'פסקאות',0,C_SF('נחלת הכלל')),
 ('Tanna Debei Eliyahu Rabbah','תנא דבי אליהו רבה','תָּנָא דְּבֵי אֵלִיָּהוּ רַבָּה','agada','פֶּרֶק',W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'),'פרקים',0,C_SF('נחלת הכלל')),
 ('Tanna debei Eliyahu Zuta','תנא דבי אליהו זוטא','תָּנָא דְּבֵי אֵלִיָּהוּ זוּטָא','agada','פֶּרֶק',W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'),'פרקים',0,C_SF('אתר דעת, נחלת הכלל')),
 ('Mekhilta DeRabbi Yishmael','מכילתא דרבי ישמעאל','מְכִילְתָּא דְּרַבִּי יִשְׁמָעֵאל','halacha','פָּרָשָׁה',W_('פרשיות','פרשה אחת','הפרשה הבאה','הפרשה הקודמת'),'פרשיות',0,C_SF('מהדורת בארי, הוצאת קורן (ירושלים תשע"ט), רישיון CC BY-NC – לשימוש לא מסחרי בלבד')),
 ('Sifra','ספרא (תורת כהנים)','סִפְרָא','halacha','פֶּרֶק',W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'),'פרקים',0,C_SF('דפוס ונציה ש"ה, ויקיטקסט')),
 ('Sifrei Bamidbar','ספרי במדבר','סִפְרֵי בְּמִדְבַּר','halacha','פִּסְקָא',W_('פסקאות','פסקא אחת','הפסקא הבאה','הפסקא הקודמת'),'פסקאות',0,C_SF('ויקיטקסט, רישיון CC BY-SA')),
 ('Sifrei Devarim','ספרי דברים','סִפְרֵי דְּבָרִים','halacha','פִּסְקָא',W_('פסקאות','פסקא אחת','הפסקא הבאה','הפסקא הקודמת'),'פסקאות',0,C_SF('ויקיטקסט ומהדורת פינקלשטיין (JTS), רישיון CC BY')),
]
_CR=CRED
for k,(en,he_,nq,sub,unit,words,plan,split,cred) in enumerate(MORE):
    secs=generic(en,unit,split)
    for sc in secs:
        if not sc['short'] or sc['short']=='המדרש': sc['short']=he_
    CRED=cred
    install('Midrash '+en,he_,nq,{'yalkut':'יַלְקוּט שִׁמְעוֹנִי','agada':'מִדְרְשֵׁי אַגָּדָה','halacha':'מִדְרְשֵׁי הֲלָכָה'}[sub],sub,words,plan,secs,3201+k)
CRED=_CR
if not any(t['id']=='midrash' for t in c['libTabs']):
    k=[t['id'] for t in c['libTabs']].index('gemara'); c['libTabs'].insert(k+1,{"id":"midrash","t":"מדרשים"})
c['libSubs']['midrash']=[{"id":"rabba","t":"מדרש רבה"},{"id":"tanchuma","t":"מדרש תנחומא"},{"id":"yalkut","t":"ילקוט שמעוני"},{"id":"agada","t":"מדרשי אגדה"},{"id":"halacha","t":"מדרשי הלכה"}]
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('vols',len(c['books']))
