# אינדקס "זוהר על הפסוק": לכל פסוק בתנ"ך (בכרכים עם מפרשים) – המקומות בזוהר שמבארים/מביאים אותו.
# בזוהר מראה המקום הוא לרוב (ספר פרק) בלבד – הפסוק מזוהה לפי המילים שאחרי מראה המקום. להריץ אחרי כל שינוי בזוהר/בתנ"ך.
import json,re,glob,os,hashlib,collections,sys
W='/home/claude/breslever-pro/www/'; SH='/home/claude/breslever-pro/devsrc/shell.html'
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
nq=lambda t: re.sub('[֑-ׇ]','',t)
G={'א':1,'ב':2,'ג':3,'ד':4,'ה':5,'ו':6,'ז':7,'ח':8,'ט':9,'י':10,'כ':20,'ל':30,'מ':40,'נ':50,'ס':60,'ע':70,'פ':80,'צ':90,'ק':100,'ר':200,'ש':300,'ת':400}
gem=lambda t: sum(G.get(x,0) for x in t)
FIN=str.maketrans('ךםןףץ','כמנפצ')
def words(t):
    t=re.sub(r'<[^>]+>',' ',t); t=t.replace('־',' '); t=nq(t)
    t=re.sub(r"[^א-ת ]",' ',t).translate(FIN)
    return [w for w in t.split() if w]
SK=lambda w: re.sub('[וי]','',w) or w
DIV={'יהוה','יי','ה','ידוד','אדני','אלהימ','אלקימ','האלהימ','האלקימ'}
def nw(ws): return [('@' if w in DIV else SK(w)) for w in ws]
AB={'שהש':'שיר השירים','שיר':'שיר השירים','דהא':'דברי הימים א','דהב':'דברי הימים ב','שא':'שמואל א','שב':'שמואל ב','מא':'מלכים א','מב':'מלכים ב','ישעיהו':'ישעיה','ירמיהו':'ירמיה','תהילים':'תהלים','דברי הימים א':'דברי הימים א','דברי הימים ב':'דברי הימים ב','דה א':'דברי הימים א','דה ב':'דברי הימים ב','קהלת':'קהלת','צפניה':'צפניה','שמואל א':'שמואל א','שמואל ב':'שמואל ב','מלכים א':'מלכים א','מלכים ב':'מלכים ב','שופטים':'שופטים'}
CH=collections.defaultdict(list)   # (ספר, פרק) → [(פסוק, מילים מנורמלות, כרך, מפתח)]
VM={}
for vi,b in enumerate(c['books']):
    if not(b and b.get('cat')=='tanach' and b.get('mg')): continue
    book=re.sub(r'\s*·?\s*(מקראות גדולות|עם מפרשים)\s*$','',b['title']).strip()
    d=json.load(open(glob.glob(W+'data/b*_V%d.*.json'%vi)[0]))
    for si,sc in enumerate(d):
        for ci,ch in enumerate(sc['c']):
            mm=re.match(r'פרק ([א-ת]+)',nq(ch['t']))
            if not mm: continue
            for ii,it in enumerate(ch['i']):
                n=nq(it.get('n') or '')
                if not n: continue
                k=(book,gem(mm.group(1)),gem(n))
                if k in VM: continue
                VM[k]=(vi,'%d.%d.%d'%(si,ci,ii))
                tx=' '.join(x[1] for x in it['b'] if isinstance(x,list) and x[0]=='p')
                CH[k[:2]].append((k[2],nw(words(tx)),vi,VM[k][1]))
print('verses',len(VM),'chapters',len(CH))
def norm(t): return nq(t).replace('‎','').replace('״','').replace('׳','').replace('"','').replace("'",'').strip()
BKN={norm(b):b for b in set(k[0] for k in VM)}; BKN.update(AB)
NUM=r'[א-ת]{1,3}'
def parse(t,last):
    t=norm(t)
    if t=='שם' and last: return (last[0],last[1],0)
    for bn in sorted(BKN,key=len,reverse=True)+['שם']:
        if t.startswith(bn+' '):
            m1=re.match(r'^('+NUM+r')(?:\s*[,:. ]\s*('+NUM+r'))?$',t[len(bn)+1:].strip())
            if not m1: return None
            bk=(last and last[0]) if bn=='שם' else BKN[bn]
            if bk and (bk,gem(m1.group(1))) in CH: return (bk,gem(m1.group(1)),gem(m1.group(2)) if m1.group(2) else 0)
            return None
    return None
def find(bk,chp,after,before):
    # מחזיר את הפסוק בפרק שמתחיל/מכיל את רצף המילים הארוך ביותר שאחרי מראה המקום
    V=CH[(bk,chp)]
    for seq in (after,before):
        if len(seq)<2: continue
        best=None
        for n in range(min(6,len(seq)),1,-1):
            pat=seq[:n] if seq is after else seq[-n:]
            if all(len(w)<=2 for w in pat): continue
            hits=[v for v in V if any(v[1][i:i+n]==pat for i in range(len(v[1])-n+1))]
            if len(hits)==1: best=hits[0]; break
            if len(hits)>1 and n>=3:
                st=[v for v in hits if v[1][:n]==pat]
                best=(st or hits)[0]; break
        if best: return best
    return None
def plain(t):
    o=[];mp=[]
    for i,ch in enumerate(t):
        if '\u0591'<=ch<='\u05C7' or ch in '"\'״׳': continue
        o.append(ch);mp.append(i)
    return ''.join(o),mp
PC={}
def hoff(tx,he,mt):
    if not he: return -1
    if id(he) not in PC: PC.clear(); PC[id(he)]=plain(he)
    hp,hm=PC[id(he)]; tp,_=plain(tx[:mt.start()]); cs,_=plain(mt.group(0))
    k=tp.count(cs); p=-1
    for _ in range(k+1):
        p=hp.find(cs,p+1)
        if p<0: break
    if p<0:
        w=plain(tx[mt.end():mt.end()+60])[0].split()[:3]
        if len(w)>=2: p=hp.find(' '.join(w))
    if p>=0: return hm[p]
    return min(len(he)-1,int(mt.start()/max(1,len(tx))*len(he)))
IDX=collections.defaultdict(lambda: collections.defaultdict(list)); st=collections.Counter(); bad=collections.Counter()
CIT=re.compile(r'\(([^()<>]{2,40})\)')
ZV=[vi for vi,b in enumerate(c['books']) if b and b.get('cat')=='zohar' and 'פירוש הגר' not in b['title']]
ZV.sort(key=lambda v:(0 if 121<=v<=125 else 1 if v==120 else 2,v))
for vi in ZV:
    d=json.load(open(glob.glob(W+'data/b*_V%d.*.json'%vi)[0]))
    zf=c['books'][vi].get('zh'); HE=json.load(open(W+'data/'+zf))['he'] if zf else {}
    for si,sc in enumerate(d):
        for ci,ch in enumerate(sc['c']):
            last=None
            for ii,it in enumerate(ch['i']):
                key='%d.%d.%d'%(si,ci,ii); he=HE.get(key,''); hpos={}
                for bi,bl in enumerate(it['b']):
                    if not(isinstance(bl,list) and bl[0]=='p') or bi>0 and False: continue
                    first=[k for k,x in enumerate(it['b']) if isinstance(x,list) and x[0]=='p'][0]
                    if bi!=first: continue      # הקטע המוצג באפליקציה הוא הפסקה הראשונה
                    tx=bl[1]
                    for mt in CIT.finditer(tx):
                        st['paren']+=1; r=parse(mt.group(1),last)
                        if not r:
                            if re.match(r'^[א-ת"\' ]+ [א-ת]{1,3}$',norm(mt.group(1))): bad[norm(mt.group(1)).rsplit(' ',1)[0]]+=1
                            continue
                        st['cit']+=1; last=r[:2]
                        if r[2] and (r[0],r[1],r[2]) in VM: tg=VM[(r[0],r[1],r[2])]
                        else:
                            aft=nw(words(re.split(r"וגו|וכו|[.:]",tx[mt.end():mt.end()+160])[0]))
                            bef=nw(words(re.split(r"[.:]",tx[max(0,mt.start()-90):mt.start()])[-1]))
                            v=find(r[0],r[1],aft,bef)
                            if not v: st['nomatch']+=1; continue
                            tg=(v[2],v[3])
                        L=IDX[tg[0]][tg[1]]; pre='%d:%s:'%(vi,key)
                        if any(x.startswith(pre) for x in L): continue
                        # היסט מקביל בתרגום: אותו מראה מקום, אותה הופעה
                        ho=hoff(tx,he,mt)
                        if len(L)<40: L.append(pre+'%d:%d'%(mt.start(),ho)); st['linked']+=1
print(dict(st)); print('unparsed books',bad.most_common(25))
for x in glob.glob(W+'data/zhx/*.json'): os.remove(x)
os.makedirs(W+'data/zhx',exist_ok=True)
for b in c['books']:
    if b and 'zhx' in b: del b['zhx']
for vi,D in IDX.items():
    js=json.dumps(D,ensure_ascii=False,separators=(',',':')); fn='zhx/V%d.%s.json'%(vi,hashlib.md5(js.encode()).hexdigest()[:8])
    open(W+'data/'+fn,'w',encoding='utf-8').write(js); c['books'][vi]['zhx']=fn
print('volumes',len(IDX),'verses with zohar',sum(len(D) for D in IDX.values()))
json.dump({str(v):dict(D) for v,D in IDX.items()},open('/tmp/zhx_all.json','w'),ensure_ascii=False)
if '--dry' not in sys.argv:
    s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
    open(SH,'w',encoding='utf-8').write(s)
