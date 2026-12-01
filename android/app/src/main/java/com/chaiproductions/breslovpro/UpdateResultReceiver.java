package com.chaiproductions.breslovpro;

import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInstaller;
import android.os.Build;

import androidx.core.app.NotificationCompat;

/** תוצאת ההתקנה השקטה של עדכון, והודעה "העדכון הותקן" אחרי שהאפליקציה הוחלפה */
public class UpdateResultReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context ctx, Intent it) {
        if (it == null) return;
        String a = it.getAction();
        if (Intent.ACTION_MY_PACKAGE_REPLACED.equals(a)) {
            // אחרי עדכון שקט האפליקציה נסגרת – מודיעים שהעדכון הותקן, ולחיצה פותחת אותה
            try {
                if (!ctx.getSharedPreferences("bp_upd", Context.MODE_PRIVATE).getBoolean("quiet", false)) return;
                ctx.getSharedPreferences("bp_upd", Context.MODE_PRIVATE).edit().putBoolean("quiet", false).apply();
                NotificationManager nm = (NotificationManager) ctx.getSystemService(Context.NOTIFICATION_SERVICE);
                if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(new NotificationChannel("bp_upd", "עדכוני האפליקציה", NotificationManager.IMPORTANCE_DEFAULT));
                Intent open = ctx.getPackageManager().getLaunchIntentForPackage(ctx.getPackageName());
                PendingIntent pi = PendingIntent.getActivity(ctx, 7711, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
                nm.notify(7711, new NotificationCompat.Builder(ctx, "bp_upd").setSmallIcon(ctx.getApplicationInfo().icon)
                        .setContentTitle("✅ ברסלב PRO עודכן").setContentText("הגרסה החדשה הותקנה – לחצו לפתיחה").setAutoCancel(true).setContentIntent(pi).build());
            } catch (Exception e) { }
            return;
        }
        int st = it.getIntExtra(PackageInstaller.EXTRA_STATUS, -999);
        String msg = it.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE);
        if (st == PackageInstaller.STATUS_PENDING_USER_ACTION) {
            // המערכת דורשת אישור – פותחים את מסך האישור שלה
            try {
                Intent confirm = Build.VERSION.SDK_INT >= 33 ? it.getParcelableExtra(Intent.EXTRA_INTENT, Intent.class) : (Intent) it.getParcelableExtra(Intent.EXTRA_INTENT);
                if (confirm != null) { confirm.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); ctx.startActivity(confirm); }
            } catch (Exception e) { st = -998; msg = "confirm: " + e.getMessage(); }
        }
        UpdaterPlugin.onInstallResult(st, msg);
    }
}
