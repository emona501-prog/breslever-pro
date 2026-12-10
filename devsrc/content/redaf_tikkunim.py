# תיקוני הזוהר (V60) והקדמת הזוהר (V120): חלוקת הפרקים לפי דפים (כל דף מתחיל בראש פרק), עם מיפוי מזהים ישן→חדש
import json,glob,re,sys,os,hashlib
sys.path.insert(0,'/home/claude/zst'); from upd_vol import write_vol
W='/home/claude/breslever-pro/www/'; SH='/home/claude/breslever-pro/devsrc/shell.html'
nq=lambda t: re.sub('[֑-ׇ]','',t)
RUNS={}; MAP={}
def short(t):
    t=t.strip()
    return t.split(' · ')[0] if t.startswith('תיקון') else t
def redo(v,tik):
    d=json.load(open(glob.glob(W+'data/b*_V%d.*.json'%v)[0],encoding='utf-8'))
    new=[]; runs=[]; cur=None; names=None
    for si,sc in enumerate(d):
        ns={k:sc[k] for k in sc if k!='c'}; ns['c']=[]; new.append(ns)
        for ci,ch in enumerate(sc['c']):
            for ii,it in enumerate(ch['i']):
                sl=[b for b in it['b'] if b[0]=='sl']
                m=sl and re.match(r"דף ([א-ת'\"״׳]+) ע",sl[0][1])
                daf=m and m.group(1).replace("'",'').replace('"','')
                if cur is None or (daf and daf!=cur['daf']):
                    # דף חדש: נפתח במדור הנוכחי
                    cur={'daf':daf or 'א','t':'','i':[],'names':[]}; ns['c'].append(cur); tgt=(len(new)-1,len(ns['c'])-1)
                it2=dict(it)
                if ii==0:
                    nm=short(ch['t'])
                    if nm not in cur['names']: cur['names'].append(nm)
                    if tik and cur['i']:   # תיקון שמתחיל באמצע דף – כותרת בתוך הדף
                        b=list(it['b']); k=1 if b and b[0][0]=='sl' else 0
                        it2['b']=b[:k]+[['h',ch['t']]]+b[k:]
                elif not cur['i'] and tik:
                    nm=short(ch['t'])
                    if nm not in cur['names']: cur['names'].append(nm)
                nid=(tgt[0],tgt[1],len(cur['i'])); cur['i'].append(it2)
                MAP['v%dg%d.%d.%d'%(v,si,ci,ii)]='v%dg%d.%d.%d'%((v,)+nid)
                if runs and runs[-1][0]==(si,ci) and runs[-1][2][:2]==nid[:2] and runs[-1][1]+runs[-1][3]==ii: runs[-1][3]+=1
                else: runs.append([(si,ci),ii,nid,1])
    for ns in new:
        for c in ns['c']:
            nm=c.pop('names'); daf=c.pop('daf')
            if tik and nm and all(x.startswith('תיקון ') for x in nm): lab=nm[0] if len(nm)==1 else 'תיקונים '+nm[0][6:]+'–'+nm[-1][6:]
            else: lab=', '.join(nm[:2])+(' ועוד' if len(nm)>2 else '')
            c['t']='דף '+daf+((' · '+lab) if tik and nm else '')
    new=[ns for ns in new if ns['c']]
    assert len(new)==len(d),'section became empty'
    RUNS[v]=[[r[0][0],r[0][1],r[1],r[2][0],r[2][1],r[2][2],r[3]] for r in runs]
    print(v,'chapters',sum(len(s['c']) for s in d),'->',sum(len(s['c']) for s in new),'items',sum(len(c['i']) for s in new for c in s['c']),'runs',len(runs))
    print('  ',[c['t'] for c in new[min(4,len(new)-1)]['c'][:6]])
    return new
N60=redo(60,True); N120=redo(120,False)
if '--dry' in sys.argv: sys.exit()
write_vol(60,N60); write_vol(120,N120)
# תרגום
s=open(SH,encoding='utf-8').read(); ix=open(W+'index.html',encoding='utf-8').read()
for v in (60,120):
    f=glob.glob(W+'data/zh/V%d.*.json'%v)[0]; z=json.load(open(f,encoding='utf-8'))
    he={MAP['v%dg%s'%(v,k)].split('g')[1]:t for k,t in z['he'].items()}; assert len(he)==len(z['he'])
    js=json.dumps({'he':he},ensure_ascii=False,separators=(',',':')); fn='zh/V%d.%s.json'%(v,hashlib.md5(js.encode()).hexdigest()[:8])
    old='zh/'+os.path.basename(f); os.remove(f); open(W+'data/'+fn,'w',encoding='utf-8').write(js)
    assert old in s; s=s.replace(old,fn); ix=ix.replace(old,fn)
open(SH,'w',encoding='utf-8').write(s); open(W+'index.html','w',encoding='utf-8').write(ix)
# הפניות: מעשיות (V222) ועיון
RX=re.compile(r'v(?:60|120)g\d+\.\d+\.\d+')
f=glob.glob(W+'data/b*_V222.*.json')[0]; t=open(f,encoding='utf-8').read(); n=len(RX.findall(t))
d222=json.loads(RX.sub(lambda m:MAP[m.group(0)],t)); write_vol(222,d222); print('V222 refs',n)
iy=json.load(open(W+'data/iyun.json',encoding='utf-8')); cnt=0
def walk(o):
    global cnt
    if isinstance(o,dict):
        x=o.get('in')
        if isinstance(x,list) and len(x)==3 and isinstance(x[0],str) and re.match(r'v(60|120)g\d+$',x[0]):
            v,si=x[0][1:].split('g'); ii=x[2] if x[2]>=0 else 0
            nv=MAP['v%sg%s.%d.%d'%(v,si,x[1],ii)]; a,b=nv.split('g'); p=b.split('.')
            o['in']=[a+'g'+p[0],int(p[1]),int(p[2])]; cnt+=1
        for y in o.values(): walk(y)
    elif isinstance(o,list):
        for y in o: walk(y)
walk(iy); json.dump(iy,open(W+'data/iyun.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print('iyun refs',cnt)
json.dump(RUNS,open('runs.json','w'),separators=(',',':')); print('runs bytes',os.path.getsize('runs.json'))
