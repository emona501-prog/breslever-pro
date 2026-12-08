# קבוצות סיפורים נוספות מספריא (נחלת הכלל) → ספר V222 + stories.json
import json,glob,hashlib,os,re,sys,importlib
sys.path.insert(0,'/home/claude/xst')
W='/home/claude/breslever-pro/www/data/'
def clean(h):
    h=re.sub(r'<(?!/?(b|small|i|br)\b)[^>]*>','',h)
    return re.sub(r'\s+',' ',h).strip()
def plain(h): return re.sub(r'<[^>]+>','',h)
def head(h,n=7):
    w=plain(h).replace('(','').replace(')','').split()
    return ' '.join(w[:n])+'…'
GROUPS=[]
for f in sorted(glob.glob('/home/claude/xst/x_*.py')):
    GROUPS+=importlib.import_module(os.path.basename(f)[:-3]).GROUPS
F=glob.glob(W+'b222_V222.*.json')[0]
d=json.load(open(F))
st=json.load(open(W+'stories.json'))
ids={G['gid'] for G in GROUPS}
d=[s for s in d if s['id'] not in {'v222'+G['sec'] for G in GROUPS}]
st['g']=[g for g in st['g'] if g['id'] not in ids]
for G in GROUPS:
    chs=[];items=[]
    for k,S in enumerate(G['stories']):
        b=[['h','<small>'+S['src']+'</small>']]
        if S.get('sum'): b+=[['p','<b>המעשה בקצרה:</b> '+S['sum']],['h','<small>לשון המקור:</small>']]
        I=[{'n':'','b':b+[['p',clean(S['ps'][0])]]}]+[{'n':'','b':[['p',clean(p)]]} for p in S['ps'][1:] if clean(p)]
        t=S.get('t') or (S['lab']+' · '+head(S['ps'][0]))
        chs.append({'t':t,'i':I})
        items.append({'t':t,'k':S.get('k','מעשה'),'s':S['src'],'id':'v222%s.%d.0'%(G['sec'],k)})
    d.append({'id':'v222'+G['sec'],'short':G['t'],'name':'','g':'V222','c':chs})
    g={'id':G['gid'],'t':G['t'],'sub':G['sub'],'items':items}
    if G.get('kun'): g['kun']=1
    ids_=[x['id'] for x in st['g']]
    at=ids_.index(G['after'])+1 if G.get('after') in ids_ else len(st['g'])
    st['g'].insert(at,g)
    print(G['t'],len(items))
js=json.dumps(d,ensure_ascii=False,separators=(',',':'))
fn='b222_V222.'+hashlib.md5(js.encode()).hexdigest()[:10]+'.json'
open(W+fn,'w').write(js)
if os.path.basename(F)!=fn: os.remove(F)
p='/home/claude/breslever-pro/devsrc/shell.html';s=open(p).read();s=s.replace(os.path.basename(F),fn);open(p,'w').write(s)
json.dump(st,open(W+'stories.json','w'),ensure_ascii=False,separators=(',',':'))
print(fn)
