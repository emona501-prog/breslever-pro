# המילון הקצר (milon/words.txt) + אינדקס לערכי ספר הערוך → www/data/milon.json
import json,re,os
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/data/'
D={}
for l in open(HERE+'/milon/words.txt',encoding='utf-8').readlines()+open(HERE+'/milon/words2.txt',encoding='utf-8').readlines()+open(HERE+'/milon/words_zohar.txt',encoding='utf-8').readlines():
    if '|' not in l: continue
    a,b=l.strip('\n').split('|')
    for w in a.split(','):
        w=re.sub(r' \(.*?\)$','',w).strip()
        if b.strip()==w: continue
        if w not in D: D[w]=b.strip()
        elif b.strip() not in D[w]: D[w]+='; '+b.strip()
D['גופא']='גוף; עצמו; "גופא" בתחילת סוגיה – חוזרים לגוף הדברים'; D['דא']='זה, זאת'; D['הא']='הרי; זה, זו'
I=json.load(open('/tmp/dic/arukh_idx.json')); X={}
for k,v in I['x'].items():
    k=re.sub(r'[^א-ת ]','',k).strip()
    if len(k)>1: X.setdefault(k,[]); X[k]+=v
# h = לשון הקודש שנראית כמו ארמית (hebrew_auto.txt: מהמקרא והמשנה; hebrew.txt: ידני, ומינוס = כן לתרגם)
H=set(open(HERE+'/milon/hebrew_auto.txt',encoding='utf-8').read().split()); N=set()
for l in open(HERE+'/milon/hebrew.txt',encoding='utf-8'):
    if l[0]!='#':
        for w in l.split(): (N if w[0]=='-' else H).add(w.lstrip('-'))
H={w for w in H-N if not (w in D and D[w].split(';')[0]==w)}
json.dump({'v':I['vi'],'h':' '.join(sorted(H)),'w':D,'x':{k:v[:6] for k,v in X.items()}},open(W+'milon.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(len(D),len(X),os.path.getsize(W+'milon.json'))
