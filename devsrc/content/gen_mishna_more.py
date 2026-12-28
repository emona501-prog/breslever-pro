# מפרשים נוספים על המשניות מספריא (כולם נחלת הכלל; "מותר קינים" CC BY). שימוש: python3 gen_mishna_more.py <תיקיית הקבצים>
# רש"י/רש"ש/ר"ש משאנץ וכו' → קובצי mg; הפירושים הארוכים על אבות (מהר"ל, מדרש שמואל, מגן אבות) → קובץ נפרד שנטען רק בלחיצה (קבוצה p ב-cmm).
# להריץ אחרי gen_hida_mg.py; אחר כך gen_cmx_mishna.py (שומר את קבוצה p).
import json,re,glob,os,sys,hashlib,html,collections
SRC=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/data/'; SH=HERE+'/../shell.html'
_g=open(HERE+'/gen_mishna.py',encoding='utf-8').read(); exec(_g[_g.index('OKT='):_g.index('def plain(')])
s=open(SH,encoding='utf-8').read(); m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2)); B=c['books']
V={b['mkey']:i for i,b in enumerate(B) if b and b.get('mkey')}
NM=collections.OrderedDict([('Rashi','רש"י'),('Rash MiShantz','פירוש הר"ש משאנץ'),("R' Shemaiah",'רבנו שמעיה'),('Rashash','הגהות הרש"ש'),('Yesh Seder LaMishnah','יש סדר למשנה'),('Hon Ashir','הון עשיר'),('Gra','ביאור הגר"א'),('Motar Kinnim','מותר קינים (הרבי מקומרנא)')])
LONG=collections.OrderedDict([('Magen Avot','מגן אבות (הרשב"ץ)'),('Derekh Chayyim','דרך חיים (המהר"ל)'),('Midrash Shmuel','מדרש שמואל')])
D=collections.defaultdict(dict)
for f in sorted(glob.glob(SRC+'/*.json')):
    J=json.load(open(f,encoding='utf-8')); assert J['license'] in('Public Domain','CC-BY'),f
    t=J['title']; who,tr=(t.split(' on ',1)+[None])[:2] if ' on ' in t else (t,None)
    if tr=='Mishnah Taanit': tr="Mishnah Ta'anit"
    if who=='Motar Kinnim': tr='Mishnah Kinnim'
    if who in LONG or tr in('Avot','Pirkei Avot'): tr='Pirkei Avot'
    if who=='Rashi' and who in D[tr]:   # פרק ו מנוסח אחר
        a=D[tr][who]; b=J['text']; D[tr][who]=[ (a[i] if i<len(a) and a[i] else b[i] if i<len(b) else []) for i in range(6)]; continue
    D[tr][who]=J['text']
flat=lambda x:[x] if isinstance(x,str) else [z for y in x or [] for z in flat(y)]
def rows(t,nch):   # -> {מפתח: html}
    o={}; intro=[]
    if isinstance(t,dict):
        intro=[z for k,x in t.items() if k for z in flat(x)]; t=t['']
    lost=0
    for ci,ch in enumerate(t):
        for ii,x in enumerate(ch or []):
            h='<br>'.join(y for y in (com(z) for z in flat(x)) if y)
            if not h: continue
            if ci>=len(nch) : lost+=1; continue
            if ii>=nch[ci]: ii=nch[ci]-1; lost+=1
            k='0.%d.%d'%(ci,ii); o[k]=o[k]+'<br>'+h if k in o else h
    if intro: o['0.0.0']='<b>הקדמה:</b> '+'<br>'.join(com(z) for z in intro)+('<br><br>'+o['0.0.0'] if '0.0.0' in o else '')
    return o,lost
tot=0; stt=collections.Counter()
for tr,Q in D.items():
    v=V[tr]; b=json.load(open(glob.glob(W+'b*_V%d.*.json'%v)[0],encoding='utf-8')); nch=[len(h['i']) for h in b[0]['c']]
    M=json.load(open(W+B[v]['mg'],encoding='utf-8')); al=set(NM.values()); keep=[i for i,n in enumerate(M['n']) if n not in al]; rm={o:i for i,o in enumerate(keep)}
    M['n']=[M['n'][i] for i in keep]; M['c']={k:[[rm[a],t] for a,t in x if a in rm] for k,x in M['c'].items()}; nw=[]
    for who,nm in NM.items():
        if who not in Q: continue
        o,l=rows(Q[who],nch)
        if l: print('  אי התאמה',tr,who,l)
        if not o: continue
        ni=len(M['n']); M['n'].append(nm); nw.append(nm); stt[nm]+=len(o)
        for k,h in o.items(): M['c'].setdefault(k,[]).append([ni,h])
    M['c']={k:x for k,x in M['c'].items() if x}
    js=json.dumps(M,ensure_ascii=False,separators=(',',':')); fn='mg/V%d.%s.json'%(v,hashlib.md5(js.encode()).hexdigest()[:8]); os.remove(W+B[v]['mg']); open(W+fn,'w',encoding='utf-8').write(js); B[v]['mg']=fn; tot+=len(js.encode())
    if tr=='Pirkei Avot':
        P={'n':[],'c':{}}
        for who,nm in LONG.items():
            o,l=rows(Q[who],nch); print(' ',nm,len(o),l); ni=len(P['n']); P['n'].append(nm); nw.append(nm); stt[nm]+=len(o)
            for k,h in o.items(): P['c'].setdefault(k,[]).append([ni,h])
        os.makedirs(W+'cmm',exist_ok=True); pf=[]
        for x in glob.glob(W+'cmm/V%dp*'%v): os.remove(x)
        for ci in range(len(nch)):   # קובץ לכל פרק
            js=json.dumps({'n':P['n'],'c':{k:x for k,x in P['c'].items() if k.split('.')[1]==str(ci)}},ensure_ascii=False,separators=(',',':')); fn='cmm/V%dp%d.%s.json'%(v,ci,hashlib.md5(js.encode()).hexdigest()[:8]); open(W+fn,'w',encoding='utf-8').write(js); pf.append(fn); print('  פרק',ci+1,len(js.encode())//1000,'KB')
        X=json.load(open(W+B[v]['cmx'],encoding='utf-8')) if B[v].get('cmx') else {'f':{},'x':{}}
        X['f']['p']=pf
        for k in X['x'].values(): k.pop('p',None)
        for k,x in P['c'].items(): X['x'].setdefault(k,{})['p']=[len(x),'']
        js=json.dumps(X,ensure_ascii=False,separators=(',',':')); fn='cmm/V%d.%s.json'%(v,hashlib.md5(js.encode()).hexdigest()[:8])
        if B[v].get('cmx') and os.path.exists(W+B[v]['cmx']): os.remove(W+B[v]['cmx'])
        open(W+fn,'w',encoding='utf-8').write(js); B[v]['cmx']=fn
    cr=re.sub(r' מפרשים נוספים .*$','',B[v]['credit']); B[v]['credit']=cr+' מפרשים נוספים ('+', '.join(nw)+'): מתוך מאגר ספריא, נחלת הכלל'+(' ("מותר קינים" – רישיון CC BY)' if 'Motar Kinnim' in Q else '')+'.'
print(dict(stt),'mg KB',tot//1000)
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; open(SH,'w',encoding='utf-8').write(s)
