import re,sys,html,subprocess
import med; from lib import *
assert not ERR,ERR
import fitz
from playwright.sync_api import sync_playwright
from pyluach import dates
FD='file:///home/claude/w/f/node_modules/@fontsource/frank-ruhl-libre/files/frank-ruhl-libre-hebrew-%d-normal.woff2'
FL=FD.replace('hebrew','latin')
TITLE='קונטרס השובבי״ם המורחב'
css=''.join(f"@font-face{{font-family:FR;font-weight:{w};src:url('{F%w}');unicode-range:{u}}}" for w in(300,400,500,700) for F,u in((FD,'U+0590-05FF,U+200C-200F,U+FB1D-FB4F'),(FL,'U+0000-00FF,U+2000-206F')))
css+='''
@page{size:148mm 210mm;margin:16mm 14mm 16mm 14mm;
 @top-center{content:"קונטרס השובבי״ם המורחב";font:8.5pt FR;color:#8a7a55}
 @bottom-center{content:counter(page);font:9.5pt FR;color:#5b4a26}}
@page cover{@top-center{content:none}@bottom-center{content:none}}
*{box-sizing:border-box} html{direction:rtl} body{margin:0;font:400 11.6pt/1.55 FR;color:#1b1712;direction:rtl}
p{margin:0 0 2.6mm;text-align:justify;orphans:3;widows:3}
.q{line-height:1.59}
.src{font-size:9pt;color:#75684c;white-space:normal}
.ed{font-size:10.6pt;line-height:1.45;color:#6d5a2c;border-right:.6mm solid #d9c48b;padding-right:2.4mm;break-after:avoid;break-inside:avoid}
.ed.ex{break-before:avoid;break-after:auto}
h1{font:700 17pt/1.3 FR;text-align:center;color:#3f2f0d;margin:0 0 5mm;padding-bottom:2mm;border-bottom:.5mm solid #c8a24a;break-after:avoid;margin-top:9mm}
h1.np,h1.tk{break-before:page;margin-top:0}

h2{font:700 12.6pt/1.35 FR;color:#5a4412;margin:4.5mm 0 2mm;padding-bottom:.8mm;border-bottom:.25mm solid #d9c48b;break-after:avoid}
.box{background:#fbf5e4;border:.35mm solid #c8a24a;border-radius:1.5mm;padding:3mm 4mm;margin:0 0 4mm;break-inside:avoid;line-height:1.5}
table{width:100%;border-collapse:collapse;font-size:10pt;margin:2mm 0 4mm;break-inside:avoid}
th{background:#fbf5e4;font-weight:700} th,td{border:.25mm solid #d9c48b;padding:1.1mm 1.6mm;text-align:right;line-height:1.35}
.cover{page:cover;height:177mm;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;border:.6mm solid #c8a24a;outline:.25mm solid #c8a24a;outline-offset:-2.2mm;padding:12mm}
.cover .a{font-size:11pt;color:#6d5a2c}.cover .t{font:700 29pt/1.25 FR;color:#3f2f0d;margin:14mm 0 5mm}.cover .s{font-size:14.5pt;line-height:1.45}.cover .d{color:#7a7060;font-size:11pt;margin-top:8mm;line-height:1.5}
.toc a{color:inherit;text-decoration:none;display:flex;align-items:baseline;line-height:1.36;break-inside:avoid}
.toc i{flex:1;border-bottom:.25mm dotted #b7a779;margin:0 1.5mm}.toc .l1{font-weight:700;margin-top:2.1mm;break-after:avoid;color:#3f2f0d}.toc .l2{font-size:9.6pt;line-height:1.27;padding-right:5mm}
.ps{text-align:center}.pr{line-height:1.7}
.idx p{margin:0 0 1.6mm;font-size:10.2pt;line-height:1.4;text-align:right}
.plan li{margin-bottom:1.3mm;line-height:1.45;break-inside:avoid}.plan{padding-right:6mm;margin:0}
.end{text-align:center;font:700 14pt FR;margin-top:5mm;color:#5a4412}
'''

import os
if os.environ.get('A4'): # הדפסה רגילה: עמוד A4 לכל דף, הכול מוגדל פי 1.17
    K=1.17; at=css.index('*{box-sizing'); hd,bd=css[:at],css[at:]
    bd=re.sub(r'(\d*\.?\d+)(pt|mm)\b',lambda m:'%.2f%s'%(float(m[1])*K,m[2]),bd).replace('height:%.2fmm'%(177*K),'height:252mm')
    css=hd.replace('size:148mm 210mm;margin:16mm 14mm 16mm 14mm','size:210mm 297mm;margin:21mm 22mm 21mm 22mm').replace('8.5pt FR','10pt FR').replace('9.5pt FR','11pt FR')+bd
VW=627 if os.environ.get('A4') else 454

FIXJS="""()=>{ // כללי עימוד: מקור צמוד לקטע, לא נשבר ולא עובר לבדו; קטע קצר לא נחתך
 for(const s of document.querySelectorAll('.src')){const p=s.closest('p,li');if(!p||s.closest('td'))continue;
  if(s.getClientRects().length>1){const w=p.clientWidth;s.style.whiteSpace='nowrap';
   if(s.getBoundingClientRect().width>w-4)s.style.whiteSpace='';
   else {const r=document.createRange();r.selectNodeContents(p);r.setEndBefore(s);const a=[...r.getClientRects()].pop();if(a&&s.getBoundingClientRect().top>a.bottom-3)s.before(document.createElement('br'))}}}
 for(const p of document.querySelectorAll('p.q')){const h=parseFloat(getComputedStyle(p).lineHeight);if(p.offsetHeight/h<6.5)p.style.breakInside='avoid'}}"""
# לוח
P=['שמות','וארא','בא','בשלח','יתרו','משפטים','תרומה','תצוה']
from pyluach import hebrewcal
def hd(d): 
    h=d.to_heb(); m=h.month_name(True); return f"{h.hebrew_day()} {m}"
rows=''
d0=dates.GregorianDate(2026,12,28)
for i,p in enumerate(P):
    a,b,c=d0+7*i,d0+7*i+3,d0+7*i+5
    f=lambda x:f'{hd(x)} <span class="src">({x.day}.{x.month})</span>'
    from pyluach import parshios; assert p==parshios.getparsha_string(c,hebrew=True)
    rows+=f'<tr><td><b>{p}</b></td><td>{f(a)}</td><td>{f(b)}</td><td>{f(c)}</td></tr>'
pre=f'''<h1 id="hp">הקדמה</h1>
<div class="box">בקונטרס זה נלקטו דברי רבנו הקדוש רבי נחמן מברסלב זיע״א, מוהרנ״ת ותלמידיהם על ימי השובבי״ם ת״ת ועל עניניהם: גלות מצרים ותיקון הברית, תשובה, צעקה, תענית, תהלים, התחזקות ושמחה.</div>
<p>הדברים באו כלשונם מן הספרים שבמאגר ״ברסלב PRO״, ובסוף כל קטע מקורו. סימן … מורה שדולג קטע. השורות הקטנות שלצד הקו הזהוב, הכותרות והסידור הם של המלקט ואינם מן המקור.</p>
<p>המלה ״שובבי״ם״ עצמה לא נמצאה בחיפוש בליקוטי מוהר״ן ובשיחות הר״ן. המקום המפורש הוא בליקוטי הלכות, הלכות גלוח ה, אות ח, והוא יסוד הקונטרס. שאר התורות נקבצו לפי הענין: פרשיות אלו, גלות מצרים, תיקון הברית והתשובה.</p>
<p>במקום שם הוי״ה נכתב ה׳. הקונטרס מלא דברי תורה ופסוקים, ויש לנהוג בו קדושה.</p>
<h2>לוח השבועות – תשפ״ז (שנה מעוברת, ועל כן גם תרומה ותצוה)</h2>
<table><tr><th>הפרשה</th><th>יום שני</th><th>יום חמישי</th><th>שבת</th></tr>{rows}</table>
'''
def idx_():
    from collections import OrderedDict
    N=[('ליקוטי מוהר״ן',0),('ליקוטי הלכות',4),('שיחות הר״ן',8),('חיי מוהר״ן',9),('שבחי הר״ן',10),('ספר המידות',3),('סיפורי מעשיות',2),('ליקוטי עצות',11),('ליקוטי תפילות',12),('עלים לתרופה',47),('ימי מוהרנ״ת',24),('משיבת נפש',15),('השתפכות הנפש',16),('פרפראות לחכמה',18),('כוכבי אור ואבניה ברזל',5),('אב״י הנחל',111),('ימי שמואל',48),('שיח שרפי קודש',110),('בת עין',295),('קדושת לוי',287),('פלא יועץ',361),('בן איש חי',368),('מסכת יומא',228)]
    G=json.load(open('cfg.json'))[0]; vs=[C[k][0] for k,_ in USED]
    known=dict((v,n) for n,v in N); miss=set(vs)-set(known); assert not miss,[G[m] for m in miss]
    return N,vs
import json
def html_(pg):
    for i,o in enumerate(OUT):
        if o=='<!--luach-->': OUT[i]=f'<p class="ed">השנה מעוברת, ועל כן נמנו גם תרומה ותצוה. הלוח חושב על ידי המלקט.</p><table><tr><th>הפרשה</th><th>יום שני</th><th>יום חמישי</th><th>שבת</th></tr>{rows}</table>'
    OUT[:]=re.sub(r'<!--np-->\x00<h1 ','<h1 class="np" ','\x00'.join(OUT)).split('\x00')
    toc=''.join(f'<a class="l{l}" href="#{i}"><span>{t}</span><i></i><span>{pg.get(i,"")}</span></a>' for l,t,i in CH)
    return f'<!doctype html><html lang="he" dir="rtl"><meta charset=utf8><title>{TITLE}</title><style>{css}</style><body><div class="cover"><div class="a">בסיעתא דשמיא</div><div class="t">קונטרס השובבי״ם<br>המורחב</div><div class="s">דיבורים, הנהגות ותפילות<br>לימי השובבי״ם<br>מדברי מוהרנ״ת, אנשי שלומנו וספרי קודש<br><br>ובסופו תיקון הכללי</div><div class="d">תשפ״ז</div></div><h1 id="ht" class="np">תוכן הענינים</h1><div class="toc">{toc}</div>{"".join(OUT).replace('<h1 id="h0">','<h1 id="h0" class="np">')}</body></html>'
# מפתח מקורות – עמוד לכל קטע
OUT[:]=[ (o.replace('<p class="q">',f'<p class="q" id="q{n}">',1) if o.startswith('<p class="q">') else o) for n,o in enumerate(OUT)]
def IDX(pg):
    ent={}
    cur=''
    last=''
    for n,o in enumerate(OUT):
        m=re.search(r'<span class="src">\((.*?)\)</span></p>$',o)
        if not o.startswith('<p class="q"') or not m: 
            if o.startswith('<h'): pass
            continue
        s=html.unescape(m.group(1)); 
        ent.setdefault(BK[n],[]).append(pg.get(f'q{n}',0))
    r=''
    for b in ORD:
        if b in ent: r+=f'<p><b>{b}</b> – {"עמוד" if len(set(ent[b]))==1 else "עמודים"} {", ".join(map(str,sorted(set(ent[b]))))}</p>'
    return f'<h1 id="hx">מפתח הספרים</h1><div class="idx">{r}</div>'
BK={}
def render(pg,links):
    h=html_(pg)
    if links: h=h.replace('</body>','<div style="page-break-before:always">'+''.join(f'<a href="#q{n}">.</a> ' for n in BK)+'<a href="#hx">.</a></div></body>')
    open('ks.html','w').write(h)
    with sync_playwright() as p:
        b=p.chromium.launch(); q=b.new_page(viewport={'width':VW,'height':700}); q.goto('file:///home/claude/w/ks.html'); q.evaluate('document.fonts.ready'); q.emulate_media(media='print'); q.evaluate(FIXJS)
        q.pdf(path='ks.pdf',prefer_css_page_size=True,print_background=True); b.close()
    d=fitz.open('ks.pdf'); return d
def pages(d):
    names_=d.resolve_names(); r={}
    for n,v in names_.items(): r[n.lstrip('/')]=v['page']+1
    return r
pg={}
for _ in range(3):
    d=render(pg,True); new=pages(d); 
    if new==pg: break
    pg=new
d=render(pg,False); n=len(d); print('עמודים',n,'יציב',new==pg, [c for c in CH if c[2] not in pg][:3])
if os.environ.get('A4'):
    d.set_metadata({'title':TITLE}); d.save('k_a4_m.pdf',garbage=4,deflate=True); sys.exit()
def impose(d,path,sides):
    m=(len(d)+3)//4*4; o=fitz.open(); W,H=841.89,595.276
    for k in range(m//4):
        for sd,(l,r) in (('A',(2*k+1,m-2*k)),('B',(m-2*k-1,2*k+2))):
            if sd not in sides: continue
            p=o.new_page(width=W,height=H)
            for x,num in((0,l),(W/2,r)):
                if num<=len(d): p.show_pdf_page(fitz.Rect(x,0,x+W/2,H),d,num-1)
            for y0,y1 in((0,8),(H-8,H)): p.draw_line((W/2,y0),(W/2,y1),color=(.6,.6,.6),width=.4)
    o.set_metadata({'title':TITLE}); o.save(path,garbage=4,deflate=True); return len(o)
import os,shutil
nm='out/קונטרס השובבים המורחב'
d.set_metadata({'title':TITLE}); d.save(nm+' - לקריאה.pdf',garbage=4,deflate=True)
print(impose(d,nm+' - קונטרס.pdf','AB'),impose(d,nm+' - צד A.pdf','A'),impose(d,nm+' - צד B.pdf','B'))
for i,p in enumerate(d): p.get_pixmap(dpi=95).save(f'pvm/{i+1:03d}.png')
