package com.chaiproductions.breslovpro;

import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;

import androidx.core.content.FileProvider;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import android.app.PendingIntent;
import android.content.pm.PackageInstaller;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/** עדכון מתוך האפליקציה: הורדה לתיקייה הפרטית של האפליקציה (עם התקדמות), פתיחת ההתקנה, ומחיקת קבצי עדכון ישנים */
@CapacitorPlugin(name = "Updater")
public class UpdaterPlugin extends Plugin {
    private File dir() { File d = new File(getContext().getCacheDir(), "updates"); if (!d.exists()) d.mkdirs(); return d; }

    /** בזמן הורדה או התקנה אסור למחוק קבצים – אחרת הקובץ נעלם באמצע וההתקנה נכשלת */
    private static volatile boolean busy = false;

    /** מחיקת כל קבצי העדכון שכבר לא צריך */
    @PluginMethod
    public void cleanup(PluginCall call) {
        int n = 0; long bytes = 0;
        if (busy) { JSObject r0 = new JSObject(); r0.put("deleted", 0); r0.put("bytes", 0); r0.put("busy", true); call.resolve(r0); return; }
        try { File[] fs = dir().listFiles(); if (fs != null) for (File f : fs) { bytes += f.length(); if (f.delete()) n++; } } catch (Exception e) { }
        JSObject r = new JSObject(); r.put("deleted", n); r.put("bytes", bytes); call.resolve(r);
    }

    @PluginMethod
    public void download(PluginCall call) {
        final String url = call.getString("url", "");
        final String ver = call.getString("version", "new").replaceAll("[^0-9a-zA-Z._-]", "");
        if (url.isEmpty()) { call.reject("no url"); return; }
        busy = true;
        new Thread(() -> {
            // הורדה עם המשך מאותה נקודה: ניתוק ברשת לא מתחיל את ההורדה מחדש (עד 8 ניסיונות)
            File out = new File(dir(), "breslever-pro-" + ver + ".apk");
            try { File[] fs = dir().listFiles(); if (fs != null) for (File f : fs) if (!f.equals(out)) f.delete(); } catch (Exception e) { }
            String lastErr = "";
            long total = -1; int lastPct = -1;
            for (int attempt = 0; attempt < 8; attempt++) {
                HttpURLConnection c = null;
                try {
                    long have = out.exists() ? out.length() : 0;
                    URL u = new URL(url); int hops = 0;
                    while (true) {
                        c = (HttpURLConnection) u.openConnection(); c.setInstanceFollowRedirects(false); c.setConnectTimeout(20000); c.setReadTimeout(60000);
                        c.setRequestProperty("Accept-Encoding", "identity");
                        if (have > 0) c.setRequestProperty("Range", "bytes=" + have + "-");
                        int code = c.getResponseCode();
                        if (code >= 300 && code < 400 && hops++ < 8) { String loc = c.getHeaderField("Location"); c.disconnect(); u = new URL(u, loc); continue; }
                        if (code == 416 && have > 0) { c.disconnect(); c = null; if (total > 0 && have >= total) break; out.delete(); have = 0; throw new Exception("restart"); }
                        if (code == 200) { if (have > 0) { out.delete(); have = 0; } total = c.getContentLengthLong(); }
                        else if (code == 206) { long len = c.getContentLengthLong(); if (len > 0) total = have + len; }
                        else throw new Exception("http " + code);
                        break;
                    }
                    if (c != null) {
                        long done = have;
                        try (InputStream in = c.getInputStream(); FileOutputStream fo = new FileOutputStream(out, have > 0)) {
                            byte[] buf = new byte[65536]; int k;
                            while ((k = in.read(buf)) > 0) { fo.write(buf, 0, k); done += k;
                                int pct = total > 0 ? (int) (done * 100 / total) : -1;
                                if (pct != lastPct) { lastPct = pct; JSObject p = new JSObject(); p.put("pct", pct); p.put("done", done); p.put("total", total); notifyListeners("progress", p); } }
                        }
                        if (total > 0 && done < total) throw new Exception("נקטע ב-" + (done * 100 / total) + "%");
                    }
                    // בדיקה שהקובץ באמת נמצא בשלמותו לפני שמתקינים
                    if (!out.exists() || out.length() < 1000000 || (total > 0 && out.length() < total)) { out.delete(); throw new Exception("הקובץ לא נשמר (" + out.length() + ")"); }
                    JSObject r = new JSObject(); r.put("path", out.getAbsolutePath()); r.put("size", out.length()); r.put("attempts", attempt + 1); call.resolve(r);
                    return;
                } catch (Exception e) {
                    lastErr = String.valueOf(e.getMessage());
                    try { Thread.sleep(2500); } catch (Exception e2) { }
                } finally { if (c != null) try { c.disconnect(); } catch (Exception e) { } }
            }
            busy = false;
            call.reject("download failed: " + lastErr);
        }).start();
    }

    @PluginMethod
    public void install(PluginCall call) {
        try {
            Context ctx = getContext();
            if (Build.VERSION.SDK_INT >= 26 && !ctx.getPackageManager().canRequestPackageInstalls()) {
                Intent s = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + ctx.getPackageName()));
                s.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); ctx.startActivity(s);
                JSObject r = new JSObject(); r.put("needPermission", true); call.resolve(r); return;
            }
            File f = new File(call.getString("path", ""));
            if (!f.exists()) { call.reject("file missing"); return; }
            // 🤫 התקנה שקטה (אנדרואיד 12+): האפליקציה מעדכנת את עצמה בלי מסך האישור. אם המערכת בכל זאת דורשת אישור – הוא ייפתח.
            if (Build.VERSION.SDK_INT >= 31 && Boolean.TRUE.equals(call.getBoolean("quiet", false))) {
                try {
                    quietInstall(ctx, f);
                    JSObject r = new JSObject(); r.put("ok", true); r.put("quiet", true); call.resolve(r); return;
                } catch (Exception e) { /* ממשיכים להתקנה הרגילה */ }
            }
            Uri uri = FileProvider.getUriForFile(ctx, ctx.getPackageName() + ".fileprovider", f);
            Intent i = new Intent(Intent.ACTION_VIEW);
            i.setDataAndType(uri, "application/vnd.android.package-archive");
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            ctx.startActivity(i);
            JSObject r = new JSObject(); r.put("ok", true); call.resolve(r);
        } catch (Exception e) { call.reject("install failed: " + e.getMessage()); }
    }

    private static UpdaterPlugin self;
    @Override public void load() { self = this; }

    /** התוצאה של ההתקנה השקטה – נשלחת לאפליקציה (אם היא עדיין חיה) */
    static void onInstallResult(int status, String msg) {
        try { if (self != null) { JSObject r = new JSObject(); r.put("status", status); r.put("msg", msg == null ? "" : msg); self.notifyListeners("installResult", r); } } catch (Exception e) { }
    }

    private void quietInstall(Context ctx, File f) throws Exception {
        PackageInstaller pi = ctx.getPackageManager().getPackageInstaller();
        PackageInstaller.SessionParams sp = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
        sp.setAppPackageName(ctx.getPackageName());
        sp.setSize(f.length());
        if (Build.VERSION.SDK_INT >= 31) sp.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED);
        int id = pi.createSession(sp);
        PackageInstaller.Session ses = pi.openSession(id);
        try {
            try (InputStream in = new FileInputStream(f); OutputStream o = ses.openWrite("base.apk", 0, f.length())) {
                byte[] buf = new byte[65536]; int k;
                while ((k = in.read(buf)) > 0) o.write(buf, 0, k);
                ses.fsync(o);
            }
            Intent cb = new Intent(ctx, UpdateResultReceiver.class).setAction("bp.upd.result").setPackage(ctx.getPackageName());
            int fl = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0);
            ctx.getSharedPreferences("bp_upd", Context.MODE_PRIVATE).edit().putBoolean("quiet", true).apply();
            ses.commit(PendingIntent.getBroadcast(ctx, id, cb, fl).getIntentSender());
        } catch (Exception e) { try { ses.abandon(); } catch (Exception e2) { } throw e; }
        finally { try { ses.close(); } catch (Exception e) { } }
    }
}
