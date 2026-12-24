# מימרות מהירושלמי → מדור "מימרות מהירושלמי" בספר הסיפורים (V222, קבוצה v222g21) – תת־מדורים לפי נושא.
# המימרות מוגדרות ב-ymi/ymi*.py: c תת־מדור (אינדקס ב-CATS), t כותרת, m מסכת, at (דף-באינדקס, קטע), to (אופציונלי – קטע הסיום),
# s/e מילות התחלה/סוף (בלי ניקוד), fold – ביאור מלא בלשון הקודש, ins – [(מילים, ביאור בסוגריים מיד אחריהן)].
import json, glob, hashlib, os, re, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'ymi'))
W = '/home/claude/breslever-pro/www/data/'; SH = '/home/claude/breslever-pro/devsrc/shell.html'
CATS = ['מעלת המידות הטובות', 'גנות המידות הרעות', 'מעלת התורה ולומדיה', 'אמונה, תפילה ותשובה', 'דמויות התנאים והאמוראים', 'מעשים שבאו לפני חכמים', 'כללים והלכות קצרות']
MI = []
for f in sorted(glob.glob(os.path.join(HERE, 'ymi', 'ymi*.py')), key=lambda f: int(re.search(r'ymi(\d+)', f).group(1))):
    MI += importlib.import_module(os.path.basename(f)[:-3]).MI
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
ORD = list(VI); DATA = {}
def book(m):
    if m not in DATA:
        vi = VI[m]; DATA[m] = (vi, json.load(open(glob.glob(W + 'b*_V%d.*.json' % vi)[0], encoding='utf-8'))[0]['c'])
    return DATA[m]
per = [[] for _ in CATS]
for S in MI:
    vi, C = book(S['m']); a = tuple(S['at']); b = tuple(S.get('to', a))
    head = ''
    for ci in range(0, a[0] + 1):
        for gi, it in enumerate(C[ci]['i']):
            if (ci, gi) > a: break
            for x in it['b']:
                m = re.match(r'<b class="yh">(.*?)</b>', x[1])
                if m: head = m.group(1)
    segs = []; ci, gi = a
    while True:
        segs.append(plain_html(C[ci]['i'][gi]['b'][-1][1]))
        if (ci, gi) == b: break
        gi += 1
        if gi >= len(C[ci]['i']): ci += 1; gi = 0
    if S.get('s'):
        mm = re.search(rx(S['s']), segs[0]); assert mm, ('start', S['t']); segs[0] = segs[0][mm.start():]
    if S.get('e'):
        mm = re.search(rx(S['e']) + '[.:?!]?', segs[-1]); assert mm, ('end', S['t']); segs[-1] = segs[-1][:mm.end()]
    segs = [x.strip() for x in segs if x.strip()]
    ck, cp = 0, 0
    for ph, tr in S.get('ins', []):
        for k in range(ck, len(segs)):
            x = segs[k]; mm = re.compile(rx(ph) + '[.:?!,]?').search(x, cp if k == ck else 0)
            if mm:
                add = ' <small>(' + tr + ')</small>'; segs[k] = x[:mm.end()] + add + x[mm.end():]; ck, cp = k, mm.end() + len(add); break
        else: raise AssertionError(('ins', S['t'], ph))
    dafname = C[a[0]]['t'].replace('דַּף', 'דף')
    src = 'תלמוד ירושלמי · מסכת %s · %s · %s' % (S['m'], head, dafname)
    B = [['h', S['t'] + '<br><small>' + src + '</small>']] + [['p', x] for x in segs]
    if S.get('fold'): B.append(['fold', ''.join('<p>' + x + '</p>' for x in S['fold']), 'ביאור'])
    B.append(['go', '📖 למקור בירושלמי', 'v%dg0.%d.%d' % (vi, a[0], a[1])])
    per[S['c']].append(((ORD.index(S['m']), a), {'n': '', 'b': B, 'sl': 'v%dg0.%d.%d' % (vi, a[0], a[1]), 'tt': S['t'], 'ss': 'ירושלמי %s · %s' % (S['m'], dafname)}))
    print('✓', CATS[S['c']][:14], '|', S['t'], sum(len(x) for x in segs))
chs = []; items = []
for k, name in enumerate(CATS):
    L = [it for _, it in sorted(per[k], key=lambda z: z[0])]
    if not L: continue
    for j, it in enumerate(L):
        x = {'t': it['tt'], 'k': '', 's': it['ss'], 'id': 'v222g21.%d.%d' % (len(chs), j)}
        if j == 0: x['hd'] = '%s (%d)' % (name, len(L))
        items.append(x); del it['tt']; del it['ss']
    chs.append({'t': name, 'i': L})
F = glob.glob(W + 'b222_V222.*.json')[0]
d = json.load(open(F, encoding='utf-8')); d = [s for s in d if s['id'] != 'v222g21']
d.append({'id': 'v222g21', 'short': 'מימרות מהירושלמי', 'name': '', 'g': 'V222', 'c': chs})
js = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
fn = 'b222_V222.' + hashlib.md5(js.encode()).hexdigest()[:10] + '.json'
open(W + fn, 'w', encoding='utf-8').write(js)
if os.path.basename(F) != fn: os.remove(F)
s = open(SH, encoding='utf-8').read(); s = s.replace(os.path.basename(F), fn); open(SH, 'w', encoding='utf-8').write(s)
st = json.load(open(W + 'stories.json', encoding='utf-8'))
st['g'] = [g for g in st['g'] if g['id'] != 'ymimrot']
gi = [g['id'] for g in st['g']].index('yerushalmi')
st['g'].insert(gi + 1, {'id': 'ymimrot', 't': 'מימרות מהירושלמי', 'sub': 'מימרות התנאים והאמוראים מהתלמוד הירושלמי – כלשונן, לפי נושאים', 'mim': 1, 'items': items})
json.dump(st, open(W + 'stories.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(fn, len(MI), [len(c['i']) for c in chs])
