#!/bin/bash
python3 /home/claude/content/lazy/gen_skel.py >/dev/null || exit 1
python3 /home/claude/content/pearls/gen_pearls.py >/dev/null 2>&1 || exit 1
# בנייה: app.js (מקור קריא) -> www/index.html (מוקטן) בריפו
set -e
cd /home/claude/src
node --check app.js
/home/claude/tools/node_modules/.bin/terser app.js -c passes=1,sequences=true -m --comments '/^!/' -o app.min.js
python3 - <<'PY'
s=open('/home/claude/src/shell.html',encoding='utf-8').read()
js=open('/home/claude/src/app.min.js',encoding='utf-8').read()
assert s.count('/*__APP_JS__*/')==1 and '</script' not in js.lower().replace('<\\/script','')
hb=open('/home/claude/src/hot/boot.js',encoding='utf-8').read();hu=open('/home/claude/src/hot/upd.js',encoding='utf-8').read()
assert s.count('/*__HOT_BOOT__*/')==1 and s.count('/*__HOT_UPD__*/')==1
open('/home/claude/breslever-pro/www/index.html','w',encoding='utf-8').write(s.replace('/*__APP_JS__*/',js).replace('/*__HOT_BOOT__*/',hb).replace('/*__HOT_UPD__*/',hu))
print('built',len(js))
PY
python3 /home/claude/src/hot/make_manifest.py
