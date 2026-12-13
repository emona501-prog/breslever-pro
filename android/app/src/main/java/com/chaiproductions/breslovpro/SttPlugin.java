package com.chaiproductions.breslovpro;

import android.app.Activity;
import android.content.Intent;
import android.speech.RecognizerIntent;

import androidx.activity.result.ActivityResult;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.util.ArrayList;

/** 🎙️ דיבור לעוזר: פותח את חלון הדיבור של הטלפון (גוגל) ומחזיר את הטקסט. בלי הרשאת מיקרופון לאפליקציה – הטלפון מטפל בזה */
@CapacitorPlugin(name = "Stt")
public class SttPlugin extends Plugin {
    @PluginMethod
    public void listen(PluginCall call) {
        try {
            Intent i = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE, call.getString("lang", "he-IL"));
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, call.getString("lang", "he-IL"));
            i.putExtra(RecognizerIntent.EXTRA_PROMPT, call.getString("prompt", "דברו – העוזר מקשיב"));
            i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3);
            startActivityForResult(call, i, "done");
        } catch (Exception e) {
            call.reject("no-recognizer");
        }
    }

    @ActivityCallback
    private void done(PluginCall call, ActivityResult r) {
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
