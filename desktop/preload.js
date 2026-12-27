// גשר קטן ובטוח בין האפליקציה לבין מנגנון העדכון של המחשב (רק גרסה, בדיקה, התקנה ומצב)
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('DESK', {
  state: () => ipcRenderer.invoke('upd:state'),
  check: () => ipcRenderer.invoke('upd:check'),
  install: () => ipcRenderer.invoke('upd:install'),
  onState: cb => { ipcRenderer.on('upd', (e, s) => cb(s)); }
});
