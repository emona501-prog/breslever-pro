import json
HN='אבגדהוזחטיכלמנסעפצקרשת'
def heb(n):
    s=''
    for v,c in ((400,'ת'),(300,'ש'),(200,'ר'),(100,'ק')):
        while n>=v: s+=c;n-=v
    if n==15: return s+'טו'
    if n==16: return s+'טז'
    for v,c in ((90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')):
        while n>=v: s+=c;n-=v
    return s
d=json.load(open('/home/claude/xst/shb.json'))['text']['']
S=[dict(lab='סימן '+heb(i+1),src='שבחי הבעש"ט · סימן '+heb(i+1),ps=x) for i,x in enumerate(d) if x]
GROUPS=[dict(gid='shbesht',sec='g14',t='קונטרס: שבחי הבעש"ט',sub='ספר שבחי הבעל שם טוב (קאפוסט תקע"ה) – כל המעשיות לפי הסדר',kun=1,after='bst',stories=S)]
