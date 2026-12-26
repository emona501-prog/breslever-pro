# המילון הקצר (milon/words.txt) + אינדקס לערכי ספר הערוך → www/data/milon.json
import json,re,os
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/data/'
D={}
for l in open(HERE+'/milon/words.txt',encoding='utf-8'):
    if '|' not in l: continue
    a,b=l.strip('\n').split('|')
    for w in a.split(','):
        w=re.sub(r' \(.*?\)$','',w).strip()
        if b.strip()==w: continue
        if w not in D: D[w]=b.strip()
        elif b.strip() not in D[w]: D[w]+='; '+b.strip()
I=json.load(open('/tmp/dic/arukh_idx.json')); X={}
for k,v in I['x'].items():
    k=re.sub(r'[^א-ת ]','',k).strip()
    if len(k)>1: X.setdefault(k,[]); X[k]+=v
json.dump({'v':I['vi'],'w':D,'x':{k:v[:6] for k,v in X.items()}},open(W+'milon.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(len(D),len(X),os.path.getsize(W+'milon.json'))
