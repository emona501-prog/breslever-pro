# מוסיף מתחת לקטעי יידיש לשונית "תרגום מיידיש" (yid/tr*.txt). להריץ אחרי gen_sheerit / gen_mikh2 (הם בונים את הקבצים מחדש). אפשר להריץ שוב ושוב.
import re,json,glob,os,hashlib
D=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(D))+'/www/'; SH=os.path.dirname(D)+'/shell.html'; T={}; cur=None
for f in sorted(glob.glob(D+'/yid/tr*.txt')):
    for l in open(f,encoding='utf-8'):
        l=l.strip()
        if not l or l[0]=='#': continue
        if l[0]=='@': cur=(int(l[1:].split()[0]),l.split()[1]); assert cur not in T,cur; T[cur]=[]
        elif l[0]=='=': v,r=l[1:].split(); T[cur]=T[(int(v),r)]
        else: T[cur].append(l)
esc=lambda t:t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'); n=0; NK=lambda t:re.sub('[\u0591-\u05bd\u05bf-\u05c7]','',re.sub(r'\s+',' ',t))
s=open(SH,encoding='utf-8').read()
for v in sorted({k[0] for k in T}):
    f=glob.glob(W+'data/b*_V%d.*.json'%v)[0]; d=json.load(open(f,encoding='utf-8'))
    for sc in d:
        for c in sc['c']:
            for i in c.get('i',[]): i['b']=[b for b in i['b'] if not(b[0]=='fold' and len(b)>2 and b[2]=='תרגום מיידיש')]
    for (vv,r),L in T.items():
        if vv!=v: continue
        a,b,c=map(int,r.split('.')); it=d[a]['c'][b]['i'][c]; tx=re.sub('<[^>]+>','',' '.join(x[1] for x in it['b'] if x[0]=='p')); H=[]
        for l in L:
            m=re.match('«(.+?)(…?)» – (.*)$',l)
            if m:
                if re.sub('[״"׳\']','',m.group(1)) not in re.sub('[״"׳\']','',NK(tx)): print('?? לא נמצא בטקסט',v,r,m.group(1))
                H.append('<p class="fnp"><b class="fnk">«'+esc(m.group(1)+m.group(2))+'»</b> – '+esc(m.group(3))+'</p>')
            else: H.append('<p class="fnp">'+esc(l)+'</p>')
        it['b'].append(['fold',''.join(H),'תרגום מיידיש','fn']); n+=1
    js=json.dumps(d,ensure_ascii=False,separators=(',',':')); g=re.sub(r'\.[0-9a-f]+\.json$','.'+hashlib.md5(js.encode()).hexdigest()[:10]+'.json',f)
    os.remove(f); open(g,'w',encoding='utf-8').write(js); s=s.replace('data/'+os.path.basename(f),'data/'+os.path.basename(g))
open(SH,'w',encoding='utf-8').write(s); print('קטעים עם תרגום:',n)
