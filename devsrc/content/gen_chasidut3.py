# ספרי חסידות – ההוספה הגדולה (2026-12): 48 ספרים מספריא + 21 ספרי דיקטה (מתוך אוצריא).
# שימוש: python3 gen_chasidut3.py <תיקיית קובצי ספריא> <תיקיית DictaToOtzaria>
# רק גוף הספר והקדמת המחבר; שערים, הסכמות והקדמות של מדפיסים/נכדים – בחוץ (DROP / drop).
import json,re,glob,os,sys,hashlib,html
SRC,DIC=sys.argv[1:3]; HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); W=ROOT+'/www/'; SH=ROOT+'/devsrc/shell.html'
_g=open(HERE+'/gen_chasidut.py',encoding='utf-8').read(); exec(_g[_g.index('def heb('):_g.index('BOOKS=[')])
W1=W_('סימנים','סימן אחד','הסימן הבא','הסימן הקודם'); WC=W_('פרקים','פרק אחד','הפרק הבא','הפרק הקודם'); WT=W_('מצוות','מצווה אחת','המצווה הבאה','המצווה הקודמת'); WR=W_('דרושים','דרוש אחד','הדרוש הבא','הדרוש הקודם'); WD=W_('דפים','קבוצת דפים','הדפים הבאים','הדפים הקודמים'); WSI=W_('סיפורים','קבוצת סיפורים','הסיפורים הבאים','הסיפורים הקודמים')
NC=lambda x:'הטקסט: '+x+', מתוך מאגר ספריא (Sefaria) – רישיון CC BY-NC, לשימוש לא מסחרי.'
DK='הטקסט: ספריית דיקטה (Dicta), בעריכת פרויקט אוצריא (otzaria.org) – רישיון CC BY-SA 4.0.'
DK0='הטקסט: ספריית דיקטה (Dicta), מתוך מאגר אוצריא (otzaria.org) – רישיון CC BY-SA 4.0.'
TZ='רַבִּי צָדוֹק הַכֹּהֵן מִלּוּבְּלִין'; PI='רַבִּי קָלוֹנִימוּס קַלְמִישׁ שַׁפִּירָא מִפְּיָאסֶצְנָה'; PL='רַבִּי יַעֲקֹב יוֹסֵף מִפּוֹלְנָאָה'; KZ='רַבִּי יִשְׂרָאֵל, הַמַּגִּיד מִקּוֹזְנִיץ'; RM='רַבִּי מְנַחֵם מֶנְדְל מֵרִימָנוֹב'; AZ='רַבִּי שְׁנֵיאוֹר זַלְמָן מִלִּיאַדִי'; DN='רַבִּי צְבִי אֱלִימֶלֶךְ מִדִּינוֹב'; LB='רַבִּי יַעֲקֹב יִצְחָק, הַחוֹזֶה מִלּוּבְּלִין'
EI='מהדורת אייכן, ירושלים תשע״א'; KH='קה״ת (Kehot Publication Society)'
# (מקור, שם, מנוקד, מחבר, מילים, מילת תוכנית, קרדיט, הגדרות). מקור שמתחיל ב-@ – קובץ דיקטה (כמה קבצים מופרדים ב-+)
B=[
('Shivchei HaBesht','שבחי הבעש״ט','שִׁבְחֵי הַבַּעַשׁ״ט','רַבִּי דֹּב בֶּער מִלִּינִץ',WSI,'סיפורים',PD('דפוס קאפוסט תקע״ה'),dict(unit='סיפור',units='סיפורים')),
('Mekor Mayim Chayim on Baal Shem Tov','מקור מים חיים','מְקוֹר מַיִם חַיִּים – עַל בַּעַל שֵׁם טוֹב','בֵּאוּר וּמְקוֹרוֹת לַסֵּפֶר בַּעַל שֵׁם טוֹב עַל הַתּוֹרָה',WP,'פרשיות',PD('דפוס לודז׳ תרצ״ח'),{}),
('Toldot Yaakov Yosef','תולדות יעקב יוסף','תּוֹלְדוֹת יַעֲקֹב יוֹסֵף',PL,WP,'פרשיות',NC('דפוס קוריץ תק״מ (נחלת הכלל) ו'+EI),{}),
('Ben Porat Yosef','בן פורת יוסף','בֵּן פּוֹרָת יוֹסֵף',PL,WP,'פרשיות',NC(EI),dict(drop=('פתיחה',))),
('Tzofnat Paneach','צפנת פענח','צָפְנַת פַּעְנֵחַ',PL,WP,'פרשיות',NC(EI),{}),
('Peri HaAretz','פרי הארץ','פְּרִי הָאָרֶץ','רַבִּי מְנַחֵם מֶנְדְל מִוִּיטֶבְּסְק',WP,'פרשיות',PD('דפוס קאפוסט תקע״ד'),{}),
('Midrash Pinchas','מדרש פנחס','מִדְרַשׁ פִּנְחָס','רַבִּי פִּנְחָס מִקּוֹרִיץ',WC,'פרקים',PD('דפוס בילגוריי תר״ץ'),dict(drop0=('הקדמה',),unit='פרק')),
('Ohr HaMeir','אור המאיר','אוֹר הַמֵּאִיר','רַבִּי זְאֵב וּוֹלְף מִזִּ׳יטוֹמִיר',WP,'פרשיות',PD('דפוס ורשה תרמ״ג'),{}),
('Yosher Divrei Emet','יושר דברי אמת','יֹשֶׁר דִּבְרֵי אֱמֶת','רַבִּי מְשֻׁלָּם פַיְבּוּשׁ מִזְּבָּרַז׳',W1,'סימנים',PD('מהדורת מונסי תשנ״ג'),dict(unit='סימן')),
('Chayyim VaChesed','חיים וחסד','חַיִּים וָחֶסֶד','רַבִּי חַיִּים חַיְקֶל מֵאַמְדוּר',WS,'סימנים',NC('הוצאת המסורה, תשס״ה בקירוב'),dict(unit='סימן',units='סימנים')),
('Darkhei Yesharim','דרכי ישרים','דַּרְכֵי יְשָׁרִים','רַבִּי מְנַחֵם מֶנְדְל מִפְּרֶמִישְׁלָאן',WC,'פרקים',PD('דפוס ורשה תרע״ג'),{}),
('@דרכי צדק','דרכי צדק','דַּרְכֵי צֶדֶק','רַבִּי זְכַרְיָה מֶנְדְל מִיָּרוֹסְלָב',WC,'פרקים',DK,{}),
('@עמוד העבודה','עמוד העבודה','עַמּוּד הָעֲבוֹדָה','רַבִּי בָּרוּךְ מִקּוֹסוֹב',WR,'דרושים',DK,{}),
('Avodat Yisrael','עבודת ישראל','עֲבוֹדַת יִשְׂרָאֵל',KZ,WP,'פרשיות',PD('דפוס קניגסברג, תר״ך בקירוב'),dict(drop=('הקדמה',))),
('Yakar MiPaz','יקר מפז','יָקָר מִפָּז – הַשְׁמָטוֹת מֵעֲבוֹדַת יִשְׂרָאֵל',KZ,WP,'פרשיות',PD('דפוס לבוב תרל״ד ומהדורת תרע״ב'),{}),
('Divrei Emet','דברי אמת','דִּבְרֵי אֱמֶת',LB,WP,'פרשיות',PD('דפוס זאלקווא (לפי ספריא, 1801)'),dict(drop=('הקדמה',))),
('@זכרון זאת (לובלין)','זכרון זאת','זִכְרוֹן זֹאת',LB,WP,'פרשיות',DK,dict(drop=('הקדמה',))),
('@מנחם ציון','מנחם ציון','מְנַחֵם צִיּוֹן',RM,WP,'פרשיות',DK,{}),
('@עטרת מנחם','עטרת מנחם','עֲטֶרֶת מְנַחֵם','תּוֹרוֹת וְסִפּוּרִים מֵרַבִּי מְנַחֵם מֶנְדְל מֵרִימָנוֹב',WC,'פרקים',DK,dict(drop=('הקדמה',))),
('@תורת אמת','תורת אמת','תּוֹרַת אֱמֶת','רַבִּי אַבְרָהָם יְהוֹשֻׁעַ הֶשִׁיל מֵאַפְּטָא',WP,'פרשיות',DK,{}),
('Maor VaShemesh','מאור ושמש','מָאוֹר וָשֶׁמֶשׁ','רַבִּי קָלוֹנִימוּס קַלְמָן הַלֵּוִי עֶפְּשְׁטֵיין מִקְּרָקָא',WP,'פרשיות',PD('דפוס ברסלוי תר״ב'),dict(drop=('הקדמת בן המחבר',))),
('Arvei Nachal','ערבי נחל','עַרְבֵי נַחַל','רַבִּי דָּוִד שְׁלֹמֹה אַיְבֶּשִׁיץ',WP,'פרשיות',PD('מהדורת ירושלים תשנ״א'),{}),
('Zera Kodesh','זרע קודש','זֶרַע קֹדֶשׁ','רַבִּי נַפְתָּלִי צְבִי הוֹרוֹבִיץ מֵרוֹפְּשִׁיץ',WP,'פרשיות',PD('דפוס לבוב תרכ״ח'),{}),
('Ohr LaShamayim','אור לשמים','אוֹר לַשָּׁמַיִם','רַבִּי מֵאִיר הַלֵּוִי מֵאַפְּטָא',WP,'פרשיות',NC('מהדורת ירושלים תשע״ג'),{}),
('@ארץ החיים','ארץ החיים','אֶרֶץ הַחַיִּים','רַבִּי חַיִּים מִטְּשֶׁרְנוֹבִיץ, בַּעַל בְּאֵר מַיִם חַיִּים',WC,'פרקים',DK,dict(drop=('הקדמה',))),
('@קהלת משה','קהלת משה','קְהִלַּת מֹשֶׁה','רַבִּי מֹשֶׁה אֱלְיָקִים בְּרִיעָה מִקּוֹזְנִיץ',WP,'פרשיות',DK,dict(h3=1)),
('Yismach Moshe','ישמח משה','יִשְׂמַח מֹשֶׁה','רַבִּי מֹשֶׁה טֵייטֶלְבּוֹים מֵאוּהֶל',WP,'פרשיות',PD('דפוס סיגט תרנ״ח'),{}),
('Agra DeKala','אגרא דכלה','אַגְרָא דְכַלָּה',DN,WP,'פרשיות',PD('מהדורת ברוקלין תשנ״ג'),{}),
('@והיה ברכה','והיה ברכה','וֶהְיֵה בְּרָכָה – עַל מִשְׁנָיוֹת בְּרָכוֹת',DN,WC,'פרקים',DK,dict(drop=('חסרון להמנות',))),
('Beit Aharon','בית אהרן','בֵּית אַהֲרֹן','רַבִּי אַהֲרֹן מִקַּרְלִין',WP,'פרשיות',PD('דפוס ברודי תרל״ה'),dict(drop=('הקדמה',))),
('Tiferet Shlomo','תפארת שלמה','תִּפְאֶרֶת שְׁלֹמֹה','רַבִּי שְׁלֹמֹה הַכֹּהֵן מֵרַדוֹמְסְק',WP,'פרשיות',PD('דפוס ורשה תרכ״ז'),{}),
('Torah Ohr','תורה אור','תּוֹרָה אוֹר',AZ,WP,'פרשיות',NC(KH),{}),
('Likkutei Torah','לקוטי תורה','לִקּוּטֵי תּוֹרָה',AZ,WP,'פרשיות',NC(KH),{}),
('Derekh Mitzvotekha','דרך מצותיך','דֶּרֶךְ מִצְוֹתֶיךָ','רַבִּי מְנַחֵם מֶנְדְל מִלְּיוּבַּאוִויטְשׁ, הַצֶּמַח צֶדֶק',WT,'מצוות',NC(KH),{}),
('@מגן אבות חלק א+מגן אבות חלק ב','מגן אבות','מָגֵן אָבוֹת','רַבִּי שְׁלֹמֹה זַלְמָן שְׁנֵיאוֹרְסוֹן מִקַּאפּוּסְט',WP,'פרשיות',DK,dict(drop=('הקדמה מבן המחבר',))),
('Sod Yesharim','סוד ישרים','סוֹד יְשָׁרִים','רַבִּי גֵּרְשׁוֹן חֲנוֹךְ הֶעְנִיךְ מֵרַאדְזִין',W_('מאמרים','קבוצת מאמרים','המאמרים הבאים','המאמרים הקודמים'),'מאמרים',PD('דפוס ורשה תרס״ב–תרס״ח'),dict(unit='אות',units='אותיות')),
('Tzidkat HaTzadik','צדקת הצדיק','צִדְקַת הַצַּדִּיק',TZ,WS,'סימנים',PD('דפוס לובלין תרע״ג'),dict(unit='סימן',units='סימנים')),
('Peri Tzadik','פרי צדיק','פְּרִי צַדִּיק',TZ,WP,'פרשיות',PD('דפוס לובלין תרס״א'),dict(drop=('הקדמה',))),
('Resisei Layla','רסיסי לילה','רְסִיסֵי לַיְלָה',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Machshavot Charutz','מחשבות חרוץ','מַחְשְׁבוֹת חָרוּץ',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Takanat HaShavin','תקנת השבין','תַּקָּנַת הַשָּׁבִין',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Yisrael Kedoshim','ישראל קדושים','יִשְׂרָאֵל קְדוֹשִׁים',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Dover Tzedek','דובר צדק','דּוֹבֵר צֶדֶק',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Divrei Soferim','דברי סופרים','דִּבְרֵי סוֹפְרִים',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Likkutei Maamarim','ליקוטי מאמרים','לִקּוּטֵי מַאֲמָרִים',TZ,WM,'מאמרים',PD('ספרי רבי צדוק הכהן'),{}),
('Ohr Zarua LaTzadik','אור זרוע לצדיק','אוֹר זָרֻעַ לַצַּדִּיק',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),dict(drop=('הקדמת המעתיק',))),
('Kometz HaMinchah','קומץ המנחה','קֹמֶץ הַמִּנְחָה',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Poked Akarim','פוקד עקרים','פּוֹקֵד עֲקָרִים',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),dict(drop=('הקדמת המעתיק',))),
('Sichat Malakhei HaSharet','שיחת מלאכי השרת','שִׂיחַת מַלְאֲכֵי הַשָּׁרֵת',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Divrei Chalomot','דברי חלומות','דִּבְרֵי חֲלוֹמוֹת',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Et HaOchel','עת האוכל','עֵת הָאֹכֶל',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('Sichat Shedim','שיחת שדים','שִׂיחַת שֵׁדִים',TZ,WC,'פרקים',PD('ספרי רבי צדוק הכהן'),{}),
('@ספר הזכרונות','ספר הזכרונות','סֵפֶר הַזִּכְרוֹנוֹת',TZ,WC,'פרקים',DK,{}),
('@@משיב צדק','משיב צדק','מֵשִׁיב צֶדֶק',TZ,WC,'פרקים',DK0,{}),
('Chiddushei HaRim on Torah','חידושי הרי״מ על התורה','חִדּוּשֵׁי הָרִי״מ עַל הַתּוֹרָה','רַבִּי יִצְחָק מֵאִיר מִגּוּר',WP,'פרשיות',PD('ספר הזכות, ורשה תרל״ז, וחידושי הרי״מ וגור אריה, בילגוריי תרע״ב'),{}),
('Shem MiShmuel','שם משמואל','שֵׁם מִשְּׁמוּאֵל','רַבִּי שְׁמוּאֵל בּוֹרְנְשְׁטֵיין מִסּוֹכָטְשׁוֹב',WP,'פרשיות',PD('דפוס פיוטרקוב תרפ״ז–תרצ״ד'),dict(drop=('הקדמה',))),
('Hakhsharat HaAvrekhim','הכשרת האברכים','הַכְשָׁרַת הָאַבְרֵכִים',PI,WC,'פרקים',PD('כתב יד המחבר'),{}),
('Mevo HaShearim','מבוא השערים','מְבוֹא הַשְּׁעָרִים',PI,WC,'פרקים',PD('כתב יד המחבר'),{}),
('Bnei Machshava Tova','בני מחשבה טובה','בְּנֵי מַחְשָׁבָה טוֹבָה',PI,WC,'פרקים','הטקסט: מהדורה מנוקדת של ספריא (Sefaria) – CC0, נחלת הכלל.',{}),
('Tzav VeZeruz','צו וזרוז','צַו וְזֵרוּז',PI,WS,'סימנים',PD('כתב יד המחבר'),dict(unit='סימן',units='סימנים')),
('@קב חן','קב חן','קַב חֵן','רַבִּי נֹחַ מִקָּארוֹב',WP,'פרשיות',DK,dict(drop=('בעזה"י ב"ה','בני אל חי!','הקדמת הכותב והמלקט'))),
('@צמח דוד (זבלטוב)','צמח דוד','צֶמַח דָּוִד','רַבִּי דָּוִד הַגֶּר מִזַּבְּלוֹטוֹב',WP,'פרשיות',DK,dict(drop=('הקדמה מנכד המחבר',))),
('@אשכולות הגפן','אשכולות הגפן','אֶשְׁכְּלוֹת הַגֶּפֶן','רַבִּי מְנַחֵם מֶנְדְל לַנְדְמַן',WC,'פרקים',DK,{}),
('@כליל תפארת חלק ד','כליל תפארת','כְּלִיל תִּפְאֶרֶת – חֵלֶק ד׳','רַבִּי יְשַׁעְיָה שׁוֹר',WP,'פרשיות',DK,{}),
('@דרך חוקיך','דרך חוקיך','דֶּרֶךְ חֻקֶּיךָ – עַל תַּרְיַ״ג מִצְווֹת','רַבִּי מְנַחֵם מֶנְדְל הַרְטְמַן',WT,'מצוות',DK,{}),
('@דברי יהושע (פריידין)','דברי יהושע','דִּבְרֵי יְהוֹשֻׁעַ','רַבִּי יְהוֹשֻׁעַ פְרֵיידִין',WP,'פרשיות',DK,dict(drop=('לוח הטעות',))),
('@אמרי צדיקים','אמרי צדיקים','אִמְרֵי צַדִּיקִים','רַבִּי מֵאִיר בּוֹרְנְשְׁטֵיין',WC,'פרקים',DK,{}),
('@גנזי יוסף','גנזי יוסף','גִּנְזֵי יוֹסֵף – עַל הַשַּׁ״ס','רַבִּי יוֹסֵף בְּלוֹךְ',WD,'דפים',DK,dict(h3=1)),
('@קדושת יום טוב חלק א','קדושת יום טוב','קְדֻשַּׁת יוֹם טוֹב – חֵלֶק א׳','רַבִּי חֲנַנְיָה יוֹם טוֹב לִיפָּא טֵייטֶלְבּוֹים',WP,'פרשיות',DK,dict(drop=('הקדמה',))),
]
SUBS=[('besht','הבעל שם טוב'),('talmidim','תלמידי הבעל שם טוב והמגיד'),('later','גדולי החסידות'),('chabad','חב״ד'),('izbica','איז׳ביצה ורבי צדוק הכהן'),('gur','קוצק, גור וסוכטשוב'),('piaseczno','פיאסצנה'),('more','ספרי חסידות נוספים')]
ORD=dict(
 besht='בעל שם טוב על התורה|מקור מים חיים|כתר שם טוב|צוואת הריב״ש|שבחי הבעש״ט',
 talmidim='מגיד דבריו ליעקב|תולדות יעקב יוסף|בן פורת יוסף|צפנת פענח|פרי הארץ|מדרש פנחס|נועם אלימלך|מאור עינים|דגל מחנה אפרים|קדושת לוי|אור המאיר|יושר דברי אמת|חיים וחסד|דרכי צדק|דרכי ישרים|עמוד העבודה',
 later='עבודת ישראל|יקר מפז|דברי אמת|זכרון זאת|מנחם ציון|עטרת מנחם|אוהב ישראל|תורת אמת|מאור ושמש|ערבי נחל|זרע קודש|אור לשמים|באר מים חיים|ארץ החיים|קהלת משה|ישמח משה|בת עין|בני יששכר|אגרא דכלה|והיה ברכה|בית אהרן|תפארת שלמה',
 chabad='תניא|תורה אור|לקוטי תורה|דרך מצותיך|מגן אבות',
 izbica='מי השילוח|סוד ישרים|צדקת הצדיק|פרי צדיק|רסיסי לילה|מחשבות חרוץ|תקנת השבין|ישראל קדושים|דובר צדק|דברי סופרים|ליקוטי מאמרים|אור זרוע לצדיק|קומץ המנחה|פוקד עקרים|שיחת מלאכי השרת|דברי חלומות|עת האוכל|שיחת שדים|ספר הזכרונות|משיב צדק',
 gur='חידושי הרי״מ על התורה|שפת אמת|שם משמואל', piaseczno='הכשרת האברכים|מבוא השערים|בני מחשבה טובה|צו וזרוז',
 more='קב חן|צמח דוד|אשכולות הגפן|כליל תפארת|דרך חוקיך|דברי יהושע|אמרי צדיקים|גנזי יוסף|קדושת יום טוב')
DROP={'שער','עמוד שער','הסכמות','הסכמה'}
MAXC=60000   # תווים לכל היותר במסך קריאה אחד
CH5=[('ספר בראשית','בראשית|נח|לך לך|לך|וירא|חיי שרה|חיי|תולדות|ויצא|וישלח|וישב|מקץ|ויגש|ויחי'),('ספר שמות','שמות|ואלה שמות|וארא|בא|בשלח|יתרו|משפטים|תרומה|תצוה|כי תשא|תשא|ויקהל|פקודי|ויקהל פקודי'),('ספר ויקרא','ויקרא|צו|שמיני|תזריע|מצורע|תזריע מצורע|אחרי מות|אחרי|קדושים|אמור|בהר|בחוקתי|בחקתי|בחקותי|בהר בחוקתי'),('ספר במדבר','במדבר|נשא|בהעלותך|בהעלתך|שלח|שלח לך|קרח|חקת|חוקת|בלק|פנחס|פינחס|מטות|מסעי|מטות ומסעי'),('ספר דברים','דברים|אלה הדברים|ואתחנן|עקב|ראה|שופטים|כי תצא|תצא|כי תבוא|תבוא|תבא|נצבים|וילך|האזינו|וזאת הברכה|ברכה')]
PAR={p:n for n,l in CH5 for p in l.split('|')}
pk=lambda t:re.sub(r'^(פרשת |לפרשת |לפ\' |ספר (?=שמות|ויקרא|במדבר|דברים)|פרשיות )+','',t).strip()
ntx=lambda t:html.unescape(re.sub(r'<[^>]+>','',re.sub(r'<i [^>]*>.*?</i>','',re.sub(r'<sup[^>]*>.*?</sup>','',t,flags=re.S),flags=re.S)))
size=lambda x:sum(len(ntx(z)) for z in flat(x))
Lc=lambda t:len(re.sub('[^א-ת]','',ntx(t)))
def sefaria(en,cf):
    D=json.load(open(os.path.join(SRC,en+'.json'),encoding='utf-8')); S=D.get('schema') or {}; out=[]
    dr=DROP|set(cf.get('drop',()))
    def w(ns,T,path):
        for n,(k,v) in zip(ns,T.items()):
            h=re.sub(r'\s+',' ',plain(n.get('heTitle')))
            if h in dr or (not path and h in cf.get('drop0',())): continue
            if n.get('nodes'): w(n['nodes'],v,path+[h] if h else path)
            elif flat(v): out.append((path,h,v))
    if S.get('nodes'): w(S['nodes'],D['text'],[])
    else: out.append(([], '',D['text']))
    return out
def dicta(src,cf):
    out=[]; dr=set(cf.get('drop',())); un=src.startswith('@@'); names=src.lstrip('@').split('+')
    for fi,nm in enumerate(names):
        p=glob.glob(glob.escape(DIC)+'/'+('לא ערוך' if un else 'ערוך')+'/ספרים/אוצריא/**/חסידות/**/'+glob.escape(nm)+'.txt',recursive=True); assert len(p)==1,(nm,p)
        t=open(p[0],encoding='utf-8').read(); t=re.sub(r'<h1[^>]*>.*?</h1>','',t,flags=re.S).lstrip('\ufeff\n ')
        t=t.split('\n',1)[1]     # שורת שם המחבר
        pre=['חלק '+'אב'[fi]+'׳'] if len(names)>1 else []; h2='';h3='';buf=[]; skip=False
        def fl():
            if any(x.strip() for x in buf) and not skip: out.append((pre+([h2] if h3 else []),h3 or h2,list(buf)))
            buf.clear()
        for ln in re.split(r'(<h[234][^>]*>.*?</h[234]>)',t,flags=re.S):
            m=re.match(r'<h([234])[^>]*>(.*?)</h',ln,re.S)
            if not m: buf+=[x for x in ln.split('\n') if x.strip()]; continue
            tt=re.sub(r'\s+',' ',plain(re.sub('<[^>]+>','',m.group(2)))).strip(' :')
            if tt.startswith('חסלת'): continue
            tt=re.sub(r'^(ספר )?'+re.escape(cf['key'])+r'( חלק \S+)?( על | - | )(?=\S)','',tt); tt=re.sub(r'^פרשת פרשת ','פרשת ',tt); tt=re.sub(r'^\[(.*)\]$',r'\1',tt)
            if m.group(1)!='2' and not cf.get('h3'): buf.append('<b>'+tt+'</b>'); continue
            fl()
            if m.group(1)=='2': h2,h3=tt,''; skip=tt in dr
            else: h3=tt
        fl()
    return out
def pack(sec,title,units,add,cf):
    # units: [(תווית, פסקאות)] – יחידות קטנות מתקבצות, יחידה גדולה מדי נחתכת בגבול פסקה
    tot=sum(size(u) for _,u in units)
    if tot<=MAXC*1.3: grp=[units]
    else:
        grp=[];cur=[];n=0
        for u in units:
            z=size(u[1])
            if cur and n+z>MAXC: grp.append(cur);cur=[];n=0
            cur.append(u);n+=z
        if cur: grp.append(cur)
    for gi,g_ in enumerate(grp):
        its=[]
        for lb,u in g_: its+=items(flat(u),lb)
        if not its: continue
        if len(grp)==1: tt=title
        else:
            a,b=g_[0][0],g_[-1][0]; rng=(gr(a) if a==b else gr(a)+'–'+gr(b)) if a else ''
            tt=title+(' · '+rng if rng else ' (%s)'%heb(gi+1))
        # יחידה בודדת ענקית
        if sum(len(i['b'][0][1]) for i in its)>MAXC*1.6:
            part=[];n=0;ps=[]
            for i in its:
                if part and n+len(i['b'][0][1])>MAXC: ps.append(part);part=[];n=0
                part.append(i);n+=len(i['b'][0][1])
            ps.append(part)
            for j,p_ in enumerate(ps): add(sec,{'t':tt+' (%s)'%heb(j+1),'i':p_})
        else: add(sec,{'t':tt,'i':its})
def build3(L,cf):
    secs=[]
    def add(sn,ch):
        if not secs or secs[-1]['short']!=sn:
            ex_=[s_ for s_ in secs if s_['short']==sn]
            if ex_: ex_[0]['c'].append(ch); return
            secs.append({'short':sn,'c':[]})
        secs[-1]['c'].append(ch)
    he=cf['he']; unit=cf.get('unit','פרק')
    # עלים קטנים ורבים תחת אותה כותרת (דפים, משניות) → קבוצות
    M=[];i=0
    while i<len(L):
        j=i
        while j<len(L) and L[j][0]==L[i][0]: j+=1
        run=L[i:j]; av=sum(size(x[2]) for x in run)/len(run); amt=re.sub(r'^\S+ ','',run[0][1])
        if (len(run)>=60 or len(run)>=12 and run[0][1].startswith('דף')) and av<3000 and depth(run[0][2])<=1:
            pth=run[0][0]; k=0; first=True
            while k<len(run):
                q=k;n=0
                while q<len(run) and (q==k or n+size(run[q][2])<18000): n+=size(run[q][2]); q+=1
                g_=run[k:q]; a,b=g_[0][1],g_[-1][1]
                M.append((pth,a if a==b else a+' – '+re.sub(r'^(דף|אות|מצוה|משנה) ','',b),[(x[1],x[2]) for x in g_],1)); k=q
        elif len(run)<=20 and run[0][0] and av<3500 and all(re.match('משנה|הלכה',x[1]) for x in run):
            M.append((run[0][0][:-1],run[0][0][-1],[(x[1],x[2]) for x in run],1))
        else: M+=[(a,b,c,0) for a,b,c in run]
        i=j
    tops={}
    for pth,t,_,_ in M: tops.setdefault(tuple(pth),[]).append(pk(t))
    cur={}
    for idx,(pth,t,v,lab) in enumerate(M):
        key=tuple(pth); names=tops[key]; npar=sum(1 for x in names if x in PAR)
        base=' · '.join(p for p in pth[-2:] if p)
        if pth and re.match(r'(ספר|סדר) (בראשית|שמות|ויקרא|במדבר|דברים)$',pth[-1]): sec=base
        elif npar>=8 or (npar>=3 and pth and re.search('תורה',base)):
            pos=cur.get(key,(0,None)); k_,sn=pos; p=pk(t)
            if p in PAR and not (sn=='מועדים וליקוטים'): sn=PAR[p]
            elif not any(x in PAR for x in names[k_:]): sn='מועדים וליקוטים'
            elif sn is None: sn='פתיחה'
            cur[key]=(k_+1,sn); sec=(pth[-1]+' · '+sn if pth and not re.search('על התורה$',pth[-1]) else sn)
        else: sec=base or he
        if lab: pack(sec,t,v,add,cf); continue
        d=depth(v)
        if d<=1:
            pack(sec,t or he,[('',v)] if size(v)<=MAXC*1.3 else [('',v)],add,cf)
        elif d==2:
            un=[(heb(k+1),u) for k,u in enumerate(v) if flat(u)]
            av=sum(size(u) for _,u in un)/len(un)
            talm=pth and re.search('על הגמרא',pth[-1])
            if talm:
                un=[('דף %s ע״%s'%(heb(k//2+1),'אב'[k%2]),u) for k,u in enumerate(v) if flat(u)]; its=[]
                for lb,u in un: its+=items(flat(u),lb)
                add(sec,{'t':t,'i':its}); continue
            if t and (key and npar>=3 or npar>=8 or pth and size(v)<MAXC): pack(sec,t,un,add,cf); continue
            s2=t or (base if pth else he)
            if t and not pth and size(v)<9000: pack(sec,t,un,add,cf); continue
            if av<4000 and len(un)>12:
                st_=10 if av<2500 else 5
                for k in range(0,len(un),st_):
                    g_=un[k:k+st_]; its=[]
                    for lb,u in g_: its+=items(flat(u),lb)
                    add(s2,{'t':'%s %s–%s'%(cf.get('units','סימנים'),gr(g_[0][0]),gr(g_[-1][0])),'i':its})
            else:
                for lb,u in un: pack(s2,'%s %s'%(unit,gr(lb)),[('',u)],add,cf)
        else:
            for k,x in enumerate(v):
                if not flat(x): continue
                nm=('%s %s'%(unit,gr(heb(k+1)))) if t else ('חלק %s'%gr(heb(k+1)))
                un=[(heb(q+1),u) for q,u in enumerate(x) if flat(u)]
                if t: pack((base+' · ' if base else '')+t if len(base)<14 else t,nm,un,add,cf)
                elif sum(size(u) for _,u in un)/len(un)<2500:
                    for q in range(0,len(un),10):
                        its=[]
                        for lb,u in un[q:q+10]: its+=items(flat(u),lb)
                        add(nm,{'t':'סימנים %s–%s'%(gr(un[q][0]),gr(un[q:q+10][-1][0])),'i':its})
                else:
                    for lb,u in un: pack(nm,'פרק %s'%gr(lb),[('',u)],add,cf)
    return secs
s=open(SH,encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="bookcfg">)(.*?)(</script>)',s,re.S); c=json.loads(m.group(2))
urls=json.loads(re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s).group(1))
sk0=re.search(r'BOOK_SKEL="([^"]+)"',s).group(1); SK=json.load(open(W+sk0,encoding='utf-8'))
ex={b['mkey']:i for i,b in enumerate(c['books']) if b and b.get('mkey')}; tot=0
for src,he,nq,au,wd,plan,cred,cf in B:
    cf=dict(cf,he=he,key=src.lstrip('@').split('+')[0].split(' (')[0].split(' חלק')[0]); L_=dicta(src,cf) if src[0]=='@' else sefaria(src,cf)
    a=sum(Lc(z) for x in L_ for z in flat(x[2])); secs=build3(L_,cf)
    if len(secs)==1: secs[0]['short']=he
    o=sum(Lc(i['b'][0][1]) for x in secs for h in x['c'] for i in h['i'])
    mkey='Chasidut '+src; vi=ex.get(mkey)
    if vi is None: vi=len(c['books']); c['books'].append(None); c['groups'].append('')
    secs=[{'id':'v%dg%d'%(vi,gi),'short':x['short'],'g':'V%d'%vi,'c':x['c']} for gi,x in enumerate(secs)]
    js=json.dumps(secs,ensure_ascii=False,separators=(',',':')); fn='data/b%02d_V%d.%s.json'%(vi-2,vi,hashlib.md5(js.encode()).hexdigest()[:10])
    for x in glob.glob(W+'data/b*_V%d.*.json'%vi): os.remove(x)
    open(W+fn,'w',encoding='utf-8').write(js); tot+=len(js.encode())
    c['books'][vi]={"title":he,"titleNiqud":nq,"author":au,"tag":"סִפְרֵי חֲסִידוּת","pre2":"","heroSize":38,"bg":"sky","heroArt":"torah","planWord":plan,"cat":"chasidut","sub":"later","credit":cred,"words":wd,"ord":4000,"mkey":mkey}
    c['groups'][vi]=he; urls=[u for u in urls if not re.search(r'_V%d\.'%vi,u)]+[fn]
    SK['v'][str(vi)]={'u':fn,'d':[],'s':[{'id':x['id'],'short':x['short'],'g':x['g'],'c':[{'t':h['t'],'i':[{'n':i['n']} for i in h['i']]} for h in x['c']]} for x in secs]}
    if vi not in SK['order']: SK['order'].append(vi)
    mx=max(sum(len(i['b'][0][1]) for i in h['i']) for x in secs for h in x['c'])
    print(vi,he,'✓' if a==o else '✗✗ %d/%d'%(a,o),a,'| חלקים',len(secs),'פרקים',sum(len(x['c']) for x in secs),'גדול',mx//1000,'k'); assert a==o,he
    if '-v' in sys.argv: print('    ',' / '.join('%s(%d: %s … %s)'%(x['short'],len(x['c']),x['c'][0]['t'],x['c'][-1]['t']) for x in secs)[:900])
c['libSubs']['chasidut']=[{'id':i,'t':t} for i,t in SUBS]
bt={b['title']:b for b in c['books'] if b and b.get('cat')=='chasidut'}; assert len(bt)==sum(1 for b in c['books'] if b and b.get('cat')=='chasidut')
for si,(sid,_) in enumerate(SUBS):
    for k_,t in enumerate(ORD[sid].split('|')): b=bt.pop(t); b['sub']=sid; b['ord']=round(4001+si+(k_+1)/100,2)
assert not bt,'ספר בלי מדור: '+str(list(bt))
urls.sort(key=lambda u:int(re.search(r'_V(\d+)\.',u).group(1)))
js=json.dumps(SK,ensure_ascii=False,separators=(',',':')); sk='data/skel.%s.json'%hashlib.md5(js.encode()).hexdigest()[:10]
os.remove(W+sk0); open(W+sk,'w',encoding='utf-8').write(js)
s=s[:m.start(2)]+json.dumps(c,ensure_ascii=False)+s[m.end(2):]
mu=re.search(r'window\.BOOK_DATA_URLS=(\[.*?\])',s); s=s[:mu.start(1)]+json.dumps(urls,ensure_ascii=False,separators=(',',':'))+s[mu.end(1):]
s=s.replace('BOOK_SKEL="'+sk0+'"','BOOK_SKEL="'+sk+'"'); open(SH,'w',encoding='utf-8').write(s); print('נוספו',len(B),'ספרים',tot//10**6,'MB · שלד',len(js.encode())//1000,'KB')
