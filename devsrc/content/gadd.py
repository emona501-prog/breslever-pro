# תוספת ל"מעשיות הגמרא" (v222g12) ישירות מנוסח האפליקציה (בלי קבצי המקור של gbuild.py). מוסיף בסוף – כדי לא לשנות מזהים קיימים; רץ שוב = מעדכן לפי כותרת.
# gst2/*.py: ST=[dict(t, m, a='ci.gi.pi', b='ci.gi.pi', he=[תרגום לכל פסקה, '' = עברית], sum=תקציר, s=תחילת הקטע)]
import json,glob,hashlib,os,re
HERE=os.path.dirname(os.path.abspath(__file__)); W='/home/claude/breslever-pro/www/data/'; SH='/home/claude/breslever-pro/devsrc/shell.html'
src=open(HERE+'/bmbuild.py',encoding='utf-8').read(); i=src.index('import json'); exec(src[i:src.index('MI = []')]); j=src.index('NK = '); exec(src[j:src.index('def build(')])
ST=[]
for f in sorted(glob.glob(HERE+'/gst2/*.py')): ns={}; exec(open(f,encoding='utf-8').read(),ns); ST+=ns['ST']
F=glob.glob(W+'b222_V222.*.json')[0]; d=json.load(open(F,encoding='utf-8')); G=[x for x in d if x['id']=='v222g12'][0]
st=json.load(open(W+'stories.json',encoding='utf-8')); g=[x for x in st['g'] if x['id']=='gemara'][0]
GV=dict(zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400]))
ORDT=[cfg['books'][VI[m]]['title'] for m in ORD]
def key(s):
    m=re.match(r'(מסכת .*?) · דף ([א-ת]+) ע״(.)',s); return (ORDT.index(m.group(1)),sum(GV[c] for c in m.group(2))*2+(m.group(3)=='ב'))
for S in ST:
    vi,C,title=book(S['m']); a=tuple(map(int,S['a'].split('.'))); b=tuple(map(int,S['b'].split('.'))); ci,gi,pi=a; seg=[]
    while True:
        x=C[ci]['i'][gi]['b'][pi]
        if x[0]=='p': seg.append((plain_html(x[1]),'v%dg0.%d.%d'%(vi,ci,gi)))
        if (ci,gi,pi)==b: break
        pi+=1; assert len(seg)<40
        if pi>=len(C[ci]['i'][gi]['b']): gi+=1;pi=0
        if gi>=len(C[ci]['i']): ci+=1;gi=0
    assert len(seg)==len(S['he']),(S['t'],len(seg),[x[0][:40] for x in seg])
    daf=re.sub('[\u0591-\u05C7]','',C[a[0]]['t']).replace('׳','').replace('דף ',''); m=re.match(r'(.*) ע״(.)',daf); src_='%s · דף %s ע״%s'%(title,re.sub('[^א-ת]','',m.group(1)),m.group(2))
    I=[]
    for k,((tx,sl),h) in enumerate(zip(seg,S['he'])):
        if k==0 and S.get('s'): tx=tx[re.search(rx(S['s']),tx).start():]
        if h: tx+=' <small>('+h+')</small>'
        B=[['p',tx]]
        if k==0: B=[['h','<small>'+src_+'</small>'],['fold','<p>'+S['sum']+'</p>','ביאור']]+B
        I.append({'n':'','b':B,'sl':sl})
    I.append({'n':'','b':[['go','📖 למקור בגמרא','v%dg0.%d.%d'%(vi,a[0],a[1])]]})
    n=[k for k,c in enumerate(G['c']) if c['t']==S['t']]
    if n: ci_=n[0]; G['c'][ci_]={'t':S['t'],'i':I}
    else: ci_=len(G['c']); G['c'].append({'t':S['t'],'i':I})
    g['items']=[x for x in g['items'] if x['t']!=S['t']]+[{'t':S['t'],'k':'מעשה','s':src_,'id':'v222g12.%d.0'%ci_}]
g['items']=[x for x in g['items'] if x['t']!='רבי מאיר עושה שלום – השטן שיצא מהבית'] # כפילות
g['items'].sort(key=lambda x:key(x['s']))
js=json.dumps(d,ensure_ascii=False,separators=(',',':')); fn='b222_V222.'+hashlib.md5(js.encode()).hexdigest()[:10]+'.json'
open(W+fn,'w',encoding='utf-8').write(js)
if os.path.basename(F)!=fn: os.remove(F)
s=open(SH,encoding='utf-8').read(); open(SH,'w',encoding='utf-8').write(s.replace(os.path.basename(F),fn))
json.dump(st,open(W+'stories.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(fn,len(G['c']),len(g['items']))
