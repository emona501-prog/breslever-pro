# מוסיף מפרשים מספריא (Sefaria-Export JSON) לקבצי המפרשים (mg) של כרכי התנ"ך הקיימים באפליקציה.
# שימוש: python3 add_sefaria_coms.py <תיקייה>
# נכנסים רק קבצים עם רישיון ברור: Public Domain, CC-BY-SA, CC-BY-NC (האפליקציה חינמית). "unknown" – מדולג.
import json,re,glob,os,sys,hashlib,html,collections
SRC=sys.argv[1]
W='/home/claude/breslever-pro/www/'; SH='/home/claude/src/shell.html'
NQ=re.compile(r'[֑-ׇ]')
GV=dict(zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400])); GV.update({'ך':20,'ם':40,'ן':50,'ף':80,'ץ':90})
def gm(t):
    t=re.sub(r'["\'׳״\s]','',NQ.sub('',t or ''))
    return sum(GV[c] for c in t) if t and all(c in GV for c in t) else 0
OKT=re.compile(r'</?(b|small)>|<br\s*/?>',re.I)
def com(t):
    t=re.sub(r'<sup[^>]*>.*?</sup>','',t,flags=re.S); keep=[]
    def k(m): keep.append(m.group(0).lower().replace('<br/>','<br>').replace('<br />','<br>')); return '\x00%d\x00'%(len(keep)-1)
    t=OKT.sub(k,t); t=re.sub(r'<[^>]+>','',t)
    t=html.escape(html.unescape(t),quote=False)
    t=re.sub('\x00(\\d+)\x00',lambda m:keep[int(m.group(1))],t)
    return re.sub(r'\s+',' ',t).strip()
HEB={'Genesis':'בראשית','Exodus':'שמות','Leviticus':'ויקרא','Numbers':'במדבר','Deuteronomy':'דברים','Joshua':'יהושע','Judges':'שופטים','I Samuel':'שמואל א','II Samuel':'שמואל ב','I Kings':'מלכים א','II Kings':'מלכים ב','Isaiah':'ישעיה','Jeremiah':'ירמיה','Ezekiel':'יחזקאל','Hosea':'הושע','Joel':'יואל','Amos':'עמוס','Obadiah':'עובדיה','Jonah':'יונה','Micah':'מיכה','Nahum':'נחום','Habakkuk':'חבקוק','Zephaniah':'צפניה','Haggai':'חגי','Zechariah':'זכריה','Malachi':'מלאכי','Psalms':'תהלים','Proverbs':'משלי','Job':'איוב','Song of Songs':'שיר השירים','Ruth':'רות','Lamentations':'איכה','Ecclesiastes':'קהלת','Esther':'אסתר','Daniel':'דניאל','Ezra':'עזרא','Nehemiah':'נחמיה','I Chronicles':'דברי הימים א','II Chronicles':'דברי הימים ב'}
CN={'Rashbam':'רשב"ם','Haamek Davar':'העמק דבר','Malbim':'מלבי"ם','Malbim Beur Hamilot':'מלבי"ם - באור המלות','Ibn Ezra':'אבן עזרא','Targum Jonathan':'תרגום יונתן','Ralbag':'רלב"ג','Ramban':'הרמב"ן','Sforno':'ספורנו','Radak':'רד"ק','Rashi':'רש"י'}
OK={'Public Domain','CC-BY-SA','CC-BY-NC','CC-BY','CC0'}
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
# כרך המפרשים לכל ספר
TGT={}
for i,b in enumerate(c['books']):
    if not b or b.get('cat')!='tanach' or not isinstance(b.get('mg'),str): continue
    base=(b.get('base') or b['title']).split(' · ')[0].replace(' עם מפרשים','').strip()
    TGT[base]=i
files=collections.defaultdict(list); skipped=[]
for f in sorted(glob.glob(os.path.join(SRC,'*.json'))):
    J=json.load(open(f,encoding='utf-8-sig'))
    mm=re.match(r'^(.+?) on (.+)$',J['title'])
    if not mm or mm.group(2) not in HEB or mm.group(1) not in CN: skipped.append((J['title'],'?')); continue
    if J.get('license') not in OK: skipped.append((J['title'],J.get('license'))); continue
    files[HEB[mm.group(2)]].append((mm.group(1),J))
CREDN={'CC-BY-SA':'רישיון CC BY-SA','CC-BY-NC':'רישיון CC BY-NC – לשימוש לא מסחרי','Public Domain':'נחלת הכלל'}
tot=0
for bk,lst in files.items():
    vi=TGT.get(bk); assert vi is not None,bk
    cfg=c['books'][vi]; mp=W+'data/'+cfg['mg']; MG=json.load(open(mp,encoding='utf-8'))
    # מיפוי פרק/פסוק -> מפתח בכרך
    vol=json.load(open(glob.glob(W+'data/b*_V%d.*.json'%vi)[0],encoding='utf-8'))
    K={}
    for si,sec in enumerate(vol):
        for ci,ch in enumerate(sec['c']):
            if ch.get('haf'): continue
            mt=re.search(r'(?:פרק|מזמור)\s+([א-ת"\'׳״]+)',NQ.sub('',ch.get('t','')))
            if not mt: continue
            cn=gm(mt.group(1))
            for ii,it in enumerate(ch.get('i',[])):
                n=gm(it.get('n',''))
                if cn and n: K[(cn,n)]='%d.%d.%d'%(si,ci,ii)
    names=MG['n']; data=MG['c']; added=[]; creds=[]
    has_bh=any(x[0]=='Malbim Beur Hamilot' for x in lst) or 'מלבי"ם - באור המלות' in names
    for en,J in sorted(lst,key=lambda x:list(CN).index(x[0])):
        nm=CN[en]
        if en=='Malbim' and has_bh: nm='מלבי"ם - באור הענין'
        if nm in names or (nm=='מלבי"ם - באור הענין' and 'מלבי"ם' in names): continue
        t=J['text']; intro=[]
        if isinstance(t,dict):
            if '' not in t: print('  skip (no verse structure):',J['title']); continue
            for k,v in t.items():
                if k and isinstance(v,list): intro+= [x for x in v if isinstance(x,str)]
            t=t['']
        names.append(nm); ni=len(names)-1; n_=0
        for ci,ch in enumerate(t):
            for vi_,v in enumerate(ch or []):
                key=K.get((ci+1,vi_+1))
                if not key: continue
                parts=[]
                if ci==0 and vi_==0 and intro: parts.append('<b>הקדמה:</b> '+'<br>'.join(com(x) for x in intro))
                vv=[v] if isinstance(v,str) else (v or [])
                parts+=[com(x) for x in vv if isinstance(x,str) and x.strip()]
                if parts:
                    data.setdefault(key,[]).append([ni,'<br>'.join(parts)]); n_+=1
        if not n_: names.pop(); continue
        added.append(nm); tot+=n_
        lic=J.get('license')
        if lic!='Public Domain': creds.append('%s: %s (%s)'%(nm,J.get('versionTitle',''),CREDN.get(lic,lic)))
    # תרגום יונתן – ראשון ברשימת המפרשים
    if 'תרגום יונתן' in names and names[0]!='תרגום יונתן':
        order=[names.index('תרגום יונתן')]+[i for i in range(len(names)) if names[i]!='תרגום יונתן']; rm={o:n for n,o in enumerate(order)}
        names=[names[o] for o in order]; data={k:sorted([[rm[a],b] for a,b in v]) for k,v in data.items()}
    else:
        data={k:sorted(v,key=lambda x:x[0]) for k,v in data.items()}
    mj=json.dumps({'n':names,'c':data},ensure_ascii=False,separators=(',',':'))
    mfn='mg/V%d.%s.json'%(vi,hashlib.md5(mj.encode()).hexdigest()[:8])
    for x in glob.glob(W+'data/mg/V%d.*.json'%vi): os.remove(x)
    open(W+'data/'+mfn,'w',encoding='utf-8').write(mj); cfg['mg']=mfn
    extra='מפרשים נוספים מתוך מאגר ספריא (Sefaria): '+', '.join(added)+' – נחלת הכלל'+(' ; '+' ; '.join(creds) if creds else '')+'.'
    cfg['credit']=re.sub(r'\s*מפרשים נוספים מתוך מאגר ספריא.*$','',cfg.get('credit','')).strip()+(' ' if cfg.get('credit') else '')+extra
    if not isinstance(cfg.get('tag'),str) or 'מְפָרְשִׁים' not in cfg['tag']: pass
    print(vi,bk,'+',', '.join(added),'| mg',len(mj)//1024,'KB')
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
open(SH,'w',encoding='utf-8').write(s)
print('entries',tot); print('skipped:',collections.Counter(x[1] for x in skipped))
