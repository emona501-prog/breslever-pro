package com.chaiproductions.breslovpro;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.View;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONObject;

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import java.util.Locale;

/** ווידג'ט "ברסלב PRO – היום": תאריך עברי, פרשה, הזמן הקרוב עם ספירה לאחור, הילולות ותזכורות מתחלפות, מצפן וכפתורים מהירים.
 *  שלושה גדלים – קטן, בינוני וגדול – לפי הגודל שהמשתמש קובע במסך הבית. */
public class BpWidget extends AppWidgetProvider {
    public static final String PREFS = "bp_widget";
    public static final String TICK = "com.chaiproductions.breslovpro.WIDGET_TICK";
    public static final String DICE = "com.chaiproductions.breslovpro.WIDGET_DICE";

    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        for (int id : ids) updateOne(ctx, mgr, id);
        scheduleNext(ctx);
    }

    @Override
    public void onAppWidgetOptionsChanged(Context ctx, AppWidgetManager mgr, int id, Bundle opts) {
        updateOne(ctx, mgr, id);
    }

    /** תצורת הווידג'ט: "s" = פשוט (זמן קרוב, הילולה, דיבור), "f" = מלא (הכול). ווידג'ט ישן שלא נבחרה לו תצורה – מלא, כמו שהיה. */
    static boolean isSimple(Context ctx, int id) {
        try { return "s".equals(ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString("mode_" + id, "f")); } catch (Exception e) { return false; }
    }

    /** ⚙ בפינת הווידג'ט – פותח את מסך בחירת התצורה */
    private static PendingIntent cfgPi(Context ctx, int id) {
        Intent i = new Intent(ctx, BpWidgetConfig.class);
        i.setAction("bp.wcfg." + id);
        i.putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, id);
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        return PendingIntent.getActivity(ctx, 5000 + (id % 1000), i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    @Override
    public void onDeleted(Context ctx, int[] ids) {
        try {
            SharedPreferences.Editor e = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit();
            for (int id : ids) e.remove("mode_" + id);
            e.apply();
        } catch (Exception e) { }
        super.onDeleted(ctx, ids);
    }

    @Override
    public void onReceive(Context ctx, Intent intent) {
        super.onReceive(ctx, intent);
        String a = intent.getAction();
        if (DICE.equals(a)) {
            // 🎲 דיבור חדש בווידג'ט עצמו
            try {
                SharedPreferences sp = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
                sp.edit().putInt("qoff", sp.getInt("qoff", 0) + 1 + (int) (Math.random() * 17)).apply();
            } catch (Exception e) { }
            updateAll(ctx);
        }
        // אחרי שינוי שעה, הפעלה מחדש של הטלפון או עדכון האפליקציה – אנדרואיד מוחק את הרענון המתוזמן, אז מרעננים מיד
        if (TICK.equals(a) || Intent.ACTION_TIME_CHANGED.equals(a) || Intent.ACTION_TIMEZONE_CHANGED.equals(a) || Intent.ACTION_BOOT_COMPLETED.equals(a) || Intent.ACTION_MY_PACKAGE_REPLACED.equals(a)) updateAll(ctx);
    }

    public static void updateAll(Context ctx) {
        AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
        int[] ids = mgr.getAppWidgetIds(new ComponentName(ctx, BpWidget.class));
        for (int id : ids) updateOne(ctx, mgr, id);
        if (ids.length > 0) scheduleNext(ctx);
    }

    private static String hex(String t) {
        StringBuilder sb = new StringBuilder();
        try { for (byte x : t.getBytes("UTF-8")) sb.append(String.format("%02x", x & 0xff)); } catch (Exception e) { }
        return sb.toString();
    }

    private static PendingIntent act(Context ctx, String a, int req) {
        Intent i = new Intent(ctx, MainActivity.class);
        i.setAction("bp.w." + a);
        i.putExtra("wact", a);
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        return PendingIntent.getActivity(ctx, req, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    private static PendingIntent web(Context ctx, String url, int req) {
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        return PendingIntent.getActivity(ctx, req, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    private static JSONObject data(Context ctx) {
        try {
            String s = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString("data", "");
            if (s == null || s.isEmpty()) return null;
            return new JSONObject(s);
        } catch (Exception e) { return null; }
    }

    /** 🌅 תאורה לפי זמני היום: השלב הנוכחי מתוך לוח המעברים שהאפליקציה שלחה */
    static int skyBg(JSONObject d, long now) {
        String p = "";
        try {
            JSONArray c = d == null ? null : d.optJSONArray("sky");
            if (c != null) for (int k = 0; k < c.length(); k++) { JSONObject x = c.getJSONObject(k); if (x.optLong("t", 0) <= now) p = x.optString("p", ""); }
        } catch (Exception e) { }
        switch (p) {
            case "dawn": return R.drawable.widget_bg_dawn;
            case "morning": return R.drawable.widget_bg_morning;
            case "day": return R.drawable.widget_bg_day;
            case "golden": return R.drawable.widget_bg_golden;
            case "dusk": return R.drawable.widget_bg_dusk;
            case "chatzot": return R.drawable.widget_bg_chatzot;
            case "night": return R.drawable.widget_bg_night;
            default: return R.drawable.widget_bg;
        }
    }

    /** חלון שבת / יום טוב שבתוכו נמצאים עכשיו (null – לא) */
    static JSONObject holyNow(JSONObject d, long now) {
        try {
            JSONArray c = d == null ? null : d.optJSONArray("holy");
            if (c != null) for (int k = 0; k < c.length(); k++) { JSONObject x = c.getJSONObject(k); if (now >= x.optLong("a", 0) && now < x.optLong("b", 0)) return x; }
        } catch (Exception e) { }
        return null;
    }

    /** המעבר הבא: כניסת שבת/חג או יציאתם */
    static long holyNext(JSONObject d, long now) {
        long n = 0;
        try {
            JSONArray c = d == null ? null : d.optJSONArray("holy");
            if (c != null) for (int k = 0; k < c.length(); k++) {
                JSONObject x = c.getJSONObject(k);
                for (long t : new long[]{x.optLong("a", 0), x.optLong("b", 0)}) if (t > now + 3000 && (n == 0 || t < n)) n = t;
            }
        } catch (Exception e) { }
        return n;
    }

    static long skyNext(JSONObject d, long now) {
        try {
            JSONArray c = d == null ? null : d.optJSONArray("sky");
            if (c != null) for (int k = 0; k < c.length(); k++) { long t = c.getJSONObject(k).optLong("t", 0); if (t > now + 3000) return t; }
        } catch (Exception e) { }
        return 0;
    }

    /** 🕎 חנוכה: כמה נרות דולקים עכשיו (0 – אין), לפי לוח המעברים שהאפליקציה שלחה */
    static int chanN(JSONObject d, long now) {
        int n = 0;
        try {
            JSONArray c = d == null ? null : d.optJSONArray("chan");
            if (c != null) for (int k = 0; k < c.length(); k++) { JSONObject x = c.getJSONObject(k); if (x.optLong("t", 0) <= now) n = x.optInt("n", 0); }
        } catch (Exception e) { }
        return n < 0 || n > 8 ? 0 : n;
    }

    /** המעבר הבא של החנוכיה (להדלקת הנר הבא בזמן) – 0 אם אין */
    static long chanNext(JSONObject d, long now) {
        try {
            JSONArray c = d == null ? null : d.optJSONArray("chan");
            if (c != null) for (int k = 0; k < c.length(); k++) { long t = c.getJSONObject(k).optLong("t", 0); if (t > now + 3000) return t; }
        } catch (Exception e) { }
        return 0;
    }

    static final int[][] CHAN = {{R.drawable.chan_1a, R.drawable.chan_1b}, {R.drawable.chan_2a, R.drawable.chan_2b}, {R.drawable.chan_3a, R.drawable.chan_3b}, {R.drawable.chan_4a, R.drawable.chan_4b}, {R.drawable.chan_5a, R.drawable.chan_5b}, {R.drawable.chan_6a, R.drawable.chan_6b}, {R.drawable.chan_7a, R.drawable.chan_7b}, {R.drawable.chan_8a, R.drawable.chan_8b}};

    /** מציג / מסתיר את החנוכיה הדולקת בפינת הווידג'ט (שתי תמונות מתחלפות – הלהבות מהבהבות) */
    static void chanShow(Context ctx, RemoteViews rv, JSONObject d, long now, int flip, int i1, int i2, int req) {
        try {
            int n = chanN(d, now);
            if (n <= 0) { rv.setViewVisibility(flip, View.GONE); return; }
            int a = CHAN[n - 1][0], b = CHAN[n - 1][1];
            rv.setImageViewResource(i1, a);
            rv.setImageViewResource(i2, b);
            rv.setViewVisibility(flip, View.VISIBLE);
            rv.setOnClickPendingIntent(flip, act(ctx, "chan", req));
        } catch (Exception e) { try { rv.setViewVisibility(flip, View.GONE); } catch (Exception e2) { } }
    }

    private static String hm(long t) { return new SimpleDateFormat("HH:mm", Locale.US).format(new Date(t)); }

    static void updateOne(Context ctx, AppWidgetManager mgr, int id) {
        int size = 1; // 0 קטן, 1 בינוני, 2 גדול
        try {
            Bundle o = mgr.getAppWidgetOptions(id);
            int h = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, 110);
            int hmax = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, h);
            int hh = Math.max(h, Math.min(hmax, h + 40));
            size = hh < 100 ? 0 : (hh < 230 ? 1 : 2);
        } catch (Exception e) { }
        int layout = size == 0 ? R.layout.widget_small : (size == 1 ? R.layout.widget_medium : R.layout.widget_large);
        RemoteViews rv = new RemoteViews(ctx.getPackageName(), layout);
        rv.setOnClickPendingIntent(R.id.w_root, act(ctx, "home", 1));
        final boolean simple = size > 0 && isSimple(ctx, id);
        if (size > 0) { try { rv.setOnClickPendingIntent(R.id.w_cfg, cfgPi(ctx, id)); } catch (Exception e) { } }
        long now = System.currentTimeMillis();
        JSONObject d = data(ctx);
        try { rv.setInt(R.id.w_root, "setBackgroundResource", skyBg(d, now)); } catch (Exception e) { }
        // 🕯️ שבת ויום טוב: הווידג'ט שקט – רק ברכה, בלי ספירה, בלי דיבורים מתחלפים ובלי זמנים
        JSONObject hw = holyNow(d, now);
        if (hw != null) {
            try {
                rv.setInt(R.id.w_root, "setBackgroundResource", R.drawable.widget_bg_chatzot);
                rv.setTextViewText(R.id.w_heb, hw.optString("g", "שבת שלום"));
                rv.setTextViewText(R.id.w_zl, "עם ישראל עם קדוש · האפליקציה אינה פעילה " + hw.optString("m", "בשבת קודש"));
                rv.setViewVisibility(R.id.w_cd, View.GONE);
                rv.setViewVisibility(R.id.w_zwarn, View.GONE);
                rv.setViewVisibility(R.id.w_flip, View.GONE);
                rv.setViewVisibility(R.id.w_chan, View.GONE);
                if (size >= 1) {
                    rv.setTextViewText(R.id.w_par, "");
                    rv.setViewVisibility(R.id.w_quote, View.GONE);
                    rv.setViewVisibility(R.id.b_qsh, View.GONE);
                }
                if (size == 2) {
                    rv.setViewVisibility(R.id.w_aly, View.GONE);
                    rv.setViewVisibility(R.id.w_cont, View.GONE);
                    rv.setViewVisibility(R.id.w_dir, View.GONE);
                }
            } catch (Exception e) { }
            mgr.updateAppWidget(id, rv);
            return;
        }
        try {
            if (d == null) {
                rv.setTextViewText(R.id.w_heb, "ברסלב PRO");
                rv.setTextViewText(R.id.w_zl, "פתחו את האפליקציה פעם אחת כדי לטעון את נתוני היום");
                rv.setViewVisibility(R.id.w_cd, View.GONE);
                mgr.updateAppWidget(id, rv);
                return;
            }
            JSONObject cfg = d.optJSONObject("cfg");
            if (cfg == null) cfg = new JSONObject();
            chanShow(ctx, rv, d, now, R.id.w_chan, R.id.w_ch1, R.id.w_ch2, 31);
            // לוגו ערוץ "גאולה וישועה" – קישור לערוץ
            rv.setViewVisibility(R.id.w_yt, cfg.optBoolean("yt", true) ? View.VISIBLE : View.GONE);
            rv.setOnClickPendingIntent(R.id.w_yt, web(ctx, d.optString("yt", "https://www.youtube.com/@yeshurun148"), 30));
            // היום (התאריך העברי מתחלף בצאת הכוכבים)
            JSONArray days = d.optJSONArray("days");
            JSONObject day = null;
            if (days != null) for (int k = 0; k < days.length(); k++) { JSONObject x = days.getJSONObject(k); if (x.optLong("from", 0) <= now) day = x; }
            if (day == null && days != null && days.length() > 0) day = days.getJSONObject(0);
            String heb = day != null ? day.optString("heb", "") : "";
            rv.setTextViewText(R.id.w_heb, heb);
            String par = day != null ? day.optString("par", "") : "";
            if (size > 0) { rv.setTextViewText(R.id.w_par, par); rv.setViewVisibility(R.id.w_par, par.isEmpty() ? View.GONE : View.VISIBLE); }

            // הזמן הקרוב + ספירה לאחור
            JSONArray zm = d.optJSONArray("zm");
            JSONObject nz = null; long nextT = 0;
            List<String> moreZ = new ArrayList<>();
            if (zm != null) for (int k = 0; k < zm.length(); k++) { JSONObject z = zm.getJSONObject(k); long t = z.optLong("t", 0); if (t > now) { if (nz == null) { nz = z; nextT = t; } else if (moreZ.size() < 3) moreZ.add("🕰️ " + z.optString("n") + " " + hm(t)); } }
            if (nz != null) {
                rv.setTextViewText(R.id.w_zl, nz.optString("i", "🕰️") + " " + nz.optString("n") + " · " + hm(nextT));
                rv.setViewVisibility(R.id.w_cd, View.VISIBLE);
                rv.setChronometer(R.id.w_cd, SystemClock.elapsedRealtime() + (nextT - now), "בעוד %s", true);
                rv.setChronometerCountDown(R.id.w_cd, true);
            } else { rv.setTextViewText(R.id.w_zl, "🕰️ זמני היום – פתחו את האפליקציה לעדכון"); rv.setViewVisibility(R.id.w_cd, View.GONE); }
            // 🔴 דקות ספורות לפני הזמן: השורה נצבעת באדום ופס מהבהב
            int warn = cfg.optInt("zwarn", 10);
            boolean hot = nz != null && warn > 0 && nextT - now <= warn * 60000L;
            rv.setInt(R.id.w_zrow, "setBackgroundResource", hot ? R.drawable.widget_red : R.drawable.widget_gold);
            // בלי שורה כפולה: באזהרה אותה שורה נצבעת באדום ומקבלת ⚠️ – לא נוספת שורה שנייה עם אותו מידע
            rv.setViewVisibility(R.id.w_zwarn, View.GONE);
            rv.setChronometer(R.id.w_zw1, SystemClock.elapsedRealtime(), "", false);
            rv.setChronometer(R.id.w_zw2, SystemClock.elapsedRealtime(), "", false);
            if (hot) {
                rv.setTextViewText(R.id.w_zl, "⚠️ " + nz.optString("n") + " · " + hm(nextT));
                // פחות משעה – הספירה מוצגת בדקות ושניות, אז כותבים "דק׳" כדי שלא ייראה כמו שעות
                rv.setChronometer(R.id.w_cd, SystemClock.elapsedRealtime() + (nextT - now), "בעוד %s דק׳", true);
                rv.setChronometerCountDown(R.id.w_cd, true);
            }
            rv.setOnClickPendingIntent(R.id.w_zrow, act(ctx, "zm", 2));

            // סרגל מתחלף: הילולות, תזכורות, חומש היום, עוד זמנים
            // כל שורה בסרגל המתחלף פותחת את המקום שלה (יעדים ← היעדים, הלכה ← ההלכה היומית...)
            List<String> tick = new ArrayList<>(); List<String> tAct = new ArrayList<>();
            if (day != null && cfg.optBoolean("tHil", true)) { JSONArray hil = day.optJSONArray("hil"); if (hil != null) for (int k = 0; k < hil.length(); k++) { tick.add("🕯️ " + hil.getString(k)); tAct.add("cal"); } }
            JSONArray rem = d.optJSONArray("rem");
            if (rem != null && cfg.optBoolean("tRem", true)) for (int k = 0; k < rem.length(); k++) { JSONObject r = rem.getJSONObject(k); long t = r.optLong("t", 0); if (t > now && t - now < 36L * 3600000L) { tick.add("⏰ " + hm(t) + " · " + r.optString("n")); tAct.add("cal"); } }
            if (!simple) {
            if (day != null && !day.optString("aly", "").isEmpty() && cfg.optBoolean("tAly", true) && !(size == 2 && cfg.optBoolean("aly", true))) { tick.add("📖 " + day.optString("aly")); tAct.add("aly"); }
            if (day != null && !day.optString("ev", "").isEmpty() && cfg.optBoolean("tEv", true)) { tick.add("✨ " + day.optString("ev")); tAct.add("cal"); }
            if (!d.optString("goals", "").isEmpty()) { tick.add(0, "🎯 " + d.optString("goals")); tAct.add(0, "goals"); }
            if (day != null && !day.optString("hal", "").isEmpty() && cfg.optBoolean("tHal", true)) { tick.add("⚖️ " + day.optString("hal")); tAct.add("hal"); }
            if (cfg.optBoolean("tZm", true)) for (String z : moreZ) { tick.add(z); tAct.add("zm"); }
            }
            // תצורה פשוטה בגודל בינוני: הדיבור נכנס לסרגל המתחלף (ראשון), כדי שלא יתפוס עוד שורה
            boolean qInTick = false;
            if (simple && size == 1 && cfg.optBoolean("quote", true)) {
                try {
                    JSONArray qs0 = d.optJSONArray("quotes");
                    if (qs0 != null && qs0.length() > 0) {
                        long qms0 = Math.max(1, cfg.optInt("qmin", 10)) * 60000L;
                        int off0 = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getInt("qoff", 0);
                        JSONObject q0 = qs0.getJSONObject((int) (((now / qms0) + off0) % qs0.length()));
                        String t0 = q0.optString("t", "");
                        if (!t0.isEmpty()) {
                            tick.add(0, "❝ " + t0);
                            String qid0 = q0.optString("id", "");
                            tAct.add(0, qid0.isEmpty() ? "random" : "qh:" + hex(qid0));
                            qInTick = true;
                        }
                    }
                } catch (Exception e) { }
            }
            if (tick.isEmpty()) { tick.add("✦ יום טוב! לחצו לפתיחת האפליקציה"); tAct.add("cal"); }
            rv.removeAllViews(R.id.w_flip);
            for (int k = 0; k < tick.size(); k++) {
                RemoteViews it = new RemoteViews(ctx.getPackageName(), R.layout.widget_tick);
                it.setTextViewText(R.id.w_tick_t, tick.get(k));
                it.setOnClickPendingIntent(R.id.w_tick_t, act(ctx, tAct.get(k), 40 + k));
                rv.addView(R.id.w_flip, it);
            }
            rv.setOnClickPendingIntent(R.id.w_flip, act(ctx, "cal", 3));

            if (size > 0) {
                rv.setOnClickPendingIntent(R.id.b_rand, act(ctx, "random", 10));
                rv.setOnClickPendingIntent(R.id.b_cont, act(ctx, "cont", 11));
                rv.setOnClickPendingIntent(R.id.b_dir, act(ctx, "dir", 12));
                rv.setOnClickPendingIntent(R.id.b_tik, act(ctx, "tikkun", 13));
            }
            // דיבור מתחלף (מהספרים שנבחרו באפליקציה). בגדול – תמיד; בבינוני – אם סומן.
            boolean qShown = false;
            if (size > 0) {
                JSONArray qs = d.optJSONArray("quotes");
                boolean want = cfg.optBoolean("quote", true) && qs != null && qs.length() > 0 && (size == 2 || (cfg.optBoolean("quoteMed", false) && !simple));
                if (want) {
                    long qms = Math.max(1, cfg.optInt("qmin", 10)) * 60000L;
                    int off = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getInt("qoff", 0);
                    JSONObject q = qs.getJSONObject((int) (((now / qms) + off) % qs.length()));
                    String src = q.optString("s", "");
                    rv.setTextViewText(R.id.w_quote, q.optString("t", "") + (src.isEmpty() ? "" : "\n— " + src));
                    rv.setOnClickPendingIntent(R.id.w_quote, act(ctx, "qh:" + hex(q.optString("id", "")), 20));
                    // 📤 שיתוף הדיבור שמוצג עכשיו – פותח את האפליקציה ישר בעיצוב לשיתוף
                    String qid = q.optString("id", "");
                    String sa = !qid.isEmpty() ? "qs:" + hex(qid) : "qt:" + hex(q.optString("t", "") + (src.isEmpty() ? "" : "\n— " + src));
                    rv.setOnClickPendingIntent(R.id.b_qsh, act(ctx, sa, 21));
                    qShown = true;
                }
                rv.setViewVisibility(R.id.w_quote, want ? View.VISIBLE : View.GONE);
                rv.setViewVisibility(R.id.b_qsh, want && !simple ? View.VISIBLE : View.GONE);
                if (qShown || qInTick) {
                    Intent di = new Intent(ctx, BpWidget.class); di.setAction(DICE);
                    rv.setOnClickPendingIntent(R.id.b_rand, PendingIntent.getBroadcast(ctx, 78, di, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
                    rv.setTextViewText(R.id.b_rand, "🎲\nדיבור חדש");
                } else rv.setTextViewText(R.id.b_rand, "🎲\nפתיחה אקראית");
                // תצורה פשוטה: שלושה כפתורים בלבד (בלי מצפן)
                if (simple) rv.setViewVisibility(R.id.b_dir, View.GONE);
            }
            if (size == 2) {
                rv.setViewVisibility(R.id.w_aly, cfg.optBoolean("aly", true) ? View.VISIBLE : View.GONE);
                rv.setViewVisibility(R.id.w_cont, cfg.optBoolean("cont", true) ? View.VISIBLE : View.GONE);
                rv.setViewVisibility(R.id.w_dir, cfg.optBoolean("dir", true) ? View.VISIBLE : View.GONE);
                rv.setViewVisibility(R.id.w_row1, cfg.optBoolean("row1", true) ? View.VISIBLE : View.GONE);
                rv.setViewVisibility(R.id.w_row2, cfg.optBoolean("row2", true) ? View.VISIBLE : View.GONE);
                // 🎲 הדיבור המתחלף צריך מקום: אם הווידג'ט לא גבוה מספיק, מסתירים שורות קיצור (כיוון התפילה, המשך, חומש) – אחרת הדיבור מתכווץ לאפס ו"דיבור חדש" נראה כאילו לא עובד
                if (simple) {
                    // תצורה פשוטה: בלי שורות הקיצור ובלי שורת הכפתורים השנייה – הדיבור מקבל את כל המקום
                    rv.setViewVisibility(R.id.w_aly, View.GONE);
                    rv.setViewVisibility(R.id.w_cont, View.GONE);
                    rv.setViewVisibility(R.id.w_dir, View.GONE);
                    rv.setViewVisibility(R.id.w_row1, View.VISIBLE);
                    rv.setViewVisibility(R.id.w_row2, View.GONE);
                } else if (qShown) {
                    try {
                        Bundle o2 = mgr.getAppWidgetOptions(id);
                        int avail = Math.max(o2.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 0), o2.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, 0));
                        if (avail > 0) {
                            int fixed = 20 + 44 + 34 + 46 + 30 + (cfg.optBoolean("row1", true) ? 52 : 0) + (cfg.optBoolean("row2", true) ? 52 : 0) + (chanN(d, now) > 0 ? 16 : 0);
                            int room = (avail - fixed - 76) / 35;
                            int[] rows = {R.id.w_aly, R.id.w_cont, R.id.w_dir};
                            String[] keys = {"aly", "cont", "dir"};
                            int shown = 0;
                            for (int k = 0; k < rows.length; k++) {
                                boolean on = cfg.optBoolean(keys[k], true) && shown < Math.max(0, room);
                                if (on) shown++;
                                rv.setViewVisibility(rows[k], on ? View.VISIBLE : View.GONE);
                            }
                        }
                    } catch (Exception e) { }
                }
                rv.setTextViewText(R.id.w_aly, day != null && !day.optString("aly", "").isEmpty() ? "📖 " + day.optString("aly") : "📖 חומש היום");
                rv.setOnClickPendingIntent(R.id.w_aly, act(ctx, "aly", 4));
                rv.setTextViewText(R.id.w_dir, "🧭 " + d.optString("dir", "כיוון התפילה"));
                rv.setOnClickPendingIntent(R.id.w_dir, act(ctx, "dir", 5));
                String cont = d.optString("cont", "");
                rv.setTextViewText(R.id.w_cont, cont.isEmpty() ? "📚 לספרייה" : "📚 המשך: " + cont);
                rv.setOnClickPendingIntent(R.id.w_cont, act(ctx, "cont", 6));
                rv.setOnClickPendingIntent(R.id.b_teh, act(ctx, "teh", 14));
                rv.setOnClickPendingIntent(R.id.b_cal, act(ctx, "cal", 15));
                rv.setOnClickPendingIntent(R.id.b_rem, act(ctx, "addrem", 16));
                rv.setOnClickPendingIntent(R.id.b_srch, act(ctx, "search", 17));
            }
        } catch (Exception e) { }
        mgr.updateAppWidget(id, rv);
    }

    /** רענון בזמן הקרוב (הזמן הבא שעובר / חצי שעה) */
    static void scheduleNext(Context ctx) {
        try {
            long now = System.currentTimeMillis(); long next = now + 30L * 60000L;
            JSONObject d = data(ctx);
            if (d != null) {
                JSONArray zm = d.optJSONArray("zm");
                JSONObject cfg = d.optJSONObject("cfg");
                int warn = cfg == null ? 10 : cfg.optInt("zwarn", 10);
                if (zm != null) for (int k = 0; k < zm.length(); k++) {
                    long t = zm.getJSONObject(k).optLong("t", 0);
                    // אותו זמן שהווידג'ט מציג עכשיו (גם אם נשארו רק שניות) – אחרת הרענון מדלג עליו והספירה נהיית שלילית
                    if (t > now) {
                        next = Math.min(next, t + 3000);
                        // רענון כשמתחילות דקות האזהרה, ואחר כך כל דקה (לעדכון "בעוד X דקות")
                        if (warn > 0) { long w = t - warn * 60000L; next = Math.min(next, w > now + 5000 ? w + 500 : now + 60000L); }
                        break;
                    }
                }
                JSONArray qs = d.optJSONArray("quotes");
                if (qs != null && qs.length() > 1 && (cfg == null || cfg.optBoolean("quote", true))) {
                    long qms = Math.max(1, cfg == null ? 10 : cfg.optInt("qmin", 10)) * 60000L;
                    next = Math.min(next, ((now / qms) + 1) * qms + 800);
                }
                JSONArray days = d.optJSONArray("days");
                if (days != null) for (int k = 0; k < days.length(); k++) { long t = days.getJSONObject(k).optLong("from", 0); if (t > now + 5000) { next = Math.min(next, t + 3000); break; } }
                long cn = chanNext(d, now);
                if (cn > 0) next = Math.min(next, cn + 2000);
                long sn = skyNext(d, now);
                if (sn > 0) next = Math.min(next, sn + 2000);
                long hn = holyNext(d, now);
                if (hn > 0) next = Math.min(next, hn + 2000);
                // בתוך שבת/חג – אין צורך ברענון תכוף (רק ביציאה)
                if (holyNow(d, now) != null && hn > 0) next = hn + 2000;
            }
            Intent i = new Intent(ctx, BpWidget.class); i.setAction(TICK);
            PendingIntent pi = PendingIntent.getBroadcast(ctx, 77, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
            AlarmManager am = (AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
            if (am != null) {
                // רענון מדויק: אחרת אנדרואיד דוחה את הרענון (חיסכון בסוללה) והספירה לאחור עוברת את הזמן ונהיית שלילית
                boolean exact = android.os.Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms();
                if (exact) am.setExactAndAllowWhileIdle(AlarmManager.RTC, next, pi);
                else am.setWindow(AlarmManager.RTC, next, 60000L, pi);
            }
        } catch (Exception e) { }
    }
}
