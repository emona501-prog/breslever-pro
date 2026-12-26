# מדרשים נוספים מספריא → לשונית "מדרשים" (השלמה ל-gen_midrash.py): 13 ספרים, כולם נחלת הכלל
# שימוש: python3 gen_midrash2.py <תיקיית קבצי JSON>
import json,re,glob,os,sys,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=sys.argv[1]
W='/home/claude/breslever-pro/www/'; SH='/home/claude/breslever-pro/devsrc/shell.html'
g=open(os.path.join(HERE,'gen_midrash.py'),encoding='utf-8').read()
def pick(a,b): i=g.index(a); exec(compile(g[i:g.index(b,i)],'gm','exec'),globals())
import html
pick('def heb(n)','def flat(x)'); pick('def W_(','def generic(')
_com=com
def com(t):
    t=t.replace('\ufeff','').replace('\u200b','').replace('\u200f','')
    t=re.sub(r'<i class="footnote">.*?</i>','',t,flags=re.S); t=_com(t)
    t=re.sub(r'(<br>\s*)+$','',re.sub(r'^(\s*<br>)+','',t)).strip()
    return re.sub(r'\s+([.,:;])',r'\1',t) if '<b> ' not in t else re.sub(r'<b>\s+','<b>',t)
def flat(x):
    if isinstance(x,str): return [x] if x.strip() else []
    if isinstance(x,dict): x=list(x.values())
    return [z for y in x for z in flat(y)] if isinstance(x,list) else []
def load(en): return json.load(open(os.path.join(SRC,en+'.json'),encoding='utf-8'))
PRK,PRS='פֶּרֶק','פָּרָשָׁה'
def paras(x): return [q for p in flat(x) for q in cut(com(p)) if q]
def ch(title,units,num=True):   # יחידות (פסוק / סימן) עם מספר בראש היחידה
    its=[]
    for k,u in enumerate(units):
        for j,p in enumerate(paras(u)): its.append({'n':heb(k+1) if num and j==0 else '','b':[['p',p]]})
    return {'t':title,'i':its} if its else None
def chs(L,unit,num=True): return [c for c in (ch(unit+' '+gr(heb(i+1)),x if isinstance(x,list) else [x],num) for i,x in enumerate(L)) if c]
def sec(name,c): return {'short':name,'c':c}
def hem(D): return {k:(n.get('heTitle') or '') for k,n in zip(D['text'],D['schema']['nodes'])}
def bynode(en,unit,num=True,skip=()):
    D=load(en); H=hem(D); return [sec(H[k],chs(v,unit,num)) for k,v in D['text'].items() if k not in skip]
def buber():
    D=load('Midrash Tanchuma Buber'); H=hem(D); o=[]
    for k,v in D['text'].items():
        c=chs(v,'סִימָן',False)
        if c: o.append(sec(H[k] if H[k].startswith('הוספה') else 'פרשת '+H[k],c))
    return o
def lt5():
    o=[]
    for en,he in (('Song of Songs','שיר השירים'),('Ruth','רות'),('Lamentations','איכה'),('Ecclesiastes','קהלת'),('Esther','אסתר')):
        T=load('Midrash Lekach Tov on '+en)['text']; c=chs(T[''],PRK); p=ch('הַקְדָּמַת הַמְחַבֵּר',[T['Introduction']],False)
        o.append(sec('לקח טוב על '+he,([p] if p else [])+c))
    return o
def rashby():
    T=load('Mekhilta DeRabbi Shimon Ben Yochai')['text']
    return [sec('המכילתא',chs(T[''],PRK)),sec('הוספה',chs(T['Additions'],PRK))]
def estr():
    T=load('Sifrei Aggadah on Esther')['text']; P=T['Midrash Panim Acherim']
    a=chs(T['Midrash Abba Guryon'],PRS,False); b=chs(P['Version I'],PRS,False); c=chs(P['Version II'],PRS,False)
    return [sec('מדרש אבא גוריון',a),sec('מדרש פנים אחרים – נוסח א׳',b),sec('מדרש פנים אחרים – נוסח ב׳',c)]
def ein():
    D=load('Ein Yaakov'); H=hem(D); o=[]
    for k,v in D['text'].items():
        c=chs(v,PRK)
        if c: o.append(sec('מסכת '+{'קינים':'קנים','ידיים':'ידים','נידה':'נדה','תענית':'תענית','הוריות':'הוריות'}.get(H[k],H[k]),c))
    return o
def one(en,he,unit,num=True):
    T=load(en)['text']; T=T[''] if isinstance(T,dict) else T; return [sec(he,chs(T,unit,num))]
PR=W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'); PS=W_('פרשיות','פרשה אחת','הפרשה הבאה','הפרשה הקודמת'); SM=W_('סימנים','סימן אחד','הסימן הבא','הסימן הקודם'); 
MS=dict(PR,sections='מסכתות',section='מסכת'); HU=dict(PR,sections='חומשים',section='חומש'); MG=dict(PR,sections='מגילות',section='מגילה'); SP=dict(SM,sections='פרשיות',section='פרשה')
MC='מִדְרְשֵׁי חֲזַ"ל'
CR=lambda x:'הטקסט: '+x+', נחלת הכלל, מתוך מאגר ספריא (Sefaria).'
B=[ # mkey, שם, מנוקד, מחבר, תת-לשונית, מילים, יחידה, תוכן, סדר, מקור
 ('Ein Yaakov','עין יעקב','עֵין יַעֲקֹב','רַבִּי יַעֲקֹב אִבְּן חֲבִיב','ein',MS,'פרקים',ein,3150,'אתר דעת'),
 ('Tanchuma Buber','תנחומא הקדום (בובר)','מִדְרַשׁ תַּנְחוּמָא הַקָּדוּם',MC,'tanchuma',SP,'סימנים',buber,3102,'מהדורת שלמה בובר, וילנא תרמ"ה'),
 ('Seder Olam Rabbah','סדר עולם רבה','סֵדֶר עוֹלָם רַבָּה','רַבִּי יוֹסֵי בֶּן חֲלַפְתָּא','agada',PR,'פרקים',lambda:one('Seder Olam Rabbah','סדר עולם רבה',PRK,False),3221,'דפוס ורשה תרס"ד'),
 ('Seder Olam Zutta','סדר עולם זוטא','סֵדֶר עוֹלָם זוּטָא',MC,'agada',PR,'פרקים',lambda:one('Seder Olam Zutta','סדר עולם זוטא',PRK,False),3222,'לונדון תר"ע'),
 ('Aggadat Bereshit','אגדת בראשית','אַגָּדַת בְּרֵאשִׁית',MC,'agada',PR,'פרקים',lambda:one('Aggadat Bereshit','אגדת בראשית',PRK,False),3223,'מהדורת שלמה בובר, קראקא תרס"ג'),
 ('Midrash Aggadah','מדרש אגדה','מִדְרַשׁ אַגָּדָה',MC,'agada',HU,'פרקים',lambda:bynode('Midrash Aggadah',PRK),3224,'מהדורת שלמה בובר, וינה תרנ"ד'),
 ('Lekach Tov','לקח טוב על התורה (פסיקתא זוטרתא)','לֶקַח טוֹב עַל הַתּוֹרָה','רַבִּי טוֹבִיָּה בְּרַבִּי אֱלִיעֶזֶר','agada',HU,'פרקים',lambda:bynode('Midrash Lekach Tov',PRK),3225,'דפוס וילנא תרמ"ד'),
 ('Lekach Tov Megillot','לקח טוב על חמש מגילות','לֶקַח טוֹב עַל חָמֵשׁ מְגִלּוֹת','רַבִּי טוֹבִיָּה בְּרַבִּי אֱלִיעֶזֶר','agada',MG,'פרקים',lt5,3226,'מהדורות ישנות (מגנצא תרמ"ז, וילנא תרמ"ו, ברלין תרס"ד, לונדון תרס"ח)'),
 ('Sekhel Tov','שכל טוב','מִדְרַשׁ שֵׂכֶל טוֹב','רַבִּי מְנַחֵם בְּרַבִּי שְׁלֹמֹה','agada',HU,'פרקים',lambda:bynode('Midrash Sekhel Tov',PRK),3227,'מהדורת שלמה בובר, ברלין תר"ס'),
 ('Mishnat Rabbi Eliezer','משנת רבי אליעזר','מִשְׁנַת רַבִּי אֱלִיעֶזֶר',MC,'agada',PS,'פרשיות',lambda:one('Mishnat Rabbi Eliezer','משנת רבי אליעזר',PRS,False),3228,'ניו יורק תרצ"ד'),
 ('Sifrei DeAggadta Esther','ספרי דאגדתא על אסתר','סִפְרֵי דְאַגָּדְתָּא עַל אֶסְתֵּר',MC,'agada',PS,'פרשיות',estr,3229,'מהדורת שלמה בובר, וילנא תרמ"ו'),
 ('Mekhilta Rashbi','מכילתא דרבי שמעון בן יוחאי','מְכִילְתָּא דְּרַבִּי שִׁמְעוֹן בֶּן יוֹחַאי',MC,'halacha',PR,'פרקים',rashby,3241,'פרנקפורט תרס"ה'),
 ('Sifrei Zuta','ספרי זוטא','סִפְרֵי זוּטָא',MC,'halacha',PR,'פרקים',lambda:one('Sifrei Zuta','ספרי זוטא',PRK),3242,'לייפציג תרע"ז'),
 ('Midrash Tannaim','מדרש תנאים על דברים','מִדְרַשׁ תַּנָּאִים עַל דְּבָרִים',MC,'halacha',PR,'פרקים',lambda:one('Midrash Tannaim on Deuteronomy','מדרש תנאים על דברים',PRK),3243,'ברלין תרס"ח'),
]
TAG={'ein':'אַגָּדוֹת הַשַּׁ"ס','tanchuma':'מִדְרַשׁ תַּנְחוּמָא עַל הַתּוֹרָה','agada':'מִדְרְשֵׁי אַגָּדָה','halacha':'מִדְרְשֵׁי הֲלָכָה'}
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
ex={b['mkey']:i for i,b in enumerate(c['books']) if b and b.get('mkey')}
for mk,t,nq,au,sub,wr,pl,fn_,od,src in B:
    mkey='Midrash2 '+mk; secs=[x for x in fn_() if x['c']]; vi=ex.get(mkey)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    secs=[{'id':'v%dg%d'%(vi,i),'short':x['short'],'g':'V%d'%vi,'c':x['c']} for i,x in enumerate(secs)]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':'))
    fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    c['books'][vi]={"title":t,"titleNiqud":nq,"author":au,"tag":TAG[sub],"pre2":"","heroSize":38 if len(t)<20 else 30,"bg":"sky","heroArt":"torah","planWord":pl,"cat":"midrash","sub":sub,"credit":CR(src),"words":wr,"ord":od,"mkey":mkey}
    c['groups'][vi]=t; urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    A=[i['b'][0][1] for x in secs for h in x['c'] for i in h['i']]; J=' '.join(A)
    print(vi,t,'| חלקים',len(secs),'פרקים',sum(len(x['c']) for x in secs),'קטעים',len(A),'max',max(map(len,A)),len(js)//1024,'KB | לועזית:',len(re.findall('[A-Za-z]{2,}',re.sub('<[^>]+>|&\\w+;','',J))),'תגיות',set(re.findall('<[^>]+>',J)))
if not any(x['id']=='ein' for x in c['libSubs']['midrash']):
    k=[x['id'] for x in c['libSubs']['midrash']].index('yalkut'); c['libSubs']['midrash'].insert(k+1,{"id":"ein","t":"עין יעקב"})
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('vols',len(c['books']))
