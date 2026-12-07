# ילקוט שמעוני: חלוקה מחדש – על התורה לפי פרשות, על נ"ך לפי ספרים (לפי מבנה ה-alts של ספריא).
# סדר הקטעים נשמר בדיוק (כדי לא לשבור את הפניות ה-@), רק הקיבוץ לחלקים/רמזים משתנה.
# שימוש: python3 regroup_yalkut.py <mid> <schemas-dir>   (אחרי gen_midrash.py)
import json,re,glob,os,sys,hashlib,html
SRC,SCH=sys.argv[1],sys.argv[2]
W='/home/claude/breslever-pro/www/'; SH='/home/claude/src/shell.html'
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mid_helpers.py')).read())
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
MAP={}
def parse_ref(r):
    m_=re.search(r'(\d+):(\d+)(?:-(?:(\d+):)?(\d+))?$',r)
    a=(int(m_.group(1)),int(m_.group(2)))
    if m_.group(4): b=(int(m_.group(3) or m_.group(1)),int(m_.group(4)))
    else: b=a
    return a,b
def run(en,alt,label,hdr=None):
    global urls
    vi=[i for i,b in enumerate(c['books']) if b and b.get('mkey')=='Midrash '+en][0]
    F=glob.glob(W+'data/b*_V%d.*.json'%vi)[0]; old=json.load(open(F,encoding='utf-8'))
    T=json.load(open(os.path.join(SRC,en+'.json'),encoding='utf-8'))['text']
    sch=json.load(open(os.path.join(SCH,en.replace(' ','_')+'.json'),encoding='utf-8'))
    groups=[(label(n['heTitle']),)+parse_ref(n['wholeRef']) for n in sch['alts'][alt]['nodes']]
    # (רמז, פסקה) לכל קטע, לפי אותו תהליך של gen_midrash
    keys=[]
    for i,x in enumerate(T):
        L=x if isinstance(x,list) else [x]
        for j,p in enumerate(L):
            for q in flat(p):
                for _ in [z for z in cut(com(q)) if z]: keys.append((i+1,j+1))
    olditems=[(si,ci,ii,ch['t'],it) for si,sc in enumerate(old) for ci,ch in enumerate(sc['c']) for ii,it in enumerate(ch['i'])]
    assert len(keys)==len(olditems),(en,len(keys),len(olditems))
    def grp(k):
        for g in groups:
            if g[1]<=k<=g[2]: return g[0]
        return None
    # בתורה: כותרת "פרשת ..." שבתוך הילקוט עצמו קובעת את תחילת הפרשה (אם היא קרובה לגבול של ספריא)
    gidx=[grp(k) for k in keys]
    if hdr:
        pln=lambda h: re.sub(r'\s+',' ',re.sub('[\u0591-\u05C7]','',re.sub(r'<[^>]+>','',h))).strip()
        starts=[next(i for i,k in enumerate(keys) if k>=g[1]) for g in groups]
        for gi,g in enumerate(groups):
            if gi==0: continue
            al=hdr.get(g[0][5:],g[0][5:])
            cand=[i for i in range(max(0,starts[gi]-60),min(len(keys),starts[gi]+60))
                  if pln(olditems[i][4]['b'][0][1]).startswith('פרשת '+al) and abs(keys[i][0]-keys[starts[gi]][0])<=3]
            if cand: starts[gi]=min(cand,key=lambda i:abs(i-starts[gi]))
        gidx=[None]*len(keys)
        for gi,st in enumerate(starts):
            en_=starts[gi+1] if gi+1<len(starts) else len(keys)
            for i in range(st,en_): gidx[i]=groups[gi][0]
    secs=[]; last=None
    for n_,(k,(si,ci,ii,t,it)) in enumerate(zip(keys,olditems)):
        g=gidx[n_] or (secs[-1]['short'] if secs else groups[0][0])
        if not secs or secs[-1]['short']!=g: secs.append({'short':g,'c':[]}); last=None
        sc=secs[-1]
        if last!=(si,ci): sc['c'].append({'t':t,'i':[]}); last=(si,ci)
        MAP[(vi,si,ci,ii)]=(vi,len(secs)-1,len(sc['c'])-1,len(sc['c'][-1]['i']))
        sc['c'][-1]['i'].append(it)
    for gi,sc in enumerate(secs): sc['id']='v%dg%d'%(vi,gi); sc['g']='V%d'%vi
    secs=[{'id':x['id'],'short':x['short'],'g':x['g'],'c':x['c']} for x in secs]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':'))
    fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    os.remove(F); open(W+fn,'w',encoding='utf-8').write(js)
    urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    print(vi,en,'sections',len(secs),'chapters',sum(len(x['c']) for x in secs),'items',len(olditems))
    return vi
v1=run('Yalkut Shimoni on Torah','Parasha',lambda h:'פרשת '+h,{'לך לך':'לך','כי תשא':'תשא','מצרע':'מצורע','אחרי מות':'אחרי','קדשים':'קדושים','אמר':'אמור','שלח לך':'שלח','שפטים':'שופטים','כי תצא':'תצא','כי תבוא':'תבא','וזאת הברכה':'ברכה'})
c['books'][v1]['words'].update({"sections":"פרשות","section":"פרשה"})
v2=run('Yalkut Shimoni on Nach','Book',lambda h:h)
c['books'][v2]['words'].update({"sections":"ספרים","section":"ספר"})
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s)
json.dump({'%d,%d,%d,%d'%k:list(v) for k,v in MAP.items()},open('/tmp/yk/map.json','w'))
print('ok')
