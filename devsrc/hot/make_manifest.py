# 🔄 עדכון חי – בונה את רשימת הקבצים וחתימות SHA-256:
#   www/hot.json      – מתפרסם באתר (GitHub Pages): מה יש בגרסה האחרונה
#   www/hot-base.json – נארז בתוך קובץ ההתקנה: מה כבר נמצא בהתקנה (כדי להוריד רק את מה שחסר)
import hashlib,json,os
W='/home/claude/breslever-pro/www/';V=json.load(open('/home/claude/breslever-pro/version.json'))
v=V['version'];url=V.get('hotUrl','https://emona501-prog.github.io/breslever-pro/hot.json')
files=[]
def add(p):
    b=open(W+p,'rb').read();files.append({'p':p,'h':hashlib.sha256(b).hexdigest(),'n':len(b)})
add('index.html')
for r,ds,fs in os.walk(W+'data'):
    for f in sorted(fs):
        add(os.path.relpath(os.path.join(r,f),W).replace(os.sep,'/'))
m={'v':v,'minNative':V.get('minNative','1.3.2'),'files':files}
if V.get('hotOff'):m['off']=True
json.dump(m,open(W+'hot.json','w'),separators=(',',':'))
json.dump({'v':v,'url':url,'files':[f['p'] for f in files if f['p']!='index.html']},open(W+'hot-base.json','w'),separators=(',',':'))
print('hot manifest',v,len(files),'files')
