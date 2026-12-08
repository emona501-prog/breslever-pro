import json,sys
sys.path.insert(0,'/home/claude/xst')
from x_1shb import heb
t=json.load(open('/home/claude/xst/sch.json'))['text']
SEL=[169,170,182,232,234,236,362,363,395,407,445,494,505,522,528,583,584,647,655,656,661,662,725,726,759,780,918,924,948,1013,1031,1042,1055]
ST=[dict(lab='סימן '+heb(n),src='ספר חסידים · סימן '+heb(n),ps=t[n-1]) for n in SEL]
GROUPS=[dict(gid='sch',sec='g17',t='מעשיות ספר חסידים',sub='מעשים קצרים מתוך ספר חסידים לרבי יהודה החסיד (ז׳יטומיר תרי"ז) – כלשון המקור',after='otzm',stories=ST)]
