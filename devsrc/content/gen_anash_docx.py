# ספרי אנשי שלומנו מקבצי Word של "אור ברסלב" (or-breslev.co.il). שימוש: python3 gen_anash_docx.py <תיקיית docx> [--saba]
# שמות הקבצים בתיקייה: chochma.docx, nativ.docx, gidulei.docx, sichat.docx, simchat.docx, saba.docx ; sichat_titles.txt – כותרות שיחת הנפש במלואן
# --gidulei: כולל את "גידולי הנחל" (ר' נח שטרנפלד, תש"מ) – לא הוכנס: אין בו איסור וגם לא היתר, ממתין לרשות
# --saba: כולל גם את "ישראל סבא" (לא הוכנס כברירת מחדל – ממתין להחלטת יוסי)
import re,html,sys,os,json,glob,hashlib,subprocess
from html.parser import HTMLParser
SRC=sys.argv[1]; R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W=R+'/www/'; SH=R+'/devsrc/shell.html'
nk=lambda s:re.sub('[\u0591-\u05c7]','',s.replace('\u05be','-'))
class P(HTMLParser):
    def __init__(s): super().__init__(); s.ev=[]; s.b=None
    def handle_starttag(s,t,a):
        if t in('p','h1','h2','h3','li'): s.b=''
        elif t=='sup' and s.b is not None: s.b+='\x01'
        elif t=='br' and s.b is not None: s.b+=' '
    def handle_endtag(s,t):
        if t in('p','h1','h2','h3','li') and s.b is not None:
            x=re.sub(r'\s+',' ',s.b.replace('\u202b','').replace('\u202c','').replace('\u200f','')).strip()
            if x: s.ev.append((t,x))
            s.b=None
        elif t=='sup' and s.b is not None: s.b+='\x02'
    def handle_data(s,d):
        if s.b is not None: s.b+=html.escape(d,quote=False)
def ev(name):
    p=P(); p.feed(subprocess.run(['pandoc','-t','html','--wrap=none',f'{SRC}/{name}.docx'],capture_output=True,text=True,check=True).stdout)
    e=p.ev; i=next(i for i,(k,t) in enumerate(e) if t.startswith('תוכן העניינים יתמלא')); return e[i+1:]
VAL=dict(zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400])); VAL.update({'ך':20,'ם':40,'ן':50,'ף':80,'ץ':90})
gem=lambda t:sum(VAL.get(x,0) for x in t)
def heb(n):
    o=''
    for v,c in ((400,'ת'),(300,'ש'),(200,'ר'),(100,'ק')):
        while n>=v: o+=c; n-=v
    if n in(15,16): return o+{15:'טו',16:'טז'}[n]
    for v,c in zip(range(90,9,-10),'צפעסנמלכי'):
        if n>=v: o+=c; n-=v; break
    return o+(' אבגדהוזחט'[n] if n else '')
it=lambda n,*b:{'n':n,'b':[list(x) if isinstance(x,tuple) else ['p',x] for x in b]}
END=it('',('H','אַשְׁרֵינוּ שֶׁיֵּשׁ לָנוּ רַבִּי כָּזֶה'))
sup=lambda t:re.sub('\x01(.*?)\x02',r'(\1)',t)
def chochma():
    e=[(k,re.sub('[\x01\x02]','',t)) for k,t in ev('chochma')]; ch=[]; cur=None; let=''; skip=False
    for k,t in e:
        if k=='h1': continue
        if k=='h2':
            t=t.replace('הקמדת','הקדמת').rstrip("'"); cur={'t':t,'i':[],'s':''}; ch.append(cur); let=''; skip=False; continue
        if k=='h3':
            m=re.fullmatch(r"אות ([א-ת\"',]+)",t)
            if m: let=heb(gem(m.group(1))); continue
            if t=='הקדמת המו"ל': skip=True; continue      # כלל קבוע: בלי הקדמת המוציא לאור
            if t=='עמוד השער': skip=False; continue
            if t.startswith('תפלה על המעשה'): cur['i'].append(it('',('h',t))); let=''; continue
            cur['s']=cur['s'] or t.replace('ז"ב יום','ז׳ בעטלירס · יום').replace("ז' בעטלירס יום","ז׳ בעטלירס · יום"); continue
        if skip: continue
        if let or not cur['i'] or cur['i'][-1]['n']=='' and cur['i'][-1]['b'][0][0]!='h': cur['i'].append(it(let,t)); let=''
        else: cur['i'][-1]['b'].append(['p',t])
    o=[]
    for c in ch:
        if not c['i']: continue
        t='שער הספר' if c['t']=='הקדמות' else c['t']+(' · '+c['s'] if c['s'] else '')
        if len(c['i'])>45:
            for a in range(0,len(c['i']),30):
                q=c['i'][a:a+30]; ns=[x['n'] for x in q if x['n']]; o.append({'t':t+f' · אותיות {ns[0]} – {ns[-1]}','i':q})
        else: o.append({'t':t,'i':c['i']})
    return [('חכמה ותבונה',o)]
def nativ():
    o=[]; prev=0
    for k,t in ev('nativ'):
        if k=='h1':
            n=gem(t)
            if n==prev+2 or n==prev+1: pass
            else: assert t=='קה',(t,prev); 
            if t=='קה' and prev==103: n=104          # במקור שני מכתבים מסומנים קה; הראשון הוא קד
            prev=n; o.append({'t':'מכתב '+heb(n),'i':[],'d':None}); continue
        c=o[-1]; p=nk(t)
        if c['d'] is None:
            c['d']=''
            m=re.match(r"ברוך השם,? (.{3,60}?) ?(?:לפרט קטן|לפרט|פה |עיר ה|טבריא|טייטרא|$)",p) if len(p)<110 else None
            if m and re.search('יום|תר|ראש|ערב',m.group(1)): c['d']=m.group(1).strip(' ,'); 
            y=re.search('תר"?[לממנ]"?[א-ת]?',p[:110])
            if c['d']: c['t']+=' · '+re.sub(r' שנת(?= תר|$)','',c['d'])
        c['i'].append(it('',t))
    for c in o: del c['d']
    return [('נתיב צדיק',o)]
def gidulei():
    S=[]; ch=None
    for k,t in ev('gidulei'):
        if k=='h1': S.append((t.rstrip('.').replace("'",'׳'),[])); ch=None; continue
        if k=='h2': ch={'t':t,'i':[]}; S[-1][1].append(ch); continue
        if ch is None: ch={'t':S[-1][0],'i':[]}; S[-1][1].append(ch)
        note='\x01' in t; t=sup(t)
        if t=='* * *': continue
        if note: ch['i'][-1]['b'].append(['p','<small>'+t+'</small>'])
        else: ch['i'].append(it('',t))
    return S
def sichat():
    T={}; cur=None
    for l in open(SRC+'/sichat_titles.txt',encoding='utf-8'):
        m=re.match('<h3>(.*?)</h3>',l)
        if m: cur=gem(m.group(1)); T[cur]=[]
        elif cur and l.strip(): T[cur].append(l.strip())
    o=[]; e=ev('sichat')[1:]; Q=[]
    for k,t in e:
        if k=='h1': Q.append((gem(t.split('-')[1]),[]))
        else: Q[-1][1].append(t.rstrip())
    L=lambda s:re.sub('[^א-ת]','',nk(s)).replace('ו','').replace('י','')
    for n,b in Q:
        full=T[n][0]; f=b[0]
        if len(nk(full))<130 and L(full).startswith(L(f)) and len(nk(f))<100: ti=full; b=b[1:]
        elif len(nk(full))<130 and L(f).startswith(L(full)[:18]): ti=full                 # הכותרת נדבקה לגוף: משאירים את הגוף שלם
        elif n in FIX: ti=FIX[n]        # הכותרת נדבקה לגוף גם במקור; הנוסח מן המפתח שבראש הספר
        else: ti=''; MISS.append((n,nk(f)[:70],nk(full)[:90]))
        o.append({'t':'אות '+heb(n)+(' · '+nk(ti).strip(' .:') if ti else ''),'i':[it('',x) for x in b]})
    return [('שיחת הנפש',o)]
MISS=[]; FIX={53:'אין שום עצה ותחבולה כי אם לצעק אל ה׳',107:'צריך להמתין הרבה ולהרבות בתפלות לה׳ יתברך'}
JUNK=re.compile(r'^(?:[\d ]+|[.>~&gtl; ]+|\.[א-ת]{1,4}\d*.*|\.\.דף מס.*|הנפש|היום|\* \* \*)$')
def simchat():
    e=ev('simchat'); i=next(i for i,(k,t) in enumerate(e) if nk(t).startswith('אוצר היראה')); intro=next(t for k,t in e if nk(t).startswith('בזה הספר יבואו'))
    ch=[{'t':'פתיחה','i':[it('',intro)]}]; n=''
    TOP={'אוצר היראה - שמחה':'אוצר היראה · שמחה','לקוטי עצות - שמחה':'לקוטי עצות · שמחה','לקוטי מוהר"ן ח"ב - כג':'לקוטי מוהר״ן ח״ב · תורה כג','כד':'לקוטי מוהר״ן ח״ב · תורה כד','לקוטי תפלות ח"ב - כא':'לקוטי תפלות ח״ב · תפלה כא','סדר היום':'סדר היום'}
    for k,t in e[i:]:
        t=re.sub('ו\\?(?=\u05b9)','ו',t); p=nk(sup(t)).strip()
        if JUNK.match(p) or p=='סדר היום' and ch[-1]['t']=='סדר היום': continue
        if p in TOP: ch.append({'t':TOP[p],'i':[]}); n=''; continue
        m=re.fullmatch('([א-ת]{1,2})\\.',p)
        if m: n=m.group(1); continue
        t=sup(t); c=ch[-1]
        if c['t']=='סדר היום' and len(p)<45 and not p.startswith('תם'): c['i'].append(it('',('h',t))); continue
        if n or not c['i'] or c['i'][-1]['n']=='' and c['i'][-1]['b'][0][0]!='h': c['i'].append(it(n,t)); n=''
        else: c['i'][-1]['b'].append(['p',t])
    return [('שמחת הנפש',ch)]
def saba():
    e=ev('saba'); o=[]; 
    for k,t in e:
        if k=='h1': continue
        if k=='h2': o.append({'t':nk(t),'i':[]}); continue
        o and o[-1]['i'].append(it('',t))
    return [('ישראל סבא',[c for c in o if c['i'] and 'תכן ענינים' not in c['t']])]
WW=lambda ch,c1,i='קטעים',i1='קטע',nx=None,pv=None,sec='חלקים',s1='חלק':{"group":"","sections":sec,"section":s1,"chapters":ch,"chapterOne":c1,"items":i,"item":i1,"next":nx,"prev":pv}
CR='הטקסט: ספריית "אור ברסלב" (or-breslev.co.il).'
B=[
 ('Anash Chochma','חכמה ותבונה','חָכְמָה וּתְבוּנָה','רַבִּי אַבְרָהָם בֶּן רַבִּי נַחְמָן מִטּוּלְטְשִׁין','בֵּאוּרִים וּרְמָזִים עַל סִפּוּרֵי מַעֲשִׂיּוֹת','stars','biur','סימנים',WW('סימנים','סימן אחד','אותיות','אות','הסימן הבא','הסימן הקודם'),chochma,{}),
 ('Anash Nativ Tzadik','נתיב צדיק','נְתִיב צַדִּיק','רַבִּי נָתָן בְּרַבִּי יְהוּדָה מִטְּבֶרְיָה זצ"ל','מִכְתָּבִים מֵאֶרֶץ הַקֹּדֶשׁ','springs','lh','מכתבים',WW('מכתבים','מכתב אחד','קטעים','קטע','המכתב הבא','המכתב הקודם'),nativ,{"tab":"mikh"}),
 ('Anash Gidulei Hanachal','גידולי הנחל','גִּדּוּלֵי הַנַּחַל','לִקֵּט וְסִדֵּר: ר׳ נֹחַ הַלֵּוִי שְׁטֶרְנְפֶלְד','תּוֹלְדוֹת תַּלְמִידֵי רַבֵּנוּ וְתַלְמִידֵי תַלְמִידָיו לְפִי א״ב','field','chayei','ערכים',WW('ערכים','ערך אחד','קטעים','קטע','הערך הבא','הערך הקודם'),gidulei,{}),
 ('Anash Sichat Hanefesh','שיחת הנפש','שִׂיחַת הַנֶּפֶשׁ','לִקּוּט מִסֵּפֶר לִקּוּטֵי הֲלָכוֹת','עַל הִתְבּוֹדְדוּת וְשִׂיחָה בֵּינוֹ לְבֵין קוֹנוֹ','dawn','etzot','אותיות',WW('אותיות','אות אחת','קטעים','קטע','האות הבאה','האות הקודמת'),sichat,{}),
 ('Anash Simchat Hanefesh','שמחת הנפש','שִׂמְחַת הַנֶּפֶשׁ','לִקּוּט מִסִּפְרֵי רַבֵּנוּ וְתַלְמִידָיו','מַאֲמָרִים וְעֵצוֹת לִהְיוֹת בְּשִׂמְחָה תָּמִיד','sky','etzot','מאמרים',WW('מאמרים','מאמר אחד','אותיות','אות','המאמר הבא','המאמר הקודם'),simchat,{}),
]
if '--gidulei' not in sys.argv: B=[b for b in B if b[0]!='Anash Gidulei Hanachal']
if '--saba' in sys.argv: B.append(('Anash Yisrael Saba','ישראל סבא','יִשְׂרָאֵל סַבָּא','רַבִּי יִשְׂרָאֵל דֹּב אוֹדֶסֶר זצ"ל','שִׂיחוֹת וְסִפּוּרִים','jerusalem','chayei','שיחות',WW('שיחות','שיחה אחת','קטעים','קטע','השיחה הבאה','השיחה הקודמת'),saba,{}))
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1)); ex={b['mkey']:i for i,b in enumerate(c['books']) if b and b.get('mkey')}
for mkey,t,nq,au,tag,bg,art,pl,wr,fn_,xt in B:
    S=fn_(); S[-1][1][-1]['i'].append(json.loads(json.dumps(END))); vi=ex.get(mkey)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    secs=[{'id':'v%dg%d'%(vi,i),'short':a,'g':'V%d'%vi,'c':[x for x in q if x['i']]} for i,(a,q) in enumerate(S)]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    c['books'][vi]=dict({"title":t,"titleNiqud":nq,"author":au,"tag":tag,"pre2":"סֵפֶר","heroSize":38,"bg":bg,"heroArt":art,"planWord":pl,"cat":"anash","credit":CR,"words":wr,"mkey":mkey},**xt)
    c['groups'][vi]=t; urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    w=[len(re.sub('<[^>]+>','',' '.join(b[1] for i in h['i'] for b in i['b'])).split()) for x in secs for h in x['c']]
    print(vi,t,'חלקים',len(secs),'פרקים',len(w),'מילים',sum(w),'פרק גדול',max(w)); print('   ',[nk(h['t']) for x in secs for h in x['c']][:14],'...',[nk(h['t']) for x in secs for h in x['c']][-4:])
print('כותרות שלא זווגו',MISS)
# לשונית מכתבים: נתיב צדיק ואב"י הנחל עוברים אליה; עלים לתרופה מופיע גם בה וגם בספרי רבי נתן
for b in c['books']:
    if b and b['title']=='אב"י הנחל': b['tab']='mikh'
    if b and b['title']=='עלים לתרופה': b['also']='mikh'
T=c['libTabs']; ids=[x['id'] for x in T]
if 'mikh' not in ids: T.insert(ids.index('anash')+1,{"id":"mikh","t":"מכתבי אנשי שלומנו"})
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('vols',len(c['books']))
