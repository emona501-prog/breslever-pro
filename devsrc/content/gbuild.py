import json,glob,hashlib,os,re,sys,html
sys.path.insert(0,'/home/claude/breslever-pro/devsrc/content')
from g import L
import glob as _g,importlib
ST=[]
for _f in sorted(_g.glob('/home/claude/gst/st*.py'),key=lambda f:int(re.search(r'st(\d+)',f).group(1))): ST+=importlib.import_module(os.path.basename(_f)[:-3]).ST
ORD=['Berakhot','Shabbat','Eruvin','Pesachim','Rosh_Hashanah','Yoma','Sukkah','Beitzah','Taanit','Megillah','Moed_Katan','Chagigah','Yevamot','Ketubot','Nedarim','Nazir','Sotah','Gittin','Kiddushin','Bava_Kamma','Bava_Metzia','Bava_Batra','Sanhedrin','Makkot','Shevuot','Avodah_Zarah','Horayot','Zevachim','Menachot','Chullin','Bekhorot','Arakhin','Temurah','Keritot','Meilah','Tamid','Niddah']
def heb(n):
    s=''
    for v,c in ((100,'ק'),):
        while n>=v: s+=c; n-=v
    if n==15: return s+'טו'
    if n==16: return s+'טז'
    for v,c in ((90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')):
        while n>=v: s+=c; n-=v
    return s
def com(t):
    t=re.sub(r'</?(big|strong)>','',t); t=re.sub(r'<[^>]+>','',t)
    return re.sub(r'\s+',' ',html.escape(html.unescape(t),quote=False)).strip()
sh=open('/home/claude/breslever-pro/devsrc/shell.html').read()
cfg=json.loads(re.search(r'id="bookcfg">(.*?)</script>',sh,re.S).group(1))
VI={b['mkey'][6:].replace(' ','_'):i for i,b in enumerate(cfg['books']) if b and str(b.get('mkey','')).startswith('Bavli ')}
chs=[];items=[];keys=[]
for S in ST:
    D=L(S['m']);g=D['gemara'];x,i=S['a'];segs=[]
    while True:
        segs.append(g[x][i])
        if (x,i)==S['b']: break
        i+=1
        if i>=len(g[x]): x+=1;i=0
    assert len(segs)==len(S['he']),(S['t'],len(segs),len(S['he']))
    ax=S['a'][0]
    src='מסכת %s · דף %s ע״%s'%(D['he'],heb(ax//2+1),'א' if ax%2==0 else 'ב')
    ci_g=sum(1 for q in g[:ax] if q)
    AR=re.compile(r'(?<![א-ת])[וד]?(איזיל|איקום|ניחא|ליך|נפקא|עייליה|לבי|נפשיה|דאתי|היינו|האי|בינן|יהבתיה|בעינן|אפילו הכי|קליה|סליק|קוטרא|ניהלייהו|שפיל|עלויהו|אבבא|הוה|הוו|הוי|ליה|לה|להו|קא|ההוא|ההיא|הנהו|אזל|אזלי|אתא|אתו|מאי|הכי|אנא|ביה|חד|חדא|נמי|איכא|לגביה|אמרי|השתא|היכא|בעא|יהב|יהבי|כי|אי|דלא|לא|מר|גברא|יומא|זימנא|אמאי|הדר|חזא|חזייה|שמע|נפק|עייל|יתיב|קם|בהדיה|מיניה|עליה|דידן|תרי|תלת|טובא|רחמי|עלמא|מיטרא|אבוה|בריה|דביתהו|היינו|אינשי|שקל|אשכח|אשכחיה|מטא|סליק|נחית)(?![א-ת])')
    from g import pl
    def isar(t):
        t=pl(t); w=t.split(); 
        n=len([m for m in AR.finditer(t) if m.group(1) not in ('לא','כי','לה','שמע','קם','על')])
        return n/max(1,len(w))>=0.07
    fl=[isar(x) for x in segs]
    if S.get('f'): fl=[c=='A' for c in S['f']]
    allar=all(fl)
    from gl import GL
    gls=dict(GL.get(S['t'],{})); gls.update(S.get('gl',{}))
    NK='[\u0591-\u05c7]*'
    def gloss(tx):
        for w in list(gls):
            pat='(?<![א-ת])'+'[\\s]+'.join(NK.join(map(re.escape,part))+NK for part in w.split())
            m=re.search(pat,tx)
            if m:
                tx=tx[:m.end()]+' <small>('+gls.pop(w)+')</small>'+tx[m.end():]
        return tx
    I=[]
    for k,(s,h) in enumerate(zip(segs,S['he'])):
        tx=com(s)
        if not fl[k]: tx=gloss(tx)
        if fl[k] and not allar: tx+=' <small>('+h+')</small>'
        b=[['p',tx]]
        if k==0:
            b=[['h','<small>'+src+'</small>']]+([['fold',''.join('<p>'+x+'</p>' for x in S['he'] if x),'ביאור']] if allar else [])+b
        I.append({'n':'','b':b})
    print(S['t'],''.join('A' if f else 'h' for f in fl))
    if gls: print('  !! gloss not placed:',list(gls))
    I.append({'n':'','b':[['go','📖 למקור בגמרא','v%dg0.%d.0'%(VI[S['m']],ci_g)]]})
    ci=len(chs); chs.append({'t':S['t'],'i':I}); items.append({'t':S['t'],'k':'מעשה','s':src,'id':'v222g12.%d.0'%ci}); keys.append((ORD.index(S['m']),S['a']))
W='/home/claude/breslever-pro/www/data/'
F=glob.glob(W+'b222_V222.*.json')[0]
d=json.load(open(F)); d=[s for s in d if s['id']!='v222g12']
d.append({'id':'v222g12','short':'מעשיות הגמרא','name':'','g':'V222','c':chs})
js=json.dumps(d,ensure_ascii=False,separators=(',',':'))
fn='b222_V222.'+hashlib.md5(js.encode()).hexdigest()[:10]+'.json'
open(W+fn,'w').write(js)
if os.path.basename(F)!=fn: os.remove(F)
p='/home/claude/breslever-pro/devsrc/shell.html';s=open(p).read();s=s.replace(os.path.basename(F),fn);open(p,'w').write(s)
items=[it for _,it in sorted(zip(keys,items),key=lambda z:z[0])]
st=json.load(open(W+'stories.json'))
zi=[g['id'] for g in st['g']].index('zohar')
st['g']=[g for g in st['g'] if g['id']!='gemara']
st['g'].insert(zi+1,{'id':'gemara','t':'מעשיות הגמרא','sub':'מעשיות מהתלמוד הבבלי – כלשון הגמרא, עם ביאור','items':items})
json.dump(st,open(W+'stories.json','w'),ensure_ascii=False,separators=(',',':'))
print(fn,len(items))
