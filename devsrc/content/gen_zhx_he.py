# תרגום לכרכי ההוספות של הזוהר (V127–V135): (1) טקסט שכבר מתורגם בגוף הזוהר – מועתק לפי התאמת המילים (/tmp/ztr.json);
# (2) תרגום מילולי שלנו – zohar_he/V*.txt (פרק.סעיף|תרגום). וההפך: מה שתרגמנו מוצמד גם למקום המקביל בגוף הזוהר, אם חסר שם.
import json,glob,os,re,hashlib,sys
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE+'/../..'); SH='devsrc/shell.html'
s=open(SH,encoding='utf-8').read(); m=re.search(r'(id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m[2]); B=c['books']
R=json.load(open('/tmp/ztr.json')) if os.path.exists('/tmp/ztr.json') else {}
esc=lambda t:t.replace('&','&amp;').replace('<','&lt;')
def put(v,add,over):
    b=B[v]; he=json.load(open('www/data/'+b['zh']))['he'] if b.get('zh') else {}; n=0
    for k,t in add.items():
        if over or not he.get(k): he[k]=t; n+=1
    js=json.dumps({'he':he},ensure_ascii=False,separators=(',',':')); fn='zh/V%d.%s.json'%(v,hashlib.md5(js.encode()).hexdigest()[:8])
    if b.get('zh')!=fn:
        if b.get('zh'): os.remove('www/data/'+b['zh'])
        open('www/data/'+fn,'w',encoding='utf-8').write(js); b['zh']=fn
    print('V%d'%v,b['title'],'+',n,'סה"כ',len(he))
for v,he in R.items():
    if he: put(int(v),he,0)
OWN={}
for f in sorted(glob.glob(HERE+'/zohar_he/V*.txt')):
    v=int(re.search(r'V(\d+)',f)[1]); OWN[v]={('' if l.split('|',1)[0].count('.')>1 else '0.')+l.split('|',1)[0]:esc(l.rstrip('\n').split('|',1)[1]).replace('⏎','<br>') for l in open(f,encoding='utf-8') if '|' in l}
    seen=set() # התווית – בקטע הראשון של כל דף
    for k in list(OWN[v]):
        d=k.rsplit('.',1)[0]
        if d not in seen: seen.add(d); OWN[v][k]='<small>(תרגום מילולי שלנו, בלי ביאור)</small> '+OWN[v][k]
    put(v,OWN[v],1)
# אדרא זוטא (V129) מתוך התרגום של פרשת האזינו (V125): /tmp/v129.json
if os.path.exists('/tmp/v129.json'): put(129,json.load(open('/tmp/v129.json')),1)
# המקבילה בגוף הזוהר (/tmp/zrev.json – rev.py)
if os.path.exists('/tmp/zrev.json'):
    for v,he in json.load(open('/tmp/zrev.json')).items(): put(int(v),he,0)
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):] ; open(SH,'w',encoding='utf-8').write(s)
