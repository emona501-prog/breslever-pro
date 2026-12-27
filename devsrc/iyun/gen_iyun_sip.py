# סיפורי מעשיות בעיון: סימונים על לשון המעשה, ביאור קצר על פי המקורות, וקטעי המקורות עצמם. פלט: www/data/iyun_sip.json
# כל קטע מקור נחתך מן הספר עצמו לפי מילות פתיחה וסיום, והסקריפט נעצר אם הן לא נמצאו – כך שאין ציטוט שלא מן הספר.
import json,glob,re,sys,html,os
W=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/www/data/'
_c={}; ERR=[]
def V(v):
    if v not in _c: _c[v]=json.load(open(glob.glob(W+'b*_V%d.*.json'%v)[0],encoding='utf-8'))
    return _c[v]
def CH(sid,ci): return [s for s in V(int(re.match(r'v(\d+)g',sid).group(1))) if s['id']==sid][0]['c'][ci]
def nmap(t,mq=False):
    """טקסט מנורמל + מיפוי לאינדקס המקורי (בלי ניקוד, תגיות ופיסוק)"""
    o=[];m=[];i=0
    while i<len(t):
        if t[i]=='<':
            j=t.index('>',i)+1; i=j; continue
        c=t[i]
        if mq and c=='\u05be': c=' '
        if not('\u0591'<=c<='\u05c7'):
            d=' ' if c in ' \n\t,.:;-' else c
            if d!=' ' or (o and o[-1]!=' '): o.append(d);m.append(i)
        i+=1
    return ''.join(o),m
N=lambda s:nmap(s)[0].strip()
def cut(sid,ci,ii,a=None,b=None):
    B=[x[1] for x in CH(sid,ci)['i'][ii]['b'] if len(x)>1 and isinstance(x[1],str) and x[0] in('p','fold')]
    if a is None: return ''.join('<p>'+x+'</p>' for x in B)
    T='\n'.join(B); s,m=nmap(T,1); a,b=nmap(a,1)[0].strip(),nmap(b,1)[0].strip()
    p=s.find(a); q=s.find(b,max(p,0))
    if p<0 or q<0: ERR.append((sid,ci,ii,a if p<0 else '',b if q<0 else '')); return ''
    e=m[q+len(b)-1]+1
    while e<len(T) and('\u0591'<=T[e]<='\u05c7' or T[e] in ',.:;)'): e+=1
    x=re.sub(r'</?(?:p|small|b|div|span|sup)[^>]*>','',T[m[p]:e]).strip()
    assert '<' not in x,x[:200]
    first=p==0 
    return ''.join('<p>'+y.strip()+'</p>' for y in (('' if first else '… ')+x+('' if q+len(b)>=len(s.rstrip()) else ' …')).split('\n') if y.strip())
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sip1
OUT={}
for M in (sip1,):
    key=M.KEY; sid,ci=key.split(':'); c=CH(sid,int(ci))
    IT=[N(' '.join(b[1] for b in i['b'])) for i in c['i']]; marks=[]; last=(-1,-1); words=0
    for w,bi,src in M.MARKS:
        w=N(w); hit=[(k,t.index(w)) for k,t in enumerate(IT) if w in t]
        if len(hit)!=1 or IT[hit[0][0]].count(w)!=1: ERR.append(('הסימון לא יחיד או חסר',w,len(hit))); continue
        if hit[0]<=last: ERR.append(('סדר',w))
        last=hit[0]
        s=[['ביאור קצר',None,None,None,'<p>'+bi+'</p>']]
        for x in src:
            lab,(sd,cc,ii)=M.S[x[0]]
            if len(x) in(2,4): ii=x[1]
            a=x[-2:] if len(x)>=3 else (None,None)
            h=cut(sd,cc,ii,*a); s.append([lab,sd,cc,ii,h]); words+=len(N(h).split())
        marks.append({'w':w,'s':s})
    OUT[key]={'tabs':M.TABS,'marks':marks,'links':[],'refs':[]}
    for t in M.TABS:
        for r in ([t['r']] if 'r' in t else t.get('list',[])): CH(r[0],r[1])
    print(key,'סימונים',len(marks),'קטעי מקור',sum(len(m['s'])-1 for m in marks),'מילים',words)
if ERR: print(*ERR,sep='\n'); sys.exit('יש מקורות שלא נמצאו')
json.dump(OUT,open(W+'iyun_sip.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
