# ספרי הדורות (סדר הדורות, אגרת רב שרירא גאון, שם הגדולים) + חפץ חיים עם באר מים חיים
# שימוש: python3 gen_dorot.py <תיקיית קבצי JSON>
import json,re,glob,os,sys,hashlib,html
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=sys.argv[1]
W='/home/claude/breslever-pro/www/'; SH='/home/claude/breslever-pro/devsrc/shell.html'
g=open(os.path.join(HERE,'gen_midrash.py'),encoding='utf-8').read()
def pick(a,b): i=g.index(a); exec(compile(g[i:g.index(b,i)],'gm','exec'),globals())
pick('def heb(n)','def flat(x)'); pick('def W_(','def generic(')
_com=com
FN=re.compile(r'<sup[^>]*>[^<]*</sup>\s*<i class="footnote">(.*?)</i>(?!</)',re.S)
def paras(x):
    o=[]
    for t in flat(x):
        t=t.replace('\ufeff','').replace('\u200b','').replace('\u200f',''); t=re.sub(r'<i data-[^>]*></i>','',t)
        notes=FN.findall(t); t=FN.sub('*',t); assert 'footnote' not in t,t[:200]
        for q in cut(_com(t)):
            q=re.sub(r'(<br>\s*)+$','',re.sub(r'^(\s*<br>)+','',q)).strip()
            if q: o.append(q)
        for n in notes:   # הגה"ה של המחבר – נשארת, באות קטנה
            n=_com(n)
            for q in cut(n): o.append('<small>* '+re.sub('</?small>','',q)+'</small>')
    return o
def flat(x):
    if isinstance(x,str): return [x] if x.strip() else []
    if isinstance(x,dict): x=list(x.values())
    return [z for y in x for z in flat(y)] if isinstance(x,list) else []
def load(en): return json.load(open(os.path.join(SRC,'_'+en+'.json'),encoding='utf-8'))['text']
def item(u,n=''):
    ps=paras(u); return {'n':n,'b':[['p',p] for p in ps]} if ps else None
def ch(t,units,num=False):
    its=[x for x in (item(u,heb(k+1) if num else '') for k,u in enumerate(units)) if x]
    return {'t':t,'i':its} if its else None
def sec(n,c): return {'short':n,'c':[x for x in c if x]}
strip=lambda t:re.sub('[\u0591-\u05C7]','',re.sub('<[^>]+>','',t))
ABC='אבגדהוזחטיכלמנסעפצקרשת'
TIT=set("""ר' רב רבי רבינו רבנו רבן רבה מר מ' הרב הר"ר ה"ר הג"מ הגאון מהר"ר מהר"י מוהר"ר מו"ה הרבינו ס' ספר הר' בר בן בר' רבנא המלך""".split())
def letters(L):   # כל ערך → אות, בסדר עולה (הספר מסודר לפי א"ב)
    C=[]
    for x in L:
        w=[y.strip('()[],.:;"') if y not in TIT else y for y in re.sub(r'^[\s(\[]+','',strip(' '.join(flat(x)))).split()[:6]]
        c=[y for y in w if y and y not in TIT]; a=c[0][0] if c else ''; b=w[0][0] if w and w[0] else ''
        C.append((a,b))
    n=len(L); INF=10**9; best=[0]*22; P=[]
    for a,b in C:
        nb=[];pr=[];m=INF;mi=0
        for l in range(22):
            if best[l]<m: m=best[l];mi=l
            nb.append(m+(0 if a==ABC[l] else .5 if b==ABC[l] else 1)); pr.append(mi)
        P.append(pr); best=nb
    l=min(range(22),key=lambda i:best[i]); out=[0]*n
    print('   אי־התאמות:',min(best),'מתוך',n)
    for i in range(n-1,-1,-1): out[i]=l; l=P[i][l]
    return out
def name(x):
    f=' '.join(flat(x)); m=re.search('<b>(.*?)</b>',f); t=strip(m.group(1) if m else f); return ' '.join(re.sub(r'[()\[\]:]','',t).split()[:3]).strip(' .,')
def byletter(L,mx=40000,ow='אות '):
    lt=letters(L); o=[]
    for l in range(22):
        X=[x for x,k in zip(L,lt) if k==l]
        if not X: continue
        parts=[[]];sz=0
        for x in X:
            s=sum(map(len,flat(x)))
            if parts[-1] and sz+s>mx: parts.append([]);sz=0
            parts[-1].append(x);sz+=s
        for k,p in enumerate(parts):
            o.append(ch(ow+ABC[l]+'׳'+('' if len(parts)==1 else ' · '+name(p[0])+' – '+name(p[-1])),p))
    return o
def dorot():
    T=load('Seder HaDorot'); A=T['Almanac']; o=[sec('הקדמת המחבר',[ch('הַקְדָּמָה',T['Introduction'])])]
    N=['הראשון','השני','השלישי','הרביעי','החמישי','השישי']; Y=A['']
    lab=lambda y:'אֶלֶף' if y==1000 else gr(heb(y))
    for e in range(6):
        cs=[]
        for k in range(10):
            its=[x for x in (item(Y[y-1],'אלף' if y%1000==0 else heb(y%1000)) for y in range(e*1000+k*100+1,e*1000+k*100+101) if y<=len(Y)) if x]
            if its: cs.append({'t':'שָׁנִים '+lab(k*100+1)+' – '+lab(k*100+100),'i':its})
        o.append(sec('ימות עולם · האלף '+N[e],cs))
    o.append(sec('סדר תנאים ואמוראים',byletter(T['Tanaim and Amoraim'])))
    o.append(sec('שמות המחברים',byletter(T['Authors'])))
    o.append(sec('שמות הספרים',byletter(T['Compositions'])))
    o.append(sec('מפתח לימות עולם',byletter(A['Index'])))
    o.append(sec('הגהות המחבר על הש"ס',[ch('הַגָּהוֹת',T['Haggahot'])]))
    return o
def shrira():
    T=load('Epistle of Rav Sherira Gaon'); return [sec('אגרת רב שרירא גאון',[ch('חֵלֶק '+gr(heb(i+1)),x) for i,x in enumerate(T)])]
def shg():
    T=load('Shem HaGedolim'); c=[]
    for (k,v),l in zip(T.items(),ABC):
        L=v[''] if isinstance(v,dict) else v; parts=[[]];sz=0
        for x in L:
            s=sum(map(len,flat(x)))
            if parts[-1] and sz+s>40000: parts.append([]);sz=0
            parts[-1].append(x);sz+=s
        for i,p in enumerate(parts): c.append(ch('מַעֲרֶכֶת '+l+'׳'+('' if len(parts)==1 else ' · חֵלֶק '+gr(heb(i+1))),p))
        if isinstance(v,dict) and v.get('Kuntres Acharon'): c.append(ch('קֻנְטְרֵס אַחֲרוֹן – אות '+l+'׳',v['Kuntres Acharon']))
    return [sec('שם הגדולים · מערכת ספרים',c)]
def cc():
    T=load('Chafetz Chaim-Chof'); M=load("Be'er Mayim Chaim on Chafetz Chaim-Be'e"); S=[];MG={}
    def add(si,ci,units,com_,num=True):
        its=[]
        for k,u in enumerate(units):
            it=item(u,heb(k+1) if num else '')
            if not it: continue
            m=paras(com_[k]) if com_ and k<len(com_) else []
            if m: MG['%d.%d.%d'%(si,ci,len(its))]=[[0,'<br>'.join(m)]]
            its.append(it)
        if com_ and len(com_)>len(units): assert not flat(com_[len(units):])
        return its
    S.append(sec('הקדמת החפץ חיים',[ch('הַקְדָּמָה',T['Preface'])]))
    k='Introduction to the Laws of the Prohibition of Lashon Hara and Rechilut'; c=[]
    for a,t in (('Opening Comments','פְּתִיחָה'),('Negative Commandments','לָאוִין'),('Positive Commandments','עֲשִׂין'),('Curses','אֲרוּרִין')):
        c.append({'t':t,'i':add(1,len(c),T[k][a],M[k][a],a!='Opening Comments')})
    S.append(sec('פתיחה – הלאוין והעשין',c))
    for si,(k,t) in enumerate((('Part One, The Prohibition Against Lashon Hara','חלק א – הלכות לשון הרע'),('Part Two, The Prohibition Against Rechilut','חלק ב – הלכות רכילות')),2):
        c=[]
        for i,(p,v) in enumerate(T[k].items()):
            pre=[x for x in [item(v['Opening Comments'])] if x]; its=add(si,i,v[''],M[k][p][''])
            if pre:   # פתיחת הכלל – קטע ראשון בלי מספר
                for q in sorted([x for x in MG if x.startswith('%d.%d.'%(si,i))],key=lambda x:-int(x.split('.')[2])):
                    MG['%d.%d.%d'%(si,i,int(q.split('.')[2])+1)]=MG.pop(q)
            c.append({'t':'כְּלָל '+gr(heb(i+1)),'i':pre+its})
        S.append(sec(t,c))
    c=[]
    for i,(p,v) in enumerate(T['Illustrations'].items()): c.append({'t':'צִיּוּר '+gr(heb(i+1)),'i':add(4,i,v,M['Illustrations'].get(p),False)})
    S.append(sec('ציורים למעשה',c))
    S.append(sec('תשובות ומקורות',[ch(t,T[k]) for k,t in (('Responsa of the Chavot Yair','תְּשׁוּבַת חַוֹּת יָאִיר'),('Responsa of the Maharik','תְּשׁוּבַת מַהֲרִי"ק'),('Responsa of the Maharik Siman 129','תְּשׁוּבַת מַהֲרִי"ק סִימָן קכ"ט'),("Aliyot d'Rabeinu Yonah, from the Shitah Mekubetzet",'עֲלִיּוֹת רַבֵּנוּ יוֹנָה'))]))
    a=sum(len(strip(x)) for x in flat(M)); b=sum(len(strip(v[0][1])) for v in MG.values()); print('   באר מים חיים: אותיות במקור',a,'נכנסו',b)
    return S,{'n':['באר מים חיים'],'c':MG}
PR=W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'); LT=dict(PR,sections='חלקים',section='חלק',items='ערכים',item='ערך'); KL=dict(PR,chapters='כללים',chapterOne='כלל אחד',next='הכלל הבא',prev='הכלל הקודם',items='סעיפים',item='סעיף')
B=[('Seder HaDorot','סדר הדורות','סֵדֶר הַדּוֹרוֹת','רַבִּי יְחִיאֵל הַיילְפְּרִין מִמִּינְסְק','תּוֹלְדוֹת הַדּוֹרוֹת','dorot',LT,'פרקים',dorot,3301,'הטקסט: דפוס ורשה תרל"ח–תרמ"ב, מתוך מאגר ספריא (Sefaria).'),
 ('Sherira','אגרת רב שרירא גאון','אִגֶּרֶת רַב שְׁרִירָא גָּאוֹן','רַב שְׁרִירָא גָּאוֹן','סֵדֶר כְּתִיבַת הַמִּשְׁנָה וְהַתַּלְמוּד','dorot',PR,'קטעים',shrira,3302,'הטקסט: "סדר החכמים", אוקספורד תרמ"ח, נחלת הכלל, מתוך מאגר ספריא (Sefaria).'),
 ('Shem HaGedolim','שם הגדולים – מערכת ספרים','שֵׁם הַגְּדוֹלִים','הַחִידָ"א – רַבִּי חַיִּים יוֹסֵף דָּוִד אֲזוּלַאי','מַעֲרֶכֶת סְפָרִים','dorot',LT,'ערכים',shg,3303,'הטקסט: דפוס פודגורזה תרס"ה, ויקיטקסט, נחלת הכלל, מתוך מאגר ספריא (Sefaria).'),
 ('Chafetz Chaim','חפץ חיים – הלכות לשון הרע','חָפֵץ חַיִּים','רַבִּי יִשְׂרָאֵל מֵאִיר הַכֹּהֵן מֵרָאדִין','עִם בְּאֵר מַיִם חַיִּים','sa',KL,'כללים',cc,2901,'הטקסט: ויקיטקסט, רישיון CC BY-SA, מתוך מאגר ספריא (Sefaria).')]
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
ex={b['mkey']:i for i,b in enumerate(c['books']) if b and b.get('mkey')}
for mk,t,nq,au,tg,cat,wr,pl,fn_,od,cr in B:
    print(t); mkey='Dorot '+mk; r=fn_(); secs,mg=r if isinstance(r,tuple) else (r,None); vi=ex.get(mkey)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    secs=[{'id':'v%dg%d'%(vi,i),'short':x['short'],'g':'V%d'%vi,'c':x['c']} for i,x in enumerate(secs)]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi)+glob.glob(W+'data/mg/V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js)
    cf={"title":t,"titleNiqud":nq,"author":au,"tag":tg,"pre2":"","heroSize":38,"bg":"jerusalem" if cat=='sa' else "sky","heroArt":"even" if cat=='sa' else "torah","planWord":pl,"cat":cat,"credit":cr,"words":wr,"ord":od,"mkey":mkey}
    if mg:
        mj=json.dumps(mg,ensure_ascii=False,separators=(',',':')); mf='mg/V%d.%s.json'%(vi,hashlib.md5(mj.encode()).hexdigest()[:8]); open(W+'data/'+mf,'w',encoding='utf-8').write(mj); cf['mg']=mf
    c['books'][vi]=cf; c['groups'][vi]=t; urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    J=' '.join(b[1] for x in secs for h in x['c'] for i in h['i'] for b in i['b'])
    print('  ',vi,'חלקים',len(secs),'פרקים',sum(len(x['c']) for x in secs),'קטעים',sum(len(h['i']) for x in secs for h in x['c']),'אותיות',len(strip(J)),'פרק גדול',max(sum(len(b[1]) for i in h['i'] for b in i['b']) for x in secs for h in x['c']),'תגיות',set(re.findall('<[^>]+>',J)))
    for x in secs: print('     ',x['short'],'|',[h['t'] for h in x['c']][:9],len(x['c']))
T=c['libTabs']
if not any(x['id']=='dorot' for x in T): T.insert([x['id'] for x in T].index('midrash')+1,{"id":"dorot","t":"ספרי הדורות"})
for x in T:
    if x['id']=='sa': x['t']='שולחן ערוך והלכה'
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print('vols',len(c['books']))
