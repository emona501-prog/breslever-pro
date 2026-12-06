  // 🔢 גימטריות וצירופים – מחשבון, צירופי אותיות (מסכת שבת קד ע"א), שווה בגימטריה, ראשי/סופי תיבות ודילוגי אותיות בספרים
  const GM = (() => {
    const AB = "אבגדהוזחטיכלמנסעפצקרשת",
      FIN = { ך: "כ", ם: "מ", ן: "נ", ף: "פ", ץ: "צ" },
      TOF = { כ: "ך", מ: "ם", נ: "ן", פ: "ף", צ: "ץ" },
      V = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400],
      BIG = { ך: 500, ם: 600, ן: 700, ף: 800, ץ: 900 },
      MIL = ["אלף", "בית", "גימל", "דלת", "הא", "וו", "זין", "חית", "טית", "יוד", "כף", "למד", "מם", "נון", "סמך", "עין", "פא", "צדי", "קוף", "ריש", "שין", "תו"],
      AB27 = "אבגדהוזחטיכלמנסעפצקרשתךםןףץ";
    const clean = (t) =>
        String(t || "")
          .replace(/<[^>]+>/g, " ")
          .replace(/&[a-z]+;/g, " ")
          .replace(/[֑-ׇ]/g, "")
          .replace(/[^א-ת\s]/g, " ")
          .replace(/\s+/g, " ")
          .trim(),
      base = (c) => FIN[c] || c,
      idx = (c) => AB.indexOf(base(c)),
      letters = (t) => [...clean(t)].filter((c) => idx(c) >= 0);
    const VC = {};
    function val(w, m) {
      m = m || "std";
      const k = m + "|" + w;
      if (k in VC) return VC[k];
      let s = 0;
      for (const c of w) {
        const i = idx(c);
        if (i < 0) continue;
        if ("big" === m) s += BIG[c] || V[i];
        else if ("small" === m) {
          let v = V[i];
          for (; v >= 10; ) v /= 10;
          s += v;
        } else if ("ord" === m) s += i + 1;
        else if ("mil" === m) s += val(MIL[i], "std");
        else s += V[i];
      }
      return (VC[k] = s);
    }
    const METH = [
      ["std", "מספר רגיל"],
      ["big", "מספר גדול (אותיות סופיות)"],
      ["small", "מספר קטן"],
      ["ord", "מספר סידורי"],
      ["mil", "מילוי האותיות"],
    ];
    // צירופי האותיות – מסכת שבת קד ע"א (א"ב, את"ב"ש, אח"ס בט"ע, א"ל ב"ם), ואיק בכ"ר
    const SUB = [
      ["atbash", 'אַ"תְּ בַּ"שׁ', "א↔ת, ב↔ש, ג↔ר… – האות הראשונה מתחלפת באחרונה", (i) => 21 - i],
      ["albam", 'אַ"ל בַּ"ם', "א↔ל, ב↔מ, ג↔ן… – חצי האל\"ף־בי\"ת הראשון מתחלף בשני", (i) => (i < 11 ? i + 11 : i - 11)],
      ["achas", 'אַ"חַס בְּטַ"ע', "א←ח←ס, ב←ט←ע, ג←י←פ… – כל אות לבאה אחריה בשלישייה", (i) => (21 === i ? 21 : i + 7 > 20 ? i % 7 : i + 7)],
      ["ab", 'אַ"ב', "כל אות מתחלפת באות שאחריה (א←ב, ב←ג…)", (i) => (i + 1) % 22],
      ["ayak", 'אַי"ק בְּכַ"ר', "א←י←ק, ב←כ←ר, ג←ל←ש… – אותיות של אותו מספר (אחדות, עשרות, מאות)", null],
    ];
    function sub(t, k) {
      const S = SUB.find((x) => x[0] === k);
      const out = [...clean(t)].map((c) => {
        if (" " === c) return c;
        if ("ayak" === k) {
          const j = AB27.indexOf(c);
          if (j < 0) return c;
          const g = j % 9,
            r = Math.floor(j / 9);
          return AB27[g + 9 * ((r + 1) % 3)];
        }
        const i = idx(c);
        return i < 0 ? c : AB[S[3](i)];
      });
      return out
        .join("")
        .split(" ")
        .map((w) => (w.length > 1 && TOF[w.slice(-1)] ? w.slice(0, -1) + TOF[w.slice(-1)] : w))
        .join(" ");
    }
    // 📚 טקסט הספרים לפי היקף
    const SCOPES = [
      ["tanach", 'תנ"ך', (b) => "tanach" === b.cat],
      ["rn", "ספרי רבנו", (b) => "rn" === b.cat || "rnt" === b.cat],
      ["zohar", "זוהר", (b) => "zohar" === b.cat],
      ["mishna", "משנה", (b) => "mishna" === b.cat],
      ["gemara", 'ש"ס בבלי', (b) => "gemara" === b.cat],
    ];
    const CORP = {};
    function corpus(keys, el, done) {
      const ck = keys.slice().sort().join(",");
      if (CORP[ck]) return void done(CORP[ck]);
      const fs = SCOPES.filter((x) => keys.includes(x[0])).map((x) => x[2]),
        vols = [];
      $t.forEach((b, v) => b && !b.hidden && fs.some((f) => f(b)) && vols.push(v));
      const build = () => {
        const R = [];
        n.forEach((sec) => {
          const v = sec && sec.g ? +String(sec.g).slice(1) : -1;
          if (!vols.includes(v) || !sec.c) return;
          sec.c.forEach((ch, ci) =>
            (ch.i || []).forEach((it, ii) => {
              const tx = (it.b || [])
                .filter((b) => "p" === b[0] && "string" == typeof b[1])
                .map((b) => b[1])
                .join(" ");
              if (!tx) return;
              const w = clean(tx).split(" ").filter(Boolean);
              w.length && R.push({ id: sec.id + "." + ci + "." + ii, w, src: m(g(sec.short || "")) + " · " + m(g(ch.t || "")) });
            }),
          );
        });
        done((CORP[ck] = R));
      };
      if (LZ.on && !LZ.readyAll(vols)) {
        if (lzGate(vols, el, build, "טוען את הספרים לחיפוש…")) return;
      }
      build();
    }
    return { AB, clean, base, idx, letters, val, METH, SUB, sub, SCOPES, corpus };
  })();
  function gimNum(n) {
    try {
      return n > 0 && n < 1e4 ? hb(n) : "";
    } catch (t) {
      return "";
    }
  }
  Ft.gim = function (p) {
    p = p || {};
    const V = l("#gimBody");
    const tab = s.get("gimTab", "calc"),
      sc = s.get("gimSc", ["tanach"]);
    V.innerHTML =
      '<div class="gm-in"><textarea id="gmIn" rows="2" placeholder="כתבו מילה, שם או משפט…">' +
      o(p.q || s.get("gimQ", "")) +
      '</textarea></div><div class="gm-tabs">' +
      [
        ["calc", "🔢 גימטריה"],
        ["sub", "🔁 צירופים"],
        ["eq", "⚖️ שווה בגימטריה"],
        ["rt", "🔠 ראשי/סופי תיבות"],
        ["els", "↔️ דילוגים"],
      ]
        .map((t) => '<button type="button" class="chip' + (t[0] === tab ? " on" : "") + '" data-gt="' + t[0] + '">' + t[1] + "</button>")
        .join("") +
      '</div><div class="gm-sc" id="gmSc"><span>חיפוש ב:</span>' +
      GM.SCOPES.map((t) => '<label><input type="checkbox" value="' + t[0] + '"' + (sc.includes(t[0]) ? " checked" : "") + "> " + t[1] + "</label>").join("") +
      '</div><div id="gmOpt"></div><div id="gmR"></div>';
    const IN = l("#gmIn", V),
      R = l("#gmR", V),
      OPT = l("#gmOpt", V),
      SC = l("#gmSc", V);
    let T = tab,
      tm = 0;
    const scopes = () => a("input", SC).filter((t) => t.checked).map((t) => t.value);
    a("input", SC).forEach(
      (t) =>
        (t.onchange = () => {
          const v = scopes();
          v.length || ((t.checked = !0), v.push(t.value));
          s.set("gimSc", v);
          ["eq", "rt", "els"].includes(T) && (R.innerHTML = "");
        }),
    );
    a("[data-gt]", V).forEach(
      (b) =>
        (b.onclick = () => {
          (a("[data-gt]", V).forEach((x) => x.classList.toggle("on", x === b)), (T = b.dataset.gt), s.set("gimTab", T), draw());
        }),
    );
    IN.oninput = () => {
      (s.set("gimQ", IN.value), clearTimeout(tm), ["calc", "sub"].includes(T) && (tm = setTimeout(draw, 150)));
    };
    const q = () => GM.clean(IN.value),
      hit = (r, from, len) =>
        r.w
          .map((w, i) => (i >= from && i < from + len ? "<mark>" + o(w) + "</mark>" : o(w)))
          .slice(Math.max(0, from - 6), from + len + 6)
          .join(" "),
      goBtn = (id, ph) => '<button type="button" class="btn sm" data-gid="' + o(id) + '" data-gph="' + o(ph || "") + '">📖 פתח</button>',
      bindGo = (el) =>
        a("[data-gid]", el).forEach(
          (b) =>
            (b.onclick = () => {
              const id = b.dataset.gid,
                ph = b.dataset.gph;
              try {
                ph ? tlmGo(id, ph) : Ye(id);
              } catch (t) {
                Ye(id);
              }
            }),
        );
    function draw() {
      const t = q();
      SC.style.display = ["eq", "rt", "els"].includes(T) ? "" : "none";
      OPT.innerHTML = "";
      if ("calc" === T) {
        if (!t) return void (R.innerHTML = '<div class="sh-sub">כתבו למעלה מילה או משפט, והגימטריה תחושב מיד.</div>');
        const ws = t.split(" ");
        R.innerHTML =
          '<div class="gm-card"><div class="gm-big">' + GM.val(t) + "</div><small>" + o(gimNum(GM.val(t))) + "</small>" +
          '<table class="gm-tb">' +
          GM.METH.map((x) => "<tr><td>" + x[1] + "</td><td><b>" + GM.val(t, x[0]) + "</b></td></tr>").join("") +
          "<tr><td>עם הכולל</td><td><b>" + (GM.val(t) + 1) + "</b></td></tr>" +
          (ws.length > 1 ? "<tr><td>עם הכולל (לפי מספר המילים)</td><td><b>" + (GM.val(t) + ws.length) + "</b></td></tr>" : "") +
          "<tr><td>מספר אותיות · מילים</td><td><b>" + GM.letters(t).length + " · " + ws.length + "</b></td></tr></table></div>" +
          (ws.length > 1
            ? '<div class="gm-card"><b>לפי מילים</b><div class="gm-ws">' + ws.map((w) => "<span><b>" + o(w) + "</b><i>" + GM.val(w) + "</i></span>").join("") + "</div></div>"
            : "") +
          '<div class="gm-card"><b>ראשי ותיבות וסופי תיבות</b><div>ראשי תיבות: <b>' + o(ws.map((w) => w[0]).join("")) + "</b> (" + GM.val(ws.map((w) => w[0]).join("")) + ")</div><div>סופי תיבות: <b>" + o(ws.map((w) => w.slice(-1)).join("")) + "</b> (" + GM.val(ws.map((w) => w.slice(-1)).join("")) + ")</div></div>" +
          '<button type="button" class="btn sm" id="gmToEq">⚖️ מה עוד עולה ' + GM.val(t) + " בספרים?</button>";
        l("#gmToEq", R).onclick = () => l('[data-gt="eq"]', V).click();
        return;
      }
      if ("sub" === T) {
        if (!t) return void (R.innerHTML = '<div class="sh-sub">כתבו מילה, ותראו אותה בכל צירופי האותיות.</div>');
        const sid = (() => {
          const v = $t.findIndex((b) => b && "Bavli Shabbat" === b.mkey);
          return v >= 0 ? "v" + v + "g0.204.4" : "";
        })();
        R.innerHTML =
          GM.SUB.map((x) => {
            const r = GM.sub(t, x[0]);
            return '<div class="gm-card"><div class="gm-sh"><b>' + x[1] + "</b><small>" + o(x[2]) + '</small></div><div class="gm-sw">' + o(r) + "</div><small>גימטריה: <b>" + GM.val(r) + "</b></small></div>";
          }).join("") +
          (sid ? '<div class="gm-src">📜 מקור הצירופים: מסכת שבת דף ק״ד ע״א – "אתו דרדקי לבי מדרשא…" ' + goBtn(sid, "א״ת ב״ש") + "</div>" : "");
        return bindGo(R);
      }
      if ("eq" === T) {
        OPT.innerHTML =
          '<div class="gm-row"><select id="gmM">' + GM.METH.map((x) => '<option value="' + x[0] + '">' + x[1] + "</option>").join("") + '</select><label><input type="checkbox" id="gmPh" checked> כולל צירופים של 2–3 מילים</label></div><div class="gm-row"><input id="gmNum" type="number" inputmode="numeric" placeholder="או מספר"><button type="button" class="btn pri" id="gmGo">🔍 חפש</button></div>';
        l("#gmGo", OPT).onclick = run;
        return void (R.innerHTML = '<div class="sh-sub">מחפש מילים וביטויים בספרים שערכם שווה לגימטריה של מה שכתבתם (או למספר).</div>');
      }
      if ("rt" === T) {
        OPT.innerHTML =
          '<div class="gm-row"><label><input type="radio" name="gmRt" value="r" checked> ראשי תיבות</label><label><input type="radio" name="gmRt" value="s"> סופי תיבות</label><label><input type="radio" name="gmRt" value="b"> שניהם</label></div><div class="gm-row"><button type="button" class="btn pri" id="gmGo">🔍 חפש</button></div>';
        l("#gmGo", OPT).onclick = run;
        return void (R.innerHTML = '<div class="sh-sub">כתבו מילה (למשל: ישראל), ונמצא בספרים רצפים של מילים שראשי התיבות או סופי התיבות שלהן יוצרים אותה.</div>');
      }
      if ("els" === T) {
        OPT.innerHTML =
          '<div class="gm-row"><label>דילוג מ־<input id="gmD1" type="number" value="2" min="2" style="width:70px"></label><label>עד <input id="gmD2" type="number" value="500" min="2" style="width:80px"></label><label><input type="checkbox" id="gmBk" checked> גם הפוך</label></div><div class="gm-row"><button type="button" class="btn pri" id="gmGo">🔍 חפש</button></div><small class="sh-sub">כל האותיות של הספרים ברצף אחד (בלי רווחים), ומחפשים את המילה באותיות בדילוג קבוע. בש"ס החיפוש איטי – עדיף תנ"ך או ספרי רבנו.</small>';
        l("#gmGo", OPT).onclick = run;
        return void (R.innerHTML = "");
      }
    }
    function run() {
      const t = q();
      if ("eq" === T) {
        const M = l("#gmM", OPT).value,
          num = +l("#gmNum", OPT).value || (t ? GM.val(t, M) : 0),
          PH = l("#gmPh", OPT).checked;
        if (!num) return st("כתבו מילה או מספר", 2e3);
        return corpus(() => {
          const F = new Map(),
            add = (k, r, i, len) => {
              let x = F.get(k);
              x || F.set(k, (x = { k, c: 0, at: [] }));
              (x.c++, x.at.length < 40 && x.at.push([r, i, len]));
            };
          C.forEach((r) => {
            const w = r.w;
            for (let i = 0; i < w.length; i++) {
              let s = 0;
              for (let j = 0; j < (PH ? 3 : 1) && i + j < w.length; j++) {
                s += GM.val(w[i + j], M);
                if (s === num) add(w.slice(i, i + j + 1).join(" "), r, i, j + 1);
                if (s > num) break;
              }
            }
          });
          const L = [...F.values()].sort((a, b) => a.k.split(" ").length - b.k.split(" ").length || b.c - a.c).slice(0, 300);
          R.innerHTML =
            '<div class="gm-card"><b>' + L.length + (L.length >= 300 ? "+" : "") + " מילים וביטויים בגימטריה " + num + "</b>" + (gimNum(num) ? " <small>(" + gimNum(num) + ")</small>" : "") + '</div><div class="gm-eq">' +
            L.map((x, j) => '<button type="button" class="gm-w" data-ge="' + j + '">' + o(x.k) + "<i>" + x.c + "</i></button>").join("") +
            '</div><div id="gmAt"></div>';
          a("[data-ge]", R).forEach(
            (b) =>
              (b.onclick = () => {
                const x = L[+b.dataset.ge],
                  A = l("#gmAt", R);
                ((A.innerHTML = '<div class="gm-card"><b>"' + o(x.k) + '" – ' + x.c + " מקומות" + (x.c > 40 ? " (מוצגים 40)" : "") + "</b></div>" + x.at.map(([r, i, n]) => '<div class="gm-hit"><small>' + o(r.src) + "</small><p>" + hit(r, i, n) + "</p>" + goBtn(r.id, x.k) + "</div>").join("")),
                  bindGo(A),
                  A.scrollIntoView({ behavior: "smooth", block: "start" }));
              }),
          );
        });
      }
      if ("rt" === T) {
        const W = GM.letters(t).map(GM.base);
        if (W.length < 2) return st("כתבו מילה של שתי אותיות לפחות", 2e3);
        const md = (a("input[name=gmRt]", OPT).find((x) => x.checked) || {}).value || "r";
        return corpus(() => {
          const out = [];
          let tot = 0;
          C.forEach((r) => {
            const w = r.w,
              N = W.length;
            for (let i = 0; i + N <= w.length; i++) {
              let okR = "s" !== md,
                okS = "r" !== md;
              for (let j = 0; j < N && (okR || okS); j++) {
                (okR && GM.base(w[i + j][0]) !== W[j] && (okR = !1), okS && GM.base(w[i + j].slice(-1)) !== W[j] && (okS = !1));
              }
              (okR || okS) && (tot++, out.length < 200 && out.push([r, i, N, okR ? "ראשי תיבות" : "סופי תיבות"]));
            }
          });
          ((R.innerHTML =
            '<div class="gm-card"><b>' + tot + ' מקומות שבהם "' + o(W.join("")) + '" יוצא ב' + ("r" === md ? "ראשי תיבות" : "s" === md ? "סופי תיבות" : "ראשי או סופי תיבות") + "</b>" + (tot > 200 ? " <small>(מוצגים 200)</small>" : "") + "</div>" +
            out.map(([r, i, n, k]) => '<div class="gm-hit"><small>' + o(r.src) + " · " + k + "</small><p>" + hit(r, i, n) + "</p>" + goBtn(r.id, r.w.slice(i, i + n).join(" ")) + "</div>").join("")),
            bindGo(R));
        });
      }
      if ("els" === T) {
        const W = GM.letters(t).map(GM.base).join("");
        if (W.length < 3) return st("כתבו מילה של 3 אותיות לפחות", 2e3);
        const d1 = Math.max(2, +l("#gmD1", OPT).value || 2),
          d2 = Math.min(5e3, Math.max(d1, +l("#gmD2", OPT).value || 500)),
          BK = l("#gmBk", OPT).checked;
        return corpus(() => {
          // רצף אותיות אחד + מיפוי לקטעים
          let S = "";
          const st0 = [];
          C.forEach((r) => (st0.push(S.length), (S += r.w.join("").replace(/[ךםןףץ]/g, (c) => GM.base(c)))));
          const at = (p) => {
            let lo = 0,
              hi = st0.length - 1;
            for (; lo < hi; ) {
              const m = (lo + hi + 1) >> 1;
              st0[m] <= p ? (lo = m) : (hi = m - 1);
            }
            return lo;
          };
          const N = S.length,
            K = W.length,
            out = [];
          let p = 0;
          R.innerHTML = '<div class="gm-card">🔎 מחפש בדילוגים… <b id="gmPr">0%</b> <button type="button" class="btn sm" id="gmStop">עצור</button></div>';
          let stop = !1;
          l("#gmStop", R).onclick = () => (stop = !0);
          const step = () => {
            const end = Math.min(N, p + 4e4);
            for (; p < end && out.length < 300; p++) {
              if (S[p] !== W[0]) continue;
              for (let d = d1; d <= d2; d++)
                for (const sg of BK ? [1, -1] : [1]) {
                  const D = d * sg,
                    last = p + D * (K - 1);
                  if (last < 0 || last >= N) continue;
                  let k = 1;
                  for (; k < K && S[p + D * k] === W[k]; k++);
                  k === K && out.push([p, D]);
                }
            }
            const pr = l("#gmPr", R);
            pr && (pr.textContent = Math.round((100 * p) / N) + "%");
            if (p < N && out.length < 300 && !stop && "els" === T) return void setTimeout(step, 0);
            out.sort((a, b) => Math.abs(a[1]) - Math.abs(b[1]));
            ((R.innerHTML =
              '<div class="gm-card"><b>' + out.length + (out.length >= 300 ? "+" : "") + ' פעמים "' + o(W) + '" בדילוגי אותיות</b> <small>(' + (stop ? "נעצר · " : "") + "מהדילוג הקטן לגדול)</small></div>" +
              out
                .slice(0, 150)
                .map(([p0, D]) => {
                  const r = C[at(p0)],
                    r2 = C[at(p0 + D * (K - 1))];
                  return '<div class="gm-hit"><small>' + o(r.src) + (r2 !== r ? " ← " + o(r2.src) : "") + "</small><p>דילוג של <b>" + Math.abs(D) + "</b> אותיות" + (D < 0 ? " (הפוך)" : "") + " · מתחיל באות " + (p0 - st0[at(p0)] + 1) + " בקטע</p>" + goBtn(r.id, "") + "</div>";
                })
                .join("")),
              bindGo(R));
          };
          setTimeout(step, 30);
        });
      }
    }
    let C = null;
    function corpus(fn) {
      const k = scopes();
      R.innerHTML = '<div class="sh-sub">טוען…</div>';
      GM.corpus(k, R, (c) => {
        C = c;
        setTimeout(() => {
          try {
            fn();
          } catch (e) {
            R.innerHTML = '<div class="sh-sub">😔 שגיאה בחיפוש</div>';
            console.warn(e);
          }
        }, 20);
      });
    }
    draw();
  };
