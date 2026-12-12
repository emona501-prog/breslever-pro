package com.chaiproductions.breslovpro;

import android.app.Activity;
import android.appwidget.AppWidgetManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** ⚙ בחירת תצורה לווידג'ט "ברסלב PRO – היום": פשוט או מלא.
 *  נפתח כשמוסיפים ווידג'ט למסך הבית, ומגלגל השיניים שבפינת הווידג'ט. */
public class BpWidgetConfig extends Activity {
    private int wid = AppWidgetManager.INVALID_APPWIDGET_ID;

    private int dp(float v) { return Math.round(v * getResources().getDisplayMetrics().density); }

    private GradientDrawable box(int color, float radius, int stroke, int strokeColor) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radius));
        if (stroke > 0) g.setStroke(dp(stroke), strokeColor);
        return g;
    }

    private TextView tv(String t, float sp, int color, boolean bold) {
        TextView v = new TextView(this);
        v.setText(t);
        v.setTextSize(sp);
        v.setTextColor(color);
        if (bold) v.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        v.setTextDirection(View.TEXT_DIRECTION_RTL);
        v.setGravity(Gravity.START);
        return v;
    }

    /** שורה קטנה שמדמה שורה בווידג'ט */
    private TextView pill(String t, boolean quote) {
        TextView v = tv(t, quote ? 14 : 12, 0xFFF6EFDC, false);
        v.setBackground(box(quote ? 0x33F3D78E : 0x22FFFFFF, 10, 1, quote ? 0x66F3D78E : 0x33FFFFFF));
        v.setPadding(dp(10), dp(quote ? 9 : 5), dp(10), dp(quote ? 9 : 5));
        v.setMaxLines(quote ? 2 : 1);
        if (quote) v.setGravity(Gravity.CENTER);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(5);
        v.setLayoutParams(lp);
        return v;
    }

    private LinearLayout card(String title, String desc, String[] rows, int quoteAt, boolean current, final String mode) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setLayoutDirection(View.LAYOUT_DIRECTION_RTL);
        c.setBackground(box(0xFF20335F, 18, current ? 2 : 1, current ? 0xFFF3D78E : 0x55FFFFFF));
        c.setPadding(dp(16), dp(14), dp(16), dp(14));
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(14);
        c.setLayoutParams(lp);
        c.addView(tv(title + (current ? "  ✓" : ""), 20, 0xFFF3D78E, true));
        TextView d = tv(desc, 14, 0xFFE8E2D0, false);
        d.setPadding(0, dp(3), 0, dp(5));
        c.addView(d);
        for (int k = 0; k < rows.length; k++) c.addView(pill(rows[k], k == quoteAt));
        TextView go = tv("לבחירה – לחצו כאן", 14, 0xFF1D2B45, true);
        go.setGravity(Gravity.CENTER);
        go.setBackground(box(0xFFF3D78E, 999, 0, 0));
        go.setPadding(dp(10), dp(9), dp(10), dp(9));
        LinearLayout.LayoutParams gl = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        gl.topMargin = dp(12);
        go.setLayoutParams(gl);
        c.addView(go);
        c.setClickable(true);
        c.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { choose(mode); }
        });
        return c;
    }

    private void choose(String mode) {
        try {
            getSharedPreferences(BpWidget.PREFS, Context.MODE_PRIVATE).edit().putString("mode_" + wid, mode).apply();
            BpWidget.updateOne(this, AppWidgetManager.getInstance(this), wid);
        } catch (Exception e) { }
        setResult(RESULT_OK, new Intent().putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, wid));
        finish();
    }

    @Override
    protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        try {
            Intent in = getIntent();
            if (in != null) wid = in.getIntExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, AppWidgetManager.INVALID_APPWIDGET_ID);
        } catch (Exception e) { }
        // אם יוצאים בלי לבחור בזמן הוספת ווידג'ט – הווידג'ט לא מתווסף (כך אנדרואיד עובד)
        setResult(RESULT_CANCELED, new Intent().putExtra(AppWidgetManager.EXTRA_APPWIDGET_ID, wid));
        // נפתח אחרי הוספה מתוך האפליקציה – הווידג'ט כבר קיים; יציאה בלי בחירה משאירה "מלא"
        if (wid == AppWidgetManager.INVALID_APPWIDGET_ID) { finish(); return; }
        try {
            boolean has = getSharedPreferences(BpWidget.PREFS, Context.MODE_PRIVATE).contains("mode_" + wid);
            boolean simple = BpWidget.isSimple(this, wid);
            ScrollView sc = new ScrollView(this);
            sc.setBackgroundColor(0xFF141F3C);
            sc.setFillViewport(true);
            sc.setFitsSystemWindows(true);
            LinearLayout root = new LinearLayout(this);
            root.setOrientation(LinearLayout.VERTICAL);
            root.setLayoutDirection(View.LAYOUT_DIRECTION_RTL);
            root.setPadding(dp(18), dp(40), dp(18), dp(28));
            sc.addView(root, new ScrollView.LayoutParams(ScrollView.LayoutParams.MATCH_PARENT, ScrollView.LayoutParams.WRAP_CONTENT));
            TextView h = tv("איזה ווידג'ט מתאים לך?", 24, 0xFFF3D78E, true);
            h.setGravity(Gravity.CENTER);
            root.addView(h);
            TextView sub = tv("בחרו תצורה אחת. אפשר להחליף בכל רגע – בגלגל השיניים ⚙ שבפינת הווידג'ט.", 14.5f, 0xFFE8E2D0, false);
            sub.setGravity(Gravity.CENTER);
            sub.setPadding(0, dp(6), 0, 0);
            root.addView(sub);
            root.addView(card("פשוט", "רק העיקר: הזמן הקרוב, הילולת היום ודיבור מרבנו.",
                    new String[]{"🕰️ הזמן הקרוב · ספירה לאחור", "🕯️ הילולת היום", "❝ דיבור מתחלף מספרי רבנו ❞", "🎲 דיבור חדש   ·   📖 המשך לימוד   ·   📜 תיקון הכללי"},
                    2, has && simple, "s"));
            root.addView(card("מלא", "כל הכלים במבט אחד – למי שרוצה הכול על המסך.",
                    new String[]{"🕰️ הזמן הקרוב + עוד זמנים", "🕯️ הילולות · תזכורות · הלכה יומית", "📖 חומש היום   ·   📚 המשך   ·   🧭 כיוון התפילה", "❝ דיבור מתחלף ❞ + שיתוף", "8 כפתורים מהירים: תהלים, לוח, חיפוש ועוד"},
                    3, has && !simple, "f"));
            TextView note = tv("בווידג'ט המלא כדאי להגדיל את הווידג'ט (לחיצה ארוכה וגרירת המסגרת), כדי שהכול ייכנס.", 13, 0xAAE8E2D0, false);
            note.setGravity(Gravity.CENTER);
            note.setPadding(0, dp(16), 0, 0);
            root.addView(note);
            setContentView(sc);
        } catch (Exception e) {
            // אם משהו השתבש בבניית המסך – לא חוסמים את הוספת הווידג'ט
            choose("f");
        }
    }
}
