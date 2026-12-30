# מפרשי הירושלמי (פני משה, קרבן העדה, מראה הפנים…) ונוסח המשנה שבירושלמי – כמפרשים על המשניות הרגילות.
# המקור: כרכי "משניות ירושלמי" (mkey MishnaYer), שהוסתרו כי לשונם כמעט זהה למשניות. רץ פעם אחת; הקלט – קובצי mg כפי שהיו ב-git (REV).
import json,re,glob,os,hashlib,difflib,collections,html,subprocess,sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=HERE+'/../../'; W=ROOT+'www/data/'; SH=HERE+'/../shell.html'; REV='ad1af33'
git=lambda p:subprocess.run(['git','-C',ROOT,'show',REV+':'+p],capture_output=True,check=True).stdout.decode()
R0=json.loads(re.search(r'id="bookcfg">(.*?)</script>',git('devsrc/shell.html'),re.S)[1])['books']
s=open(SH,encoding='utf-8').read(); m=re.search(r'(id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2)); B=c['books']
TI=lambda t:t.replace('מסכת ','').replace('משניות ירושלמי · ','')
MI={TI(b['title']):i for i,b in enumerate(R0) if b and str(b.get('mkey')).startswith('Mishnah ')}; YE={TI(b['title']):i for i,b in enumerate(R0) if b and str(b.get('mkey')).startswith('MishnaYer ')}
vol=lambda v: json.load(open(glob.glob(W+'b*_V%d.*.json'%v)[0]))
nk=lambda t:re.sub('[\u0591-\u05bd\u05bf-\u05c7\u05f3\u05f4"\'׳״\u034f]','',html.unescape(re.sub('<[^>]+>',' ',t))).replace('־',' ')
sk=lambda w:re.sub('[וי]','',w).replace('ן','ם').replace('ך','כ')
wds=lambda t:[sk(w) for w in re.findall('[א-ת]+',nk(t))]
def lem(L,w):  # אורך הרצף המשותף הארוך ביותר בין הדיבור המתחיל ללשון המשנה
    eq=lambda a,b:a==b or (len(a)>2 and len(b)>2 and (a in b or b in a)); b=0; pr=[0]*(len(w)+1)
    for x in L:
        cu=[0]*(len(w)+1)
        for i,y in enumerate(w):
            if eq(x,y): cu[i+1]=pr[i]+1; b=max(b,cu[i+1])
        pr=cu
    return b
st=collections.Counter(); show=[]
for t,yv in YE.items():
    mv=MI[t]; M=vol(mv); Y=vol(yv); g0=json.loads(git('www/data/'+R0[yv]['mg'])); m0=json.loads(git('www/data/'+R0[mv]['mg']))
    ML=[('%d.%d.%d'%(a,b,i),' '.join(x[1] for x in it['b'])) for a,q in enumerate(M) for b,h in enumerate(q['c']) for i,it in enumerate(h['i'])]; MW=[wds(x[1]) for x in ML]
    A=[];own=[]
    for k,w in enumerate(MW): A+=w; own+=[k]*len(w)
    YL=[];BK=[];pos=[]   # pos: (הלכה, מספר התיבה בטקסט)
    for b,h in enumerate(Y[0]['c']):
        for i,it in enumerate(h['i']):
            tk=' '.join(x[1] for x in it['b']).replace('\u034f','').split(); tk=[x for x in tk if not re.fullmatch(r'\d+[.:]?',x)]
            for q,x in enumerate(tk):
                for w in wds(x): BK.append(w); pos.append((len(YL),q))
            YL.append(('0.%d.%d'%(b,i),tk))
    own2=[None]*len(BK)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,BK,A,autojunk=False).get_opcodes():
        if tag=='equal':
            for x in range(i2-i1): own2[i1+x]=own[j1+x]
        elif tag=='replace' and i2-i1==j2-j1:
            for x in range(i2-i1): own2[i1+x]=-1 if False else None
    cnt=collections.defaultdict(collections.Counter)
    for (y,_),o in zip(pos,own2): 
        if o is not None: cnt[y][o]+=1
    NEW=collections.defaultdict(dict); TX=collections.defaultdict(list); last=0
    for y,(yk,tk) in enumerate(YL):
        C=[k for k,n in sorted(cnt[y].items()) if n>=3 and n>=.25*len(MW[k])] or [k for k,_ in cnt[y].most_common(1)] or [last]
        last=C[-1]
        # נוסח: חיתוך הטקסט לפי המשניות
        cur=C[0]; seg={C[0]:[]}; mark={}
        for (yy,q),o in zip(pos,own2):
            if yy==y and o in C and q not in mark: mark[q]=o
        for q,x in enumerate(tk):
            if q in mark and mark[q]>cur: cur=mark[q]
            seg.setdefault(cur,[]).append(x)
        for k,x in seg.items(): TX[k]+=x
        for a,h in g0['c'].get(yk,[]):
            nm=g0['n'][a]
            if len(C)==1: NEW[C[0]].setdefault(nm,[]).append(h); st['שלם']+=1; continue
            # חלוקה מונוטונית: כל דיבור המתחיל למשנה שבה הוא נמצא, בסדר עולה, בסך ההתאמה הגבוה ביותר
            P=re.split(r'<br>(?=<b>)',h); S=[]
            for p in P:
                L=re.match(r'\s*<b>(.*?)</b>',p); L=[w for w in wds(L.group(1)) if w not in('מתנ','גמ','כ')] if L else wds(p)[:4]
                S.append([(lambda r:r if r>=2 else .5*r*(len(L)==1))(lem(L,MW[x])) for x in C])
            n=len(C); D=[]; bk=[]
            for r in S:
                row=[];bb=[];best=(-1,0)
                for x in range(n):
                    pv=D[-1][x] if D else 0
                    if pv>best[0]: best=(pv,x)
                    row.append(best[0]+r[x]); bb.append(best[1])
                D.append(row); bk.append(bb)
            x=D[-1].index(max(D[-1])); pt=[]
            for z in range(len(P)-1,-1,-1): pt.append(x); x=bk[z][x]
            pt=pt[::-1]
            for p,x in zip(P,pt): NEW[C[x]].setdefault(nm,[]).append(p); st['חולק']+=1
    # נוסח הירושלמי – רק כשיש הבדל בתיבות (לא כתיב מלא/חסר), והתיבות השונות מודגשות
    SFX=' (ירושלמי)'; names=[n for n in m0['n'] if not n.endswith(SFX) and n!='נוסח הירושלמי']; out={k:[r[:] for r in v] for k,v in m0['c'].items()}
    order=['נוסח הירושלמי']+[n+SFX for n in g0['n']]; names+=order; ix={n:i for i,n in enumerate(names)}
    for k,(mk,mt) in enumerate(ML):
        add=[]
        if TX.get(k):
            fl=[(w,q) for q,x in enumerate(TX[k]) for w in wds(x)]; bad=set(); d=0
            fz=lambda a,b:a==b or {a,b}<={'לעזר','אלעזר'} or re.sub('[אה]$','',a)==re.sub('[אה]$','',b)
            for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[w for w,_ in fl],MW[k],autojunk=False).get_opcodes():
                if tag=='equal' or (tag=='replace' and i2-i1==j2-j1 and all(fz(fl[i1+z][0],MW[k][j1+z]) for z in range(i2-i1))): continue
                if ''.join(w for w,_ in fl[i1:i2])==''.join(MW[k][j1:j2]): continue
                d+=1; bad|={q for _,q in fl[i1:i2]}
            if d: add.append([ix['נוסח הירושלמי'],' '.join('<b>'+x+'</b>' if q in bad else x for q,x in enumerate(TX[k]))]); st['נוסח שונה']+=1
            else: st['נוסח זהה']+=1
        for n in g0['n']:
            if n in NEW.get(k,{}): add.append([ix[n+SFX],'<br>'.join(NEW[k][n])]); st['קטעי מפרש']+=1
        if add: out[mk]=out.get(mk,[])+add
        if t in('פאה','תרומות') and len(show)<4 and k in(7,8,40,41): show.append((t,mk,mt[:200],[(names[a],h[:260]) for a,h in add]))
    # שום אות לא הלכה לאיבוד
    L0=sum(len(re.sub('<br>','',r[1])) for v in g0['c'].values() for r in v); L1=sum(len(re.sub('<br>','',h)) for v in NEW.values() for q in v.values() for h in q); assert L0==L1,(t,L0,L1)
    js=json.dumps({'n':names,'c':out},ensure_ascii=False,separators=(',',':')); fn='mg/V%d.%s.json'%(mv,hashlib.md5(js.encode()).hexdigest()[:8])
    for f in glob.glob(W+'mg/V%d.*.json'%mv)+glob.glob(W+'mg/V%d.*.json'%yv)+glob.glob(W+'cmm/V%d.*.json'%yv): os.remove(f)
    open(W+fn,'w',encoding='utf-8').write(js); b=B[mv]; b['mg']=fn
    X=' מפרשי הירושלמי על המשנה: דפוס וילנא, מתוך מאגר ספריא; נוסח המשנה בירושלמי: מהדורת היינריך גוגנהיימר (De Gruyter) במאגר ספריא, רישיון CC BY-NC.'
    if X not in b['credit']: b['credit']+=X
    y=B[yv]; y.pop('mg',None); y.pop('cmx',None); y['hidden']=True; y['cat']='hidden'; y.pop('sub',None)
c['libSubs']['mishna']=[x for x in c['libSubs']['mishna'] if not x['id'].startswith('y')]
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; open(SH,'w',encoding='utf-8').write(s)
print(dict(st)); 
for x in show: print(x[0],x[1],x[2]); [print('    ',*z) for z in x[3]]
