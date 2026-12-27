# מילון יידיש–עברית קצר (yid/words.txt) → www/data/yid.json. e: צורה → מספר ערך · t: [תרגום, סוג (i/p), צורת רבים]
import json,os
H=os.path.dirname(os.path.abspath(__file__)); T=[]; E={}
for l in open(H+'/yid/words.txt',encoding='utf-8'):
    l=l.strip('\n')
    if not l or l[0]=='#': continue
    p=l.split('|'); f,t,k=p[0],p[1],(p[2] if len(p)>2 else '')
    a=''
    if k=='i' and ';' in t: t,a=[x.strip() for x in t.split(';')]
    T.append([t,k,a] if a else [t,k] if k else [t]); n=len(T)-1
    for w in f.split(','):
        w=w.strip()
        if w: E.setdefault(w,n)
json.dump({'e':E,'t':T},open(H+'/../../www/data/yid.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(len(E),len(T))
