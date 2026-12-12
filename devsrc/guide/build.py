import re, markdown, os, sys
from PIL import Image

SRC = '/home/claude/out/g/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/breslever-pro/www/guide/'
os.makedirs(OUT + 'img', exist_ok=True)

idx = open('/home/claude/breslever-pro/www/index.html', encoding='utf8').read()
fonts = [f for f in re.findall(r'@font-face\{[^}]*\}', idx) if re.search(r"'(Frank Ruhl Libre|Heebo)'", f)]

md = open(os.path.dirname(os.path.abspath(__file__)) + '/' + (sys.argv[2] if len(sys.argv) > 2 else 'guide.md'), encoding='utf8').read()
os.makedirs('/home/claude/guide', exist_ok=True)
used = re.findall(r'!\[[^\]]*\]\(([0-9a-z_]+)\)', md)
for n in used:
    if os.path.exists(SRC + n + '.png'):
        im = Image.open(SRC + n + '.png').convert('RGB')
        im.save(OUT + 'img/' + n + '.webp', 'WEBP', quality=72, method=6)
    else:
        im = Image.open('/home/claude/breslever-pro/www/guide/img/' + n + '.webp').convert('RGB')
        im.save(OUT + 'img/' + n + '.webp', 'WEBP', quality=72, method=6)
    im.save('/home/claude/guide/pdfimg_' + n + '.jpg', 'JPEG', quality=70)

body = markdown.markdown(md, extensions=['tables', 'attr_list'])

def fig(m):
    alt, n = m.group(1), m.group(2)
    return ('<figure class="shot"><div class="phone"><img loading="lazy" src="img/%s.webp" alt="%s"></div>'
            '<figcaption>%s</figcaption></figure>') % (n, alt, alt)
body = re.sub(r'<p><img alt="([^"]*)" src="([0-9a-z_]+)" ?/?></p>', fig, body)
body = body.replace('<table>', '<div class="tw"><table>').replace('</table>', '</table></div>')

# split into section cards
parts = re.split(r'(?=<h2 )', body)
secs, toc = [], []
icons = ['🌟', '🏠', '📚', '📖', '🕯️', '🙏', '🤖', '🔔', '📤', '⚙️']
for i, p in enumerate([x for x in parts if x.strip()]):
    m = re.match(r'<h2 id="([^"]+)">(.*?)</h2>', p)
    sid, title = m.group(1), m.group(2)
    toc.append('<a href="#%s"><i>%s</i><span>%d. %s</span></a>' % (sid, icons[i], i + 1, title))
    p = p.replace(m.group(0), '<h2 id="%s"><i>%s</i>%d. %s</h2>' % (sid, icons[i], i + 1, title))
    secs.append('<section class="card">%s</section>' % p)

CSS = '''
*{box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;background:#f6f0e2;color:#1f2433;font-family:Heebo,Arial,sans-serif;font-size:16px;line-height:1.7;direction:rtl}
a{color:#8a6a1f}
.hero{background:radial-gradient(ellipse at top,#2f3f66,#141b2e 70%);color:#f7ecd0;text-align:center;padding:34px 18px 30px;border-bottom:4px solid #c9a24a}
.hero .brand{font-size:13px;letter-spacing:.5px;color:#d9be78;margin-bottom:4px}
.hero h1{font-family:'Frank Ruhl Libre',serif;font-size:32px;margin:4px 0 6px;color:#f3d78e;line-height:1.25}
.hero p{margin:0 auto 18px;max-width:520px;opacity:.9;font-size:15px}
.acts{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;gap:8px;padding:11px 18px;border-radius:999px;font-weight:700;font-size:15px;text-decoration:none;border:0;cursor:pointer;font-family:inherit}
.btn.gold{background:linear-gradient(#f0d58c,#c9a24a);color:#231a05;box-shadow:0 3px 0 #8a6a1f,0 6px 14px rgba(0,0,0,.3)}
.btn.ghost{background:rgba(255,255,255,.1);color:#f7ecd0;border:1px solid rgba(243,215,142,.5)}
.wrap{max-width:860px;margin:0 auto;padding:16px 12px 60px}
.toc{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:8px;margin:-34px 0 18px;position:relative}
.toc a{display:flex;align-items:center;gap:8px;background:#fffdf7;border:1px solid #e6d7b0;border-radius:14px;padding:10px 12px;text-decoration:none;color:#1f2433;font-weight:700;font-size:14px;box-shadow:0 2px 8px rgba(60,40,0,.08)}
.toc a i{font-style:normal;font-size:20px}
.card{background:#fffdf7;border:1px solid #eadfc2;border-radius:18px;padding:6px 18px 14px;margin:0 0 16px;box-shadow:0 2px 10px rgba(60,40,0,.06)}
h2{font-family:'Frank Ruhl Libre',serif;font-size:25px;color:#1d2a44;margin:14px 0 8px;padding-bottom:6px;border-bottom:2px solid #ecd9a6;display:flex;gap:8px;align-items:center}
h2 i{font-style:normal}
strong{color:#1d2a44}
.tw{overflow-x:auto;margin:10px 0 14px;border-radius:12px;border:1px solid #ecdfbf}
table{border-collapse:collapse;width:100%;font-size:14.5px;background:#fff}
th{background:#1d2a44;color:#f3d78e;text-align:right;padding:8px 10px;font-weight:700;white-space:nowrap}
td{padding:8px 10px;border-top:1px solid #f0e6cc;vertical-align:top}
tr:nth-child(even) td{background:#fcf8ee}
td:first-child{font-weight:700;color:#1d2a44}
ul,ol{padding-right:22px;margin:8px 0}
li{margin:3px 0}
.shot{margin:14px auto 18px;text-align:center}
.phone{display:inline-block;padding:8px;background:#141b2e;border-radius:28px;box-shadow:0 8px 24px rgba(20,27,46,.28)}
.phone img{display:block;width:250px;max-width:70vw;height:auto;border-radius:20px}
figcaption{font-size:13px;color:#7a6a45;margin-top:8px;font-weight:700}
.top{position:fixed;left:14px;bottom:16px;width:46px;height:46px;border-radius:50%;background:#1d2a44;color:#f3d78e;display:flex;align-items:center;justify-content:center;text-decoration:none;font-size:20px;box-shadow:0 4px 12px rgba(0,0,0,.3)}
.foot{text-align:center;color:#7a6a45;font-size:13px;margin-top:20px}
@media(min-width:760px){
 .shot{float:left;margin:4px 18px 12px 0}
 .card::after{content:"";display:block;clear:both}
 h2{clear:both}
}
'''
PRINT = '''
@page{size:A4;margin:14mm 13mm}
body{background:#fff;font-size:11.5pt}
.acts,.top,.toc{display:none!important}
.hero{padding:60mm 10mm 20mm;min-height:268mm;border-radius:0;page-break-after:always}
.hero h1{font-size:34pt}
.hero p{font-size:13pt}
.ptoc{display:block!important;margin-top:16mm;text-align:right;color:#f7ecd0;font-size:13pt;line-height:2;column-count:2}
.wrap{max-width:none;padding:0}
.card{box-shadow:none;border:0;padding:0;margin:0;page-break-before:always}
.card:first-child{page-break-before:auto}
.shot{float:none;margin:3mm auto 5mm;break-inside:avoid}
.phone{border-radius:16px;padding:5px;box-shadow:none}
.phone img{width:52mm;max-width:none;border-radius:12px}
tr,li,p{break-inside:avoid}
.tw{overflow:visible;border:1px solid #ddd}
h2{break-after:avoid}
'''

def page(pdf=False):
    b = '\n'.join(secs)
    if pdf:
        b = re.sub(r'src="img/([0-9a-z_]+)\.webp"', lambda m: 'src="file:///home/claude/guide/pdfimg_%s.jpg"' % m.group(1), b)
        b = b.replace('loading="lazy" ', '')
    ptoc = '<div class="ptoc" style="display:none">' + '<br>'.join(re.sub(r'<[^>]+>', '', t).replace('🌟', '').strip() for t in toc) + '</div>'
    return '''<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>המדריך המלא — ברסלב PRO</title>
<style>%s%s%s</style></head><body>
<header class="hero" id="top"><div class="brand">חי אפליקציות · ברסלב PRO</div>
<h1>המדריך המלא והמפורט</h1>
<p>כל מסך, כל כפתור וכל אפשרות באפליקציה — עם צילומי מסך והסברים.</p>
<div class="acts"><a class="btn gold" href="breslev-pro-guide.pdf" download id="pdfBtn">⬇️ הורדת המדריך כ-PDF</a></div>%s
</header>
<main class="wrap"><nav class="toc">%s</nav>%s
<div class="foot">ברסלב PRO · חי אפליקציות · שאלות? וואטסאפ 054-6137202 (הודעות בלבד)</div></main>
<a class="top" href="#top" aria-label="לראש העמוד">⬆</a>
<script>
// בתוך האפליקציה: הורדת ה-PDF נפתחת בדפדפן החיצוני
(function(){var b=document.getElementById("pdfBtn");b.onclick=function(e){try{if(window.parent!==window){e.preventDefault();window.parent.postMessage({bpGuide:"pdf"},"*");}}catch(x){}};})();
</script>
</body></html>''' % (''.join(fonts), CSS, ('@media all{' + PRINT + '}') if pdf else '', ptoc if pdf else '', ''.join(toc), b)

open(OUT + 'index.html', 'w', encoding='utf8').write(page())
open('/home/claude/guide/print.html', 'w', encoding='utf8').write(page(True))
print('ok', len(secs), 'sections', len(used), 'images')
