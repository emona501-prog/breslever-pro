# מדרשים מספריא → לשונית "מדרשים": מדרש רבה (תורה + חמש מגילות) ומדרש תנחומא
# שימוש: python3 gen_midrash.py <תיקיית mid>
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
if not any(t['id']=='midrash' for t in c['libTabs']):
    k=[t['id'] for t in c['libTabs']].index('gemara'); c['libTabs'].insert(k+1,{"id":"midrash","t":"מדרשים"})
c['libSubs']['midrash']=[{"id":"rabba","t":"מדרש רבה"},{"id":"tanchuma","t":"מדרש תנחומא"}]
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('vols',len(c['books']))
