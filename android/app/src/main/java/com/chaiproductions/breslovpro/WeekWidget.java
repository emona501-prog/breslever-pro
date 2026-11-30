package com.chaiproductions.breslovpro;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.view.View;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONObject;

import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.Locale;

/** 📅 ווידג'ט "ברסלב PRO – השבוע": שבעה ימים מראשון עד שבת – תאריך עברי ולועזי, הילולות, חגים ופרשה.
 *  הנתונים מגיעים מהאפליקציה (5 שבועות קדימה), כך שהוא ממשיך לעבוד גם בלי לפתוח אותה כל יום. */
public class WeekWidget extends AppWidgetProvider {
    static final String TICK = "com.chaiproductions.breslovpro.WEEK_TICK";
    static final String[] DN = {"ראשון", "שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת"};
    static final int[] ROW = {R_.r0, R_.r1, R_.r2, R_.r3, R_.r4, R_.r5, R_.r6};

    // מזהי השורות בפריסה
    static final class R_ {
        static final int r0 = com.chaiproductions.breslovpro.R.id.k_r0, r1 = com.chaiproductions.breslovpro.R.id.k_r1, r2 = com.chaiproductions.breslovpro.R.id.k_r2, r3 = com.chaiproductions.breslovpro.R.id.k_r3, r4 = com.chaiproductions.breslovpro.R.id.k_r4, r5 = com.chaiproductions.breslovpro.R.id.k_r5, r6 = com.chaiproductions.breslovpro.R.id.k_r6;
    }
    static final int[] N = {com.chaiproductions.breslovpro.R.id.k_n0, com.chaiproductions.breslovpro.R.id.k_n1, com.chaiproductions.breslovpro.R.id.k_n2, com.chaiproductions.breslovpro.R.id.k_n3, com.chaiproductions.breslovpro.R.id.k_n4, com.chaiproductions.breslovpro.R.id.k_n5, com.chaiproductions.breslovpro.R.id.k_n6};
    static final int[] H = {com.chaiproductions.breslovpro.R.id.k_h0, com.chaiproductions.breslovpro.R.id.k_h1, com.chaiproductions.breslovpro.R.id.k_h2, com.chaiproductions.breslovpro.R.id.k_h3, com.chaiproductions.breslovpro.R.id.k_h4, com.chaiproductions.breslovpro.R.id.k_h5, com.chaiproductions.breslovpro.R.id.k_h6};
    static final int[] G = {com.chaiproductions.breslovpro.R.id.k_g0, com.chaiproductions.breslovpro.R.id.k_g1, com.chaiproductions.breslovpro.R.id.k_g2, com.chaiproductions.breslovpro.R.id.k_g3, com.chaiproductions.breslovpro.R.id.k_g4, com.chaiproductions.breslovpro.R.id.k_g5, com.chaiproductions.breslovpro.R.id.k_g6};

    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        for (int id : ids) updateOne(ctx, mgr, id);
        scheduleMidnight(ctx);
    }

    @Override
    public void onReceive(Context ctx, Intent intent) {
        super.onReceive(ctx, intent);
        String a = intent.getAction();
        if (TICK.equals(a) || Intent.ACTION_TIME_CHANGED.equals(a) || Intent.ACTION_TIMEZONE_CHANGED.equals(a) || Intent.ACTION_BOOT_COMPLETED.equals(a) || Intent.ACTION_MY_PACKAGE_REPLACED.equals(a)) updateAll(ctx);
    }

    public static void updateAll(Context ctx) {
        AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
        int[] ids = mgr.getAppWidgetIds(new ComponentName(ctx, WeekWidget.class));
        for (int id : ids) updateOne(ctx, mgr, id);
        if (ids.length > 0) scheduleMidnight(ctx);
    }

    static void scheduleMidnight(Context ctx) {
        try {
            Calendar c = Calendar.getInstance();
            c.add(Calendar.DAY_OF_YEAR, 1);
            c.set(Calendar.HOUR_OF_DAY, 0); c.set(Calendar.MINUTE, 1); c.set(Calendar.SECOND, 0);
            Intent i = new Intent(ctx, WeekWidget.class).setAction(TICK);
            PendingIntent p = PendingIntent.getBroadcast(ctx, 7301, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
            AlarmManager am = (AlarmManager) ctx.getSystemService(Context.ALARM_SERVICE);
            long when = c.getTimeInMillis();
            // 🕎 בחנוכה – רענון גם בזמן ההדלקה, כדי שהנר הבא יידלק בזמן
            try {
                String cs = ctx.getSharedPreferences(BpWidget.PREFS, Context.MODE_PRIVATE).getString("data", "");
                long cn = cs == null || cs.isEmpty() ? 0 : BpWidget.chanNext(new JSONObject(cs), System.currentTimeMillis());
                if (cn > 0 && cn + 2000 < when) when = cn + 2000;
            } catch (Exception e) { }
            am.setAndAllowWhileIdle(AlarmManager.RTC, when, p);
        } catch (Exception e) { }
    }

    private static PendingIntent act(Context ctx, String a, int req) {
        Intent i = new Intent(ctx, MainActivity.class);
        i.setAction("bp.w." + a);
        i.putExtra("wact", a);
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        return PendingIntent.getActivity(ctx, req, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    static void updateOne(Context ctx, AppWidgetManager mgr, int id) {
        RemoteViews rv = new RemoteViews(ctx.getPackageName(), com.chaiproductions.breslovpro.R.layout.widget_week);
        rv.setOnClickPendingIntent(com.chaiproductions.breslovpro.R.id.k_root, act(ctx, "cal", 7310));
        // 🕎 חנוכיה דולקת בפינה בימי החנוכה
        try {
            String cs = ctx.getSharedPreferences(BpWidget.PREFS, Context.MODE_PRIVATE).getString("data", "");
            JSONObject cd = cs == null || cs.isEmpty() ? null : new JSONObject(cs);
            BpWidget.chanShow(ctx, rv, cd, System.currentTimeMillis(), com.chaiproductions.breslovpro.R.id.k_chan, com.chaiproductions.breslovpro.R.id.k_ch1, com.chaiproductions.breslovpro.R.id.k_ch2, 7340);
        } catch (Exception e) { }
        try {
            String s = ctx.getSharedPreferences(BpWidget.PREFS, Context.MODE_PRIVATE).getString("data", "");
            JSONArray wk = s == null || s.isEmpty() ? null : new JSONObject(s).optJSONArray("wk");
            String today = new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new java.util.Date());
            int ti = -1;
            if (wk != null) for (int i = 0; i < wk.length(); i++) if (today.equals(wk.getJSONObject(i).optString("g"))) { ti = i; break; }
            if (ti < 0) {
                rv.setTextViewText(com.chaiproductions.breslovpro.R.id.k_title, "ברסלב PRO – השבוע");
                rv.setTextViewText(com.chaiproductions.breslovpro.R.id.k_par, "");
                for (int r = 0; r < 7; r++) {
                    rv.setTextViewText(N[r], r == 0 ? "📅" : "");
                    rv.setTextViewText(H[r], r == 0 ? "פתחו את האפליקציה פעם אחת כדי לטעון את הלוח" : "");
                    rv.setTextViewText(G[r], "");
                    rv.setInt(ROW[r], "setBackgroundColor", Color.TRANSPARENT);
                }
                mgr.updateAppWidget(id, rv);
                return;
            }
            Calendar c = Calendar.getInstance();
            int wd = c.get(Calendar.DAY_OF_WEEK) - 1; // 0 = ראשון
            int st = Math.max(0, ti - wd);
            String par = "", first = "", last = "";
            for (int r = 0; r < 7; r++) {
                int k = st + r;
                if (k >= wk.length()) { rv.setViewVisibility(ROW[r], View.INVISIBLE); continue; }
                rv.setViewVisibility(ROW[r], View.VISIBLE);
                JSONObject d = wk.getJSONObject(k);
                String hd = d.optString("hd") + " " + d.optString("hm");
                if (r == 0) first = hd;
                last = hd;
                rv.setTextViewText(N[r], DN[r] + " · " + d.optString("hd"));
                StringBuilder t = new StringBuilder();
                String ev = d.optString("ev"), p = d.optString("par");
                if (!p.isEmpty()) { par = p; t.append("📖 ").append(p); }
                if (!ev.isEmpty()) { if (t.length() > 0) t.append(" · "); t.append("✨ ").append(ev); }
                JSONArray hl = d.optJSONArray("hl");
                if (hl != null && hl.length() > 0) {
                    if (t.length() > 0) t.append(" · ");
                    t.append("🕯️ ");
                    for (int j = 0; j < hl.length(); j++) { if (j > 0) t.append(" · "); t.append(hl.optString(j)); }
                }
                rv.setTextViewText(H[r], t.toString());
                rv.setTextViewText(G[r], d.optInt("gd") + "." + d.optInt("gm"));
                boolean isToday = k == ti;
                rv.setInt(ROW[r], "setBackgroundResource", isToday ? com.chaiproductions.breslovpro.R.drawable.widget_gold : (r == 6 ? com.chaiproductions.breslovpro.R.drawable.widget_chip : 0));
                rv.setOnClickPendingIntent(ROW[r], act(ctx, "cd:" + d.optString("g").replace("-", ""), 7320 + r));
            }
            rv.setTextViewText(com.chaiproductions.breslovpro.R.id.k_title, "📅 השבוע · " + first + " – " + last);
            rv.setTextViewText(com.chaiproductions.breslovpro.R.id.k_par, "");
        } catch (Exception e) { }
        mgr.updateAppWidget(id, rv);
    }
}
