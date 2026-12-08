import re,sys
sys.path.insert(0,'/home/claude/xst')
from otzsel import *
NOTE=re.compile(r'^\s*[\[(].{0,250}[\])]\s*$')
def fix(ps,title=None):
    out=[]
    for i,p in enumerate(ps):
        q=re.sub('<[^>]+>','',p).strip()
        if not q or NOTE.match(q): continue
        if i<2 and len(q)<45 and not q.endswith('.'): continue   # שורת כותרת
        out.append(p)
    return out
SUM={
'Nathan of Tzitzuta':'נתן דציצותא היה עשיר שנכשל ברצון אסור כלפי אישה נשואה ענייה ויפה בשם חנה, עד שחלה מכך. בעלה של חנה נאסר בבית הסוהר על חובותיו, והיא הוכרחה לבקש מנתן הלוואה לפדותו. כשנתן ביקש ממנה דבר אסור, השיבה לו בדברי מוסר נוקבים: אל תאבד את עולמך הבא בשעה קלה. דבריה נכנסו ללבו, הוא כבש את יצרו, חזר בתשובה שלמה ונתן לה את הכסף בלי כלום. לימים ראה רבי עקיבא אור גדול על ראשו, ושמע ממנו את המעשה, ואמר שהוא מיורשי העולם הבא.',
'The Woman Who Was Stoned':'אישה צדקת שבעלה יצא לדרך ארוכה סירבה לחטוא עם אחי בעלה. הוא נקם בה, שכר עדי שקר שהעידו עליה עדות שקר, והיא נדונה לסקילה. בנס נשארה בחיים, ועברה תלאות רבות – גם שם עמדה בניסיון – עד שהגיעה לארץ רחוקה ונעשתה רופאה מפורסמת. לימים באו אליה אחי בעלה ועדי השקר, מוכים בצרעת, והיא התנתה את רפואתם בהודאה על חטאם. כך התגלתה צדקתה לעיני בעלה, ונתקיים בה שה׳ מציל את הצדיקים מלשון הרע.',
}
SEL=[k for k in t['Selection of Various Tales'] if k not in ('Translation','The Jewish Pope','Who is the True Son','The Time of Redemption','Arvas the Philosopher','Story of the Old Man with Only Son','The Rich Man and the Pauper','The Rich Man with the Beautiful Wife')]
ST=[]
for k in SEL:
    d=dict(t=HE[('Selection of Various Tales',k)],src='אוצר מדרשים · מעשיות שונות',ps=fix(ent('Selection of Various Tales',k)))
    if k in SUM: d['sum']=SUM[k]
    ST.append(d)
def add(top,sub,title=None,src=None,sm=None,ps=None):
    d=dict(t=title or HE[(top,sub)],src='אוצר מדרשים · '+(src or HE[(top,'')]),ps=ps or fix(ent(top,sub)))
    if sm: d['sum']=sm
    ST.append(d)
add('A Tale of Rabbi Yehoshua ben Levy','','מעשה דרבי יהושע בן לוי – כניסתו לגן עדן')
add('A Tale of Rabbi Yehoshua ben Levy','Letter of Rabbi Yehoshua ben Levy','אגרת רבי יהושע בן לוי – גן עדן וגיהנום')
add('A Tale of Rabbi Kahana','','רב כהנא ובנו סליק – המרגלית')
add('A Tale of Rabbi Meir','','רבי מאיר והאישה שאחרה בליל שבת – גדול השלום',ps=fix(ent('A Tale of Rabbi Meir','')[:5]))
add('The Weasel and the Pit','','החולדה והבור – עדות על נאמנות')
add('A Certain Woman From the Wives of the Sons of the Prophets','','אשת עובדיה – ואשה אחת מנשי בני הנביאים')
add('Bustanai','The Tale of Rabbi Bustanai')
add('Avraham our Father','The Story of Avraham our Father and Nimrod')
add('The Ten Martyrs',"Midrash on the Ten Martyrs 'These I recall'",'עשרה הרוגי מלכות – מדרש אלה אזכרה')
add('Yehudit','The Tale of Yehudit (Version 2)','מעשה יהודית',sm='בימי המצור על ירושלים קם יהודית, אלמנה צדקת ויראת שמים, להציל את עמה. היא התפללה לה׳, התקשטה ויצאה למחנה האויב. בחוכמתה ובאומץ לבה, ובלי שנכשלה בשום חטא, הצליחה להגיע אל שר הצבא הולופרנס, ובלילה – כשנרדם בשכרותו – כרתה את ראשו והביאה אותו לעיר. האויבים נבהלו וברחו, וישראל ניצלו. בגלל נס זה נהגו לאכול מאכלי חלב בחנוכה.')
add('Chanukah','Midrash The Tale of Chanukah','מעשה חנוכה – בת מתתיהו',sm='היוונים גזרו גזרות קשות על ישראל, ובכלל זה גזרה מבזה על כל כלה ביום חתונתה. בתו של מתתיהו כהן גדול, ביום חופתה, עמדה לפני אחיה וקרעה את בגדיה בפניהם כדי לזעזע אותם ולעורר אותם: אם בשביל זה אתם מתקנאים – איך אינכם מתקנאים על הגזרה שתימסר אחותכם לשר הגוי? דבריה עוררו את בני חשמונאי, הם קמו נגד היוונים, וה׳ עשה להם נס וניצחו.')
add('Chanukah','The Tale of Chanukah, (Version 2)','מעשה חנוכה – נוסח ב')
add('The Story of Daniel','','מעשה דניאל')
add('Midrashim on Moses Our Master','The Death of Moses (Version 1)','פטירת משה רבנו')
for k in ('The Three Wise Sayings','The Jugs of Honey and the Coins','The Man with Two Heads','The Story of the Ant and the Sealed Palace'):
    add('Midrashim on King Solomon',k,'שלמה המלך – '+HE[('Midrashim on King Solomon',k)])
v=t['Midrash on the Ten Commandments'][''][0]
TC=[(20,'האישה ושבעת בניה – אנכי ה׳ אלהיך'),(23,'העשיר שלא נשבע כל ימיו'),(25,'הפרה ששמרה שבת'),(29,'הבן שהאכיל את אביו יונים'),(30,'הבן ששלח את אביו לטחון ברחיים'),(32,'הזקן שאהב את התינוקות של בית רבן'),(35,'רבי מתיא בן חרש – שמימיו לא נשא עיניו'),(36,'רבי עקיבא והמת הנושא עצים – ברכו את ה׳ המבורך'),(40,'האיש שהזמין את העניים לחופת בנו'),(41,'שאול שביקש מה׳ בן'),(43,'שלמה המלך ושלושת הטומנים ממון'),(46,'הסוחר והארנק שנטמן'),(48,'התלמיד חכם ובן מעיא המוכס באשקלון')]
for i,tt in TC:
    ps=[v[i]]+([v[44],v[45]] if i==43 else [])+([v[49]] if i==48 and len(v)>49 else [])
    d=dict(t=tt,src='אוצר מדרשים · מדרש עשרת הדברות',ps=ps)
    if i==36: d['sum']='אדם רשע עבר עבירה חמורה של פריצות ביום הכיפורים ונהרג. רבי עקיבא פגש את נשמתו בעולם האמת, כשהוא נושא משא עצים כבד לגיהנום. המת סיפר שתיקונו יבוא רק כשבנו יעלה לתורה ויאמר "ברכו את ה׳ המבורך". רבי עקיבא חיפש את הבן, דאג שימולו אותו, לימד אותו תורה, וכשעלה לתורה ואמר "ברכו" – הוציאו את אביו מגיהנום והכניסוהו לגן עדן.'
    ST.append(d)
GROUPS=[dict(gid='otzm',sec='g16',t='מעשיות אוצר המדרשים',sub='מעשיות ומדרשי אגדה מתוך "אוצר מדרשים" (אייזנשטיין, תרע"ה) – כלשון המקור',after='adrn',stories=ST)]
