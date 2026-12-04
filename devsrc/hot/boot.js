/* ===== 🔄 עדכון חי – טעינה (רץ ראשון בדף, לפני כל דבר אחר) =====
   אם הורד עדכון ואומת – טוען את הגרסה החדשה מהזיכרון של הטלפון במקום הגרסה שבתוך קובץ ההתקנה.
   שכבות הגנה: גרסה שלא אישרה "עלייה תקינה" פעמיים – נפסלת וחוזרים לגרסה הקודמת/המקורית; קובץ חסר/קטוע – לא נטען;
   גרסת התקנה חדשה יותר מהעדכון – העדכון נמחק; ?nohot – עקיפה ידנית. */
(function(){
  if(window.__HOTB)return;window.__HOTB=1;
  var C=window.Capacitor;
  try{if(!C||!C.isNativePlatform||!C.isNativePlatform()||C.getPlatform()!=='android')return}catch(e){return}
  if(/[?&]nohot\b/.test(location.search))return;
  function g(k){try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}}
  function s(k,v){try{if(v==null)localStorage.removeItem(k);else localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
  function cmp(a,b){a=String(a||'0').split('.');b=String(b||'0').split('.');for(var i=0;i<3;i++){var x=+a[i]||0,y=+b[i]||0;if(x!==y)return x>y?1:-1}return 0}
  function sx(u){try{var x=new XMLHttpRequest();x.open('GET',u,false);x.send();return (x.status===200||x.status===0)?x.responseText:null}catch(e){return null}}
  function log(t){try{var L=g('hot_log')||[];L.push(new Date().toISOString().slice(5,16)+' '+t);s('hot_log',L.slice(-30))}catch(e){}}
  var base=null;try{base=JSON.parse(sx('/hot-base.json?t='+Date.now())||'null')}catch(e){}
  var bv=base&&base.v||'0',bad=g('hot_bad')||[];
  /* עדכון שהורד במלואו מחכה – הופך לגרסה הנוכחית (הקודמת נשמרת לגיבוי) */
  var nx=g('hot_next');
  if(nx&&bad.indexOf(nx.v)<0&&cmp(nx.v,bv)>0){var c0=g('hot_cur');if(c0&&c0.ok)s('hot_prev',c0);nx.ok=false;nx.tries=0;s('hot_cur',nx);log('הפעלה '+nx.v)}
  s('hot_next',null);
  var cur=g('hot_cur');if(!cur)return;
  /* גרסת ההתקנה חדשה או שווה לעדכון – לא צריך אותו */
  if(cmp(cur.v,bv)<=0){s('hot_cur',null);s('hot_prev',null);log('ההתקנה חדשה יותר '+bv);return}
  /* כשל: גרסה שלא אישרה עלייה תקינה פעמיים – נפסלת */
  if(!cur.ok&&(cur.tries||0)>=2){bad.push(cur.v);s('hot_bad',bad.slice(-20));log('נפסלה '+cur.v);
    var pv=g('hot_prev');s('hot_prev',null);cur=(pv&&pv.ok&&bad.indexOf(pv.v)<0&&cmp(pv.v,bv)>0)?pv:null;s('hot_cur',cur);if(!cur)return}
  if(!cur.ok){cur.tries=(cur.tries||0)+1;s('hot_cur',cur)}
  var html=sx(C.convertFileSrc(cur.idx));
  /* בדיקת שלמות: אורך מדויק, סוף הקובץ, וסימן הטעינה */
  if(!html||html.length!==cur.len||html.lastIndexOf('</html>')<html.length-40||html.indexOf('__HOTB')<0){cur.tries=9;cur.ok=false;s('hot_cur',cur);var hv=g('hot_have');if(hv){delete hv['#'+cur.v];s('hot_have',hv)}log('קובץ פגום '+cur.v);return}
  var F=cur.files||{},O=location.origin;
  function map(u){try{if(typeof u!=='string')u=u&&u.url||'';if(u.indexOf(O)===0)u=u.slice(O.length);u=u.replace(/^\.?\//,'').split('?')[0].split('#')[0];var f=F[u];return f?C.convertFileSrc(f):null}catch(e){return null}}
  window.__HOT={v:cur.v,map:map};
  var f0=window.fetch;if(f0)window.fetch=function(u,o){var m=map(u);return m?f0.call(this,m,o):f0.apply(this,arguments)};
  var o0=XMLHttpRequest.prototype.open;XMLHttpRequest.prototype.open=function(mt,u){var m=map(u);if(m)arguments[1]=m;return o0.apply(this,arguments)};
  /* שומר-זמן: אם הגרסה החדשה לא אישרה עלייה תקינה תוך 25 שניות – טוענים מחדש (וכך אחרי פעמיים חוזרים לגרסה הקודמת) */
  if(!cur.ok)setTimeout(function(){if(!window.__HOT_OK){log('לא עלתה '+cur.v);location.reload()}},25000);
  document.write(html+'<plaintext id="__hotrest" style="display:none">');
})();
