# אינדקס "מדרשים על הפסוק": לכל פסוק בתנ"ך (בכרכים עם מפרשים) – המקומות במדרשים שמביאים אותו.
# נבנה ממראי המקומות <small>(ספר פרק, פסוק)</small> שבתוך טקסט המדרשים. להריץ אחרי כל הוספת מדרש.
import json,re,glob,os,hashlib,collections
W='/home/claude/breslever-pro/www/'; SH='/home/claude/src/shell.html'
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
nq=lambda t: re.sub('[֑-ׇ]','',t)
G={'א':1,'ב':2,'ג':3,'ד':4,'ה':5,'ו':6,'ז':7,'ח':8,'ט':9,'י':10,'כ':20,'ל':30,'מ':40,'נ':50,'ס':60,'ע':70,'פ':80,'צ':90,'ק':100,'ר':200,'ש':300,'ת':400}
gem=lambda t: sum(G.get(x,0) for x in t)
AB={'שה"ש':'שיר השירים','דה"א':'דברי הימים א','דה"ב':'דברי הימים ב','ש"א':'שמואל א','ש"ב':'שמואל ב','מ"א':'מלכים א','מ"ב':'מלכים ב','ישעיהו':'ישעיה','ירמיהו':'ירמיה','תהילים':'תהלים'}
# מפת הפסוקים: (ספר, פרק, פסוק) → (כרך, מפתח)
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
                if n: VM.setdefault((book,gem(mm.group(1)),gem(n)),(vi,'%d.%d.%d'%(si,ci,ii)))
print('verses',len(VM))
IDX=collections.defaultdict(lambda: collections.defaultdict(list)); tot=hit=0
CIT=re.compile(r'\(([^()<>]{3,45})\)')
BOOKS=set(k[0] for k in VM)|set(AB)
NUM=r'[א-ת]{1,3}'
def norm(t): return re.sub('[\u0591-\u05C7]','',t).replace('\u200e','').replace('״','').replace('׳','').replace('"','').replace("'",'').strip()
ABN={norm(k):v for k,v in AB.items()}; BKN={norm(b):b for b in set(k[0] for k in VM)}
def parse(t,last):
    t=norm(t)
    m1=re.match(r'^(.+?) ('+NUM+r')\s*[,:. ]\s*('+NUM+r')(?:$|[ \-–,.])',t)
    if m1:
        bk=m1.group(1).strip()
        if bk=='שם': bk=last and last[0]
        else: bk=ABN.get(bk) or BKN.get(bk)
        if bk: return (bk,gem(m1.group(2)),gem(m1.group(3)))
        return None
    m2=re.match(r'^שם (?:פסוק )?('+NUM+r')$',t)
    if m2 and last: return (last[0],last[1],gem(m2.group(1)))
    return None
for vi,b in enumerate(c['books']):
    if not(b and b.get('cat')=='midrash'): continue
    d=json.load(open(glob.glob(W+'data/b*_V%d.*.json'%vi)[0]))
    for si,sc in enumerate(d):
        for ci,ch in enumerate(sc['c']):
            last=None
            for ii,it in enumerate(ch['i']):
                for bl in it['b']:
                    if bl[0]!='p': continue
                    for mt in CIT.finditer(bl[1]):
                        tot+=1; r=parse(mt.group(1),last)
                        if not r: continue
                        last=r; tg=VM.get(r)
                        if not tg: continue
                        L=IDX[tg[0]][tg[1]]; pre='%d:%d.%d.%d:'%(vi,si,ci,ii)
                        if any(x.startswith(pre) for x in L): continue
                        if len(L)<60: L.append(pre+str(mt.start())); hit+=1
print('citations',tot,'linked',hit)
for x in glob.glob(W+'data/mdx/*.json'): os.remove(x)
os.makedirs(W+'data/mdx',exist_ok=True)
for vi,b in enumerate(c['books']):
    if b and 'mdx' in b: del b['mdx']
for vi,D in IDX.items():
    js=json.dumps(D,ensure_ascii=False,separators=(',',':')); fn='mdx/V%d.%s.json'%(vi,hashlib.md5(js.encode()).hexdigest()[:8])
    open(W+'data/'+fn,'w',encoding='utf-8').write(js); c['books'][vi]['mdx']=fn
print('volumes',len(IDX),'verses with midrash',sum(len(D) for D in IDX.values()))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
open(SH,'w',encoding='utf-8').write(s)
