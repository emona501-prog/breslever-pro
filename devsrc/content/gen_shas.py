# ש"ס בבלי מספריא → כרך לכל מסכת (פרק = עמוד) + קובץ מפרשים (רש"י, תוספות), בלשונית "גמרא"
# שימוש: python3 gen_shas.py <תיקיית shas>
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
    t=re.sub(r'<sup[^>]*>.*?</sup>','',t,flags=re.S); t=re.sub(r'<i [^>]*></i>','',t)
    t=re.sub(r'</?strong>',lambda m:m.group(0).replace('strong','b'),t); keep=[]
    def k(m): keep.append(m.group(0).lower().replace('<br/>','<br>').replace('<br />','<br>')); return '\x00%d\x00'%(len(keep)-1)
    t=OKT.sub(k,t); t=re.sub(r'<[^>]+>','',t)
    t=html.escape(html.unescape(t),quote=False)
    t=re.sub('\x00(\\d+)\x00',lambda m:keep[int(m.group(1))],t)
    return re.sub(r'\s+',' ',t).strip()
SEDER=[('zeraim','סדר זרעים',['Berakhot']),
 ('moed','סדר מועד',['Shabbat','Eruvin','Pesachim','Rosh Hashanah','Yoma','Sukkah','Beitzah','Taanit','Megillah','Moed Katan','Chagigah']),
 ('nashim','סדר נשים',['Yevamot','Ketubot','Nedarim','Nazir','Sotah','Gittin','Kiddushin']),
 ('nezikin','סדר נזיקין',['Bava Kamma','Bava Metzia','Bava Batra','Sanhedrin','Makkot','Shevuot','Avodah Zarah','Horayot']),
 ('kodashim','סדר קדשים',['Zevachim','Menachot','Chullin','Bekhorot','Arakhin','Temurah','Keritot','Meilah','Tamid']),
 ('tahorot','סדר טהרות',['Niddah'])]
WORDS={"sections":"חלקים","section":"חלק","chapters":"עמודים","chapterOne":"עמוד אחד","items":"קטעים","item":"קטע","next":"העמוד הבא","prev":"העמוד הקודם"}
CRED='טקסט הגמרא המנוקד: מהדורת William Davidson במאגר ספריא (Sefaria), רישיון CC BY-NC – לשימוש לא מסחרי בלבד. רש"י ותוספות: דפוס וילנא מתוך מאגר ספריא.'
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
ex={((b or {}).get('mkey')):i for i,b in enumerate(c['books']) if b and b.get('mkey')}
k_ord=0; tot=0
for sid,sname,trs in SEDER:
    for en in trs:
        k_ord+=1
        D=json.load(open(os.path.join(SRC,en.replace(' ','_')+'.json'),encoding='utf-8'))
        title='מסכת '+D['he']; mkey='Bavli '+en
        coms=[(n,D[k]) for k,n in (('rashi','רש"י'),('tosafot','תוספות')) if D.get(k)]
        names=[x[0] for x in coms]; mg={}; chs=[]
        for ai,segs in enumerate(D['gemara']):
            if not segs: continue
            ci=len(chs); its=[]
            # איחוד קטעים קצרים לפסקה אחת (~600 תווים), ופסקה חדשה בתחילת מתני'/גמ'
            grp=[]; cur=[]; ln=0
            for mi,mt in enumerate(segs):
                t=re.sub(r'<[^>]+>','',mt).strip()
                if cur and (ln>=600 or re.match(r'[^א-ת]*(מ[^א-ת]*ת[^א-ת]*נ[^א-ת]*י|ג[^א-ת]*מ[^א-ת]*[׳\'](?![א-ת])|ה[^א-ת]*ד[^א-ת]*ר[^א-ת]*ן)',t)):
                    grp.append(cur); cur=[]; ln=0
                cur.append(mi); ln+=len(t)
            if cur: grp.append(cur)
            for gi,G in enumerate(grp):
                its.append({'n':heb(gi+1),'b':[['p',com(segs[mi])] for mi in G]})
                row=[]
                for k,(chn,t) in enumerate(coms):
                    parts=[]
                    for mi in G:
                        try: cm=t[ai][mi] if ai<len(t) and t[ai] and mi<len(t[ai]) else []
                        except Exception: cm=[]
                        if isinstance(cm,str): cm=[cm]
                        parts+=[com(x) for x in cm if isinstance(x,str) and x.strip()]
                    if parts: row.append([k,'<br>'.join(parts)])
                if row: mg['0.%d.%d'%(ci,gi)]=row
            chs.append({'t':'דַּף '+gr(heb(ai//2+1))+' '+('ע״א' if ai%2==0 else 'ע״ב'),'i':its})
        vi=ex.get(mkey)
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
        c['books'][vi]={"title":title,"titleNiqud":title,"author":"תַּלְמוּד בַּבְלִי","tag":sname+" · עִם רַשִׁ\"י וְתוֹסָפוֹת","pre2":"","heroSize":38,"bg":"sky","heroArt":"torah","planWord":"עמודים","cat":"gemara","sub":sid,"mg":mfn,"credit":CRED,"words":WORDS,"ord":2100+k_ord,"mkey":mkey}
        c['groups'][vi]=title
        urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
        tot+=1
        print(vi,title,len(chs),'עמודים',len(js)//1024,'KB · mg',len(mj)//1024,'KB')
if not any(t['id']=='gemara' for t in c['libTabs']):
    k=[t['id'] for t in c['libTabs']].index('mishna'); c['libTabs'].insert(k+1,{"id":"gemara","t":"גמרא"})
c['libSubs']['gemara']=[{"id":sid,"t":sname} for sid,sname,_ in SEDER]
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('installed',tot,'tractates; vols',len(c['books']))
