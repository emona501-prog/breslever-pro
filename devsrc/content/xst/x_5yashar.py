import json,sys
sys.path.insert(0,'/home/claude/xst')
from x_1shb import heb
d=json.load(open('/home/claude/xst/yashar.json'));t=d['text']
ST=[]
for n in d['schema']['nodes'][1:]:
    v=t.get(n['enTitle'])
    if not v: continue
    if isinstance(v,dict):
        for c in n['nodes']:
            ps=[p for p in v.get(c['enTitle'],[]) if p.strip()]
            for k in range(0,len(ps),12):
                lab=n['heTitle']+' · פרשת '+c['heTitle']+((' · חלק '+heb(k//12+1)) if len(ps)>12 else '')
                ST.append(dict(t=lab,src='ספר הישר · '+lab,ps=ps[k:k+12],k='סיפור'))
    else:
        ps=[p for p in v if isinstance(p,str) and p.strip()]
        for k in range(0,len(ps),8):
            lab=n['heTitle']+((' · חלק '+heb(k//8+1)) if len(ps)>8 else '')
            ST.append(dict(t=lab,src='ספר הישר · '+lab,ps=ps[k:k+8],k='סיפור'))
GROUPS=[dict(gid='yashar',sec='g18',t='קונטרס: ספר הישר',sub='ספר הישר (ליוורנו תר"ל) – תולדות הדורות מבריאת העולם ועד ימי השופטים, לפי הסדר',kun=1,after='sch',stories=ST)]
