import pickle,re,html
C=pickle.load(open('/home/claude/w/c.pkl','rb'))
PT='\u0591-\u05bd\u05bf\u05c1-\u05c7\u200b-\u200f'
USED=[];ERR=[]
def nkmap(t):
    idx=[i for i,c in enumerate(t) if not re.match('['+PT+']',c)]
    return ''.join(t[i] for i in idx).replace('\u05be','-'),idx
def seg(k,a,b):
    t=C[k][7]; p,idx=nkmap(t)
    s=0 if a is None else p.find(a)
    if s<0: ERR.append((k,'START',a)); return '??'
    if b is None: e=len(p)
    else:
        e=p.find(b,s)
        if e<0: ERR.append((k,'END',b)); return '??'
        e+=len(b)
    i=idx[s]; j=idx[e] if e<len(idx) else len(t)
    r=t[i:j]; USED.append((k,p[s:e])); return r
def fix(r,k):
    v=C[k][0]
    r=re.sub(r'&[lg]t;','',r); r=re.sub("''",'״',r).replace('"','״')
    P='['+PT+']'
    r=re.sub(r"יְהֹוָה|יְהוָה|יְהֹוִה|יהוה|יקוק","ה'",r)
    if v in(0,):
        r=re.sub(r"(?<![א-ת"+PT+r"\-\u05be'׳״])ה(?![א-ת"+PT+r"'׳״])","ה'",r)
        r=re.sub(r"(ל\u05b7|ב\u05bc?\u05b7\u05bc?)ה(?![א-ת"+PT+r"'׳״])",r"\1ה'",r)
        r=re.sub(r"(וְכוּ|וכו)(?![א-ת"+PT+r"'׳])",r"\1'",r)
        r=re.sub(r'(^|[\s(״])([ושהמבלכ]['+PT+r']+) (?=[א-ת])',r'\1\2',r) # אות שימוש שנותקה
    r=re.sub(r'\s+',' ',r).strip()
    r=re.sub(r' ([,.:;!?)])',r'\1',r); r=r.replace("'",'׳')
    r=re.sub(r'\*','',r)
    if v==11: r=re.sub(r'[:.\s]*\((?:[^()]|\([^()]*\))*\)?\s*$','',r)
    return r.rstrip(': ').rstrip(':')
OUT=[];VOL={};KEYS={}
def Q(k,*segs,src,pre='',post=''):
    """segs: (start,end) pairs"""
    ks=k if isinstance(k,(list,tuple)) else [k]
    ps=[]
    if len(ks)>1 and not isinstance(segs[0],dict):
        # each k with own seg
        for kk,s in zip(ks,segs): ps.append(fix(seg(kk,*s),kk))
        body=' '.join(ps) if post=='join' else '</p><p class="q">'.join(html.escape(x,quote=False) for x in ps)
        if post=='join': body=html.escape(body,quote=False)
    else:
        segs=segs or ((None,None),)
        body=html.escape(' … '.join(fix(seg(ks[0],*s),ks[0]).rstrip(' ,;:') for s in segs),quote=False)
    VOL[len(OUT)]=C[ks[0]][0]; KEYS[len(OUT)]=ks[0]; OUT.append(f'<p class="q">{body} <span class="src">({html.escape(src,quote=False)})</span></p>')
def T(x): OUT.append(f'<p class="ed">{x}</p>')
def BX(x): OUT.append(f'<p class="ed ex">{x}</p>') # ביאור שאחרי המקור – צמוד אליו
CH=[]
def H1(t):
    i=len(CH); CH.append((1,t,f'h{i}')); OUT.append(f'<h1 id="h{i}">{t}</h1>')
def H2(t,toc=True):
    i=len(CH)
    if toc: CH.append((2,t,f'h{i}')); OUT.append(f'<h2 id="h{i}">{t}</h2>')
    else: OUT.append(f'<h3>{t}</h3>')
def RAW(x): OUT.append(x)
