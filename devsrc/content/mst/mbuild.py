# מעשיות המדרשים → קבוצה בלשונית הסיפורים (V222, v222g13). הטקסט נחתך מילה במילה מספרי המדרש שבאפליקציה.
import json,glob,hashlib,os,re,sys,importlib
sys.path.insert(0,'/home/claude/mst')
from m import V,pl
ST=[]
for f in sorted(glob.glob('/home/claude/mst/mst*.py'),key=lambda f:int(re.search(r'mst(\d+)',f).group(1))): ST+=importlib.import_module(os.path.basename(f)[:-3]).ST
ST.sort(key=lambda S:(S["v"],S.get("at") or S["items"][0]))
sh=open('/home/claude/breslever-pro/devsrc/shell.html',encoding='utf-8').read()
cfg=json.loads(re.search(r'id="bookcfg">(.*?)</script>',sh,re.S).group(1))
NK='[\u0591-\u05C7]*'
def pmap(h):
    # טקסט פשוט (בלי תגיות וניקוד) + מיקום כל תו במקור
    out=[];pos=[];i=0
    while i<len(h):
        c=h[i]
        if c=='<':
            j=h.index('>',i); i=j+1; continue
        if '\u0591'<=c<='\u05C7': i+=1; continue
        out.append(c);pos.append(i);i+=1
    return ''.join(out),pos
def anc(p): return re.sub(r'\\?\s+',r'\\s+',re.escape(p))
def cutstory(S):
    si,ci,ii=S['at']; ch=V(S['v'])[si]['c'][ci]
    h=' '.join(ch['i'][k]['b'][0][1] for k in range(ii,S.get('to',ii)+1))
    P,pos=pmap(h)
    m1=re.search(anc(S['a']),P); assert m1,('start',S['t'])
    m2=re.search(anc(S['b']),P[m1.start():]); assert m2,('end',S['t'])
    a=pos[m1.start()]; e=m1.start()+m2.end(); b=pos[e] if e<len(pos) else len(h)
    # לא לחתוך באמצע <small>(…)</small> שקודם לתחילה
    t=h[a:b].strip()
    for tg in ('small','b'):
        if t.count('<%s>'%tg)>t.count('</%s>'%tg): t+='</%s>'%tg
        if t.count('</%s>'%tg)>t.count('<%s>'%tg): t='<%s>'%tg+t
    return t,ch
def paras(t,mx=420):
    parts=re.split(r'(?<=[.])\s+(?![^<]*>)',t); out=[];cur=''
    for p in parts:
        if cur and len(pl(cur))+len(pl(p))>mx: out.append(cur);cur=p
        else: cur=(cur+' '+p) if cur else p
    if cur: out.append(cur)
    # פסקה שנשארה ארוכה מאוד (בלי נקודות) – לחתוך בפסיק
    res=[]
    for o in out:
        if len(pl(o))>mx*2:
            cur=''
            for p in re.split(r'(?<=,)\s+(?![^<]*>)(?![^(]*\))',o):
                if cur and len(pl(cur))+len(pl(p))>mx: res.append(cur);cur=p
                else: cur=(cur+' '+p) if cur else p
            if cur: res.append(cur)
        else: res.append(o)
    fix=[];carry=''
    for o in res:
        o=carry+o;carry=''
        for tg in ('b','small'):
            if o.count('<%s>'%tg)>o.count('</%s>'%tg): o+='</%s>'%tg;carry+='<%s>'%tg
        fix.append(o)
    return fix
chs=[];items=[]
for S in ST:
    if S.get('items'):
        S['at']=S['items'][0]; ch=V(S['v'])[S['at'][0]]['c'][S['at'][1]]
        ps=[V(S['v'])[x[0]]['c'][x[1]]['i'][x[2]]['b'][0][1] for x in S['items']]; t=' '.join(ps)
        if S.get('chname'): ch={'t':S['chname']}
    else:
        t,ch=cutstory(S); ps=paras(t)
    gls=dict(S.get('gl') or {})
    def gloss(tx):
        for w in sorted(gls,key=len,reverse=True):
            pat='(?<![א-ת])'+(r'[,.:;]?\s+').join(NK.join(map(re.escape,part))+NK for part in w.split())+'(?![א-ת\u0591-\u05C7])'
            m=re.search(pat,tx)
            if m and '<' not in tx[m.start():m.end()]:
                e=m.end()
                tx=tx[:e]+' <small>('+gls.pop(w)+')</small>'+tx[e:]
        return tx
    ps=[gloss(p) for p in ps]
    if gls: print('  !! gloss not placed:',S['t'],list(gls))
    b=cfg['books'][S['v']]; src=b['title']+' · '+re.sub('[\u0591-\u05C7]','',(V(S['v'])[S['at'][0]]['short']+' · ' if len(V(S['v']))>1 else '')+ch['t'])
    I=[]
    for k,p in enumerate(ps):
        bl=[['p',p]]
        if k==0: bl=[['h','<small>'+src+'</small>']]+([['fold',''.join('<p>'+x+'</p>' for x in S['he']),'ביאור']] if S.get('he') else [])+bl
        I.append({'n':'','b':bl})
    I.append({'n':'','b':[['go','📖 למקור במדרש','v%dg%d.%d.%d'%(S['v'],*S['at'])]]})
    ci=len(chs); chs.append({'t':S['t'],'i':I}); items.append({'t':S['t'],'k':'מעשה','s':src,'id':'v222g13.%d.0'%ci})
    print(S['t'],'|',len(ps),'פסקאות',len(pl(t)),'תווים')
if '--dry' in sys.argv:
    for c in chs[-int(sys.argv[sys.argv.index('--dry')+1]):]:
        print('=====',c['t'])
        for it in c['i']: print('  ·',pl(' '.join(x[1] for x in it['b'] if x[0]=='p')))
    sys.exit()
W='/home/claude/breslever-pro/www/data/'
F=glob.glob(W+'b222_V222.*.json')[0]
d=json.load(open(F)); d=[s for s in d if s['id']!='v222g13']
d.append({'id':'v222g13','short':'מעשיות המדרשים','name':'','g':'V222','c':chs})
js=json.dumps(d,ensure_ascii=False,separators=(',',':'))
fn='b222_V222.'+hashlib.md5(js.encode()).hexdigest()[:10]+'.json'
open(W+fn,'w').write(js)
if os.path.basename(F)!=fn: os.remove(F)
for p in ('/home/claude/breslever-pro/devsrc/shell.html',):
    s=open(p,encoding='utf-8').read();s=s.replace(os.path.basename(F),fn);open(p,'w',encoding='utf-8').write(s)
st=json.load(open(W+'stories.json'))
st['g']=[g for g in st['g'] if g['id']!='midrash']
gi=[g['id'] for g in st['g']].index('gemara')
st['g'].insert(gi+1,{'id':'midrash','t':'מעשיות המדרשים','sub':'מעשיות ומשלים ממדרשי חז"ל – כלשון המדרש, עם ביאור','items':items})
json.dump(st,open(W+'stories.json','w'),ensure_ascii=False,separators=(',',':'))
print('stories',len(items),fn)
