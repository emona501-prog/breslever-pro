// ברסלב PRO למחשב (Windows) – אותה אפליקציה בדיוק, עובדת גם בלי אינטרנט, ומתעדכנת לבד מעמוד ההורדות
const { app, BrowserWindow, protocol, shell, net, Menu, ipcMain } = require('electron');
const path = require('path');
const { pathToFileURL } = require('url');

protocol.registerSchemesAsPrivileged([{ scheme: 'app', privileges: { standard: true, secure: true, supportFetchAPI: true, allowServiceWorkers: true, corsEnabled: true, stream: true } }]);
const ROOT = path.join(__dirname, 'app');
let win = null;

if (!app.requestSingleInstanceLock()) app.quit();
app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });

function createWindow() {
  win = new BrowserWindow({
    width: 1200, height: 880, minWidth: 380, minHeight: 500, backgroundColor: '#020E29', autoHideMenuBar: true,
    title: 'ברסלב PRO', icon: path.join(__dirname, 'icon.png'),
    webPreferences: { contextIsolation: true, spellcheck: false, preload: path.join(__dirname, 'preload.js') }
  });
  const ext = url => !url.startsWith('app://');
  win.webContents.setWindowOpenHandler(({ url }) => { if (ext(url)) { shell.openExternal(url); return { action: 'deny' }; } return { action: 'allow' }; });
  win.webContents.on('will-navigate', (e, url) => { if (ext(url)) { e.preventDefault(); shell.openExternal(url); } });
  win.on('page-title-updated', e => e.preventDefault());
  win.loadURL('app://local/index.html');
}

// ===== עדכונים: בדיקה בפתיחה, כל 3 שעות ובלחיצה; הורדה ברקע; התקנה בלחיצה או בסגירת התוכנה =====
const REPO = 'emona501-prog/breslever-pro';
let upd = null, busy = null;
const st = { s: 'idle', cur: app.getVersion(), v: '', pct: 0, err: '' };
const send = o => { Object.assign(st, o); if (win && !win.isDestroyed()) win.webContents.send('upd', { ...st }); return { ...st }; };
const newer = (a, b) => { const x = a.split('.').map(Number), y = b.split('.').map(Number); for (let i = 0; i < 3; i++) if ((x[i] || 0) !== (y[i] || 0)) return (x[i] || 0) > (y[i] || 0); return false; };

// קובץ ההתקנה למחשב עולה כמה דקות אחרי שהגרסה מתפרסמת, ולכן בוחרים את הגרסה האחרונה שכבר יש בה קובץ
async function feed() {
  const r = await net.fetch('https://api.github.com/repos/' + REPO + '/releases?per_page=15', { headers: { Accept: 'application/vnd.github+json' } });
  if (!r.ok) throw new Error('http' + r.status);
  const L = (await r.json()).filter(x => !x.draft && !x.prerelease && /^v\d+\.\d+\.\d+$/.test(x.tag_name) && x.assets.some(a => a.name === 'latest.yml') && x.assets.some(a => a.name === 'breslever-pro-setup.exe'));
  L.sort((a, b) => newer(a.tag_name.slice(1), b.tag_name.slice(1)) ? -1 : 1);
  return L[0] ? L[0].tag_name : '';
}
function check() {
  if (st.s === 'ready') return Promise.resolve({ ...st });
  if (busy) return busy;
  busy = (async () => {
    try {
      if (!upd) throw new Error('updater');
      send({ s: 'check', err: '' });
      let tag = '';
      try { tag = await feed(); } catch (e) {}
      if (tag) {
        if (!newer(tag.slice(1), st.cur)) return send({ s: 'none', v: tag.slice(1) });
        upd.setFeedURL({ provider: 'generic', url: 'https://github.com/' + REPO + '/releases/download/' + tag });
      }
      const q = await upd.checkForUpdates();
      if (!q || !newer(q.updateInfo.version, st.cur)) return send({ s: 'none' });
      send({ s: 'down', v: q.updateInfo.version, pct: 0 });
      upd.downloadUpdate().catch(e => send({ s: 'err', err: String(e && e.message || e).slice(0, 160) }));
      return { ...st };
    } catch (e) { return send({ s: 'err', err: String(e && e.message || e).slice(0, 160) }); }
    finally { busy = null; }
  })();
  return busy;
}
function updInit() {
  try {
    upd = require('electron-updater').autoUpdater;
    upd.autoDownload = false; upd.autoInstallOnAppQuit = true;
    upd.on('download-progress', p => send({ s: 'down', pct: Math.round(p.percent || 0) }));
    upd.on('update-downloaded', i => send({ s: 'ready', v: i.version, pct: 100 }));
    upd.on('error', e => { if (st.s === 'down') send({ s: 'err', err: String(e && e.message || e).slice(0, 160) }); });
  } catch (e) { upd = null; }
  setTimeout(check, 6000);
  setInterval(() => { if (st.s !== 'down') check(); }, 3 * 3600 * 1000);
}
ipcMain.handle('upd:state', () => ({ ...st }));
ipcMain.handle('upd:check', () => st.s === 'down' ? { ...st } : check());
ipcMain.handle('upd:install', () => { if (st.s === 'ready' && upd) setImmediate(() => upd.quitAndInstall(true, true)); return { ...st }; });

app.whenReady().then(() => {
  protocol.handle('app', req => {
    let p = decodeURIComponent(new URL(req.url).pathname || '/');
    if (p === '/' || p === '') p = '/index.html';
    const f = path.normalize(path.join(ROOT, p));
    if (!f.startsWith(ROOT)) return new Response('forbidden', { status: 403 });
    return net.fetch(pathToFileURL(f).toString());
  });
  Menu.setApplicationMenu(null);
  app.setAppUserModelId('com.chaiproductions.breslovpro');
  createWindow();
  updInit();
});
app.on('window-all-closed', () => app.quit());
