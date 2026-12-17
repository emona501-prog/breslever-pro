# ספרי חסידות מספריא → לשונית "ספרי חסידות". שימוש: python3 gen_chasidut.py <תיקיית המקור> <shell.html>
# נכנסות רק מהדורות שספריא מסמנת כנחלת הכלל / CC0, ושתיים ברישיון CC BY-NC (תניא – קה"ת, בת עין) עם קרדיט ולשימוש לא מסחרי.
import json,re,glob,os,sys,hashlib,html
SRC=sys.argv[1]; SH=sys.argv[2]
W='/home/claude/breslever-pro/www/'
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
    t=re.sub(r'\s+',' ',t).strip()
    return re.sub(r'^(<br>\s*)+|(\s*<br>)+$','',t).strip()
def cut(t,mx=1500):
    # פסקה ארוכה מאוד → כמה קטעים, בסוף משפט (לא בתוך תגית)
    if len(t)<=mx*1.3: return [t]
    out=[];cur=''
    for part in re.split(r'(?<=[.:])\s+(?![^<]*>)|<br>',t):
        if not part: continue
        if cur and len(cur)+len(part)>mx: out.append(cur);cur=part
        else: cur=(cur+' '+part) if cur else part
    if cur: out.append(cur)
    # אין נקודות בטקסט (דפוסים ישנים) → חותכים אחרי פסיק / "וכו'" ולבסוף ברווח, שלא יישאר קטע ענק
    def hard(x):
        if len(x)<=mx*1.6: return [x]
        r=[];c_=''
        for part in re.split(r"(?<=[,;'])\s+(?![^<]*>)",x):
            if c_ and len(c_)+len(part)>mx: r.append(c_);c_=part
            else: c_=(c_+' '+part) if c_ else part
        if c_: r.append(c_)
        o2=[]
        for y in r:
            while len(y)>mx*1.8:
                k=y.rfind(' ',0,mx)
                if k<200 or y.count('<',0,k)!=y.count('>',0,k): break
                o2.append(y[:k]); y=y[k+1:]
            o2.append(y)
        return o2
    out=[z for o_ in out for z in hard(o_)]
    res=[];carry=''
    for o_ in out:
        o_=carry+o_;carry=''
        for tg in ('b','small'):
            if o_.count('<%s>'%tg)>o_.count('</%s>'%tg): o_+='</%s>'%tg;carry+='<%s>'%tg
        res.append(o_)
    return res
def flat(x):
    if isinstance(x,str): return [x] if x.strip() else []
    return [z for y in (x or []) for z in flat(y)]
def depth(x):
    if isinstance(x,str): return 0
    for y in x or []:
        if y: return 1+depth(y)
    return 1
def items(paras,n=''):
    out=[]
    for p in paras:
        for q in cut(com(p)):
            if q: out.append({'n':n if not out else '','b':[['p',q]]})
    return out
def chapter(title,x,num=False):
    # x: רשימת פסקאות, או רשימה של יחידות (כל יחידה – פסקאות). num – למספר את היחידות (אות א, אות ב…)
    its=[]
    if depth(x)<=1: its=items(flat(x))
    else:
        for k,u in enumerate(x):
            its+=items(flat(u),heb(k+1) if num else '')
    return {'t':title,'i':its} if its else None
def plain(t): return re.sub('[\u0591-\u05C7]','',t or '').strip()
CHUM={'בראשית':'ספר בראשית','שמות':'ספר שמות','ויקרא':'ספר ויקרא','במדבר':'ספר במדבר','דברים':'ספר דברים'}
LAST=('וזאת הברכה','ברכה','וזאת הברכה ')
def build(D,cf):
    T=D['text']; S=D.get('schema') or {}
    secs=[]
    def sec(name):
        for s_ in secs:
            if s_['short']==name: return s_
        secs.append({'short':name,'c':[]}); return secs[-1]
    def add(sname,ch):
        if ch: sec(sname)['c'].append(ch)
    unit=cf.get('unit','פרק')
    def leaf(sname,title,x,top=False,named=True):
        d=depth(x)
        if d>=3:
            # יחידה גדולה (מאמר / חלק) → פרק לכל אחת, והאותיות שבתוכה ממוספרות
            for k,u in enumerate(x):
                if d>=4:
                    for kk,uu in enumerate(u): add(sname,chapter('%s %s – %s %s'%(cf.get('unit3','חלק'),gr(heb(k+1)),unit,gr(heb(kk+1))),uu,cf.get('num',False)))
                else: add(sname,chapter((title+' – ' if named and not top else '')+'%s %s'%(unit,gr(heb(k+1))),u,True))
        elif d==2 and (top or not named):
            for k,u in enumerate(x): add(sname,chapter('%s %s'%(cf.get('units',{}).get(title,unit),gr(heb(k+1))),u))
        else: add(sname,chapter(title,x,cf.get('num',False)))
    if not S.get('nodes'):
        # ספר בלי מבנה שמי (כתר שם טוב): חלקים → סימנים, בקבוצות של 20
        for vi,vol in enumerate(T):
            sn='חלק '+('ראשון','שני','שלישי')[vi]; g=cf.get('group',20)
            for k in range(0,len(vol),g):
                its=[]
                for j in range(k,min(len(vol),k+g)): its+=items(flat(vol[j]),heb(j+1))
                if its: sec(sn)['c'].append({'t':'%s %s–%s'%(cf.get('unitP','סימנים'),gr(heb(k+1)),gr(heb(min(len(vol),k+g)))),'i':its})
        return secs
    cur=[cf.get('pre','פתיחה')]
    def walk(nodes,Tn,path,lvl):
        for n,(key,val) in zip(nodes,Tn.items()):
            he=plain(n.get('heTitle') or '')
            if n.get('nodes'):
                name=re.sub(r'^חלק \S+; ','',' · '.join(path+[he]) if he else ' · '.join(path))
                if cf.get('flat') and lvl==0: cur[0]=name
                walk(n['nodes'],val,path+[re.sub(r'^חלק \S+; ','',he)] if he else path,lvl+1)
            else:
                if lvl==0:
                    if cf.get('flat'):
                        # ספר שהפרשיות שלו ברצף אחד: מחלקים לחמישה חומשים; מה שלפני – פתיחה, מה שאחרי – ליקוטים
                        if he in CHUM and not cf.get('_seen',{}).get(he): cf.setdefault('_seen',{})[he]=1; cur[0]=CHUM[he]
                        leaf(cur[0],he,val)
                        if he in LAST: cur[0]=cf.get('post','ליקוטים')
                    else: leaf(re.sub(r'^חלק \S+; ','',he or cf['he']),he or cf['he'],val,top=True)
                else:
                    sname=' · '.join(path) if not cf.get('flat') else (cur[0] if lvl==1 and False else ' · '.join(path))
                    leaf(sname,he,val,named=bool(he))
    walk(S['nodes'],T,[],0)
    return [s_ for s_ in secs if s_['c']]
def W_(ch,one,nx,pv): return {"sections":"חלקים","section":"חלק","chapters":ch,"chapterOne":one,"items":"קטעים","item":"קטע","next":nx,"prev":pv}
WP=W_('פרשיות','פרשה אחת','הפרשה הבאה','הפרשה הקודמת'); WK=W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'); WM=W_('מאמרים','מאמר אחד','המאמר הבא','המאמר הקודם'); WS=W_('סימנים','קבוצת סימנים','הסימנים הבאים','הסימנים הקודמים')
PD=lambda x:'הטקסט: '+x+' – נחלת הכלל, מתוך מאגר ספריא (Sefaria).'
BOOKS=[
 # קובץ, שם, שם מנוקד, מחבר, תת-מדור, מילים, מילת תוכנית, הגדרות, קרדיט
 ("Ba'al Shem Tov",'בעל שם טוב על התורה','בַּעַל שֵׁם טוֹב עַל הַתּוֹרָה','תּוֹרוֹת רַבִּי יִשְׂרָאֵל בַּעַל שֵׁם טוֹב','besht',WP,'פרשיות',{'flat':1,'num':1},PD('ספר בעל שם טוב, לודז׳ תרצ״ח')),
 ('Keter Shem Tov','כתר שם טוב','כֶּתֶר שֵׁם טוֹב','תּוֹרוֹת רַבִּי יִשְׂרָאֵל בַּעַל שֵׁם טוֹב','besht',WS,'סימנים',{'unit':'סימן'},PD('דפוס זאלקווא תקנ״ד')),
 ('Kedushat Levi','קדושת לוי','קְדֻשַּׁת לֵוִי','רַבִּי לֵוִי יִצְחָק מִבַּרְדִּיטְשׁוֹב','talmidim',WP,'פרשיות',{},PD('דפוס מונקאטש תרצ״ט')),
 ('Noam Elimelekh','נועם אלימלך','נֹעַם אֱלִימֶלֶךְ','רַבִּי אֱלִימֶלֶךְ מִלִּיזֶ׳נְסְק','talmidim',WP,'פרשיות',{},PD('דפוס לבוב תקמ״ח, ויקיטקסט')),
 ("Me'or Einayim",'מאור עינים','מְאוֹר עֵינַיִם','רַבִּי מְנַחֵם נַחוּם מִטְּשֶׁרְנוֹבִּיל','talmidim',WP,'פרשיות',{'flat':1},PD('מהדורת "און יור וויי"')),
 ('Degel Machaneh Ephraim','דגל מחנה אפרים','דֶּגֶל מַחֲנֵה אֶפְרַיִם','רַבִּי מֹשֶׁה חַיִּים אֶפְרַיִם מִסְּדִילְקוֹב','talmidim',WP,'פרשיות',{'flat':1},PD('דפוס קוריץ תק״ע')),
 ('Bnei Yissaschar','בני יששכר','בְּנֵי יִשָּׂשכָר','רַבִּי צְבִי אֱלִימֶלֶךְ מִדִּינוֹב','later',WM,'מאמרים',{'unit':'מאמר'},PD('דפוס פיעטרקוב תרמ״ג')),
 ('Sefat Emet','שפת אמת','שְׂפַת אֱמֶת','רַבִּי יְהוּדָה אַרְיֵה לֵיבּ מִגּוּר','later',WP,'פרשיות',{},PD('דפוס פיעטרקוב תרס״ה–תרס״ח')),
 ('Mei HaShiloach','מי השילוח','מֵי הַשִּׁלּוֹחַ','רַבִּי מָרְדְּכַי יוֹסֵף מֵאִיזְ׳בִּיצָה','later',WP,'פרשיות',{},'הטקסט המנוקד: מהדורת ספריא המנוקדת (Sefaria), רישיון CC0.'),
 ('Tanya','תניא','תַּנְיָא – לִקּוּטֵי אֲמָרִים','רַבִּי שְׁנֵיאוֹר זַלְמָן מִלִּיאַדִי','chabad',WK,'פרקים',{'units':{'אגרת הקדש':'אגרת','קונטרס אחרון':'סימן'}},'הטקסט: הוצאת קה״ת (Kehot Publication Society, kehot.com), מתוך מאגר ספריא (Sefaria), רישיון CC BY-NC – לשימוש לא מסחרי בלבד.'),
 ('Bat Ayin','בת עין','בַּת עַיִן','רַבִּי אַבְרָהָם דֹּב מֵאַבְרִיטְשׁ','later',WP,'פרשיות',{'flat':1},'הטקסט: מהדורת ירושלים תשס״א, מתוך מאגר ספריא (Sefaria), רישיון CC BY-NC – לשימוש לא מסחרי בלבד.'),
]
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
ex={((b or {}).get('mkey')):i for i,b in enumerate(c['books']) if b and b.get('mkey')}
for k,(en,he_,nq,author,sub,words,plan,cf,cred) in enumerate(BOOKS):
    D=json.load(open(os.path.join(SRC,en+'.json'),encoding='utf-8')); cf=dict(cf); cf['he']=he_
    secs=build(D,cf)
    for sc in secs:
        if not sc['short']: sc['short']=he_
    mkey='Chasidut '+en; vi=ex.get(mkey)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    secs=[{'id':'v%dg%d'%(vi,gi),'short':x['short'],'g':'V%d'%vi,'c':x['c']} for gi,x in enumerate(secs)]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':'))
    fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    c['books'][vi]={"title":he_,"titleNiqud":nq,"author":author,"tag":"סִפְרֵי חֲסִידוּת","pre2":"","heroSize":38,"bg":"sky","heroArt":"torah","planWord":plan,"cat":"chasidut","sub":sub,"credit":cred,"words":words,"ord":4001+k,"mkey":mkey}
    c['groups'][vi]=he_
    urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    its=[it for x in secs for ch in x['c'] for it in ch['i']]
    print(vi,he_,'| sections',len(secs),'chapters',sum(len(x['c']) for x in secs),'items',len(its),'max',max(len(i['b'][0][1]) for i in its),len(js)//1024,'KB')
    print('    ',' / '.join(x['short']+'(%d)'%len(x['c']) for x in secs)[:330])
if not any(t['id']=='chasidut' for t in c['libTabs']):
    k=[t['id'] for t in c['libTabs']].index('kuntres'); c['libTabs'].insert(k+1,{"id":"chasidut","t":"ספרי חסידות"})
c['libSubs']['chasidut']=[{"id":"besht","t":"הבעל שם טוב"},{"id":"talmidim","t":"תלמידי הבעל שם טוב והמגיד"},{"id":"chabad","t":"חב״ד"},{"id":"later","t":"גדולי החסידות"}]
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('vols',len(c['books']))
