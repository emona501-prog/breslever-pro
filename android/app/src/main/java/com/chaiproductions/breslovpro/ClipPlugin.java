package com.chaiproductions.breslovpro;

import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/** 📋 קריאת הטקסט שהועתק (להדבקת מפתח בלחיצה אחת) */
@CapacitorPlugin(name = "Clip")
public class ClipPlugin extends Plugin {
    @PluginMethod
    public void read(PluginCall call) {
        getActivity().runOnUiThread(() -> {
            JSObject o = new JSObject();
            String t = "";
            try {
                ClipboardManager cm = (ClipboardManager) getContext().getSystemService(Context.CLIPBOARD_SERVICE);
                ClipData d = cm != null ? cm.getPrimaryClip() : null;
                if (d != null && d.getItemCount() > 0) {
                    CharSequence s = d.getItemAt(0).coerceToText(getContext());
                    if (s != null) t = s.toString();
                }
            } catch (Exception e) { }
            o.put("value", t);
            call.resolve(o);
        });
    }
}
