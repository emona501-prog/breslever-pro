# תלמוד ירושלמי לברסלב PRO: כרך לכל מסכת, פרק = דף (דפוס וילנא), ומפרשי הירושלמי בלשונית "מפרשים" (בלי ביאור הרב טשינגל)
# מקור: ספריית אוצריא (הטקסט המנוקד של ספריא + מפרשי דפוס וילנא וקישורי השורות)
# שימוש: python3 gen_yerushalmi.py <otzaria-library root> <shell.html>
import json, re, glob, os, sys, hashlib, html
ROOT, SH = sys.argv[1], sys.argv[2]
W = '/home/claude/breslever-pro/www/'
MAIN = ROOT + '/אוצריא/תלמוד ירושלמי/'
SED = [('yzeraim', 'סדר זרעים', ['ברכות', 'פאה', 'דמאי', 'כלאים', 'שביעית', 'תרומות', 'מעשרות', 'מעשר שני', 'חלה', 'ערלה', 'ביכורים']),
       ('ymoed', 'סדר מועד', ['שבת', 'עירובין', 'פסחים', 'יומא', 'שקלים', 'סוכה', 'ראש השנה', 'ביצה', 'תענית', 'מגילה', 'חגיגה', 'מועד קטן']),
       ('ynashim', 'סדר נשים', ['יבמות', 'סוטה', 'כתובות', 'נדרים', 'נזיר', 'גיטין', 'קידושין']),
       ('ynezikin', 'סדר נזיקין', ['בבא קמא', 'בבא מציעא', 'בבא בתרא', 'סנהדרין', 'מכות', 'שבועות', 'עבודה זרה', 'הוריות']),
       ('ytahorot', 'סדר טהרות', ['נדה'])]
ALT = {'ביכורים': 'בכורים'}
MEF = [('פני משה', 'פני משה'), ('קרבן העדה', 'קרבן העדה'), ('מראה הפנים', 'מראה הפנים'), ('שיירי קרבן', 'שיירי קרבן'),
       ('עמודי ירושלים', 'עמודי ירושלים'), ('חידושי רידבז', 'רידב"ז'), ('תוספות הריד', 'תוספות הרי"ד'), ('חידושי חתם סופר', 'חתם סופר'),
       ('ככר לאדן', 'ככר לאדן'), ('הגהות מהרם די לונזאנו', 'מהר"ם די לונזאנו'), ('הגהות יפמ', 'יפ"מ'), ('הגהות רדא', 'רד"א'),
       ('חידושי מהרא גריידץ', 'מהר"א גריידץ')]
WORDS = {"sections": "חלקים", "section": "חלק", "chapters": "דפים", "chapterOne": "דף אחד", "items": "קטעים", "item": "קטע", "next": "הדף הבא", "prev": "הדף הקודם"}
CRED = 'טקסט הירושלמי המנוקד: מהדורת היינריך גוגנהיימר (De Gruyter) במאגר ספריא (Sefaria), רישיון CC BY-NC – לשימוש לא מסחרי בלבד. המפרשים (פני משה, קרבן העדה, מראה הפנים ועוד): דפוס וילנא, מתוך מאגר ספריא דרך ספריית אוצריא. חלוקת הדפים לפי דפוס וילנא.'
TG = re.compile('<[^>]+>'); NK = re.compile('[\u0591-\u05C7\u200d\u200e\u200f]')
def heb(n):
    s = ''
    for v, c in ((400, 'ת'), (300, 'ש'), (200, 'ר'), (100, 'ק')):
        while n >= v: s += c; n -= v
    if n == 15: return s + 'טו'
    if n == 16: return s + 'טז'
    for v, c in ((90, 'צ'), (80, 'פ'), (70, 'ע'), (60, 'ס'), (50, 'נ'), (40, 'מ'), (30, 'ל'), (20, 'כ'), (10, 'י'), (9, 'ט'), (8, 'ח'), (7, 'ז'), (6, 'ו'), (5, 'ה'), (4, 'ד'), (3, 'ג'), (2, 'ב'), (1, 'א')):
        while n >= v: s += c; n -= v
    return s
def gr(s): return s + '׳' if len(s) == 1 else s[:-1] + '״' + s[-1]
def norm(t): return re.sub(r'\s+', ' ', re.sub(r'[^א-ת ]', '', NK.sub('', TG.sub('', t)))).strip()
def esc(t): return html.escape(html.unescape(t.replace('&nbsp;', ' ')), quote=False)
def txt(t):
    """ שורת טקסט ראשי → html פשוט: משנה/גמרא מודגשים, בלי תגיות אחרות """
    t = re.sub(r'<i [^>]*></i>', '', t)
    t = re.sub(r'^\s*\([א-ת]+\)\s*', '', t)
    t = re.sub(r'<strong>\s*<big>(.*?)</big>\s*</strong>', lambda m: '\x01' + TG.sub('', m.group(1)) + '\x02', t)
    t = re.sub(r'</?(strong|b)>', lambda m: '\x01' if m.group(0)[1] != '/' else '\x02', t)
    t = esc(TG.sub('', t)).replace('\x01', '<b>').replace('\x02', '</b>')
    t = re.sub(r'<b>\s*</b>', '', t)
    return re.sub(r'\s+', ' ', t).strip()
def find(pat, name):
    for nm in (name, ALT.get(name, name)):
        g = glob.glob(pat.replace('{}', nm))
        if g: return g[0]
    return None
def pieces(t, mx=650):
    """ פסקה ארוכה → כמה קטעים, בסוף משפט ולא בתוך תגית """
    if len(t) <= mx * 1.35: return [t]
    out = []; cur = ''
    for part in re.split(r'(?<=[.:?!])\s+(?![^<]*>)', t):
        if cur and len(cur) + len(part) > mx: out.append(cur); cur = part
        else: cur = (cur + ' ' + part) if cur else part
    if cur: out.append(cur)
    res = []; carry = ''
    for o in out:
        o = carry + o; carry = ''
        if o.count('<b>') > o.count('</b>'): o += '</b>'; carry = '<b>'
        res.append(o)
    return res

def main_text(path):
    """ → רשימת שורות: (מספר שורה 1-, פרק, הלכה, [(דף, html)...]) – שורה שעובר בה דף נחתכת במקום הסימן """
    L = open(path, encoding='utf-8').read().split('\n'); daf = 1; rows = []; pe = ha = ''
    for i, l in enumerate(L):
        m = re.match(r'<h([23])>(.*?)</h', l)
        if m:
            if m.group(1) == '2': pe = TG.sub('', m.group(2)).strip(); ha = ''
            else: ha = TG.sub('', m.group(2)).strip()
            continue
        if l.startswith('<h1') or not l.strip(): continue
        parts = []; last = 0
        for x in re.finditer(r'<i data-overlay="Vilna Pages" data-value="(\d+)([ab])"></i>', l):
            d = int(x.group(1))
            if d != daf:
                seg = l[last:x.start()]
                if TG.sub('', seg).strip(): parts.append((daf, seg))
                last = x.end(); daf = d
        parts.append((daf, l[last:]))
        rows.append((i + 1, pe, ha, [(d, txt(s)) for d, s in parts if txt(s)]))
    return rows

def coms(name):
    """ → {שורה בטקסט הראשי: [(מפרש, דיבור, טקסט), ...]} """
    res = {}
    for folder, label in MEF:
        f = find(MAIN + 'מפרשים/' + folder + ' על תלמוד ירושלמי/*/' + folder + ' על תלמוד ירושלמי {}.txt', name)
        lk = find(ROOT + '/links/' + folder + ' על תלמוד ירושלמי {}_links.json', name)
        if not f or not lk: continue
        L = open(f, encoding='utf-8').read().split('\n')
        mp = {}
        for x in json.load(open(lk, encoding='utf-8')):
            p2 = (x.get('path_2') or '').replace('\\', '/')
            if x.get('line_index_2') and 'ירושלמי' in p2 and 'תלמוד ירושלמי' in p2 and '/מפרשים/' not in p2:
                mp.setdefault(int(x['line_index_1']), int(x['line_index_2']))
        cur = None
        for i, l in enumerate(L):
            if not l.strip() or l.startswith('<h'): continue
            if (i + 1) in mp: cur = mp[i + 1]
            if cur is None: continue
            if i < 3 and '<' not in l: continue  # שם המחבר/המקליד
            m = re.match(r'\s*((?:מתני\'|גמ\'|גמרא|מתניתין)?)\s*<b>(.*?)</b>\s*(.*)$', l, re.S)
            if m and len(TG.sub('', m.group(2))) < 180:
                dh = re.sub(r'\s+', ' ', esc(TG.sub('', m.group(2)))).strip().rstrip('.:').strip(); tx = re.sub(r'\s+', ' ', esc(TG.sub('', m.group(3)))).strip()
            else: dh = ''; tx = re.sub(r'\s+', ' ', esc(TG.sub('', l))).strip()
            if tx or dh: res.setdefault(cur, []).append((label, dh, tx))
    return res

s = open(SH, encoding='utf-8').read()
m = re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)', s, re.S); c = json.loads(m.group(2))
urls = json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])', s).group(1))
ex = {((b or {}).get('mkey')): i for i, b in enumerate(c['books']) if b and b.get('mkey')}
k_ord = 0; tot = 0; TOTK = 0
for sid, sname, names in SED:
    for name in names:
        k_ord += 1
        mp_ = find(MAIN + '*/תלמוד ירושלמי {}.txt', name)
        rows = main_text(mp_); CM = coms(name)
        labels = [lb for _, lb in MEF]
        chs = []; mg = {}; byd = {}
        # קטעים לפי דף; כל קטע זוכר מאיזו שורה בא, כדי להצמיד אליו את המפרשים
        lastph = None
        for ln, pe, ha, parts in rows:
            for d, h in parts:
                P = byd.setdefault(d, [])
                head = '%s · %s' % (pe, ha) if ha else pe
                for k, pc in enumerate(pieces(h)):
                    P.append({'ln': ln, 'h': head if (head != lastph and k == 0) else '', 'x': pc})
                    if k == 0: lastph = head
        byln = {}
        for d in sorted(byd):
            ci = len(chs); its = []; segs = byd[d]
            for gi, sg in enumerate(segs):
                b = []
                if sg['h']: b.append(['p', '<b class="yh">' + sg['h'] + '</b>'])
                b.append(['p', sg['x']]); its.append({'n': heb(gi + 1), 'b': b})
                byln.setdefault(sg['ln'], []).append((ci, gi, norm(sg['x'])))
            chs.append({'t': 'דַּף ' + gr(heb(d)), 'i': its})
        # מפרשים: כל דיבור הולך לקטע של אותה שורה (גם כשהשורה עוברת דף) שבו מופיעות מילות הפתיחה שלו
        rowsmg = {}
        for ln, N in byln.items():
            ents = CM.pop(ln, [])
            ptr = {}
            for label, dh, tx in ents:
                w = norm(dh).split(); hit = None; p0 = ptr.get(label, 0)
                for key in ([' '.join(w[:3]), ' '.join(w[:2])] if len(w) >= 2 else ([w[0]] if w and len(w[0]) > 3 else [])):
                    hit = next((j for j, x in enumerate(N) if j >= p0 and key in x[2]), None)
                    if hit is None: hit = next((j for j, x in enumerate(N) if key in x[2]), None)
                    if hit is not None: break
                if hit is None: hit = p0
                ptr[label] = hit; ci, gi = N[hit][0], N[hit][1]
                rowsmg.setdefault((ci, gi), {}).setdefault(labels.index(label), []).append(('<b>' + dh + '</b>' + (' – ' + tx if tx else '')) if dh else tx)
        for (ci, gi), dct in rowsmg.items():
            mg['0.%d.%d' % (ci, gi)] = [[ki, '<br>'.join(v)] for ki, v in sorted(dct.items())]
        # דיבורים שלא נמצא להם קטע (שורה ללא טקסט) – לקטע האחרון שלפניהם
        title = 'ירושלמי ' + name; mkey = 'Yerushalmi ' + name
        vi = ex.get(mkey)
        if vi is None: vi = len(c['books']); c['books'].append(None); c['groups'].append('')
        sec = [{'id': 'v%dg0' % vi, 'short': title, 'g': 'V%d' % vi, 'c': chs}]
        js = json.dumps(sec, ensure_ascii=False, separators=(',', ':'))
        fn = 'data/b%02d_V%d.%s.json' % (vi - 2, vi, hashlib.md5(js.encode()).hexdigest()[:10])
        for x in glob.glob(W + 'data/b*_V%d.*.json' % vi): os.remove(x)
        open(W + fn, 'w', encoding='utf-8').write(js)
        used = sorted({r[0] for v in mg.values() for r in v})
        remap = {k: j for j, k in enumerate(used)}
        mg = {k: [[remap[r[0]], r[1]] for r in v] for k, v in mg.items()}
        mj = json.dumps({'n': [labels[k] for k in used], 'c': mg}, ensure_ascii=False, separators=(',', ':'))
        mfn = 'mg/V%d.%s.json' % (vi, hashlib.md5(mj.encode()).hexdigest()[:8])
        for x in glob.glob(W + 'data/mg/V%d.*.json' % vi): os.remove(x)
        open(W + 'data/' + mfn, 'w', encoding='utf-8').write(mj)
        c['books'][vi] = {"title": title, "titleNiqud": title, "author": "תַּלְמוּד יְרוּשַׁלְמִי", "tag": sname + " · עם " + " ו".join([labels[k] for k in used][:2]), "pre2": "", "heroSize": 38, "bg": "sky", "heroArt": "torah", "planWord": "דפים", "cat": "gemara", "sub": sid, "mg": mfn, "credit": CRED, "words": WORDS, "ord": 2200 + k_ord, "mkey": mkey}
        c['groups'][vi] = title
        urls = [u for u in urls if not re.search(r'_V%d\.' % vi, u)] + [fn]
        tot += 1; left = sum(len(v) for v in CM.values()); TOTK += left
        print(vi, title, len(chs), 'דפים', sum(len(x['i']) for x in chs), 'קטעים', len(js) // 1024, 'KB · מפרשים', len(used), len(mj) // 1024, 'KB · דיבורים שלא הוצמדו', left)
subs = c['libSubs'].get('gemara', [])
for sid, sname, _ in SED:
    if not any(x['id'] == sid for x in subs): subs.append({"id": sid, "t": "ירושלמי · " + sname})
c['libSubs']['gemara'] = subs
urls.sort(key=lambda u: int(re.search(r'_V(\d+)\.', u).group(1)))
s = s[:m.start(2)] + json.dumps(c, ensure_ascii=False) + s[m.end(2):]
mu = re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])', s)
s = s[:mu.start(1)] + json.dumps(urls, ensure_ascii=False, separators=(',', ':')) + s[mu.end(1):]
open(SH, 'w', encoding='utf-8').write(s); print('installed', tot, 'tractates; vols', len(c['books']), 'unlinked', TOTK)
