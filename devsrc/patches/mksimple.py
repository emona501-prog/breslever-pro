#!/usr/bin/env python3
# 📚 הופך את www/index.html ל"ספרייה פשוטה" – אפליקציה נפרדת בלי הכלים שמסביב.
# שימוש: mksimple.py <index.html> <1|2>   (1 = כל הספרים – "ברסלב PRO בסיסי" · 2 = ספרי ברסלב בלבד – "ספריית ברסלב")
# לא משנה את הקוד – רק מסמן window.SIMPLE ומוריד את סרטון הפתיחה.
import re, sys
p = sys.argv[1]
m = sys.argv[2]
assert m in ('1', '2')
name = 'ברסלב PRO בסיסי' if m == '1' else 'ספריית ברסלב'
s = open(p, encoding='utf-8').read()
assert 'window.SIMPLE=' not in s and 'window.LITE=1' not in s, 'already patched'
s = s.replace('<head>', '<head><script>window.SIMPLE=%s</script>' % m, 1)
s, n = re.subn(r'<video[^>]*id="spVid"[^>]*>\s*</video>', '', s, count=1, flags=re.S)
s = s.replace('<div id="splash">', '<div id="splash" class="novid">', 1)
s = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % name, s, count=1)
open(p, 'w', encoding='utf-8').write(s)
print('simple', m, 'ok, video removed:', n, 'size', len(s.encode()))
