# הסתרת "מכתבי שמואל" (V443) עד לקבלת רשות מהיורשים. מקום הכרך נשמר כדי שמספרי הכרכים לא יזוזו.
# להחזרה: git checkout 67538bb -- devsrc/content/shmuel/letters.json ; python3 devsrc/content/gen_shmuel.py ; cmx, cms, skel, build
import re,json,os,glob,hashlib
D=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(D))+'/www/'; SH=os.path.dirname(D)+'/shell.html'
s=open(SH,encoding='utf-8').read(); m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
vi=next(i for i,b in enumerate(c['books']) if b and b.get('mkey')=='Anash Mikhtevei Shmuel'); b=c['books'][vi]; b.update(hidden=True,cat='hidden'); b.pop('tab',None)
js=json.dumps([{'id':'v%dg0'%vi,'short':'מכתבי שמואל','g':'V%d'%vi,'c':[{'t':'הספר אינו זמין כרגע','i':[{'n':'','b':[['p','הספר הוסר זמנית מהאפליקציה.']]}]}]}],ensure_ascii=False,separators=(',',':'))
fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
for f in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(f)
open(W+fn,'w',encoding='utf-8').write(js)
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; s=re.sub(r'data/b\d+_V%d\.[0-9a-f]+\.json'%vi,fn,s); open(SH,'w',encoding='utf-8').write(s); print(fn)
