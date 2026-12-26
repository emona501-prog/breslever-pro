# ספרי מוסר ואמונה, מסכתות קטנות, הלכה וקבלה (ספריא). שימוש: python3 gen_musar.py <תיקיית JSON>
# לא הוכנסו (חיי מוהר"ן תז): שער הייחוד שבחובות הלבבות, ספר העקרים; ממתינים להחלטה: הכוזרי, שמונה פרקים; קיצור שולחן ערוך – לא (פסקי אשכנז).
import json,re,glob,os,sys,hashlib,html
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=sys.argv[1]
src=open(HERE+'/gen_dorot.py',encoding='utf-8').read()
exec(src[:src.index("def load(en)")].replace("t=re.sub(r'<i data-[^>]*></i>','',t)","t=re.sub(r'<i data-[^>]*></i>','',t); t=re.sub(r'<img[^>]*>',' (ציור במקור) ',t); t=re.sub(r'</?(big|strong)>','',t)"))
exec(src[src.index("strip=lambda"):src.index("def byletter")])
def J(n): return json.load(open(os.path.join(SRC,n+'.json'),encoding='utf-8'))
def item(u,n=''):
    ps=paras(u); return {'n':n,'b':[['p',p] for p in ps]} if ps else None
def ch(t,units,num=False,pre=()):
    its=[x for x in [item(u) for u in pre]+[item(u,heb(k+1) if num else '') for k,u in enumerate(units if isinstance(units,list) else [units])] if x]
    return {'t':t,'i':its} if its else None
def sec(n,c): return {'short':n,'c':split([x for x in c if x])}
def split(C,mx=60000):   # פרק ענק → חלקים
    o=[]
    for c in C:
        z=[sum(len(b[1]) for b in i['b']) for i in c['i']]
        if sum(z)<=mx*1.3 or len(z)<4: o.append(c); continue
        k=round(sum(z)/mx+.4); tgt=sum(z)/k; parts=[[]]; s=0
        for i,l in zip(c['i'],z):
            if s>=tgt and len(parts)<k: parts.append([]); s=0
            parts[-1].append(i); s+=l
        for j,p in enumerate(parts): o.append({'t':c['t']+' · חֵלֶק '+gr(heb(j+1)),'i':p})
    return o
def units(L,u,num=False): return [ch(u+' '+gr(heb(i+1)),x if isinstance(x,list) else [x],num) for i,x in enumerate(L)]
def nodes(d): return dict(zip(d['text'].keys(),d['schema']['nodes'])) if isinstance(d['text'],dict) else {}
def node(v,n,u,num=False):   # ערך של צומת → רשימת פרקים
    if isinstance(v,dict):
        o=[]
        for (k,x),m in zip(v.items(),n['nodes']):
            C=[y for y in node(x,m,u,num) if y]
            if k!='' and (isinstance(x,dict) or len(C)>1): C=[dict(y,t=m['heTitle']+' · '+y['t']) for y in C]
            o+=C
        return o
    if v and isinstance(next((y for y in v if y),''),list): return units(v,u,num)
    return [ch(n.get('heTitle') or 'הספר',v,num)]
def bynode(name,u,num=False,skip=(),ren={}):
    d=J(name); N=nodes(d); return [sec(ren.get(N[k]['heTitle'],N[k]['heTitle']) or name,node(v,N[k],u,num)) for k,v in d['text'].items() if k not in skip]
def one(name,he,u,num=False):
    d=J(name); T=d['text']
    if isinstance(T,dict): N=nodes(d); c=[y for k,v in T.items() for y in node(v,N[k],u,num)]
    else: c=units(T,u,num)
    return [sec(he,c)]
PRK='פֶּרֶק'
def shevet():
    a=J('Shevet Musar')['text']; b=J('Shevet Musar2')['text']['']; c=[]
    for i in range(52):
        x=a[''][i] if i<len(a['']) and flat(a[''][i]) else b[i]; assert flat(x),i; c.append(ch(PRK+' '+gr(heb(i+1)),x))
    return [sec('הקדמה ותוכן הפרקים',[ch('הַקְדָּמָה',a["Author's Preface"]),ch('תֹּכֶן הַפְּרָקִים',a['Index'])]),sec('שבט מוסר',c)]
def pele():
    T=J('Pele Yoetz')['text']; L=[x for x in T[''] if flat(x)]; lt=letters(L); o=[sec('הקדמה',[ch('הַקְדָּמָה',T['Introduction'])])]
    def nm(x):
        f=re.sub('<[^>]+>','',flat(x)[0]); t=re.split(r'\s[-–]\s|\s-|-\s',f)[0].strip(' .:'); return t if len(t)<45 else ' '.join(t.split()[:5])
    for l in range(22):
        c=[ch(nm(x),x) for x,k in zip(L,lt) if k==l]
        if c: o.append(sec('אות '+ABC[l]+'׳',c))
    o.append(sec('נספח',[ch('נִסְפָּח',T['Supplement'])])); return o
def groups(L,u,us,step,big):   # סימנים קצרים: פרק = step סימנים, חלק = big סימנים
    o=[]
    for a in range(0,len(L),big):
        c=[]
        for b in range(a,min(a+big,len(L)),step):
            e=min(b+step,len(L)); its=[x for x in (item(L[i],heb(i+1)) for i in range(b,e)) if x]
            if its: c.append({'t':us+' '+gr(heb(b+1))+' – '+gr(heb(e)),'i':its})
        o.append(sec(us+' '+gr(heb(a+1))+' – '+gr(heb(min(a+big,len(L)))),c))
    return o
def heb1000(n): return n
_heb=heb
def heb(n): return ("א'" if n<1000 else '')+_heb(n) if n<1000 and False else (_heb(n) if n<1000 else ("אלף" if n==1000 else "אלף "+_heb(n-1000)))
_gr=gr
def gr(s): return s if s.startswith('אלף') else _gr(s)
def chinuch():
    T=J('Sefer HaChinukh')['text']; K=list(T); o=[sec('הקדמת המחבר',[ch('אִגֶּרֶת הַמְחַבֵּר',T[K[1]]),ch('הַקְדָּמַת הַמְחַבֵּר',T[K[0]])])]; L=T['']; assert len(L)==613
    def nm(i,x):
        m=re.match(r'\s*<b>(.*?)</b>',flat(x)[0]); t=re.sub('<[^>]+>','',m.group(1)).strip(' .:–-') if m else ''
        return 'מִצְוָה '+gr(heb(i+1))+(' · '+t if t and len(strip(t))<60 else '')
    for a in range(0,613,100): e=min(a+100,613); o.append(sec('מצוות '+gr(heb(a+1))+' – '+gr(heb(e)),[ch(nm(i,L[i]),L[i]) for i in range(a,e)]))
    return o
def bih():
    d=J('Ben Ish Hai'); T=d['text']; N=nodes(d); o=[]
    for k,nmx in (('Halachot 1st Year','הלכות שנה ראשונה'),('Halachot 2nd Year','הלכות שנה שנייה')):
        c=[]
        for (p,v),n in zip(T[k].items(),N[k]['nodes']): c.append(ch(n['heTitle'] if n['heTitle'].startswith('הלכות') else 'פרשת '+n['heTitle'],v.get('') or [],True,v.get('Introduction') or []) if isinstance(v,dict) else ch(n['heTitle'],v,True))
        o.append(sec(nmx,c))
    c=[ch('דרוש לפרשת '+n['heTitle'],v) for (p,v),n in zip(T['Drashot'].items(),N['Drashot']['nodes']) if v]; o.append(sec('דרשות',c)); return o
def ktanot():
    o=[]
    for f,h in (('Avot DeRabbi Natan','אבות דרבי נתן'),('Tractate Soferim','מסכת סופרים'),('Tractate Semachot','מסכת שמחות (אבל רבתי)'),('Tractate Kallah','מסכת כלה'),('Tractate Kallah Rabbati','מסכת כלה רבתי'),('Tractate Derekh Eretz Rabbah','מסכת דרך ארץ רבה'),('Tractate Derekh Eretz Zuta','מסכת דרך ארץ זוטא'),('Tractate Gerim','מסכת גרים'),('Tractate Sefer Torah','מסכת ספר תורה')): o+=one(f,h,PRK,True)
    return o
def yetz(): return one('Sefer Yetzirah','ספר יצירה',PRK,True)
def orah(): return one("Sha'arei Orah",'שערי אורה','')
PR=W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'); SH_=dict(PR,sections='שערים',section='שער'); SM=W_('סימנים','סימן אחד','הבא','הקודם'); MZ=W_('מצוות','מצוה אחת','המצוה הבאה','המצוה הקודמת'); ER=dict(W_('ערכים','ערך אחד','הערך הבא','הערך הקודם'),sections='אותיות',section='אות'); MS=dict(PR,sections='מסכתות',section='מסכת',items='הלכות',item='הלכה'); PSH=dict(W_('פרשיות','פרשה אחת','הפרשה הבאה','הפרשה הקודמת'),items='סעיפים',item='סעיף')
PD='נחלת הכלל'; NC='רישיון CC BY-NC – לשימוש לא מסחרי בלבד'; V='המהדורה המנוקדת של ספריא, CC0'
CR=lambda x:'הטקסט: '+x+', מתוך מאגר ספריא (Sefaria).'
M,K,H,R_='musar','kabbalah','sa','ramchal'
B=[
 ('Mesillat Yesharim','מסילת ישרים','מְסִלַּת יְשָׁרִים','רַבֵּנוּ מֹשֶׁה חַיִּים לוּצָאטוֹ – הָרַמְחַ"ל',R_,'',PR,'פרקים',lambda:one('Mesillat Yesharim','מסילת ישרים',PRK),V),
 ('Chovot HaLevavot','חובות הלבבות','חוֹבוֹת הַלְּבָבוֹת','רַבֵּנוּ בַּחְיֵי אִבְּן פָּקוּדָה',M,'',SH_,'פרקים',lambda:[dict(x,short=x['short'].split(' - ')[-1]) for x in bynode('Duties of the Heart',PRK,skip=('First Treatise on Unity',))],V+'. שער הייחוד לא הובא, על פי אזהרת רבנו (חיי מוהר"ן, סימן תז)'),
 ("Sha'arei Teshuvah",'שערי תשובה','שַׁעֲרֵי תְּשׁוּבָה','רַבֵּנוּ יוֹנָה מִגֵּירוֹנְדִי',M,'',W_('שערים','שער אחד','השער הבא','השער הקודם'),'שערים',lambda:one("Sha'arei Teshuvah",'שערי תשובה','שַׁעַר',True),V),
 ('Orchot Tzadikim','ארחות צדיקים','אָרְחוֹת צַדִּיקִים','',M,'',W_('שערים','שער אחד','השער הבא','השער הקודם'),'שערים',lambda:one('Orchot Tzadikim','ארחות צדיקים','שַׁעַר'),'ויקיטקסט, רישיון CC BY-SA'),
 ('Reshit Chokhmah','ראשית חכמה','רֵאשִׁית חָכְמָה','רַבִּי אֵלִיָּהוּ דִי וִידַאשׁ',M,'',SH_,'פרקים',lambda:bynode('Reshit Chokhmah',PRK),'הוצאת המסורה, ירושלים תשס"ה, '+NC),
 ('Kav HaYashar','קב הישר','קַב הַיָּשָׁר','רַבִּי צְבִי הִירְשׁ קָאִידָנוֹבֶר',M,'',PR,'פרקים',lambda:one('Kav HaYashar','קב הישר',PRK),'הוצאת מצודה תשס"ז, רישיון CC BY'),
 ('Tomer Devorah','תומר דבורה','תֹּמֶר דְּבוֹרָה','רַבֵּנוּ מֹשֶׁה קוֹרְדוֹבֵירוֹ – הָרַמַ"ק',M,'',PR,'פרקים',lambda:one('Tomer Devorah','תומר דבורה',PRK),'"תורת אמת", '+NC),
 ('Orchot Chaim Rosh','ארחות חיים לרא"ש','אָרְחוֹת חַיִּים','רַבֵּנוּ אָשֵׁר בֶּן יְחִיאֵל – הָרֹא"שׁ',M,'',W_('ימים','יום אחד','היום הבא','היום הקודם'),'ימים',lambda:one("Orchot Chaim L'HaRosh",'ארחות חיים','יוֹם'),'"תורת אמת", '+PD),
 ('Pele Yoetz','פלא יועץ','פֶּלֶא יוֹעֵץ','רַבִּי אֱלִיעֶזֶר פָּאפּוֹ',M,'',ER,'ערכים',pele,'"תורת אמת", '+NC),
 ('Shevet Musar','שבט מוסר','שֵׁבֶט מוּסָר','רַבִּי אֵלִיָּהוּ הַכֹּהֵן הָאִיתָמָרִי',M,'',PR,'פרקים',shevet,'דפוסי וילהרמסדורף תצ"ח (CC BY-SA) ופיורדא תקכ"א (נחלת הכלל)'),
 ('Sefer Chasidim','ספר חסידים','סֵפֶר חֲסִידִים','רַבֵּנוּ יְהוּדָה הֶחָסִיד',M,'',SM,'סימנים',lambda:groups(J('Sefer Chasidim')['text'],'','סימנים',10,100),'דפוס זיטומיר תרי"ז, '+PD),
 ('Derekh Hashem','דרך ה\'','דֶּרֶךְ ה׳','רַבֵּנוּ מֹשֶׁה חַיִּים לוּצָאטוֹ – הָרַמְחַ"ל',R_,'',PR,'פרקים',lambda:bynode('Derekh Hashem',PRK),'מהדורת תרנ"ו, '+PD),
 ('Nefesh HaChayim','נפש החיים','נֶפֶשׁ הַחַיִּים','רַבִּי חַיִּים מִוּוֹלוֹזִ׳ין',M,'',SH_,'פרקים',lambda:bynode('Nefesh HaChayim',PRK),'דפוס וילנא תרל"ד, '+PD),
 ('Masechtot Ktanot','מסכתות קטנות','מַסֶּכְתּוֹת קְטַנּוֹת','חֲזַ"ל','midrash','katanot',MS,'פרקים',ktanot,'תלמוד בבלי דפוס וילנא תרמ"ג, '+PD),
 ('Sefer HaChinukh','ספר החינוך','סֵפֶר הַחִנּוּךְ','מְיֻחָס לְרַבֵּנוּ אַהֲרֹן הַלֵּוִי',H,'',MZ,'מצוות',chinuch,V),
 ('Ben Ish Hai','בן איש חי','בֶּן אִישׁ חַי','רַבֵּנוּ יוֹסֵף חַיִּים מִבַּגְדָּאד',H,'',PSH,'פרשיות',bih,'ויקיטקסט, '+PD),
 ('Ahavat Chesed','אהבת חסד','אַהֲבַת חֶסֶד','רַבִּי יִשְׂרָאֵל מֵאִיר הַכֹּהֵן – הֶחָפֵץ חַיִּים',H,'',PR,'פרקים',lambda:bynode('Ahavat Chesed',PRK),'"תורת אמת", '+PD),
 ('Sefer Yetzirah','ספר יצירה','סֵפֶר יְצִירָה','',K,'',PR,'פרקים',yetz,'דפוס ורשה תרמ"ד, '+PD),
 ('Sefer HaBahir','ספר הבהיר','סֵפֶר הַבָּהִיר','מְיֻחָס לְרַבִּי נְחוּנְיָא בֶּן הַקָּנָה',K,'',SM,'סימנים',lambda:groups(J('Sefer HaBahir')['text'],'','סימנים',10,200),'"תורת אמת", '+PD),
 ("Sha'arei Orah",'שערי אורה','שַׁעֲרֵי אוֹרָה','רַבִּי יוֹסֵף גִּ׳יקָטִילְיָא',K,'',W_('שערים','שער אחד','הבא','הקודם'),'שערים',orah,PD),
 ("Sha'arei Kedusha",'שערי קדושה','שַׁעֲרֵי קְדֻשָּׁה','רַבֵּנוּ חַיִּים וִיטַאל',K,'',PR,'שערים',lambda:bynode("Sha'arei Kedusha",'שַׁעַר'),PD),
 ("Sha'ar HaGilgulim",'שער הגלגולים','שַׁעַר הַגִּלְגּוּלִים','רַבֵּנוּ חַיִּים וִיטַאל, מִפִּי הָאֲרִ"י הַקָּדוֹשׁ',K,'',W_('הקדמות','הקדמה אחת','ההקדמה הבאה','ההקדמה הקודמת'),'הקדמות',lambda:one("Sha'ar HaGilgulim",'שער הגלגולים','הַקְדָּמָה'),PD),
 ('Pri Etz Chaim','פרי עץ חיים','פְּרִי עֵץ חַיִּים','רַבֵּנוּ חַיִּים וִיטַאל, מִפִּי הָאֲרִ"י הַקָּדוֹשׁ',K,'',SH_,'פרקים',lambda:bynode('Pri Etz Chaim',PRK),PD),
 ('Chesed LeAvraham','חסד לאברהם','חֶסֶד לְאַבְרָהָם','רַבִּי אַבְרָהָם אֲזוּלַאי',K,'',dict(W_('נהרות','נהר אחד','הנהר הבא','הנהר הקודם'),sections='מעיינות',section='מעיין'),'נהרות',None,PD),
 ('Asarah Perakim','עשרה פרקים','עֲשָׂרָה פְּרָקִים','רַבֵּנוּ מֹשֶׁה חַיִּים לוּצָאטוֹ – הָרַמְחַ"ל',R_,'',PR,'פרקים',lambda:one('Asarah Perakim LeRamchal','עשרה פרקים',PRK),'"תורת אמת", '+PD),
 ('Derech Etz Chayim','דרך עץ החיים','דֶּרֶךְ עֵץ הַחַיִּים','רַבֵּנוּ מֹשֶׁה חַיִּים לוּצָאטוֹ – הָרַמְחַ"ל',R_,'',PR,'קטעים',lambda:[sec('דרך עץ החיים',[ch('דֶּרֶךְ עֵץ הַחַיִּים',J('Derech Etz Chayim (Ramchal)')['text'])])],'ויקיטקסט, רישיון CC BY-SA'),
 ('Kalach Pitchei','קל"ח פתחי חכמה','קַלַ"ח פִּתְחֵי חָכְמָה','רַבֵּנוּ מֹשֶׁה חַיִּים לוּצָאטוֹ – הָרַמְחַ"ל',R_,'',W_('פתחים','פתח אחד','הפתח הבא','הפתח הקודם'),'פתחים',lambda:one('Kalach Pitchei Chokhmah','קל"ח פתחי חכמה','פֶּתַח'),PD),
]
def chesed():
    d=J('Chesed LeAvraham'); T=d['text']; N=nodes(d); E='Even Shetiya'; o=[sec('הקדמה',[ch('הַקְדָּמָה',T['Introduction'])])]
    for (k,v),n in zip(T[E].items(),N[E]['nodes']): o.append(sec(n['heTitle'],units(v,'נָהָר')))
    o.append(sec('בריכת אברהם',units(T['Breichat Avraham'],'נָהָר'))); return o
TAG={'musar':'סִפְרֵי מוּסָר','ramchal':'סִפְרֵי הָרַמְחַ"ל','katanot':'מַסֶּכְתּוֹת קְטַנּוֹת','sa':'הֲלָכָה','kabbalah':'סִפְרֵי קַבָּלָה'}
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
ex={b['mkey']:i for i,b in enumerate(c['books']) if b and b.get('mkey')}
for od,(mk,t,nq,au,cat,sub,wr,pl,fn_,cr) in enumerate(B):
    mkey='Musar '+mk; secs=[x for x in (fn_ or chesed)() if x['c']]; vi=ex.get(mkey)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    secs=[{'id':'v%dg%d'%(vi,i),'short':x['short'],'g':'V%d'%vi,'c':x['c']} for i,x in enumerate(secs)]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    cf={"title":t,"titleNiqud":nq,"author":au,"tag":TAG[sub or cat],"pre2":"","heroSize":38,"bg":"jerusalem" if cat=='sa' else "sky","heroArt":"even" if cat=='sa' else "torah","planWord":pl,"cat":cat,"credit":CR(cr),"words":wr,"ord":{'midrash':3160,'sa':2902}.get(cat,3400)+od,"mkey":mkey}
    if sub: cf['sub']=sub
    c['books'][vi]=cf; c['groups'][vi]=t; urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    Z=[b[1] for x in secs for h in x['c'] for i in h['i'] for b in i['b']]; q=' '.join(Z)
    print(vi,t,'| חלקים',len(secs),'פרקים',sum(len(x['c']) for x in secs),'אותיות',len(strip(q)),'פרק גדול',max(sum(len(b[1]) for i in h['i'] for b in i['b']) for x in secs for h in x['c']),'לועזי',len(re.findall('[A-Za-z]{3,}',re.sub('<[^>]+>|&\\w+;','',q))),set(re.findall('<[^>]+>',q)))
    print('     ',[x['short'][:22] for x in secs][:9],'|',[h['t'] for h in secs[min(1,len(secs)-1)]['c']][:4])
T=c['libTabs']; ids=[x['id'] for x in T]
if 'musar' not in ids: T.insert(ids.index('sa')+1,{"id":"musar","t":"ספרי מוסר"})
if 'ramchal' not in ids: T.insert([x["id"] for x in T].index('musar')+1,{"id":"ramchal","t":"ספרי הרמח\"ל"})
if 'kabbalah' not in ids: T.insert([x['id'] for x in T].index('zohar')+1,{"id":"kabbalah","t":"ספרי קבלה"})
if not any(x['id']=='katanot' for x in c['libSubs']['midrash']): c['libSubs']['midrash'].append({"id":"katanot","t":"מסכתות קטנות"})
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('vols',len(c['books']))
