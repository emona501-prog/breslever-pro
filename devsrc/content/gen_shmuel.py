# מכתבי שמואל (חלק ב) – מתוך shmuel/letters.json (פוענח מה-PDF, ראו shmuel/extract_pdf.txt). לשונית "מכתבי אנשי שלומנו"
import re,json,os,glob,hashlib
D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(D)); W=R+'/www/'; SH=R+'/devsrc/shell.html'
esc=lambda t:t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
L=json.load(open(D+'/shmuel/letters.json',encoding='utf-8')); ch=[]
YR=r'(?:תפר״ח|תרצדי״ק|תר[א-ת]{0,2}״[א-ת]|תש[א-ת]{0,2}״[א-ת])'
def title(x):
    n=x['l'].replace('״','').replace('׳',''); d=' '.join(t for k,t in x['p'][:2] if k=='d')[:260]
    y=re.search(YR,d); s=''
    m=re.search(r'\[([^\]]*'+YR+r')\]',d)
    if m and m.group(1)!=y.group(): s=m.group(1)
    elif m:
        s=re.split(r' (?:פה|פעה״ק|בעה״ק|עיה״ק|ירושלים|מירון|צפת)(?= |$)|\[',re.sub(r'^ב(?:״ה|עזהי״ת),? ','',d))[0].strip()+' '+y.group()
        if len(s)>42: s=y.group()
    elif y:
        s=re.sub(r'^ב(?:״ה|עזהי״ת),? ','',d[:y.end()])
        s=re.sub(r' (?:פה|פעה״ק|בעה״ק|עיה״ק|לפ״ק)\b.*?(?= '+YR+')','',s); s=re.sub(r'שנת ','',s)
        if len(s)>42: s=y.group()
    return 'מכתב '+n+(' · '+s if s else '')
for x in L:
    I=[]
    for i,(k,t) in enumerate(x['p']):
        h=re.sub('\x01([^\x02]+)\x02',r'<sup class="fnr">\1</sup>',esc(t))
        b=[['p','<b>'+h+'</b>' if k=='d' and i==0 else h]]
        F=[n for n in x['n'] if n['i']==i]
        if F: b.append(['fold',''.join('<p class="fnp"><b class="fnk">'+n['k']+'</b> '+esc(n['t'])+'</p>' for n in F),'תרגום מיידיש והערה' if len(F)==1 else 'תרגום מיידיש והערות (%d)'%len(F),'fn'])
        I.append({'n':'','b':b})
    ch.append({'t':title(x),'i':I})
ch[-1]['i'].append({'n':'','b':[['H','אַשְׁרֵינוּ שֶׁיֵּשׁ לָנוּ רַבִּי כָּזֶה']]})
s=open(SH,encoding='utf-8').read(); m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
MK='Anash Mikhtevei Shmuel'; vi=next((i for i,b in enumerate(c['books']) if b and b.get('mkey')==MK),None)
if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
js=json.dumps([{'id':'v%dg0'%vi,'short':'מכתבי שמואל','g':'V%d'%vi,'c':ch}],ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
for f in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(f)
open(W+fn,'w',encoding='utf-8').write(js)
nat=next(b for b in c['books'] if b and b.get('mkey')=='Anash Nativ Tzadik')
b=json.loads(json.dumps(nat)); b.update(title='מכתבי שמואל',titleNiqud='מִכְתְּבֵי שְׁמוּאֵל',author='רַבִּי שְׁמוּאֵל הַלֵּוִי הוֹרוֹוִיץ זצ"ל',tag='מִכְתָּבֵי הִתְחַזְּקוּת וְכִסּוּפִים לְצִיּוֹן רַבֵּנוּ',mkey=MK,credit='מכתבי ר׳ שמואל הלוי הורוויץ, חלק ב. הסורק: ספריית ajew.org.'.replace('הסורק','מקור הקובץ'))
c['books'][vi]=b; c['groups'][vi]='מכתבי שמואל'
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1)); urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]; urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]; mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s)
s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]; open(SH,'w',encoding='utf-8').write(s)
print(vi,fn,len(ch)); print([x['t'] for x in ch])
