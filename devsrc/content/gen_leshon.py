# לשון חכמים (הבן איש חי), שני חלקים – מהדורת בכשי בוויקיטקסט, דרך ספריא (CC-BY-SA). שימוש: python3 gen_leshon.py /tmp/lit/Leshon_Chakhamim.json
import json,re,glob,os,sys,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/'; SH=HERE+'/../shell.html'
D=json.load(open(sys.argv[1]))['text']; s=open(SH,encoding='utf-8').read(); m=re.search(r'(id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2)); B=c['books']
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
bare=lambda t: re.sub(r'\s+',' ',re.sub('<[^>]+>','',t)).strip(' .:\u200e')
def cl(t):
    t=re.sub(r'<br\s*/?>',' ',t).replace('\u2009',' ').replace('\u200e','').replace('\u200d',''); t=re.sub(r'<b>\s*</b>','',t); return re.sub(r'\s+',' ',t).strip()
def num(n):
    r=''
    for v,l in ((100,'ק'),(90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י')):
        if n>=v and not (n in(15,16)): r+=l; n-=v
    if n in(15,16): return r+{15:'טו',16:'טז'}[n]
    return r+(' אבגדהוזחט'[n] if n else '')
T1={10:'לליל ראש השנה',11:'בשני ימים של ראש השנה קודם תקיעת שופר',50:'ליל הסדר – קדש',51:'ליל הסדר – ורחץ, כרפס, יחץ',52:'ליל הסדר – מגיד',53:'ליל הסדר – בקשה לנטילת ידים של סעודה',54:'ליל הסדר – שלחן עורך'}
isH=lambda x: re.fullmatch(r'\s*<big>\s*<strong>.*?</strong>\s*</big>\s*',x,re.S)
def chap(L,t0,pre):
    L=[x for x in L if x.strip()]; t=t0; k=0
    if L and isH(L[0]): t=t0 or bare(L[0]); k=1
    t=t or bare(L[0])[:60]; its=[]; pend=[]
    for x in L[k:]:
        if isH(x): pend.append(['h',bare(x)]); continue
        x=re.sub(r'</?(?:big|strong)>','',cl(x))
        if not bare(x): continue
        its.append({'n':'','b':pend+[['p',x]]}); pend=[]
    if pend: its[-1]['b']+=pend
    return {'t':pre+t,'i':its}
secs=[]
for part,nm in (('Part I','חלק ראשון'),('Part II','חלק שני')):
    ch=[chap(D[part]['Introduction'],'הקדמת המחבר ותולדותיו' if part=='Part I' else None,'')]
    for i,L in enumerate(D[part][''],1):
        if not any(isinstance(x,str) and x.strip() for x in L): print('empty',part,i); continue
        ch.append(chap(L,T1.get(i) if part=='Part I' else None,'סימן '+num(i)+' · '))
    secs.append((nm,ch))
mk='Leshon Chakhamim'; vi=next((i for i,b in enumerate(B) if b and b.get('mkey')==mk),None)
if vi is None: vi=len(B); B.append(None); c['groups'].append('')
js=json.dumps([{'id':'v%dg%d'%(vi,i),'short':n,'g':'V%d'%vi,'c':ch} for i,(n,ch) in enumerate(secs)],ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
open(W+fn,'w',encoding='utf-8').write(js); urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]; urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
B[vi]={"title":"לשון חכמים","titleNiqud":"לְשׁוֹן חֲכָמִים","author":"רַבִּי יוֹסֵף חַיִּים, הַבֶּן אִישׁ חַי","tag":"תפילות, בקשות וסדרי לימוד לכל השנה ולכל עניין","pre2":"","heroSize":44,"bg":"sky","heroArt":"torah","planWord":"סימנים","cat":"tefilot","credit":"מהדורת בכשי, תשפ\"א, מתוך ויקיטקסט ומאגר ספריא (Sefaria), ברישיון CC-BY-SA (creativecommons.org/licenses/by-sa/3.0). שינינו רק את החלוקה והעיצוב; הטקסט בכרך זה נשאר פתוח באותו רישיון.","words":{"sections":"חלקים","section":"חלק","chapters":"סימנים","chapterOne":"סימן אחד","items":"קטעים","item":"קטע","next":"הסימן הבא","prev":"הסימן הקודם"},"ord":2955,"mkey":mk}; c['groups'][vi]='לשון חכמים'
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]; open(SH,'w',encoding='utf-8').write(s)
q=lambda t: re.sub(r'[\u0591-\u05c7\s]','',re.sub('<[^>]+>','',t)).replace('\u200d','').replace('\u200e','')
a=sum(len(q(x)) for p in D.values() for x in list(p['Introduction'])+[y for L in p[''] for y in L if isinstance(y,str)]); z=sum(len(q(x[1])) for _,ch in secs for h in ch for it in h['i'] for x in it['b']); print(vi,len(js)//1024,'KB source chars',a,'out',z)
for n,ch in secs: print(n,len(ch),' | '.join(h['t'] for h in ch))
print([(h['t'],[bare(x[1])[:60] for it in h['i'][:2] for x in it['b']]) for h in secs[0][1] if re.search('תיקון [א-י]$',h['t'])][:3])
