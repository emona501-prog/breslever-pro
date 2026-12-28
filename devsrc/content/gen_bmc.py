# באר מים חיים על התורה כספר שלם (לפי פרשיות). שימוש: python3 gen_bmc.py <merged.json מספריא>
# המהדורה בספריא: ירושלים תשנ"א, רישיון "לא ידוע" (לא כתוב איסור) – הוכנס לפי החלטת יוסי 2026-12-28. נכנס רק גוף הספר, בלי הערות שוליים.
import json,re,glob,os,sys,hashlib,html
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); W=ROOT+'/www/'; SH=ROOT+'/devsrc/shell.html'
_g=open(HERE+'/gen_chasidut.py',encoding='utf-8').read(); exec(_g[_g.index('def heb('):_g.index('BOOKS=[')])
D=json.load(open(sys.argv[1],encoding='utf-8'))['text']
P=[('Genesis','ספר בראשית','בראשית 1:1|נח 6:9|לך לך 12:1|וירא 18:1|חיי שרה 23:1|תולדות 25:19|ויצא 28:10|וישלח 32:4|וישב 37:1|מקץ 41:1|ויגש 44:18|ויחי 47:28'),
('Exodus','ספר שמות','שמות 1:1|וארא 6:2|בא 10:1|בשלח 13:17|יתרו 18:1|משפטים 21:1|תרומה 25:1|תצוה 27:20|כי תשא 30:11|ויקהל 35:1|פקודי 38:21'),
('Leviticus','ספר ויקרא','ויקרא 1:1|צו 6:1|שמיני 9:1|תזריע 12:1|מצורע 14:1|אחרי מות 16:1|קדושים 19:1|אמור 21:1|בהר 25:1|בחוקותי 26:3'),
('Numbers','ספר במדבר','במדבר 1:1|נשא 4:21|בהעלותך 8:1|שלח 13:1|קרח 16:1|חקת 19:1|בלק 22:2|פינחס 25:10|מטות 30:2|מסעי 33:1'),
('Deuteronomy','ספר דברים','דברים 1:1|ואתחנן 3:23|עקב 7:12|ראה 11:26|שופטים 16:18|כי תצא 21:10|כי תבוא 26:1|נצבים 29:9|וילך 31:1|האזינו 32:1|וזאת הברכה 33:1')]
MAXC=60000; Lc=lambda t:len(re.sub('[^א-ת]','',re.sub('<[^>]+>','',t)))
clean=lambda t:re.sub(r'<i [^>]*>.*?</i>','',re.sub(r'<sup[^>]*>.*?</sup>','',t,flags=re.S),flags=re.S)
secs=[];a=o=0
for en,sn,ps in P:
    st=[(x.rsplit(' ',1)[0],tuple(map(int,x.rsplit(' ',1)[1].split(':')))) for x in ps.split('|')]; by={n:[] for n,_ in st}
    for ci,c_ in enumerate(D[en]):
        for vi_,v in enumerate(c_):
            u=[x for x in flat(v) if x.strip()]
            if not u: continue
            pr=[n for n,s_ in st if s_<=(ci+1,vi_+1)][-1]; a+=sum(Lc(clean(x)) for x in u); by[pr].append(((ci+1,vi_+1),items(u,heb(ci+1)+', '+heb(vi_+1))))
    chs=[]
    for n,_ in st:
        grp=[];cur=[];k=0
        for ref,its in by[n]:
            z=sum(len(i['b'][0][1]) for i in its)
            if cur and k+z>MAXC: grp.append(cur);cur=[];k=0
            cur.append((ref,its));k+=z
        if cur: grp.append(cur)
        for g in grp:
            f,l=g[0][0],g[-1][0]; F=gr(heb(f[0]))+' '+gr(heb(f[1])); L=gr(heb(l[0]))+' '+gr(heb(l[1]))
            t='פרשת '+n if n!='וזאת הברכה' else n
            chs.append({'t':t if len(grp)==1 else t+' · '+(F if f==l else F+' – '+L),'i':[i for _,x in g for i in x]})
        if not grp: print('ריק:',n)
    secs.append((sn,chs)); o+=sum(Lc(i['b'][0][1]) for h in chs for i in h['i'])
    print(sn,len(chs),[h['t'] for h in chs][:6],max(sum(len(i['b'][0][1]) for i in h['i']) for h in chs))
print('אותיות',a,o); assert a==o
s=open(SH,encoding='utf-8').read(); m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1)); mk="Chasidut Be'er Mayim Chaim"
vi=next((i for i,b in enumerate(c['books']) if b and b.get('mkey')==mk),None)
if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
R=next(b for b in c['books'] if b and b.get('cat')=='chasidut' and b['title']=='ארץ החיים'); T=next(b for b in c['books'] if b and b['title']=='מאור ושמש' and b.get('cat')=='chasidut')
js=json.dumps([{'id':'v%dg%d'%(vi,i),'short':n,'g':'V%d'%vi,'c':h} for i,(n,h) in enumerate(secs)],ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
open(W+fn,'w',encoding='utf-8').write(js)
c['books'][vi]=dict(T,title='באר מים חיים',titleNiqud='בְּאֵר מַיִם חַיִּים – עַל הַתּוֹרָה',author='רַבִּי חַיִּים מִטְּשֶׁרְנוֹבִיץ',credit='הטקסט: מתוך מאגר ספריא (Sefaria), לפי מהדורת ירושלים תשנ״א.',ord=round(R['ord']-.005,3),mkey=mk)
c['groups'][vi]='באר מים חיים'; urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]; urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s); s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]; open(SH,'w',encoding='utf-8').write(s); print('V',vi,len(js)//1000,'K',R['ord'],T['ord'])
