package com.chaiproductions.breslovpro;

import android.Manifest;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.media.AudioManager;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;

import androidx.activity.result.ActivityResult;

import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;

import java.util.ArrayList;

/**
 * 🎙️ דיבור לעוזר.
 * hear(): מאזין בתוך האפליקציה ושולח אוטומטית אחרי 3 שניות שקט (אפשר גם ללחוץ stop).
 * listen(): חלון הדיבור של הטלפון (גיבוי כשאין זיהוי דיבור פנימי או אין הרשאה).
 */
@CapacitorPlugin(name = "Stt", permissions = { @Permission(strings = { Manifest.permission.RECORD_AUDIO }, alias = "mic") })
public class SttPlugin extends Plugin {
    private final Handler h = new Handler(Looper.getMainLooper());
    private SpeechRecognizer sr;
    private PluginCall cur;
    private String best = "", acc = "";
    private long totW = 0, lastVad = 0; private boolean vadOn = false;
    private Intent lastIntent;
    private boolean stopping = false;
    private boolean heard = false, done = false;
    private long silenceMs = 3000, startAt = 0, lastSound = 0;
    // 📖 keep: מצב "גלילה לפי הקריאה" – מקשיב ברצף עד stop, בלי לסיים בשקט, ובלי הצפצוף בכל התחלה מחדש
    private boolean keep = false, muted = false;
    private RecognitionListener lsn;
    private static final long MAX_MS = 40000, NO_SPEECH_MS = 7000;

    @PluginMethod
    public void available(PluginCall call) {
        JSObject o = new JSObject();
        o.put("inApp", SpeechRecognizer.isRecognitionAvailable(getContext()));
        o.put("mic", getPermissionState("mic") == PermissionState.GRANTED);
        call.resolve(o);
    }

    @PluginMethod
    public void hear(PluginCall call) {
        if (!SpeechRecognizer.isRecognitionAvailable(getContext())) { call.reject("no-inapp"); return; }
        if (getPermissionState("mic") != PermissionState.GRANTED) { requestPermissionForAlias("mic", call, "afterMic"); return; }
        startHear(call);
    }

    @PermissionCallback
    private void afterMic(PluginCall call) {
        if (getPermissionState("mic") != PermissionState.GRANTED) { call.reject("no-permission"); return; }
        startHear(call);
    }

    private void startHear(PluginCall call) {
        h.post(() -> {
            try {
                stopAll();
                cur = call; best = ""; acc = ""; totW = 0; vadOn = false; heard = false; done = false; stopping = false;
                keep = call.getBoolean("keep", false);
                if (keep) mute(true);
                silenceMs = Math.max(500, call.getInt("silence", 2000));
                startAt = System.currentTimeMillis(); lastSound = startAt;
                lsn = new RecognitionListener() {
                    @Override public void onReadyForSpeech(Bundle b) { emit("ready", ""); }
                    @Override public void onBeginningOfSpeech() { heard = true; lastSound = System.currentTimeMillis(); }
                    @Override public void onRmsChanged(float db) {
                        if (db > 4.5f) lastSound = System.currentTimeMillis();
                        if (keep) {
                            // 🎙️ האם הקורא מדבר עכשיו – הגלילה זזה רק כשיש קול
                            long now = System.currentTimeMillis(); boolean v = db > 3.5f;
                            if (v != vadOn || now - lastVad > 400) { vadOn = v; lastVad = now; JSObject o = new JSObject(); o.put("v", v); o.put("db", db); notifyListeners("vad", o); }
                        }
                    }
                    @Override public void onBufferReceived(byte[] b) { }
                    @Override public void onEndOfSpeech() { }
                    @Override public void onError(int e) {
                        if (keep && !stopping && e != SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS) {
                            commit("");
                            if (e == SpeechRecognizer.ERROR_NETWORK || e == SpeechRecognizer.ERROR_NETWORK_TIMEOUT || e == SpeechRecognizer.ERROR_SERVER) emit("ferr", "" + e);
                            boolean fresh = e == SpeechRecognizer.ERROR_CLIENT || e == SpeechRecognizer.ERROR_RECOGNIZER_BUSY || e == 11 || e == SpeechRecognizer.ERROR_SERVER;
                            boolean slow = e == SpeechRecognizer.ERROR_NETWORK || e == SpeechRecognizer.ERROR_NETWORK_TIMEOUT;
                            restartKeep(fresh, slow ? 1500 : (fresh ? 400 : 60));
                            return;
                        }
                        // הטלפון עצר לבד באמצע הפסקה קצרה – ממשיכים להקשיב עד 3 שניות שקט
                        if (!stopping && (e == SpeechRecognizer.ERROR_NO_MATCH || e == SpeechRecognizer.ERROR_SPEECH_TIMEOUT)) { commit(""); restart(); return; }
                        commit(""); finish(acc, e);
                    }
                    @Override public void onResults(Bundle b) {
                        commit(first(b));
                        if (stopping) finish(acc, 0); else restart();
                    }
                    @Override public void onPartialResults(Bundle b) {
                        String t = first(b);
                        if (!t.isEmpty() && !t.equals(best)) { best = t; heard = true; lastSound = System.currentTimeMillis(); emitP((acc + " " + t).trim()); }
                    }
                    @Override public void onEvent(int t, Bundle b) { }
                };
                sr = SpeechRecognizer.createSpeechRecognizer(getContext());
                sr.setRecognitionListener(lsn);
                Intent i = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
                i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
                i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, call.getString("lang", "he-IL"));
                i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, call.getString("lang", "he-IL"));
                i.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true);
                i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3);
                i.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, silenceMs);
                i.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS, silenceMs);
                i.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_MINIMUM_LENGTH_MILLIS, 15000L);
                lastIntent = i;
                sr.startListening(i);
                h.postDelayed(tick, 250);
            } catch (Exception e) {
                call.reject("start-failed");
            }
        });
    }

    private void commit(String t) {
        if (t == null || t.isEmpty()) t = best;
        if (t != null && !t.isEmpty()) { acc = (acc.isEmpty() ? t : acc + " " + t).trim(); totW += wc(t); }
        best = "";
        if (keep) {
            // שומרים רק את המילים האחרונות – מספיק כדי לדעת איפה הקורא נמצא
            String[] w = acc.split("\\s+");
            if (w.length > 40) { StringBuilder sb = new StringBuilder(); for (int k = w.length - 40; k < w.length; k++) sb.append(k > w.length - 40 ? " " : "").append(w[k]); acc = sb.toString(); }
        }
    }

    private void restart() {
        h.postDelayed(() -> {
            if (done || sr == null || stopping) return;
            try { sr.startListening(lastIntent); } catch (Exception e) { finish(acc, -1); }
        }, 120);
    }

    private void restartKeep(boolean fresh, long delay) {
        h.postDelayed(() -> {
            if (done || stopping || lastIntent == null) return;
            try {
                if (fresh || sr == null) {
                    try { if (sr != null) { sr.cancel(); sr.destroy(); } } catch (Exception x) { }
                    sr = SpeechRecognizer.createSpeechRecognizer(getContext());
                    sr.setRecognitionListener(lsn);
                }
                sr.startListening(lastIntent);
            } catch (Exception x) { restartKeep(true, 1200); }
        }, delay);
    }

    // 🔇 בלי הצפצוף של הטלפון בכל פעם שהזיהוי מתחיל מחדש
    private void mute(boolean on) {
        if (on == muted) return;
        try {
            AudioManager am = (AudioManager) getContext().getSystemService(Context.AUDIO_SERVICE);
            int d = on ? AudioManager.ADJUST_MUTE : AudioManager.ADJUST_UNMUTE;
            for (int st : new int[] { AudioManager.STREAM_MUSIC, AudioManager.STREAM_SYSTEM }) {
                try { am.adjustStreamVolume(st, d, 0); } catch (Exception x) { }
            }
            muted = on;
        } catch (Exception x) { }
    }

    private void endNow() {
        stopping = true;
        try { if (sr != null) sr.stopListening(); } catch (Exception e) { }
        h.postDelayed(() -> { commit(""); finish(acc, 0); }, 1500);
    }

    // ⏱️ שומר הזמן: 3 שניות בלי דיבור ובלי רעש אחרי שהתחלתם לדבר ← שולח
    private final Runnable tick = new Runnable() {
        @Override public void run() {
            if (done || sr == null) return;
            if (keep) { h.postDelayed(this, 500); return; }
            long now = System.currentTimeMillis();
            if (heard && now - lastSound >= silenceMs) { endNow(); return; }
            if (!heard && now - startAt >= NO_SPEECH_MS) { finish("", 0); return; }
            if (now - startAt >= MAX_MS) { endNow(); return; }
            h.postDelayed(this, 250);
        }
    };

    @PluginMethod
    public void stop(PluginCall call) {
        h.post(() -> {
            // לחיצה שנייה על המיקרופון: עוצרים ושולחים מיד (לא מחכים לשקט)
            if (sr != null && !done) { stopping = true; try { sr.stopListening(); } catch (Exception e) { } h.postDelayed(() -> { commit(""); finish(acc, 0); }, 450); }
            call.resolve();
        });
    }

    private void finish(String t, int err) {
        if (done) return;
        done = true;
        h.removeCallbacks(tick);
        if (muted) h.postDelayed(() -> mute(false), 600);
        keep = false;
        PluginCall c = cur; cur = null;
        h.post(this::stopAll);
        if (c == null) return;
        JSObject o = new JSObject();
        o.put("text", t == null ? "" : t);
        o.put("err", err);
        c.resolve(o);
    }

    private void stopAll() {
        try { if (sr != null) { sr.cancel(); sr.destroy(); } } catch (Exception e) { }
        sr = null;
    }

    private static int wc(String t) { t = t == null ? "" : t.trim(); return t.isEmpty() ? 0 : t.split("\\s+").length; }

    // מספר המילים שנשמעו מתחילת ההקשבה – לחישוב קצב הקריאה
    private void emitP(String t) {
        JSObject o = new JSObject();
        o.put("text", t);
        o.put("n", totW + wc(best));
        notifyListeners("partial", o);
    }

    private void emit(String ev, String t) {
        JSObject o = new JSObject();
        o.put("text", t);
        notifyListeners(ev, o);
    }

    private static String first(Bundle b) {
        try {
            ArrayList<String> L = b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
            if (L != null && !L.isEmpty() && L.get(0) != null) return L.get(0);
        } catch (Exception e) { }
        return "";
    }

    @Override
    protected void handleOnDestroy() { mute(false); h.post(this::stopAll); }

    @Override
    protected void handleOnPause() {
        // יוצאים מהאפליקציה – מפסיקים להקשיב ומחזירים את הצלילים
        if (keep && !done) { stopping = true; commit(""); finish(acc, 0); }
    }

    // ===== גיבוי: חלון הדיבור של הטלפון =====
    @PluginMethod
    public void listen(PluginCall call) {
        try {
            Intent i = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, call.getString("lang", "he-IL"));
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, call.getString("lang", "he-IL"));
            i.putExtra(RecognizerIntent.EXTRA_PROMPT, call.getString("prompt", "דברו – העוזר מקשיב"));
            i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3);
            i.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 3000L);
            startActivityForResult(call, i, "doneUi");
        } catch (Exception e) {
            call.reject("no-recognizer");
        }
    }

    @ActivityCallback
    private void doneUi(PluginCall call, ActivityResult r) {
        if (call == null) return;
        JSObject o = new JSObject();
        String t = "";
        try {
            if (r.getResultCode() == Activity.RESULT_OK && r.getData() != null) {
                ArrayList<String> L = r.getData().getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
                if (L != null && !L.isEmpty()) t = L.get(0);
            }
        } catch (Exception e) { }
        o.put("text", t);
        call.resolve(o);
    }
}
