# עדכון קובץ כרך: כתיבה בשם hash חדש, עדכון skel והפניות ב-index.html ו-shell.html
import json,glob,hashlib,re,os
W='/home/claude/breslever-pro/www/'; SH='/home/claude/breslever-pro/devsrc/shell.html'
def strip(t): return re.sub(r'<[^>]+>','',t).strip()
def write_vol(v,data):
    old=glob.glob(W+'data/b*_V%d.*.json'%v)[0]; oldn=os.path.basename(old)
    pre=oldn.split('.')[0]
    js=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    newn='%s.%s.json'%(pre,hashlib.md5(js.encode()).hexdigest()[:10])
    open(W+'data/'+newn,'w',encoding='utf-8').write(js)
    if newn!=oldn: os.remove(old)
    sk=glob.glob(W+'data/skel.*.json')[0]; skn=os.path.basename(sk)
    S=json.load(open(sk,encoding='utf-8'))
    ent=S['v'][str(v)]; ent['u']='data/'+newn
    secs=[]
    for s in data:
        cs=[]
        for c in s['c']:
            its=[]
            for it in c['i']:
                o={'n':it.get('n','')}
                b=it.get('b')
                if isinstance(b,list):
                    h=[x for x in b if isinstance(x,list) and x and x[0]=='h']
                    if h and b[0][0]=='h': o['h0']=strip(h[0][1])
                its.append(o)
            cs.append({'t':c['t'],'i':its})
        secs.append({k:s[k] for k in s if k!='c'}|{'c':cs})
    ent['s']=secs
    sj=json.dumps(S,ensure_ascii=False,separators=(',',':'))
    nskn='skel.%s.json'%hashlib.md5(sj.encode()).hexdigest()[:10]
    open(W+'data/'+nskn,'w',encoding='utf-8').write(sj)
    if nskn!=skn: os.remove(sk)
    for f in (W+'index.html',SH):
        t=open(f,encoding='utf-8').read()
        assert oldn in t and skn in t, f
        t=t.replace(oldn,newn).replace(skn,nskn); open(f,'w',encoding='utf-8').write(t)
    print('vol',oldn,'->',newn,'skel',skn,'->',nskn)
