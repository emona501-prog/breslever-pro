# שמירה מפני "הפניות שזזו": קטע כפול בספר נשמר כהפניה {'@': מספר} לקטע זהה במקום אחר.
# המספר הוא מקום גלובלי לפי סדר כל הספרים – אם ספר מוקדם יותר משנה את מספר הקטעים, ההפניות שאחריו מצביעות על טקסט אחר!
# הבדיקה: לכל הפניה נשמרת "טביעת אצבע" של הטקסט שהיא אמורה להביא. שינוי – הבנייה נעצרת.
import json,re,hashlib,sys,os
W='/home/claude/breslever-pro/www/'; SH='/home/claude/src/shell.html'; FP='/home/claude/content/lazy/refs_fp.json'
s=open(SH,encoding='utf-8').read()
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
allb=[];D={}
for u in urls:
    d=json.load(open(W+u,encoding='utf-8'));D[u]=d
    for sc in d:
        for ch in sc.get('c',[]):
            for it in ch.get('i',[]):
                b=it.get('b')
                if not(isinstance(b,dict) and '@' in b): allb.append(b)
cur={}
for u in urls:
    k=re.sub(r'\.[0-9a-f]{10}\.json$','',u.split('/')[-1]);L=[]
    for sc in D[u]:
        for ch in sc.get('c',[]):
            for it in ch.get('i',[]):
                b=it.get('b')
                if isinstance(b,dict) and '@' in b:
                    r=b['@'];L.append(hashlib.md5(json.dumps(allb[r] if r<len(allb) else None,ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:8])
    L and cur.__setitem__(k,L)
if '--update' in sys.argv or not os.path.exists(FP):
    json.dump(cur,open(FP,'w'),separators=(',',':'));print('refs fp saved',sum(map(len,cur.values())));sys.exit(0)
old=json.load(open(FP));bad=[]
for k,L in cur.items():
    if k in old and len(old[k])==len(L):
        n=sum(1 for a,b in zip(old[k],L) if a!=b)
        n and bad.append((k,n))
if bad:
    print('!!! הפניות שזזו (טקסט כפול מצביע על קטע אחר):',bad);print('תקנו את ההפניות, או אם השינוי מכוון: python3 check_refs.py --update');sys.exit(1)
print('refs ok',sum(map(len,cur.values())))
