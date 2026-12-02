# ששה סדרי משנה מספריא (Sefaria-Export JSON) → כרך לכל מסכת + קובץ מפרשים (mg), בלשונית "משנה"
# שימוש: python3 gen_mishna.py <תיקייה>
# רישיונות: הטקסט המנוקד – תורת אמת (CC BY-NC); ברטנורא ועיקר תוי"ט – תורת אמת (CC BY-NC); שאר המפרשים – דפוס וילנא (נחלת הכלל).
# קובץ שהרישיון שלו "unknown" – לא נכנס.
import json,re,glob,os,sys,hashlib,html,collections
SRC=sys.argv[1]
W='/home/claude/breslever-pro/www/'; SH='/home/claude/src/shell.html'
def heb(n):
    if n==15: return 'טו'
    if n==16: return 'טז'
    s=''
    for v,c in ((400,'ת'),(300,'ש'),(200,'ר'),(100,'ק'),(90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')):
        while n>=v: s+=c; n-=v
    return s
OKT=re.compile(r'</?(b|small)>|<br\s*/?>',re.I)
def com(t):
    t=re.sub(r'<sup[^>]*>.*?</sup>','',t,flags=re.S); keep=[]
    def k(m): keep.append(m.group(0).lower().replace('<br/>','<br>').replace('<br />','<br>')); return '\x00%d\x00'%(len(keep)-1)
    t=OKT.sub(k,t); t=re.sub(r'<[^>]+>','',t)
    t=html.escape(html.unescape(t),quote=False)
    t=re.sub('\x00(\\d+)\x00',lambda m:keep[int(m.group(1))],t)
    return re.sub(r'\s+',' ',t).strip()
def plain(t): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',t))).strip()
SEDER=[('zeraim','סדר זרעים',['Berakhot','Peah','Demai','Kilayim','Sheviit','Terumot','Maasrot','Maaser Sheni','Challah','Orlah','Bikkurim']),
 ('moed','סדר מועד',['Shabbat','Eruvin','Pesachim','Shekalim','Yoma','Sukkah','Beitzah','Rosh Hashanah',"Ta'anit",'Megillah','Moed Katan','Chagigah']),
 ('nashim','סדר נשים',['Yevamot','Ketubot','Nedarim','Nazir','Sotah','Gittin','Kiddushin']),
 ('nezikin','סדר נזיקין',['Bava Kamma','Bava Metzia','Bava Batra','Sanhedrin','Makkot','Shevuot','Eduyot','Avodah Zarah','Pirkei Avot','Horayot']),
 ('kodashim','סדר קדשים',['Zevachim','Menachot','Chullin','Bekhorot','Arakhin','Temurah','Keritot','Meilah','Tamid','Middot','Kinnim']),
 ('tahorot','סדר טהרות',['Kelim','Oholot','Negaim','Parah','Tahorot','Mikvaot','Niddah','Makhshirin','Zavim','Tevul Yom','Yadayim','Oktzin'])]
COMS=[('Bartenura','ברטנורא'),('Rambam','פירוש המשניות לרמב"ם'),('Rabbeinu Yonah','רבינו יונה'),('Tosafot Yom Tov','תוספות יום טוב'),('Ikar Tosafot Yom Tov','עיקר תוספות יום טוב'),
      ('Yachin','תפארת ישראל – יכין'),('Boaz','תפארת ישראל – בועז'),('Melekhet Shelomoh','מלאכת שלמה'),('Tosafot Rabbi Akiva Eiger','תוספות רבי עקיבא איגר')]
OK={'Public Domain','CC-BY-NC','CC-BY-SA','CC-BY','CC0'}
F=collections.defaultdict(dict)   # title -> who -> json
for f in glob.glob(os.path.join(SRC,'*.json')):
    J=json.load(open(f,encoding='utf-8-sig'))
    if J.get('license') not in OK: print('skip (license %s):'%J.get('license'),J['title']); continue
    t=J['title']
    if ' on ' in t: who,tr=t.split(' on ',1)
    else: who,tr='TEXT:'+J['versionTitle'],t
    F[tr][who]=J
CRED_T='טקסט המשנה המנוקד: תוכנת "תורת אמת" (toratemetfreeware.com), רישיון CC BY-NC – לשימוש לא מסחרי בלבד. '
WORDS={"sections":"חלקים","section":"חלק","chapters":"פרקים","chapterOne":"פרק אחד","items":"משניות","item":"משנה","next":"הפרק הבא","prev":"הפרק הקודם"}
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
ex={((b or {}).get('mkey')):i for i,b in enumerate(c['books']) if b and b.get('mkey')}
k_ord=0; tot=0
for sid,sname,trs in SEDER:
    for en in trs:
        k_ord+=1
        tr=en if en=='Pirkei Avot' else 'Mishnah '+en
        D=dict(F.get(tr.replace("'",''),{})); D.update(F.get(tr,{})); T=D.get('TEXT:Torat Emet 357'); src_t='te'
        if not T: T=D.get('TEXT:Mishnah, ed. Romm, Vilna 1913'); src_t='vilna'
        assert T,tr
        he=T.get('heTitle') or en
        name=he.replace('משנה ','') if he.startswith('משנה ') else he
        title='פרקי אבות' if en=='Pirkei Avot' else 'מסכת '+name
        coms=[]; lic_nc=[]
        for cen,chn in COMS:
            J=D.get(cen)
            if not J: continue
            t=J['text']; intro=[]
            if isinstance(t,dict):
                for kk,v in t.items():
                    if kk and isinstance(v,list): intro+=[x for x in v if isinstance(x,str)]
                t=t.get('',[])
            if J['license']!='Public Domain': lic_nc.append(chn)
            coms.append((chn,t,intro))
        names=[x[0] for x in coms]; mg={}; chs=[]
        for ci,ms in enumerate(T['text']):
            its=[]
            for mi,mt in enumerate(ms):
                its.append({'n':heb(mi+1),'b':[['p',plain(mt)]]})
                row=[]
                for k,(chn,t,intro) in enumerate(coms):
                    parts=[]
                    if ci==0 and mi==0 and intro: parts.append('<b>הקדמה:</b> '+'<br>'.join(com(x) for x in intro))
                    try: cm=t[ci][mi] if t and ci<len(t) and t[ci] and mi<len(t[ci]) else []
                    except Exception: cm=[]
                    if chn.endswith('בועז'):
                        # בועז מסודר לפי פרקים (לא לפי משניות) – כל הערות הפרק אחרי המשנה האחרונה בפרק
                        cm=(t[ci] if ci<len(t) and isinstance(t[ci],list) else []) if mi==len(ms)-1 else []
                    if isinstance(cm,str): cm=[cm]
                    parts+=[com(x) for x in cm if isinstance(x,str) and x.strip()]
                    if parts: row.append([k,'<br>'.join(parts)])
                if row: mg['0.%d.%d'%(ci,mi)]=row
            chs.append({'t':'פֶּרֶק '+heb(ci+1),'i':its})
        used=sorted({r[0] for rows in mg.values() for r in rows}); rm={o:n for n,o in enumerate(used)}
        names=[names[o] for o in used]; mg={kk:[[rm[a],b] for a,b in v] for kk,v in mg.items()}
        vi=ex.get(tr)
        if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
        sec=[{'id':'v%dg0'%vi,'short':title,'g':'V%d'%vi,'c':chs}]
        js=json.dumps(sec,ensure_ascii=False,separators=(',',':'))
        fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
        for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
        open(W+fn,'w',encoding='utf-8').write(js)
        mj=json.dumps({'n':names,'c':mg},ensure_ascii=False,separators=(',',':'))
        mfn='mg/V%d.%s.json'%(vi,hashlib.md5(mj.encode()).hexdigest()[:8])
        for x in glob.glob(W+'data/mg/V%d.*.json'%vi): os.remove(x)
        open(W+'data/'+mfn,'w',encoding='utf-8').write(mj)
        cred=(CRED_T if src_t=='te' else 'טקסט המשנה: דפוס וילנא – נחלת הכלל. ')+'המפרשים מתוך מאגר ספריא (Sefaria)'+(': '+', '.join(lic_nc)+' – תורת אמת, רישיון CC BY-NC; השאר' if lic_nc else '')+' – דפוס וילנא, נחלת הכלל.'
        c['books'][vi]={"title":title,"titleNiqud":title,"author":"שִׁשָּׁה סִדְרֵי מִשְׁנָה","tag":sname+" · עִם מְפָרְשִׁים","pre2":"","heroSize":38,"bg":"sky","heroArt":"torah","planWord":"פרקים","cat":"mishna","sub":sid,"mg":mfn,"credit":cred,"words":WORDS,"ord":2000+k_ord,"mkey":tr}
        c['groups'][vi]=title
        urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
        tot+=1
        print(vi,title,len(chs),'פרקים',len(js)//1024,'KB · mg',len(mj)//1024,'KB',len(names),'מפרשים')
if not any(t['id']=='mishna' for t in c['libTabs']):
    k=[t['id'] for t in c['libTabs']].index('tanach'); c['libTabs'].insert(k+1,{"id":"mishna","t":"משנה"})
c['libSubs']['mishna']=[{"id":sid,"t":sname} for sid,sname,_ in SEDER]
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('installed',tot,'tractates; vols',len(c['books']))
