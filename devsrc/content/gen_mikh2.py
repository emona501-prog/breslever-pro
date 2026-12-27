# ספרי מכתבים: ר׳ ישראל קרדונר (+תיקוני הר"ן), ר׳ יצחק ברייטר, ר׳ אהרן לייב ציגלמן; והשלמות למכתבי אנ"ש (דאשיווסקע, קרקובסקי, גלידמן).
# רק מכתבים שמחבריהם נפטרו לפני יותר מ-70 שנה. בלי הקדמות המלקטים, בלי הערות, בלי ניקוד. מקור: mikh/letters.json
import re,json,os,glob,hashlib,subprocess,sys
D=os.path.dirname(os.path.abspath(__file__)); W=os.path.dirname(os.path.dirname(D))+'/www/'; SH=os.path.dirname(D)+'/shell.html'
esc=lambda t:t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
O=json.load(open(D+'/mikh/letters.json',encoding='utf-8'))
H={'n':'','b':[['H','אַשְׁרֵינוּ שֶׁיֵּשׁ לָנוּ רַבִּי כָּזֶה']]}
def ch(c): return {'t':c['t'],'i':[{'n':'','b':[['p','<b>'+esc(p)+'</b>' if i==0 and re.match('ב(?:"ה|ע"ה|עז)|ברוך ה',p) and len(p)<130 else esc(p)]]} for i,p in enumerate(c['P'])]}
# 1. השלמה למכתבי אנ"ש – בסוף, בלי להזיז הפניות קיימות
P=D+'/sheerit/letters.json'; S=json.load(open(P,encoding='utf-8'))
if not any('דאשיווסקע' in x['a'] for x in S):
    from_t=lambda c:(c['t'].split(' · ')+[''])[1]
    for nm,k in (('רבי אפרים קרקובסקי','krak'),('רבי משה גלידמן','glid')):
        x=next(x for x in S if x['a']==nm)
        for c in O[k]: x['c'].append({'n':'נוסף','h':from_t(c),'P':c['P']})
    S.append({'a':'רבי דוד צבי דאשיווסקע','c':[{'n':c['t'].split(' · ')[0].replace('מכתב ',''),'h':from_t(c),'P':c['P']} for c in O['dash']]})
    json.dump(S,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
subprocess.check_call([sys.executable,D+'/gen_sheerit.py'])
# 2. שלושה ספרים
B=[('karduner','Anash Mikhtevei Karduner','מכתבי ר׳ ישראל קרדונר','מִכְתְּבֵי רַבִּי יִשְׂרָאֵל קַרְדוּנֶר','רַבִּי יִשְׂרָאֵל הַיילְפְּרִין (קַרְדוּנֶר) זַצַ"ל','וְנִסְפָּח: תִּקּוּנֵי הָרַב רַבִּי נַחְמָן','״תיקוני הרב רבי נחמן״ נכתב בצפת בשנת תרמ״ט. שם המחבר אינו ידוע בוודאות. כאן הובאו הדברים עצמם בלבד.'),
('breiter','Anash Mikhtevei Breiter','מכתבי ר׳ יצחק ברייטר','מִכְתְּבֵי רַבִּי יִצְחָק בְּרַייטֶר','רַבִּי יִצְחָק בְּרַייטֶר זַצַ"ל הי"ד','מִכְתָּבִים מִוַּרְשָׁא לְאַנְשֵׁי שְׁלוֹמֵנוּ','המכתבים נלקטו בספר ״שארית יצחק״. כאן הובאו המכתבים בלבד.'),
('zigelman','Anash Mikhtevei Zigelman','מכתבי ר׳ אהרן לייב ציגלמן','מִכְתְּבֵי רַבִּי אַהֲרֹן לֵייבּ צִיגֶלְמַן','רַבִּי אַהֲרֹן לֵייבּ צִיגֶלְמַן זַצַ"ל הי"ד','מִכְתְּבֵי הִתְחַזְּקוּת מִוַּרְשָׁא','המכתבים נלקטו בספרים ״אור צדיקים״ ו״רינת ציון״. כאן הובאו המכתבים בלבד.')]
s=open(SH,encoding='utf-8').read(); m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1)); nat=next(b for b in c['books'] if b and b.get('mkey')=='Anash Nativ Tzadik')
for k,MK,t,tn,au,tag,cr in B:
    vi=next((i for i,b in enumerate(c['books']) if b and b.get('mkey')==MK),None)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    G=[(a,[ch(x) for x in L]) for a,L in O[k]]; G[-1][1][-1]['i'].append(H)
    js=json.dumps([{'id':'v%dg%d'%(vi,j),'short':a,'g':'V%d'%vi,'c':h} for j,(a,h) in enumerate(G)],ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for f in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(f)
    open(W+fn,'w',encoding='utf-8').write(js)
    b=json.loads(json.dumps(nat)); b.update(title=t,titleNiqud=tn,author=au,tag=tag,mkey=MK,credit=cr); c['books'][vi]=b; c['groups'][vi]=t
    urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]; print(vi,fn,[(a,len(h)) for a,h in G])
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]; open(SH,'w',encoding='utf-8').write(s)
