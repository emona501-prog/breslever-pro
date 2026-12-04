/* ===== 🔄 עדכון חי – הורדה ברקע =====
   בודק אם יש גרסה חדשה, מוריד רק את מה שהשתנה, מאמת כל קובץ (SHA-256) ושומר. העדכון נכנס בפתיחה הבאה של האפליקציה – לא באמצע עבודה.
   שכבות הגנה: אימות חתימה לכל קובץ · כתיבה לקובץ זמני ורק אחר כך שינוי שם · המשך מאיפה שנעצר אם הקליטה נפלה ·
   מתג חירום מרחוק (off) · גרסת התקנה מינימלית (minNative) · רשימת גרסאות פסולות · ניקוי קבצים ישנים · מגבלת גודל. */
(function(){
  var C=window.Capacitor;
  try{if(!C||!C.isNativePlatform||!C.isNativePlatform()||C.getPlatform()!=='android')return}catch(e){return}
  var FS=C.Plugins&&C.Plugins.Filesystem,AP=C.Plugins&&C.Plugins.App;if(!FS)return;
  var D='DATA',busy=0,lastChk=0,MAXMB=80;
  function g(k){try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}}
  function s(k,v){try{if(v==null)localStorage.removeItem(k);else localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
  function cmp(a,b){a=String(a||'0').split('.');b=String(b||'0').split('.');for(var i=0;i<3;i++){var x=+a[i]||0,y=+b[i]||0;if(x!==y)return x>y?1:-1}return 0}
  function log(t){try{var L=g('hot_log')||[];L.push(new Date().toISOString().slice(5,16)+' '+t);s('hot_log',L.slice(-30))}catch(e){}}
  function tmo(p,ms){return Promise.race([p,new Promise(function(_,r){setTimeout(function(){r(new Error('timeout'))},ms)})])}
  function hex(b){var a=new Uint8Array(b),o='';for(var i=0;i<a.length;i++)o+=(a[i]<16?'0':'')+a[i].toString(16);return o}
  function b64(buf){var a=new Uint8Array(buf),o='',CH=0x8000;for(var i=0;i<a.length;i+=CH)o+=String.fromCharCode.apply(null,a.subarray(i,i+CH));return btoa(o)}
  /* קובץ קיים ובגודל המדויק (קובץ קטוע/פגום = יורד מחדש) */
  function note(t){try{var d=document.createElement('div');d.textContent=t;d.setAttribute('role','status');d.style.cssText='position:fixed;left:50%;bottom:90px;transform:translateX(-50%);z-index:99999;background:#1d2a44;color:#f3d78e;padding:10px 16px;border-radius:14px;font:600 15px system-ui,sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.35);direction:rtl;max-width:90vw;text-align:center';document.body.appendChild(d);setTimeout(function(){d.remove()},5000)}catch(e){}}
  function exists(p,n){return FS.stat({path:p,directory:D}).then(function(st){return !n||!st||st.size==null||+st.size===+n},function(){return false})}
  /* ✅ אישור עלייה תקינה: הדף נטען והאפליקציה הציגה תוכן */
  function ready(){if(window.__HOT_OK)return;var a=document.getElementById('app');if(!window.__APP_UP||!a)return false;
    window.__HOT_OK=1;var cur=g('hot_cur');if(window.__HOT&&cur&&cur.v===window.__HOT.v&&!cur.ok){cur.ok=true;cur.tries=0;s('hot_cur',cur);log('עלתה תקין '+cur.v);note('✨ האפליקציה התעדכנה לגרסה '+cur.v+' – בלי התקנה')}
    var r=document.getElementById('__hotrest');if(r)r.remove();setTimeout(clean,30000);return true}
  window.addEventListener('load',function(){var n=0;(function t(){if(ready()!==false||++n>12)return;setTimeout(t,2500)})()});
  var base=null;function getBase(){if(base)return Promise.resolve(base);return fetch('/hot-base.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(j){base=j;base.set={};(j.files||[]).forEach(function(p){base.set[p]=1});return base})}
  function curV(){var c=g('hot_cur'),n=g('hot_next'),v=base&&base.v||'0';[c,n].forEach(function(x){if(x&&cmp(x.v,v)>0)v=x.v});return v}
  async function dl(url,h,path,isIdx){
    var r=await tmo(fetch(url,{cache:'no-store'}),90000);if(!r.ok)throw new Error('http '+r.status);
    var buf=await tmo(r.arrayBuffer(),120000);var hh=hex(await crypto.subtle.digest('SHA-256',buf));
    if(hh!==h)throw new Error('sha '+path);
    var len=0;if(isIdx){var tx=new TextDecoder('utf-8').decode(buf);if(tx.indexOf('__HOTB')<0||tx.lastIndexOf('</html>')<tx.length-40)throw new Error('idx');len=tx.length}
    await FS.writeFile({path:path+'.tmp',data:b64(buf),directory:D,recursive:true});
    try{await FS.deleteFile({path:path,directory:D})}catch(e){}
    await FS.rename({from:path+'.tmp',to:path,directory:D});
    return len}
  async function check(force){
    if(busy||(!force&&Date.now()-lastChk<36e5))return;if(navigator.onLine===false)return;busy=1;lastChk=Date.now();
    try{
      await getBase();var url=base.url;if(!url)return;
      var m=await tmo(fetch(url+(url.indexOf('?')<0?'?':'&')+'t='+Date.now(),{cache:'no-store'}).then(function(r){if(!r.ok)throw new Error('m '+r.status);return r.json()}),20000);
      if(!m||!m.v)return;
      /* 🛑 מתג חירום מרחוק: מבטל את כל העדכונים וחוזרים לגרסה שבהתקנה (בפתיחה הבאה) */
      if(m.off){if(g('hot_cur')||g('hot_next')){s('hot_cur',null);s('hot_next',null);s('hot_prev',null);log('מתג חירום')}return}
      if(cmp(m.v,curV())<=0)return;
      var bad=g('hot_bad')||[];if(bad.indexOf(m.v)>=0)return;
      if(m.minNative){var nv='0';try{nv=(await AP.getInfo()).version}catch(e){}if(cmp(nv,m.minNative)<0){s('hot_needApk',m.v);log('צריך התקנה חדשה '+m.v);return}}
      var bu=m.base||url.replace(/[^\/]*$/,''),files=(m.files||[]).filter(function(f){return f.p==='index.html'||!base.set[f.p]});
      var have=g('hot_have')||{},size=files.reduce(function(n,f){return n+(have[f.p]&&have[f.p].h===f.h?0:(+f.n||0))},0);
      if(size>MAXMB*1048576){log('גדול מדי '+m.v);return}
      var idx=null,len=0,map={};
      for(var i=0;i<files.length;i++){var f=files[i],isI=f.p==='index.html',path=isI?'hot/'+m.v+'/index.txt':'hot/f/'+f.p;
        var hv=have[isI?'#'+m.v:f.p];
        if(!(hv&&hv.h===f.h&&await exists(path,f.n))){
          var tries=0;for(;;){try{var l=await dl(bu+f.p+'?h='+f.h.slice(0,10),f.h,path,isI);if(isI)len=l;break}catch(e){if(++tries>=3)throw e;await new Promise(function(r){setTimeout(r,4000*tries)})}}
          have[isI?'#'+m.v:f.p]={h:f.h,len:isI?len:0};s('hot_have',have)}
        else if(isI)len=hv.len;
        var u=(await FS.getUri({path:path,directory:D})).uri;if(isI)idx=u;else map[f.p]=u}
      if(!idx||!len)throw new Error('no idx');
      s('hot_next',{v:m.v,idx:idx,len:len,files:map,at:Date.now()});log('מוכן '+m.v+' ('+files.length+' קבצים)');
      try{window.dispatchEvent(new CustomEvent('hotready',{detail:m.v}))}catch(e){}
    }catch(e){log('נעצר: '+(e&&e.message||e))}finally{busy=0}}
  /* 🧹 ניקוי: מוחק גרסאות וקבצים שאינם בשימוש (נוכחית, קודמת, ממתינה) */
  async function clean(){if(busy)return;try{var keep={},kf={};['hot_cur','hot_prev','hot_next'].forEach(function(k){var x=g(k);if(x){keep[x.v]=1;Object.keys(x.files||{}).forEach(function(p){kf[p]=1})}});
    var L=(await FS.readdir({path:'hot',directory:D})).files||[];
    for(var i=0;i<L.length;i++){var n=L[i].name||L[i];if(n==='f'||keep[n])continue;try{await FS.rmdir({path:'hot/'+n,directory:D,recursive:true})}catch(e){}}
    var have=g('hot_have')||{};Object.keys(have).forEach(function(p){if(p[0]==='#'?!keep[p.slice(1)]:!kf[p]){var path=p[0]==='#'?null:'hot/f/'+p;delete have[p];if(path)FS.deleteFile({path:path,directory:D}).catch(function(){})}});s('hot_have',have)}catch(e){}}
  window.hotCheck=function(){return check(1)};
  window.hotInfo=function(){return {bundle:base&&base.v,cur:g('hot_cur'),next:g('hot_next'),prev:g('hot_prev'),bad:g('hot_bad'),log:g('hot_log')}};
  setTimeout(function(){check()},20000);setInterval(function(){check()},6*36e5);
  try{AP&&AP.addListener&&AP.addListener('appStateChange',function(st){if(st&&st.isActive)setTimeout(function(){check()},5000)})}catch(e){}
})();
