# קונטרס חנוכה (V36): סדר ההדלקה הקיים + תפילות הבן איש חי + ליקוטי תפילות לשמונת הימים + דיבורים קצרים
import json,glob,re,hashlib,os
W='/home/claude/breslever-pro/www/'; SH='/home/claude/src/shell.html'
def load(v): return json.load(open(glob.glob(W+'data/b*_V%d.*'%v)[0],encoding='utf-8'))
old=glob.glob(W+'data/b*_V36.*')[0]
d=json.load(open(old,encoding='utf-8'))
seder=[c for c in d[0]['c'] if 'סדר הדלקת' in re.sub(r'[֑-ׇ]','',c['t'])][0]
L=open('/home/claude/content/chan/bih.txt',encoding='utf-8').read().split('\n')
L=[x.strip() for x in L]
def lines(a,b): return [x for x in L[a-1:b] if x]
# --- הבן איש חי
assert L[7].startswith('תפילה מיוחדת') and L[19].startswith('בכל יום')
c1={'t':'תְּפִלַּת הַבֶּן אִישׁ חַי לִימֵי חֲנֻכָּה','i':[{'n':'','b':[['ins',L[7]]]}]+[{'n':'','b':[['p',x]]} for x in lines(10,18)]}
c2={'t':'בַּקָּשָׁה לְכָל יוֹם מִימֵי חֲנֻכָּה','i':[{'n':'','b':[['ins',L[19]]]}]+[{'n':'','b':[['p',x]]} for x in lines(22,40)]}
# --- ליקוטי תפילות
T=load(12)
def P(si,ci,ii): return [b[1] for i in ii for b in T[si]['c'][ci]['i'][i]['b'] if b[0]=='p']
zm=T[2]['c'][18]['i']
ORD=['רִאשׁוֹן','שֵׁנִי','שְׁלִישִׁי','רְבִיעִי','חֲמִישִׁי','שִׁשִּׁי','שְׁבִיעִי','שְׁמִינִי']
days=[
 ('לִקּוּטֵי תְּפִלּוֹת חֵלֶק א, תְּפִלָּה יד – לַחֲנֻכָּה',P(0,13,[14])),
 ('לִקּוּטֵי תְּפִלּוֹת חֵלֶק ב, תְּפִלָּה ב – לַחֲנֻכָּה',P(1,1,[17,18])),
 ('לִקּוּטֵי תְּפִלּוֹת חֵלֶק ב, תְּפִלָּה ז – לַחֲנֻכָּה',P(1,6,[18])),
 ('לִקּוּטֵי תְּפִלּוֹת חֵלֶק ב, מִתּוֹךְ תְּפִלָּה לז',[re.sub(r'^<small>[^<]*</small>\s*','',zm[3]['b'][0][1])]),
 ('לִקּוּטֵי תְּפִלּוֹת – לַחֲנֻכָּה',[re.sub(r'^<small>[^<]*</small>\s*','',zm[4]['b'][0][1])]),
 ('לִקּוּטֵי תְּפִלּוֹת חֵלֶק ב, תְּפִלָּה ב – יְמֵי חֲנֻכָּה הֵם יְמֵי הוֹדָאָה (א)',P(1,1,[0,1])),
 ('לִקּוּטֵי תְּפִלּוֹת חֵלֶק ב, תְּפִלָּה ב – יְמֵי חֲנֻכָּה הֵם יְמֵי הוֹדָאָה (ב)',P(1,1,[2])),
 ('לִקּוּטֵי תְּפִלּוֹת חֵלֶק ב, תְּפִלָּה ב – יְמֵי חֲנֻכָּה הֵם יְמֵי הוֹדָאָה (ג)',P(1,1,[3])),
]
assert all(p for _,p in days)
c3={'t':'לִקּוּטֵי תְּפִלּוֹת לִשְׁמוֹנַת יְמֵי חֲנֻכָּה','i':[{'n':'','b':[['ins','תפילות מוהרנ"ת על חנוכה, מחולקות לשמונת הימים – קטע לכל יום. לוחצים על היום והתפילה נפתחת.']]}]+
 [{'n':'','b':[['fold','<div class="fold-sub">%s</div>'%src+''.join('<p>%s</p>'%x for x in ps),'נֵר '+ORD[k]]]} for k,(src,ps) in enumerate(days)]}
# --- דיבורים קצרים
A=load(11)[2]['c'][10]['i']; B=load(41)[0]['c'][20]['i']
c4={'t':'דִּבּוּרִים קְצָרִים עַל חֲנֻכָּה','i':
 [{'n':'','b':[['h','מִתּוֹךְ לִקּוּטֵי עֵצוֹת – מוֹעֲדֵי ה׳, חֲנֻכָּה']]}]+[{'n':'','b':[b for b in it['b'] if b[0]=='p']} for it in A]+
 [{'n':'','b':[['h','מִתּוֹךְ הָעֵצוֹת הַמְבֹאָרוֹת – יְמֵי הַחֲנֻכָּה']]}]+[{'n':'','b':[b for b in it['b'] if b[0]=='p']} for it in B]}
d[0]['short']='קֻנְטְרֵס חֲנֻכָּה'
d[0]['c']=[seder,c1,c2,c3,c4]
js=json.dumps(d,ensure_ascii=False,separators=(',',':'))
pre=re.match(r'(b\d+_V36)\.',os.path.basename(old)).group(1)
fn='data/%s.%s.json'%(pre,hashlib.md5(js.encode()).hexdigest()[:10])
open(W+fn,'w',encoding='utf-8').write(js)
if os.path.basename(old)!=os.path.basename(fn): os.remove(old)
s=open(SH,encoding='utf-8').read()
s,n=re.subn(r'data/b\d+_V36\.[0-9a-f]+\.json',fn,s); assert n>=1,n
open(SH,'w',encoding='utf-8').write(s)
print(fn,n,[ (re.sub(r'[֑-ׇ]','',c['t']),len(c['i'])) for c in d[0]['c']])
