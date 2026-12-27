# מכתבי אנ"ש – המכתבים בלבד, בלי ניקוד, מתוך 'שארית ישראל' (OCR מוגה: sheerit/letters.json).
# לא נכנסו: שער, הקדמת המלקט, 'יקרא דחיי', הערות המלקט, ושלושה מכתבים שזהות הכותב/שנת הפטירה לא התבררה: קכג, קלז, קלח.
import re,json,os,glob,hashlib
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(D)); W=R+'/www/'; SH=R+'/devsrc/shell.html'
esc=lambda t:t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
O=json.load(open(D+'/sheerit/letters.json',encoding='utf-8')); S=[]
for k,x in enumerate(O):
    ch=[{'t':'מכתב '+c['n']+(' · '+c['h'] if c['h'] else ''),'i':[{'n':'','b':[['p','<b>'+esc(p)+'</b>' if i==0 and re.match('ב(?:״ה|ע״ה|עז)',p) and len(p)<130 else esc(p)]]} for i,p in enumerate(c['P'])]} for c in x['c']]
    S.append((x['a'],ch))
S[-1][1][-1]['i'].append({'n':'','b':[['H','אַשְׁרֵינוּ שֶׁיֵּשׁ לָנוּ רַבִּי כָּזֶה']]})
s=open(SH,encoding='utf-8').read(); m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
MK='Anash Mikhtevei Anash'; vi=next((i for i,b in enumerate(c['books']) if b and b.get('mkey')==MK),None)
if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
js=json.dumps([{'id':'v%dg%d'%(vi,k),'short':a.replace('רבי ','ר׳ '),'g':'V%d'%vi,'c':h} for k,(a,h) in enumerate(S)],ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
for f in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(f)
open(W+fn,'w',encoding='utf-8').write(js)
nat=next(b for b in c['books'] if b and b.get('mkey')=='Anash Nativ Tzadik')
b=json.loads(json.dumps(nat)); b.update(title='מכתבי אנ"ש',titleNiqud='מִכְתְּבֵי אַנְשֵׁי שְׁלוֹמֵנוּ',author='גְּדוֹלֵי אַנְשֵׁי שְׁלוֹמֵנוּ שֶׁבְּכָל הַדּוֹרוֹת',tag='מִכְתָּבִים מִטְּבֶרְיָא, אוּמַן, וַרְשָׁא וִירוּשָׁלַיִם',mkey=MK,credit='המכתבים נלקטו בספר ״שארית ישראל – מכתבי אנ״ש״ (המלקט: ר׳ נתן צבי קעניג). כאן הובאו המכתבים בלבד.')
c['books'][vi]=b; c['groups'][vi]='מכתבי אנ"ש'
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1)); urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]; urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]; open(SH,'w',encoding='utf-8').write(s)
print(vi,fn,len(S),sum(len(h) for a,h in S))
