# קונטרס השובבי"ם (V520) – שני חלקים: המורחב והמקוצר. מקור: content.json
import json,re,hashlib,os,glob
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(D+'/../../..'); W=R+'/www/'; SH=R+'/devsrc/shell.html'
C=json.load(open(D+'/content.json',encoding='utf-8'))
src=lambda t:re.sub(r'\s*<span class="src">(.*?)</span>',r' <small>\1</small>',t,flags=re.S)
IN='שלצד הקו הזהוב'
def conv(L):
    ch=[];pend=[]
    def add(*b):
        ch[-1]['i'].append({'n':'','b':pend+[list(x) for x in b]}); pend.clear()
    for o in L:
        o=o.strip()
        if o.startswith('<!--np'): continue
        m=re.match(r'<h1[^>]*>(.*)</h1>$',o)
        if m: assert not pend; ch.append({'t':m[1],'i':[]}); continue
        if o=='<!--luach-->':
            t=re.sub(r'<table>','<table class="shv-t">',C['table'])
            add(['ins','השנה מעוברת, ועל כן נמנו גם תרומה ותצוה. הלוח חושב על ידי המלקט.'+src(t)]); continue
        m=re.match(r'<h2[^>]*>(.*?)</h2>(.*)$',o,re.S)
        if m:
            pend.append(['h',m[1]]); o=m[2]
            if not o: continue
        if o.startswith('<ul'):
            for x in re.findall(r'<li>(.*?)</li>',o,re.S): add(['p',src(x)])
            continue
        m=re.match(r'<p class="(\w+)[^"]*"[^>]*>(.*)</p>$',o,re.S); assert m,o[:80]
        t=src(m[2])
        if m[1]=='ed': t=t.replace(IN,'הקטנות').replace(' הקונטרס טעון גניזה.','')
        add(['H','אַשְׁרֵינוּ שֶׁיֵּשׁ לָנוּ רַבִּי כָּזֶה'] if m[1]=='end' else ['ins' if m[1]=='ed' else 'p',t])
    assert not pend; return ch
s=open(SH,encoding='utf-8').read(); m=re.search(r'(id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m[2])
MK='Kuntres Shovavim'; vi=next((i for i,b in enumerate(c['books']) if b and b.get('mkey')==MK),len(c['books']))
b=json.loads(json.dumps(c['books'][55])); b.update(title='קונטרס השובבי"ם',titleNiqud='קוּנְטְרֵס הַשּׁוֹבָבִי״ם',author='דִּבְרֵי מוֹהֲרַנַ״ת, אַנְשֵׁי שְׁלוֹמֵנוּ וְסִפְרֵי קֹדֶשׁ',tag='דִּבּוּרִים, הַנְהָגוֹת וּתְפִלּוֹת לִימֵי הַשּׁוֹבָבִי״ם · הַמֻּרְחָב וְהַמְקֻצָּר',pre2='',heroSize=34,planWord='קטעים',mkey=MK)
b['words'].update(sections='קונטרסים',section='קונטרס',chapters='פרקים',chapterOne='פרק אחד',items='קטעים',item='קטע',next='הפרק הבא',prev='הפרק הקודם')
if vi==len(c['books']): c['books'].append(b); c['groups'].append(b['title'])
else: c['books'][vi]=b; c['groups'][vi]=b['title']
G='V%d'%vi
d=[{'id':'v%dg%d'%(vi,k),'short':t,'g':G,'c':conv(C[x])} for k,(x,t) in enumerate((('full','הקונטרס המורחב'),('short','הקונטרס המקוצר')))]
js=json.dumps(d,ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
for f in glob.glob(W+'data/b*_V%d.*'%vi): os.remove(f)
open(W+fn,'w',encoding='utf-8').write(js)
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
u=re.search(r'(window\.BOOK_DATA_URLS=)(\[.*?\])',s); U=[x for x in json.loads(u[2]) if '_V%d.'%vi not in x]+[fn]
s=s[:u.start(2)]+json.dumps(U,ensure_ascii=False,separators=(',',':'))+s[u.end(2):]
if '.shv-t{' not in s: s=s.replace('.pdf-dl{display:flex','.shv-t{width:100%;border-collapse:collapse;margin:10px 0 2px;font-size:.92em}.shv-t th,.shv-t td{border:1px solid var(--gold,#c9a54a);padding:5px 6px;text-align:right}.pdf-dl.sm{margin:0 0 7px;padding:9px 12px}button.pdf-dl{width:calc(100% - 28px);cursor:pointer;font:inherit}.pdf-dl{display:flex',1); assert '.shv-t{' in s
open(SH,'w',encoding='utf-8').write(s)
print(vi,fn,[(x['short'],[(y['t'],len(y['i'])) for y in x['c']]) for x in d])
