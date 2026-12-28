# ספרי חסידות – סבבי ההוספה (2026-12). מוסיף ספרים לתצורה ולשלד בלי לגעת בספרים הקיימים.
# שימוש: python3 gen_chasidut2.py <תיקיית קובצי ספריא>   (מעדכן devsrc/shell.html, www/data ואת השלד)
# "tst":1 – ספר בבדיקה: נראה רק במכשיר של המנהל (admDev / ghTok). משחררים לכולם במחיקת הסימון.
import json,re,glob,os,sys,hashlib,html
SRC=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); W=ROOT+'/www/'; SH=ROOT+'/devsrc/shell.html'
_g=open(HERE+'/gen_chasidut.py',encoding='utf-8').read(); exec(_g[_g.index('def heb('):_g.index('BOOKS=[')])
W1=W_('סימנים','סימן אחד','הסימן הבא','הסימן הקודם')
B=[
 dict(en="Tzava'at HaRivash",he='צוואת הריב״ש',nq='צַוָּאַת הָרִיבַ״שׁ',au='הַנְהָגוֹת הַבַּעַל שֵׁם טוֹב וְהַמַּגִּיד מִמֶּזְרִיטְשׁ',sub='besht',words=WS,plan='סימנים',cf={'group':10},cred=PD('דפוס ורשה תרע״ג'),ord=4002.5,tst=1),
 dict(en='Maggid Devarav leYaakov',he='מגיד דבריו ליעקב',nq='מַגִּיד דְּבָרָיו לְיַעֲקֹב – לִקּוּטֵי אֲמָרִים',au='רַבִּי דֹּב בֶּער, הַמַּגִּיד מִמֶּזְרִיטְשׁ',sub='talmidim',words=W1,plan='סימנים',cf={'unit':'סימן'},cred=PD('דפוס קוריץ תקמ״א'),ord=4002.6,tst=1),
 dict(en='Ohev Yisrael',he='אוהב ישראל',nq='אוֹהֵב יִשְׂרָאֵל',au='רַבִּי אַבְרָהָם יְהוֹשֻׁעַ הֶשִׁיל מֵאַפְּטָא',sub='later',words=WP,plan='פרשיות',cf={'flat':1},split=[('ספר דברים','לשבת','שבתות ומועדים'),('לקוטי נ"ך','השמטה לשבת הגדול','השמטות ותוספות')],drop=('שער','הסכמות','הקדמה','שיר לכבוד המחבר'),cred=PD('דפוס זיטומיר תרכ״ג'),ord=4011.5,tst=1),
]
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s); urls=json.loads(mu.group(1))
sk0=re.search(r'BOOK_SKEL="([^"]+)"',s).group(1); SK=json.load(open(W+sk0,encoding='utf-8'))
ex={b['mkey']:i for i,b in enumerate(c['books']) if b and b.get('mkey')}
for b in B:
    D=json.load(open(os.path.join(SRC,b['en']+'.json'),encoding='utf-8')); cf=dict(b['cf']); cf['he']=b['he']
    if not (D.get('schema') or {}).get('nodes'): D['text']=[D['text']]
    else:
        # גוף הספר בלבד: בלי שער, הסכמות ותוספות של המדפיסים
        z=[(n,kv) for n,kv in zip(D['schema']['nodes'],D['text'].items()) if plain(n.get('heTitle')) not in b.get('drop',())]
        D['schema']['nodes']=[a for a,_ in z]; D['text']=dict(kv for _,kv in z)
    secs=build(D,cf)
    for sn,t0,nn in b.get('split',()):
        # חלק שנגמר באמצע (מועדים אחרי ספר דברים וכד') – חלק משלו
        q=next(i for i,x in enumerate(secs) if plain(x['short'])==sn); k_=next(i for i,h in enumerate(secs[q]['c']) if h['t']==t0)
        secs.insert(q+1,{'short':nn,'c':secs[q]['c'][k_:]}); secs[q]['c']=secs[q]['c'][:k_]
    if len(secs)==1: secs[0]['short']=b['he']
    mkey='Chasidut '+b['en']; vi=ex.get(mkey)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    secs=[{'id':'v%dg%d'%(vi,gi),'short':x['short'],'g':'V%d'%vi,'c':x['c']} for gi,x in enumerate(secs)]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    k={"title":b['he'],"titleNiqud":b['nq'],"author":b['au'],"tag":"סִפְרֵי חֲסִידוּת","pre2":"","heroSize":38,"bg":"sky","heroArt":"torah","planWord":b['plan'],"cat":"chasidut","sub":b['sub'],"credit":b['cred'],"words":b['words'],"ord":b['ord'],"mkey":mkey}
    if b.get('tst'): k['tst']=1
    c['books'][vi]=k; c['groups'][vi]=b['he']
    urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    SK['v'][str(vi)]={'u':fn,'d':[],'s':[{'id':x['id'],'short':x['short'],'g':x['g'],'c':[{'t':h['t'],'i':[{'n':i['n']} for i in h['i']]} for h in x['c']]} for x in secs]}
    if vi not in SK['order']: SK['order'].append(vi)
    # שלמות: כל האותיות שבמקור (אחרי ההשמטות) נמצאות בספר
    L=lambda t:len(re.sub('[^א-ת]','',html.unescape(re.sub(r'<[^>]+>','',t)))); a=sum(L(z) for z in flat([list_ for list_ in (D['text'].values() if isinstance(D['text'],dict) else D['text'])]) ) if not any(isinstance(v,dict) for v in (D['text'].values() if isinstance(D['text'],dict) else [])) else sum(L(z) for v in D['text'].values() for q in (v.values() if isinstance(v,dict) else [v]) for z in flat(q))
    o=sum(L(i['b'][0][1]) for x in secs for h in x['c'] for i in h['i'])
    print(vi,b['he'],'אותיות במקור',a,'בספר',o,'✓' if a==o else '✗ הפרש %d'%(a-o),'| חלקים',len(secs),'פרקים',sum(len(x['c']) for x in secs),len(js)//1024,'KB')
    assert a==o
    print('   ',' / '.join(x['short']+'(%d)'%len(x['c']) for x in secs))
# 🗂️ מדורי לשונית החסידות – מדור בלי ספרים גלויים לא מוצג, ומופיע לבד כשנכנס אליו ספר
c['libSubs']['chasidut']=[{'id':i,'t':t} for i,t in (('besht','הבעל שם טוב'),('talmidim','תלמידי הבעל שם טוב והמגיד'),('later','גדולי החסידות'),('chabad','חב״ד'),('izbica','איז׳ביצה ורבי צדוק הכהן'),('gur','קוצק, גור וסוכטשוב'),('piaseczno','פיאסצנה'))]
# שיוך וסדר (לפי הדורות) של כל ספרי החסידות
ORD=[('besht',['בעל שם טוב על התורה','כתר שם טוב','צוואת הריב״ש']),('talmidim',['מגיד דבריו ליעקב','נועם אלימלך','מאור עינים','דגל מחנה אפרים','קדושת לוי']),('later',['אוהב ישראל','בת עין','בני יששכר']),('chabad',['תניא']),('izbica',['מי השילוח']),('gur',['שפת אמת'])]
bt={b['title']:b for b in c['books'] if b and b.get('cat')=='chasidut'}
for si,(sid,l) in enumerate(ORD):
    for k_,t in enumerate(l): b=bt.pop(t); b['sub']=sid; b['ord']=round(4001+si+(k_+1)/100,2)
assert not bt,'ספר בלי מדור: '+str(list(bt))
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
js=json.dumps(SK,ensure_ascii=False,separators=(',',':')); sk='data/skel.%s.json'%hashlib.md5(js.encode()).hexdigest()[:10]
os.remove(W+sk0); open(W+sk,'w',encoding='utf-8').write(js)
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s); s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
s=s.replace('BOOK_SKEL="'+sk0+'"','BOOK_SKEL="'+sk+'"'); open(SH,'w',encoding='utf-8').write(s); print('ספרים',len(c['books']),sk)
