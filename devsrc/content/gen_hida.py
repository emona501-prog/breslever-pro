# לשונית "ספרי החיד"א" (ספריא). שימוש: python3 gen_hida.py <תיקיית קבצי merged JSON של ספריא>
# לא הוכנסו: אהבת דוד ופירושי ההגדה (שמחת הרגל, גאולת עולם, פה אחד, שפה אחת, זרוע ימין על ההגדה) – הרישיון בספריא "unknown".
# אחרי הרצה: gen_cmx.py (שיבוץ בתנ"ך) ו-gen_hida_mg.py (שיבוץ בש"ס, במשנה ובמסכתות קטנות).
import json,re,glob,os,sys,hashlib,html
HERE=os.path.dirname(os.path.abspath(__file__)); _m=open(HERE+'/gen_musar.py',encoding='utf-8').read()
_f=__file__; exec(_m[:_m.index("def shevet():")]); exec(_m[_m.index("def groups("):_m.index("def chinuch():")])
exec(_m[_m.index("PR=W_("):_m.index("PD=")])
def T_(n): return J(n)['text']
plain_=lambda x:re.sub(r'\s+',' ',strip(html.unescape(x))).replace('\u202c','').replace('\u202a','').strip()
NUM=re.compile(r'^((?:<b>|<small>|\s)*)([א-ת]{1,4})\s*[.]\s+(?=\S)')
def it2(u,n=''):   # סעיף שמתחיל ב"א. " – האות עוברת למספר הסעיף
    f=flat(u)
    if not f: return None
    if not n:
        m=NUM.match(f[0])
        if m and len(m.group(2))<=3 and re.fullmatch('[א-ת]+',m.group(2)) and '״' not in m.group(2): n=m.group(2); f=[f[0][:m.start(2)]+f[0][m.end():]]+f[1:]
    return item([f],n)
def mk(t,its): its=[x for x in its if x]; return {'t':t,'i':its} if its else None
SIM='סִימָן '
def bysiman(name):   # מורה באצבע, צפורן שמיר: סעיפים במספור רץ, הכותרות פותחות סימן
    o=[]; cur=None; a=T_(name)
    for i,s in enumerate(a):
        f=flat(s)
        if not f: continue
        h=re.match(r'\s*<big><strong>(.*?)</strong></big>',f[0]); t=plain_(h.group(1)) if h else ''
        m=re.match(r'סימן ([א-ת]+)[׳\']?\.?\s*(.*)$',t)
        if m:
            q=m.group(2).split('.')[0].strip(' :.'); cur=[SIM+gr(m.group(1) if m.group(1)!='יוד' else 'י')+(' · '+q if q else ''),[]]; o.append(cur)
        x=item([f],heb(i+1)); 
        if x: cur[1].append(x)
    return [mk(t,L) for t,L in o]
def simple(name,titles=True,skip=()):
    o=[]
    for i,s in enumerate(T_(name)):
        f=flat(s)
        if not f: continue
        h=next((plain_(x) for x in f if not re.match('בינ״ו',plain_(x))),''); h=re.sub(r'^סימן [א-ת]+\.\s*','',h); h=h.split('.')[0].strip(' :.')
        o.append(mk(SIM+gr(heb(i+1))+(' · '+h if titles and i not in skip and 3<len(h)<58 and '״ר ' not in h[:8] else ''),[it2(x) for x in f]))
    return o
def kesher():
    o=[]
    for i,s in enumerate(T_('Kesher Gudal')):
        f=flat(s); m=re.match(r'\s*<big><strong>\s*סימן ([^.]+)\.\s*([^.:]+)[.:]?.*?</strong></big>',f[0]); t=SIM+gr(heb(i+1))+(' · '+plain_(m.group(2)) if m else ' · קצת מנהגים ואזהרות'); its=[]
        for x in f:
            p=re.match(r'(\s*<big><strong>.*?</strong></big>)\s*<br\s*/?>\s*(.*)$',x,re.S)
            if p: its+=[item(p.group(1)),it2(p.group(2))]
            else: its.append(it2(x))
        o.append(mk(t,its))
    return o
def avoda():
    return [sec('מורה באצבע',bysiman('Moreh BeEtzba')),sec('צפורן שמיר',bysiman('Tziporen Shamir')),sec('כף אחת',simple('Kaf Achat')),sec('יוסף בסדר',simple('Yosef BeSeder',skip=(0,1))),sec('סנסן ליאיר',simple('Sansan LeYair')),sec('שומר ישראל',simple('Shomer Yisrael',False)),sec('קשר גודל',kesher())]
def ency(name,he):
    T=T_(name); o=[sec('הקדמה ושער הספר',[mk('שַׁעַר הַסֵּפֶר',[item(x) for x in T['Introduction']])])]; k=0
    for q,v in T.items():
        if 'Letter' not in q: continue
        L=[x for x in v if flat(x)]; c=[]
        for i,x in enumerate(L):
            f=' '.join(flat(x)); f2=re.sub(r'^((?:<b>|\s)*)[א-ת]{1,4}(?:[.\'׳"״][א-ת]?)*[.]?\s+(?=<b>)','',f); b=re.search(r'<b>(.*?)</b>',f2)
            h=plain_(b.group(1)) if b and b.start()<25 else ' '.join(plain_(f2).split()[:4])
            h=' '.join(h.split()[:6]).strip(' .:,'); c.append(mk(gr(heb(i+1))+' · '+h,[item(f2)]))
        o.append(sec('אות '+ABC[k]+'׳',c)); k+=1
    assert k==22; o.append(sec('תיקונים והוספות',[mk('תִּקּוּנִים וְהוֹסָפוֹת',[item(x) for x in T['Rectifications and Additions']])])); return o
CH5=(('Genesis','בראשית',82),('Exodus','שמות',83),('Leviticus','ויקרא',84),('Numbers','במדבר',85),('Deuteronomy','דברים',86))
_G=dict(zip(ABC,[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400])); gem=lambda t:sum(_G.get(x,0) for x in t)
def nkedumim():
    T=T_('Nachal Kedumim on Torah'); o=[]
    for en,he,vi in CH5:
        c=[]
        for s in json.load(open(glob.glob(W+'data/b*_V%d.*.json'%vi)[0],encoding='utf-8')):
            its=[]
            for h in s['c']:
                m=re.match('פרק ([א-ת]+)',strip(h['t']))
                if not m: continue
                p=gem(m.group(1))
                for v in h['i']:
                    n=gem(strip(v.get('n') or ''))
                    if not n: continue
                    x=T[en][p-1][n-1] if p<=len(T[en]) and n<=len(T[en][p-1]) else None
                    if x and flat(x): its.append(item(x,heb(p)+', '+heb(n))); T[en][p-1][n-1]=[]
            c.append(mk('פָּרָשַׁת '+strip(s['short']).replace('פרשת ','').strip(),its))
        assert not flat(T[en]),(en,flat(T[en])[:2]); o.append(sec(he,c))
    return o
def pdavid():
    d=J('Penei David'); T=d['text']; N=nodes(d); o=[sec('הקדמה',[mk('הַקְדָּמָה',[item(x) for x in T['Title Page']])])]
    for en,he,_ in CH5: o.append(sec(he,[ch('פָּרָשַׁת '+re.sub(r'\s+',' ',m['heTitle']).replace('פרשת ',''),v,True) for (k,v),m in zip(T[en].items(),N[en]['nodes'])]))
    return o
def rdavid():
    d=J('Rosh David'); T=d['text']; N=nodes(d); K=list(T); o=[sec('הקדמה',[mk('הַקְדָּמָה',[item(x) for x in T[K[0]]])])]
    for (a,b),(_,he,_2) in zip(((1,13),(13,23),(23,32),(32,41),(41,51)),CH5): o.append(sec(he,[mk('פָּרָשַׁת '+N[k]['heTitle'].replace('פרשת ',''),[item(y) for x in T[k] for f in flat(x) for y in paras(f)]) for k in K[a:b]]))
    return o
def haft(name):
    d=J(name); T=d['text']; N=nodes(d); K=list(T); o=[]
    if 'Title Page' in T: o.append(sec('הקדמה',[mk('הַקְדָּמָה',[item(x) for x in T['Title Page']])])); K.remove('Title Page')
    z=next(i for i,k in enumerate(K) if 'Rosh Chodesh' in k)
    t=lambda k:re.sub(r'\s+',' ',N[k]['heTitle'])
    for a,n in ((K[:z],'הפטרות הפרשיות'),(K[z:],'הפטרות המועדים')): o.append(sec(n,[mk(t(k),[it2(x) for x in T[k]]) for k in a]))
    return o
def eshkol():
    return [sec(he,[mk(PRK+' '+gr(heb(i+1)),[item(v,heb(j+1)) for j,v in enumerate(c)]) for i,c in enumerate(T_('Nachal Eshkol on '+en))]) for en,he in (('Song of Songs','שיר השירים'),('Ruth','רות'),('Lamentations','איכה'),('Ecclesiastes','קהלת'),('Esther','אסתר'))]
SED=re.search(r'SEDER=\[.*?\]\)\]',open(HERE+'/gen_shas.py',encoding='utf-8').read(),re.S).group(0); exec(SED)
_c=json.loads(re.search(r'id="bookcfg">(.*?)</script>',open(SH,encoding='utf-8').read(),re.S).group(1))['books']; MK={b['mkey']:b['title'] for b in _c if b and b.get('mkey')}
MISH=['Peah','Demai','Kilayim','Sheviit','Terumot','Maasrot','Maaser Sheni','Challah','Orlah','Bikkurim','Shekalim','Eduyot','Middot','Kinnim','Kelim','Oholot','Negaim','Parah','Tahorot','Mikvaot','Makhshirin','Zavim','Tevul Yom','Yadayim','Oktzin']
def daf(i): return 'דַּף '+gr(heb(i//2+1))+' ע״'+'אב'[i%2]
def shas(pre):
    o=[]
    for _,_n,tr in SEDER:
        for en in tr: o.append(sec(MK['Bavli '+en],[mk(daf(i),[item(x,heb(j+1)) for j,x in enumerate(v)]) for i,v in enumerate(T_(pre+' on '+en))]))
    for en in MISH+['Pirkei Avot']:
        f=pre+' on '+('Mishnah ' if en!='Pirkei Avot' else '')+en
        if os.path.exists(os.path.join(SRC,f+'.json')): o.append(sec('משנה · '+(MK.get('Mishnah '+en) or MK[en]),[ch(PRK+' '+gr(heb(i+1)),v,True) for i,v in enumerate(T_(f))]))
    return o
def zeroa(): return [sec('זרוע ימין על פרקי אבות',[ch(PRK+' '+gr(heb(i+1)),v,True) for i,v in enumerate(T_('Zeroa Yamin'))])]
def kise():
    o=[]
    for f,h in (("Kisse Rahamim on Avot D'Rabbi Natan",'אבות דרבי נתן'),('Kisse Rahamim on Tractate Soferim','מסכת סופרים'),('Kisse Rahamim on Tractate Kallah','מסכת כלה'),('Commentary of Chida on Tractate Gerim','מסכת גרים')): o.append(sec(h,[ch(PRK+' '+gr(heb(i+1)),v,True) for i,v in enumerate(T_(f))]))
    return o
def brit(): return [dict(x,c=x['c']) for x in groups(T_('Brit Olam on Sefer Chasidim'),'','סימנים',10,200)]
_open=open
def open(p,*a,**k):   # שמות הקבצים נשמרו עם קו תחתון במקום רווח
    return _open(os.path.join(os.path.dirname(p),os.path.basename(p).replace(' ','_')) if str(p).startswith(SRC) else p,*a,**k)
_ex=os.path.exists; os.path.exists=lambda p:_ex(os.path.join(os.path.dirname(p),os.path.basename(p).replace(' ','_')) if str(p).startswith(SRC) else p)
ERK=dict(ER,chapters='ערכים'); PRS=dict(W_('פרשיות','פרשה אחת','הפרשה הבאה','הפרשה הקודמת'),sections='חומשים',section='חומש'); HF=W_('הפטרות','הפטרה אחת','ההפטרה הבאה','ההפטרה הקודמת'); DF=dict(W_('דפים','עמוד אחד','העמוד הבא','העמוד הקודם'),sections='מסכתות',section='מסכת'); MG_=dict(PR,sections='מגילות',section='מגילה',items='פסוקים',item='פסוק')
PD='נחלת הכלל'
B=[
 ('Avodat HaKodesh','עבודת הקודש','עֲבוֹדַת הַקֹּדֶשׁ','הַנְהָגוֹת וּתְפִלּוֹת',dict(SM,sections='ספרים',section='ספר',items='סעיפים',item='סעיף'),'סימנים',avoda,'דפוסי ליוורנו תר"ב ופרשבורג תרי"ט, '+PD),
 ('Midbar Kedemot','מדבר קדמות','מִדְבַּר קְדֵמוֹת','עֲרָכִים לְפִי א״ב',ERK,'ערכים',lambda:ency('Midbar Kedemot','מדבר קדמות'),'דפוס ליוורנו, '+PD),
 ('Devash LeFi','דבש לפי','דְּבַשׁ לְפִי','עֲרָכִים לְפִי א״ב',ERK,'ערכים',lambda:ency('Devash LeFi','דבש לפי'),'דפוס ליוורנו תקס"א, '+PD),
 ('Ayin Zokher','יעיר אוזן – עין זוכר','עַיִן זוֹכֵר','כְּלָלֵי הַשַּׁ״ס לְפִי א״ב',ERK,'כללים',lambda:ency('Ayin Zokher','עין זוכר'),'דפוס ליוורנו, '+PD),
 ('Nachal Kedumim','נחל קדומים','נַחַל קְדוּמִים','עַל הַתּוֹרָה',dict(PRS,items='פסוקים',item='פסוק'),'פרשיות',nkedumim,'דפוס ורשה תרמ"ט, '+PD),
 ('Penei David','פני דוד','פְּנֵי דָוִד','עַל הַתּוֹרָה',PRS,'פרשיות',pdavid,'"תורת אמת", רישיון CC BY'),
 ('Rosh David','ראש דוד','רֹאשׁ דָּוִד','עַל הַתּוֹרָה',PRS,'פרשיות',rdavid,'דפוס מנטובה תקל"ו, '+PD),
 ('Nachal Sorek','נחל שורק','נַחַל שׂוֹרֵק','עַל הַהַפְטָרוֹת',HF,'הפטרות',lambda:haft('Nachal Sorek'),'דפוס ליוורנו תקנ"ה, '+PD),
 ('Tzaverei Shalal','צוארי שלל','צַוְּארֵי שָׁלָל','עַל הַהַפְטָרוֹת',HF,'הפטרות',lambda:haft('Tzaverei Shalal'),'הוצאת ירושלים תשכ"ה, '+PD),
 ('Nachal Eshkol','נחל אשכול','נַחַל אֶשְׁכּוֹל','עַל חָמֵשׁ מְגִלּוֹת',MG_,'פרקים',eshkol,'דפוס ורשה תרמ"ט, '+PD),
 ('Petach Einayim','פתח עינים','פֶּתַח עֵינַיִם','עַל הַשַּׁ״ס וְהַמִּשְׁנָה',DF,'דפים',lambda:shas('Petach Einayim'),'הוצאת ירושלים תשי"ט, '+PD),
 ('Marit HaAyin','מראית העין','מַרְאִית הָעַיִן','עַל הַשַּׁ״ס',DF,'דפים',lambda:shas('Marit HaAyin'),'הוצאת ירושלים תש"כ, '+PD),
 ('Zeroa Yamin','זרוע ימין','זְרוֹעַ יָמִין','עַל פִּרְקֵי אָבוֹת',dict(PR,items='משניות',item='משנה'),'פרקים',zeroa,'דפוס ליוורנו תק"נ, '+PD),
 ('Kisse Rachamim','כסא רחמים','כִּסֵּא רַחֲמִים','עַל מַסֶּכְתּוֹת קְטַנּוֹת',MS,'פרקים',kise,'דפוסי ליוורנו תקס"ג ווילנא תרמ"ג, '+PD),
 ('Brit Olam','ברית עולם','בְּרִית עוֹלָם','עַל סֵפֶר חֲסִידִים',SM,'סימנים',brit,'דפוס יוזעפוב תר"ל, '+PD),
]
AU='רַבֵּנוּ חַיִּים יוֹסֵף דָּוִד אֲזוּלַאי – הַחִידָ"א'
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
ex={b['mkey']:i for i,b in enumerate(c['books']) if b and b.get('mkey')}
WC=lambda x:len(re.sub('<[^>]+>',' ',' '.join(flat(x))).split())
for od,(mk_,t,nq,tag,wr,pl,fn_,cr) in enumerate(B):
    mkey='Hida '+mk_; secs=[x for x in fn_() if x['c']]; vi=ex.get(mkey)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    secs=[{'id':'v%dg%d'%(vi,i),'short':x['short'],'g':'V%d'%vi,'c':x['c']} for i,x in enumerate(secs)]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    c['books'][vi]={"title":t,"titleNiqud":nq,"author":AU,"tag":tag,"pre2":"","heroSize":38,"bg":"jerusalem","heroArt":"torah","planWord":pl,"cat":"hida","credit":'הטקסט: '+cr+', מתוך מאגר ספריא (Sefaria).',"words":wr,"ord":3500+od,"mkey":mkey}
    c['groups'][vi]=t; urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    Z=[b[1] for x in secs for h in x['c'] for i in h['i'] for b in i['b']]; q=' '.join(Z)
    print(vi,t,'| חלקים',len(secs),'פרקים',sum(len(x['c']) for x in secs),'מילים',len(re.sub('<[^>]+>','',q).split()),'פרק גדול',max(sum(len(b[1]) for i in h['i'] for b in i['b']) for x in secs for h in x['c']),'לועזי',len(re.findall('[A-Za-z]{3,}',re.sub('<[^>]+>|&\\w+;','',q))),set(re.findall('<[^>]+>',q)))
    print('     ',[x['short'] for x in secs][:8],'|',[[h['t'],[i['n'] for i in h['i']][:4]] for x in secs[:4] for h in x['c'][:3]])
i=ex.get('Dorot Shem HaGedolim')
if i is not None: c['books'][i].update(cat='hida',ord=3500+len(B),author=AU)
T=c['libTabs']; ids=[x['id'] for x in T]
if 'hida' not in ids: T.insert(ids.index('ramchal')+1,{"id":"hida","t":"ספרי החיד\"א"})
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('vols',len(c['books']))
