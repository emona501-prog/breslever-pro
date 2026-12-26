# מימרות מהבבלי → מדור "מימרות מהבבלי" בספר הסיפורים (V222, קבוצה v222g22) – תת־מדורים לפי נושא.
# bmi/*.py: M (שם המסכת כבמפתח Bavli), R = [(c, כותרת, 'ci.gi.pi', 'ci.gi.pi' סיום או None, dict(s,e,ins,fold))]
import json, glob, hashlib, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
W = '/home/claude/breslever-pro/www/data/'; SH = '/home/claude/breslever-pro/devsrc/shell.html'
CATS = ['מעלת המידות הטובות', 'גנות המידות הרעות', 'מעלת התורה ולומדיה', 'אמונה, תפילה ותשובה', 'דמויות התנאים והאמוראים', 'מעשים שבאו לפני חכמים', 'כללים והלכות קצרות', 'האיש ואשתו – בניין הבית', 'מעלת ארץ ישראל', 'פתגמים שאומרים האנשים', 'מעלת הצדקה והחסד', 'דמויות התנ"ך', 'ירושלים, גן עדן והעתיד לבוא']
sh = open(SH, encoding='utf-8').read()
cfg = json.loads(re.search(r'id="bookcfg">(.*?)</script>', sh, re.S).group(1))
VI = {b['mkey'][6:]: i for i, b in enumerate(cfg['books']) if b and str(b.get('mkey', '')).startswith('Bavli ')}
ORD = list(VI)
MI = []
for f in sorted(glob.glob(os.path.join(HERE, 'bmi', '*.py')), key=lambda f: (ORD.index(re.sub(r'\d+\.py$', '', os.path.basename(f)).replace('_', ' ')), int(re.search(r'(\d+)\.py$', f).group(1)))):
    ns = {}; exec(open(f, encoding='utf-8').read(), ns); MI += ns['MI']
NK = '[\u0591-\u05C7]*'
def rx(phrase):
    out = []
    for ch in re.sub(r'[^א-ת ]', '', phrase).strip():
        out.append('[\\s\u05BE.,:;?!\'"״׳()\\[\\]—–-]*' if ch == ' ' else re.escape(ch) + NK + '[״׳"\'()\\[\\]]*')
    return ''.join(out)
def plain_html(t): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t).replace('\u200d', '')).strip()
DATA = {}; BAD = []
def book(m):
    if m not in DATA:
        vi = VI[m]; DATA[m] = (vi, json.load(open(glob.glob(W + 'b*_V%d.*.json' % vi)[0], encoding='utf-8'))[0]['c'], cfg['books'][vi]['title'])
    return DATA[m]
def build(MI, CATS, GID, SHORT, SID, SUB, AFTER):
    per = [[] for _ in CATS]; seen = set()
    for S in MI:
        vi, C, title = book(S['m']); a = tuple(S['at']); b = tuple(S.get('to', a))
        assert (S['m'], a) not in seen, ('dup', S['t']); seen.add((S['m'], a))
        segs = []; ci, gi, pi = a; n = 0
        while True:
            x = C[ci]['i'][gi]['b'][pi]
            if x[0] == 'p': segs.append(plain_html(x[1]))
            if (ci, gi, pi) == b: break
            pi += 1; n += 1; assert n < 40, ('range', S['t'])
            if pi >= len(C[ci]['i'][gi]['b']): gi += 1; pi = 0
            if gi >= len(C[ci]['i']): ci += 1; gi = 0
        if S.get('s'):
            mm = re.search(rx(S['s']), segs[0]); assert mm, ('start', S['t']); segs[0] = segs[0][mm.start() - (segs[0][:mm.start()][-1:] == '״' and segs[0][:mm.start()][-2:-1] in ('', ' ')):]
        if S.get('e'):
            mm = re.search(rx(S['e']) + '[.:?!״]*', segs[-1]); assert mm, ('end', S['t']); segs[-1] = segs[-1][:mm.end()] + S.get('q', '')
        segs = [x.strip() for x in segs if x.strip()]
        ck, cp = 0, 0
        for ph, tr in S.get('ins', []):
            for k in range(ck, len(segs)):
                x = segs[k]; mm = re.compile(rx(ph) + '[.:?!,״]*').search(x, cp if k == ck else 0)
                if mm:
                    add = ' <small>(' + tr + ')</small>'; segs[k] = x[:mm.end()] + add + x[mm.end():]; ck, cp = k, mm.end() + len(add); break
            else: BAD.append(('ins', S['t'], ph))
        daf = C[a[0]]['t'].replace('דַּף', 'דף')
        src = 'תלמוד בבלי · %s · %s' % (title, daf)
        B = [['h', S['t'] + '<br><small>' + src + '</small>']] + [['p', x] for x in segs]
        if S.get('fold'): B.append(['fold', ''.join('<p>' + x + '</p>' for x in S['fold']), 'ביאור'])
        B.append(['go', '📖 למקור בגמרא', 'v%dg0.%d.%d' % (vi, a[0], a[1])])
        per[S['c']].append(((ORD.index(S['m']), a), {'n': '', 'b': B, 'sl': 'v%dg0.%d.%d' % (vi, a[0], a[1]), 'tt': S['t'], 'ss': '%s · %s' % (title.replace('מסכת ', ''), daf)}))
    if BAD: print(*BAD, sep='\n'); sys.exit(1)
    chs = []; items = []
    for k, name in enumerate(CATS):
        L = [it for _, it in sorted(per[k], key=lambda z: z[0])]
        if not L: continue
        for j, it in enumerate(L):
            x = {'t': it['tt'], 'k': '', 's': it['ss'], 'id': GID + '.%d.%d' % (len(chs), j)}
            if j == 0: x['hd'] = '%s (%d)' % (name, len(L))
            items.append(x); del it['tt']; del it['ss']
        chs.append({'t': name, 'i': L})
    F = glob.glob(W + 'b222_V222.*.json')[0]
    d = json.load(open(F, encoding='utf-8')); d = [s for s in d if s['id'] != GID + '']
    d.append({'id': GID + '', 'short': SHORT, 'name': '', 'g': 'V222', 'c': chs})
    js = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
    fn = 'b222_V222.' + hashlib.md5(js.encode()).hexdigest()[:10] + '.json'
    open(W + fn, 'w', encoding='utf-8').write(js)
    if os.path.basename(F) != fn: os.remove(F)
    s = open(SH, encoding='utf-8').read(); s = s.replace(os.path.basename(F), fn); open(SH, 'w', encoding='utf-8').write(s)
    st = json.load(open(W + 'stories.json', encoding='utf-8'))
    st['g'] = [g for g in st['g'] if g['id'] != SID]
    gi = [g['id'] for g in st['g']].index(AFTER)
    st['g'].insert(gi + 1, {'id': SID, 't': SHORT, 'sub': SUB, 'mim': 1, 'items': items})
    json.dump(st, open(W + 'stories.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

    print(fn, len(MI), [len(c['i']) for c in chs])

build(MI, CATS, 'v222g22', 'מימרות מהבבלי', 'bmimrot', 'מימרות התנאים והאמוראים מהתלמוד הבבלי – כלשונן, לפי נושאים', 'ymimrot')
HI = []
for f in sorted(glob.glob(os.path.join(HERE, 'bhi', '*.py'))):
    ns = {}; exec(open(f, encoding='utf-8').read(), ns); HI += ns['MI']
if HI: build(HI, ['הספדים שנאמרו על חכמים', 'מה אירע בפטירת החכמים', 'מעלת ההספד'], 'v222g23', 'הספדים', 'hesped', 'הספדים שנאמרו על חכמי ישראל – כלשון התלמוד הבבלי', 'bmimrot')
