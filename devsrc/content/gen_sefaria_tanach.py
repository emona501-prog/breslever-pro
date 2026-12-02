# ספרי תנ"ך מתוך ספריא (Sefaria-Export, JSON) → כרכי האפליקציה + קבצי מפרשים (mg), באותו מבנה של gen_tanach.py
# שימוש: python3 gen_sefaria_tanach.py <תיקיית קבצי ה-JSON>
# כל הקבצים שנבחרו מסומנים בספריא Public Domain (הטקסט: tanach.us; המפרשים: tora.ws / ויקיטקסט)
import json,re,glob,os,sys,hashlib,html
SRC=sys.argv[1]
W='/home/claude/breslever-pro/www/'; SH='/home/claude/src/shell.html'
TEAM=re.compile('[֑-֯]')   # טעמי המקרא (הניקוד והמתג נשארים)
def heb(n):
    if n==15: return 'טו'
    if n==16: return 'טז'
    s=''
    for v,c in ((400,'ת'),(300,'ש'),(200,'ר'),(100,'ק'),(90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')):
        while n>=v: s+=c; n-=v
    return s
def verse(t):
    t=re.sub(r'<[^>]+>','',t)
    t=TEAM.sub('',t).replace('־','-').replace('׀','|').replace('׃',':')
    t=re.sub(r'\s+',' ',t).strip()
    return t
OKT=re.compile(r'</?(b|small)>|<br\s*/?>',re.I)
def com(t):
    t=re.sub(r'<sup[^>]*>.*?</sup>','',t,flags=re.S)
    keep=[]
    def k(m): keep.append(m.group(0).lower().replace('<br/>','<br>').replace('<br />','<br>')); return '\x00%d\x00'%(len(keep)-1)
    t=OKT.sub(k,t); t=re.sub(r'<[^>]+>','',t)
    t=html.escape(html.unescape(t),quote=False)
    t=re.sub('\x00(\\d+)\x00',lambda m:keep[int(m.group(1))],t)
    return re.sub(r'\s+',' ',t).strip()
CRED='הטקסט והמפרשים: מאגר ספריא (Sefaria) – הטקסט לפי tanach.us, המפרשים מתוך tora.ws וויקיטקסט; מסומנים בספריא כנחלת הכלל (Public Domain).'
WORDS={"sections":"חלקים","section":"חלק","chapters":"פרקים","chapterOne":"פרק אחד","items":"פסוקים","item":"פסוק","next":"הפרק הבא","prev":"הפרק הקודם"}
# (שם באנגלית, שם, שם מנוקד, תת-לשונית, סדר קנוני)
BOOKS=[('Jeremiah','ירמיה','סֵפֶר יִרְמְיָה','nev',13),('Ezekiel','יחזקאל','סֵפֶר יְחֶזְקֵאל','nev',14),('Hosea','הושע','סֵפֶר הוֹשֵׁעַ','nev',15),('Joel','יואל','סֵפֶר יוֹאֵל','nev',16),('Jonah','יונה','סֵפֶר יוֹנָה','nev',19),
       ('Job','איוב','סֵפֶר אִיּוֹב','ket',29),('Lamentations','איכה','מְגִלַּת אֵיכָה','ket',32),('Esther','אסתר','מְגִלַּת אֶסְתֵּר','ket',34),('Daniel','דניאל','סֵפֶר דָּנִיֵּאל','ket',35),('I Chronicles','דברי הימים א','דִּבְרֵי הַיָּמִים א','ket',38),('II Chronicles','דברי הימים ב','דִּבְרֵי הַיָּמִים ב','ket',39)]
COMS=[('Rashi','רש"י'),('Metzudat David','מצודת דוד'),('Metzudat Zion','מצודת ציון'),('Malbim','מלבי"ם'),('Malbim Beur Hamilot','מלבי"ם - באור המלות')]
def find(pat):
    f=[x for x in glob.glob(os.path.join(SRC,'*.json')) if pat in os.path.basename(x)]
    return f[0] if f else None
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
ex={(b or {}).get('title'):i for i,b in enumerate(c['books'])}
for en,he,nq,sub,ordn in BOOKS:
    tf=find('__'+en.replace(' ','_')+'__Hebrew__Tanach_with_Ta_amei_Hamikra')
    assert tf,en
    T=json.load(open(tf))
    assert T['license']=='Public Domain',(en,T['license'])
    text=T['text']
    names=[];mg={}
    coms=[]
    for cen,chn in COMS:
        f=find('__'+cen.replace(' ','_')+'_on_'+en.replace(' ','_')+'__Hebrew__')
        if not f: continue
        J=json.load(open(f)); assert J['license']=='Public Domain',(f,J['license'])
        t=J['text']; intro=None
        if isinstance(t,dict): intro=t.get('Introduction'); t=t['']
        if cen=='Malbim' and find('__Malbim_Beur_Hamilot_on_'+en.replace(' ','_')+'__'): chn='מלבי"ם - באור הענין'
        coms.append((chn,t,intro))
    names=[chn for chn,_,_ in coms]
    chs=[]
    for ci,vs in enumerate(text):
        its=[]
        for vi,v in enumerate(vs):
            its.append({'n':heb(vi+1),'b':[['p',verse(v)]]})
            row=[]
            for chn,t,intro in coms:
                parts=[]
                if ci==0 and vi==0 and intro:
                    parts.append('<b>הקדמה:</b> '+'<br>'.join(com(x) for x in (intro if isinstance(intro,list) else [intro]) if isinstance(x,str)))
                try: cm=t[ci][vi]
                except (IndexError,TypeError): cm=[]
                if isinstance(cm,str): cm=[cm]
                parts+= [com(x) for x in cm if isinstance(x,str) and x.strip()]
                if parts:
                    if chn not in names: names.append(chn)
                    row.append([names.index(chn),'<br>'.join(parts)])
            if row: mg['0.%d.%d'%(ci,vi)]=row
        chs.append({'t':'פֶּרֶק '+heb(ci+1),'i':its})
    used=sorted({r[0] for rows in mg.values() for r in rows}); rm={o:n for n,o in enumerate(used)}
    names=[names[o] for o in used]; mg={k:[[rm[a],b] for a,b in v] for k,v in mg.items()}
    vi_=ex.get(he)
    if vi_ is None: vi_=len(c['books']); c['books'].append(None); c['groups'].append('')
    sec=[{'id':'v%dg0'%vi_,'short':he,'g':'V%d'%vi_,'c':chs}]
    js=json.dumps(sec,ensure_ascii=False,separators=(',',':'))
    fn='data/b%02d_V%d.%s.json'%(vi_-2,vi_,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi_): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    mj=json.dumps({'n':names,'c':mg},ensure_ascii=False,separators=(',',':'))
    mfn='mg/V%d.%s.json'%(vi_,hashlib.md5(mj.encode()).hexdigest()[:8])
    for x in glob.glob(W+'data/mg/V%d.*.json'%vi_): os.remove(x)
    open(W+'data/'+mfn,'w',encoding='utf-8').write(mj)
    cat_t='נְבִיאִים' if sub=='nev' else 'כְּתוּבִים'
    c['books'][vi_]={"title":he,"titleNiqud":nq,"author":cat_t,"tag":cat_t+" · עִם מְפָרְשִׁים","pre2":"","heroSize":38,"bg":"sky","heroArt":"torah","planWord":"פרקים","cat":"tanach","sub":sub,"mg":mfn,"credit":CRED,"words":WORDS,"ord":1000+ordn}
    c['groups'][vi_]=he
    urls=[u for u in urls if not re.search(r'_V%d\.'%vi_,u)]+[fn]
    print(vi_,he,len(chs),'פרקים',len(js)//1024,'KB · mg',len(mj)//1024,'KB',names)
# סדר קנוני לכל ספרי התנ"ך (ord) – כדי שהספרים החדשים יופיעו במקומם ולא בסוף
CAN=['בראשית','שמות','ויקרא','במדבר','דברים','יהושע','שופטים','שמואל א','שמואל ב','מלכים א','מלכים ב','ישעיה','ירמיה','יחזקאל','הושע','יואל','עמוס','עובדיה','יונה','מיכה','נחום','חבקוק','צפניה','חגי','זכריה','מלאכי','תהלים','משלי','איוב','שיר השירים','רות','איכה','קהלת','אסתר','דניאל','עזרא','נחמיה','דברי הימים א','דברי הימים ב']
for i,b in enumerate(c['books']):
    if b and b.get('cat')=='tanach':
        base=(b.get('base') or b['title']).split(' · ')[0].replace(' עם מפרשים','').strip()
        if base in CAN: b['ord']=1000+CAN.index(base)+(0.5 if b.get('sub')=='mg' else 0)
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('installed; vols',len(c['books']))
