# מעשיות הירושלמי → מדור "מעשיות הירושלמי" בספר הסיפורים (V222) ובלשונית הסיפורים.
# המעשיות מוגדרות ב-yst/yst*.py: t כותרת, m מסכת, a/b (דף-באינדקס, קטע) התחלה/סוף, s/e מילות התחלה/סוף (בלי ניקוד),
# fold – ביאור מלא בלשון הקודש (למעשה שכולו/רובו ארמית), ins – [(מילים, ביאור בסוגריים מיד אחריהן)], sum – תקציר עדין (לא חובה)
import json, glob, hashlib, os, re, sys, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yst'))
W = '/home/claude/breslever-pro/www/data/'; SH = '/home/claude/breslever-pro/devsrc/shell.html'
ST = []
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yst', 'yst*.py')), key=lambda f: int(re.search(r'yst(\d+)', f).group(1))):
    ST += importlib.import_module(os.path.basename(f)[:-3]).ST
NK = '[\u0591-\u05C7]*'
def rx(phrase):
    out = []
    for ch in re.sub(r'[^א-ת ]', '', phrase).strip():
        out.append('[\\s\u05BE.,:;?!\'"״׳()\\[\\]-]*' if ch == ' ' else re.escape(ch) + NK)
    return ''.join(out)
def plain_html(t): return re.sub(r'<[^>]+>', '', t).replace('\u200d', '')
sh = open(SH, encoding='utf-8').read()
cfg = json.loads(re.search(r'id="bookcfg">(.*?)</script>', sh, re.S).group(1))
VI = {b['mkey'][11:]: i for i, b in enumerate(cfg['books']) if b and str(b.get('mkey', '')).startswith('Yerushalmi ')}
ORD = list(VI)
DATA = {}
def book(m):
    if m not in DATA:
        vi = VI[m]; DATA[m] = (vi, json.load(open(glob.glob(W + 'b*_V%d.*.json' % vi)[0], encoding='utf-8'))[0]['c'])
    return DATA[m]
def heb(n):
    s = ''
    for v, c in ((90, 'צ'), (80, 'פ'), (70, 'ע'), (60, 'ס'), (50, 'נ'), (40, 'מ'), (30, 'ל'), (20, 'כ'), (10, 'י'), (9, 'ט'), (8, 'ח'), (7, 'ז'), (6, 'ו'), (5, 'ה'), (4, 'ד'), (3, 'ג'), (2, 'ב'), (1, 'א')):
        while n >= v: s += c; n -= v
    return s
chs = []; items = []; keys = []
for S in ST:
    vi, C = book(S['m'])
    # פרק/הלכה של תחילת המעשה – הכותרת האחרונה שלפניו
    head = ''
    for ci in range(0, S['a'][0] + 1):
        for gi, it in enumerate(C[ci]['i']):
            if (ci, gi) > tuple(S['a']): break
            for x in it['b']:
                m = re.match(r'<b class="yh">(.*?)</b>', x[1])
                if m: head = m.group(1)
    segs = []; ci, gi = S['a']
    while True:
        if (ci, gi) not in [tuple(x) for x in S.get('skip', [])]: segs.append(plain_html(C[ci]['i'][gi]['b'][-1][1]))
        if (ci, gi) == tuple(S['b']): break
        gi += 1
        if gi >= len(C[ci]['i']): ci += 1; gi = 0
    if S.get('s'):
        mm = re.search(rx(S['s']), segs[0]); assert mm, ('start', S['t']); segs[0] = segs[0][mm.start():]
    if S.get('e'):
        mm = re.search(rx(S['e']) + '[.:?!]?', segs[-1]); assert mm, ('end', S['t']); segs[-1] = segs[-1][:mm.end()]
    segs = [x.strip() for x in segs if x.strip()]
    ck, cp = 0, 0  # הביאורים לפי הסדר – כל חיפוש ממשיך מאחרי הקודם
    for ph, tr in S.get('ins', []):
        for k in range(ck, len(segs)):
            x = segs[k]; mm = re.compile(rx(ph) + '[.:?!,]?').search(x, cp if k == ck else 0)
            if mm:
                add = ' <small>(' + tr + ')</small>'; segs[k] = x[:mm.end()] + add + x[mm.end():]; ck, cp = k, mm.end() + len(add); break
        else: raise AssertionError(('ins', S['t'], ph))
    dafname = C[S['a'][0]]['t'].replace('דַּף', 'דף')
    src = 'תלמוד ירושלמי · מסכת %s · %s · %s' % (S['m'], head, dafname)
    first = [['h', '<small>' + src + '</small>']]
    if S.get('sum'): first.append(['fold', '<p>' + S['sum'] + '</p>', 'תקציר'])
    if S.get('fold'): first.append(['fold', ''.join('<p>' + x + '</p>' for x in S['fold']), 'ביאור'])
    tot = sum(len(x) for x in segs)
    I = []
    if tot < 1600: I.append({'n': '', 'b': first + [['p', x] for x in segs], 'sl': 'v%dg0.%d.%d' % (vi, S['a'][0], S['a'][1])})
    else:
        for k, x in enumerate(segs): I.append({'n': '', 'b': (first if k == 0 else []) + [['p', x]], **({'sl': 'v%dg0.%d.%d' % (vi, S['a'][0], S['a'][1])} if k == 0 else {})})
    I.append({'n': '', 'b': [['go', '📖 למקור בירושלמי', 'v%dg0.%d.%d' % (vi, S['a'][0], S['a'][1])]]})
    ci_ = len(chs); chs.append({'t': S['t'], 'i': I})
    items.append({'t': S['t'], 'k': 'מעשה', 's': 'ירושלמי %s · %s' % (S['m'], dafname), 'id': 'v222g20.%d.0' % ci_}); keys.append((ORD.index(S['m']), tuple(S['a'])))
    print('✓', S['t'], len(segs), tot)
F = glob.glob(W + 'b222_V222.*.json')[0]
d = json.load(open(F, encoding='utf-8')); d = [s for s in d if s['id'] != 'v222g20']
d.append({'id': 'v222g20', 'short': 'מעשיות מתלמוד ירושלמי', 'name': '', 'g': 'V222', 'c': chs})
js = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
fn = 'b222_V222.' + hashlib.md5(js.encode()).hexdigest()[:10] + '.json'
open(W + fn, 'w', encoding='utf-8').write(js)
if os.path.basename(F) != fn: os.remove(F)
s = open(SH, encoding='utf-8').read(); s = s.replace(os.path.basename(F), fn); open(SH, 'w', encoding='utf-8').write(s)
items = [it for _, it in sorted(zip(keys, items), key=lambda z: z[0])]
st = json.load(open(W + 'stories.json', encoding='utf-8'))
st['g'] = [g for g in st['g'] if g['id'] != 'yerushalmi']
gi = [g['id'] for g in st['g']].index('gemara')
st['g'].insert(gi + 1, {'id': 'yerushalmi', 't': 'מעשיות מתלמוד ירושלמי', 'sub': 'מעשיות מהתלמוד הירושלמי – כלשון הירושלמי, עם ביאור', 'items': items})
json.dump(st, open(W + 'stories.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(fn, len(items))
