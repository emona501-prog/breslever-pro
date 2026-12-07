import re,html
def heb(n):
    s=''
    for v,c in ((400,'ת'),(300,'ש'),(200,'ר'),(100,'ק')):
        while n>=v: s+=c; n-=v
    if n==15: return s+'טו'
    if n==16: return s+'טז'
    for v,c in ((90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')):
        while n>=v: s+=c; n-=v
    return s
def gr(s): return s+'׳' if len(s)==1 else s[:-1]+'״'+s[-1]
OKT=re.compile(r'</?(b|small)>|<br\s*/?>',re.I)
def com(t):
    t=t.replace('‎','')
    t=re.sub(r'<sup[^>]*>.*?</sup>','',t,flags=re.S); t=re.sub(r'<i [^>]*>.*?</i>','',t,flags=re.S)
    t=re.sub(r'</?strong>',lambda m:m.group(0).replace('strong','b'),t); keep=[]
    def k(m): keep.append(m.group(0).lower().replace('<br/>','<br>').replace('<br />','<br>')); return '\x00%d\x00'%(len(keep)-1)
    t=OKT.sub(k,t); t=re.sub(r'<[^>]+>','',t)
    t=html.escape(html.unescape(t),quote=False)
    t=re.sub('\x00(\\d+)\x00',lambda m:keep[int(m.group(1))],t)
    return re.sub(r'\s+',' ',t).strip()
def flat(x):
    if isinstance(x,str): return [x] if x.strip() else []
    return [z for y in x for z in flat(y)]
def cut(t,mx=1500):
    # פסקה ארוכה מאוד → כמה קטעים, בסוף משפט (לא בתוך תגית)
    if len(t)<=mx*1.3: return [t]
    out=[];cur=''
    for part in re.split(r'(?<=[.:])\s+(?![^<]*>)',t):
        if cur and len(cur)+len(part)>mx: out.append(cur);cur=part
        else: cur=(cur+' '+part) if cur else part
    if cur: out.append(cur)
    # איזון <b>/<small> שנחתכו
    res=[];carry=''
    for o_ in out:
        o_=carry+o_;carry=''
        for tg in ('b','small'):
            if o_.count('<%s>'%tg)>o_.count('</%s>'%tg): o_+='</%s>'%tg;carry+='<%s>'%tg
        res.append(o_)
    return res
