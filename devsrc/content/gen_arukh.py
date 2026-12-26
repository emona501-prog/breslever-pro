# ספר הערוך (ספריא, לובלין 1883, נחלת הכלל). שימוש: python3 gen_arukh.py arukh.json
import json,re,sys,os,html,hashlib,glob
HERE=os.path.dirname(os.path.abspath(__file__)); W=HERE+'/../../www/'; SH=HERE+'/../shell.html'
T=json.load(open(sys.argv[1],encoding='utf-8'))['text']
ABC='אבגדהוזחטיכלמנסעפצקרשת'; HE='אלף בית גימל דלת הא ויו זיין חית טית יוד כף למד מם נון סמך עין פא צדי קוף ריש שין תיו'.split()
FIN=str.maketrans('ךםןףץ','כמנפצ')
def hd(e):
    m=re.match(r'\s*<b><big>(.*?)</big></b>[\s\xa0]*(.*)$',e,re.S); return (re.sub('<[^>]+>','',m.group(1)).strip(' .:()[]'),m.group(2).strip()) if m else None
def cl(t):
    t=re.sub(r'[\xa0\s]+',' ',t); t=re.sub(r'</?big>','',t)
    # התרגום לאשכנזית-גרמנית שהוסיפו בדפוס לובלין (לבקשת יוסי – הוסר), כולל סוגריים שבורים
    t=re.sub(r'^\s*\[[^\]()]*[\])]\s*[.:,]?\s*','',t) if re.match(r'^\s*\[[^\]()]*[\])]',t) else re.sub(r'^\s*\[[^\]()]*(?=\()','',t)
    t=re.sub(r'^\s*\([^\]()]*\]\s*[.:,]?\s*','',t)
    if 'ערך' not in t[:70]: t=re.sub(r'^[^\[\]()<]{1,70}\]\s*[.:,]?\s*','',t)
    t=re.sub(r'\(ולדעת המוסיף איין יריד[^)]*\)\s*','',t)
    t=re.sub(r'\s*\[([^\]()]*)\]\s*',lambda m:m.group(0) if m.group(1) in('במ"ק כא','נחמן') else ' ',t).strip()
    return t
vi=[len([0])]; s=open(SH,encoding='utf-8').read(); m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
ex={b['mkey']:i for i,b in enumerate(c['books']) if b and b.get('mkey')}; mk='Milon Arukh'; vi=ex.get(mk)
if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
K=list(T); S=[]; IDX={}
S.append({'short':'הקדמת מוסף הערוך','c':[{'t':'הַקְדָּמַת רַבִּי בִּנְיָמִין מוּסַפְיָא','i':[{'n':'','b':[['p',cl(x)]]} for x in T[K[0]]]}]})
n=0; DROP=[]
for li,k in enumerate(K[1:]):
    E=[]
    for e in T[k]:
        h=hd(e)
        if h: E.append(h)
        elif E and not re.search('של[םמ]|סליק',e): E[-1]=(E[-1][0],E[-1][1]+' '+e)
    E2=[]
    for w,x in E:
        if E2 and E2[-1]==('אא',''): E2[-1]=('אא',w+' '+x); continue      # הערך נחתך בדפוס הדיגיטלי: "בשבת..." הוא המשכו
        if len(re.sub('<[^>]+>|[ .:]','',cl(x)))<2:
            if w=='אא': E2.append((w,''))
            else: DROP.append(w)
            continue
        E2.append((w,x))
    E=E2; G=[]; 
    for h in E:
        k2=h[0].translate(FIN)[:2]
        if G and ((G[-1][0]==k2 and len(G[-1][1])<30) or len(G[-1][1])<8): G[-1][1].append(h)
        else: G.append((k2,[h]))
    C=[]
    for _,g in G:
        a,b=g[0][0],g[-1][0]; ci=len(C)
        for j,(w,x) in enumerate(g): IDX.setdefault(w.translate(FIN).replace('"','').replace("'",''),[]).append('%d.%d.%d'%(li+1,ci,j))
        C.append({'t':a if a==b else a+' – '+b,'i':[{'n':'','b':[['h',w],['p',cl(x)]]} for w,x in g]}); n+=len(g)
    S.append({'short':'אות '+HE[li],'c':C})
secs=[{'id':'v%dg%d'%(vi,i),'short':x['short'],'g':'V%d'%vi,'c':x['c']} for i,x in enumerate(S)]
js=json.dumps(secs,ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
open(W+fn,'w',encoding='utf-8').write(js)
json.dump({'vi':vi,'x':IDX},open('/tmp/dic/arukh_idx.json','w'),ensure_ascii=False)
c['books'][vi]={"title":"ספר הערוך","titleNiqud":"סֵפֶר הֶעָרוּךְ","author":"רַבֵּנוּ נָתָן מֵרוֹמִי","tag":"מִלּוֹן לַתַּלְמוּד, לַמִּדְרָשִׁים וְלַתַּרְגּוּם","pre2":"","heroSize":38,"bg":"sky","heroArt":"torah","planWord":"ערכים","cat":"milon","credit":"הטקסט: דפוס לובלין תרמ\"ג (1883), עם תוספות \"מוסף הערוך\" (א\"ב – אמר בנימין), נחלת הכלל, מתוך מאגר ספריא (Sefaria).","words":{"sections":"אותיות","section":"אות","chapters":"ערכים","chapterOne":"קבוצת ערכים אחת","items":"ערכים","item":"ערך","next":"הבא","prev":"הקודם"},"ord":2890,"mkey":mk}
c['groups'][vi]='ספר הערוך'
ids=[x['id'] for x in c['libTabs']]
if 'milon' not in ids: c['libTabs'].insert(ids.index('gemara')+1,{"id":"milon","t":"מילון הש\"ס"})
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s); urls=[u for u in json.loads(mu.group(1)) if not re.search(r'_V%d\.'%vi,u)]+[fn]; urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s); s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
open(SH,'w',encoding='utf-8').write(s); print(vi,'ערכים',n,'קבוצות',[len(x['c']) for x in S],len(IDX),max(len(b[1]) for x in secs for h in x['c'] for i in h['i'] for b in i['b'])); print([h['t'] for h in S[1]['c']][:12])
print('הוסרו (רק תרגום לועזי):',DROP)
