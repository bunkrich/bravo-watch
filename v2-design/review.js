/* REVIEW TOOL for the v2 design mockups only (PLAN R-15). It is not part of the design.
   The real site follows the device theme and has no switch (D-11). This file is deleted with /v2-design/.
   ?theme=light|dark forces a theme by rewriting the prefers-color-scheme media rules.
   ?w=430|1180|1920 shows the page at that width: on a phone by changing the viewport, on a desktop inside a scaled frame.
   ?look=neon|glass|marquee shows the same screen in another candidate look (a class on <html>; the rules are in looks.css).
   Notes: a Note button saves comments on this device only (localStorage); "Copy all notes" puts them on the clipboard.
   Two things only happen on a Netlify deploy preview, and both broke the switches until Dec 8:
   1. Netlify rewrites links between pages ("home.html" becomes "/v2-design/home"), so links() must read both forms.
   2. Netlify adds its own review toolbar across the bottom of the screen, so the bar has to sit above it. */
(function () {
  var PAGES = [{"file":"home.html","name":"Homepage · Tonight and the 7 nights"},{"file":"home-open.html","name":"Homepage · rows open"},{"file":"home-peacock.html","name":"Homepage · Peacock view"},{"file":"home-quiet.html","name":"Homepage · nothing new tonight"},{"file":"show.html","name":"Show page · RHOSLC"},{"file":"wwhl.html","name":"WWHL page"},{"file":"extras.html","name":"Extras hub"},{"file":"christmas.html","name":"Christmas guide"},{"file":"trips.html","name":"Trip Atlas"},{"file":"about.html","name":"About (editorial and utility template)"},{"file":"beta.html","name":"Beta page · The Receipts"},{"file":"widget.html","name":"Widget page"},{"file":"states.html","name":"States and parts"},{"file":"options.html","name":"Two things to pick"},{"file":"note.html","name":"Design note, contrast and weight"}];
  var doc = document, root = doc.documentElement, inj = window.__rv, q = new URLSearchParams(location.search);
  var theme = inj ? inj.theme : (q.get("theme") || ""), w = inj ? inj.w : (+q.get("w") || 0), staged = !!inj;
  var file = inj ? inj.file : (location.pathname.split("/").pop() || "index");
  file = file.replace(/\.html$/, "") + ".html";   // works whether the host serves /home.html or the pretty /home
  if (theme !== "light" && theme !== "dark") theme = "";
  if ([430, 1180, 1920].indexOf(w) < 0) w = 0;
  var LOOKS = [["", "Quiet", "Quiet"], ["neon", "Neon Night", "Neon"], ["glass", "Liquid Glass", "Glass"], ["marquee", "Marquee", "Marquee"]];   // id, name, short name
  var look = inj ? inj.look : (q.get("look") || "");
  if (!LOOKS.some(function (o) { return o[0] === look; })) look = "";
  var isIndex = file === "index.html";
  // The mockup folder and the site address. Inside the desktop frame (an about:srcdoc page) they come from the outer page.
  var DIR = inj ? inj.dir : location.pathname.replace(/[^\/]*$/, ""), ORIGIN = inj ? inj.origin : location.origin;
  if (look && !isIndex) root.classList.add("look-" + look);   // the index stays plain: it shows a sample of every look side by side
  function url(f, t, ww, lk) { if (lk === undefined) lk = look; var h = "", i = f.indexOf("#"); if (i >= 0) { h = f.slice(i); f = f.slice(0, i); } var p = []; if (lk) p.push("look=" + lk); if (t) p.push("theme=" + t); if (ww) p.push("w=" + ww); return f + (p.length ? "?" + p.join("&") : "") + h; }

  /* ---- theme ---- */
  function walk(rules) {
    for (var i = 0; i < rules.length; i++) {
      var r = rules[i];
      if (r.media && /prefers-color-scheme/.test(r.media.mediaText)) {
        r.media.mediaText = r.media.mediaText.replace(/\(\s*prefers-color-scheme\s*:\s*(dark|light)\s*\)/g, function (m, v) { return v === theme ? "(min-width:0px)" : "(min-width:99999px)"; });
      }
      if (r.cssRules) walk(r.cssRules);
    }
  }
  function force() {
    if (!theme) return;
    root.style.colorScheme = theme;
    for (var i = 0; i < doc.styleSheets.length; i++) { try { walk(doc.styleSheets[i].cssRules); } catch (e) { } }
  }
  force();

  /* ---- width ---- */
  var k = 1, mobile = false;   // k: how much the page is shrunk on a phone, so the review bar can stay readable
  if (w && !staged && !isIndex) {
    var vp = doc.querySelector("meta[name=viewport]"), dev = Math.min(screen.width, screen.height) || 390;
    if (vp) vp.setAttribute("content", "width=" + w + ",initial-scale=" + (dev / w).toFixed(4) + ",minimum-scale=0.1,viewport-fit=cover");
  }

  function local(h) {   // the mockup file a link points at ("home.html#x"), or null for a link to anywhere else
    var path;
    if (/^https?:/i.test(h)) { if (h.indexOf(ORIGIN + "/") !== 0) return null; path = h.slice(ORIGIN.length); }
    else if (h.charAt(0) === "/") path = h;
    else if (/^[a-z][a-z0-9+.-]*:/i.test(h)) return null;   // mailto:, webcal:, tel:
    else return h;                                           // already relative, as in the repo
    if (path.indexOf(DIR) !== 0) return null;
    var m = /^([^?#\/]*)(\?[^#]*)?(#.*)?$/.exec(path.slice(DIR.length));
    return m ? (m[1] || "index").replace(/\.html$/, "") + ".html" + (m[3] || "") : null;
  }
  function links() {   // carry the switches from screen to screen
    [].forEach.call(doc.querySelectorAll("a[href]"), function (a) {
      var h = a.getAttribute("href");
      if (h.charAt(0) === "#") { if (staged) a.addEventListener("click", function (e) { e.preventDefault(); var t = h.length > 1 && doc.getElementById(h.slice(1)); if (t) t.scrollIntoView(); }); return; }
      var f = local(h);
      if (f === null) { if (staged) a.target = "_blank"; return; }
      var lk = a.getAttribute("data-look");   // a link that opens a named look ("" = the first mockups)
      a.setAttribute("href", url(f, theme, w, lk === null ? undefined : lk));
    });
  }
  function seg(label, opts, cur, make, cls, short) {
    return '<span class="rv-g' + (cls ? " " + cls : "") + '" role="group" aria-label="' + label + '">' + opts.map(function (o) { return '<a href="' + make(o[0]) + '"' + (String(o[0]) === String(cur) ? ' aria-current="true"' : "") + (short ? ' aria-label="' + o[1] + '"' : "") + ">" + (short ? o[2] : o[1]) + "</a>"; }).join("") + "</span>";
  }
  var THEMES = [["", "Auto"], ["light", "Light"], ["dark", "Dark"]], WIDTHS = [[0, "Device"], [430, "430"], [1180, "1180"], [1920, "1920"]];
  var UI = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif";
  var CSS = "#rv{position:fixed;left:0;right:0;bottom:0;z-index:1000;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px 10px;padding:8px 10px calc(8px + env(safe-area-inset-bottom));background:rgba(22,22,26,.94);color:#fff;font:600 13px/1 " + UI + ";letter-spacing:0;border-top:1px solid rgba(255,255,255,.18)}" +
    "#rv a,#rv button{all:unset;box-sizing:border-box;cursor:pointer;min-height:44px;min-width:40px;padding:0 11px;border-radius:10px;display:inline-flex;align-items:center;justify-content:center;color:#fff;white-space:nowrap}" +
    "#rv a:focus-visible,#rv button:focus-visible,.rvn button:focus-visible,.rvn textarea:focus-visible{outline:2px solid #4aa8ff;outline-offset:1px}" +
    "#rv .rv-g{display:inline-flex;background:rgba(255,255,255,.12);border-radius:12px;padding:2px}#rv .rv-g a{min-height:40px}#rv .rv-g a[aria-current]{background:#fff;color:#111}" +
    "#rv .rv-lk a[aria-current]{background:linear-gradient(90deg,#ff4fae,#a67aff);color:#140b24;font-weight:700}" +
    "#rv .rv-n{background:rgba(255,255,255,.12)}#rv .rv-c b{margin-left:6px;min-width:18px;height:18px;border-radius:9px;background:#ff4fae;color:#140b24;font-size:11px;display:inline-grid;place-items:center}#rv .rv-c b:empty{display:none}" +
    "#rv .rv-t{flex:1 1 100%;text-align:center;font-weight:500;font-size:12px;color:#c9c9d1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}#rv .rv-br{display:none}" +
    "#rv.nar .rv-t,#rv.nar .rv-w{display:none}#rv.nar{gap:6px}#rv.nar .rv-br{display:block;flex:1 1 100%;height:0}" +
    "#rv.min{left:auto;right:8px;border-radius:12px;padding:2px;border:1px solid rgba(255,255,255,.18)}#rv.min>:not(.rv-x){display:none}" +
    "#rvp{position:fixed;left:0;right:0;top:0;z-index:1001;max-height:72vh;overflow:auto;padding:calc(12px + env(safe-area-inset-top)) 14px 14px;background:rgba(22,22,26,.98);color:#fff;border-bottom:1px solid rgba(255,255,255,.2);box-shadow:0 18px 40px rgba(0,0,0,.45)}#rvp[hidden]{display:none}" +
    ".rvn{font:500 15px/1.4 " + UI + ";letter-spacing:0;display:grid;gap:10px}.rvn-h{font-weight:700}.rvn-h small{display:block;font-weight:500;font-size:13px;opacity:.8}" +
    ".rvn textarea{box-sizing:border-box;width:100%;font:16px/1.4 " + UI + ";padding:10px 12px;border-radius:12px;border:1px solid currentColor;background:transparent;color:inherit;resize:vertical}" +
    ".rvn-r{display:flex;flex-wrap:wrap;gap:8px}.rvn button{all:unset;box-sizing:border-box;cursor:pointer;min-height:44px;padding:0 14px;border-radius:12px;border:1px solid currentColor;font:600 14px/1 " + UI + ";display:inline-flex;align-items:center}" +
    ".rvn button[disabled]{opacity:.45;cursor:default}.rvn .rvn-s{background:#ff4fae;border-color:transparent;color:#140b24}.rvn-m{margin:0;font-size:14px;min-height:1.4em}.rvn-m:empty{display:none}" +
    ".rvn-l{margin:0;padding:0;list-style:none;display:grid;gap:8px}.rvn-l li{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:start;padding-top:8px;border-top:1px solid rgba(128,128,128,.35)}" +
    ".rvn-w{font-size:12px;font-weight:600;opacity:.75;grid-column:1}.rvn-x{grid-column:1;white-space:pre-wrap;overflow-wrap:anywhere}.rvn-l button{grid-column:2;grid-row:1/3;min-height:44px;font-size:13px;padding:0 10px}" +
    "#rvstage{position:fixed;inset:0;background:#3a3a40;overflow:hidden}#rvstage iframe{border:0;background:#fff;transform-origin:0 0;display:block;box-shadow:0 10px 50px rgba(0,0,0,.5)}";

  /* ---- notes: comments kept on this device, copied out as text ---- */
  var NK = "ctv2notes", MEM = [], onNotes = [];
  function notes() { try { var a = JSON.parse(localStorage.getItem(NK) || "[]"); return Array.isArray(a) ? a : []; } catch (e) { return MEM; } }
  function keep(a) { MEM = a; var ok = true; try { localStorage.setItem(NK, JSON.stringify(a)); } catch (e) { ok = false; } onNotes.forEach(function (f) { f(); }); return ok; }
  function where(n) { return n.n + " · " + n.l + " · " + n.th + " · " + n.w; }
  function asText(a) { return "Clubhouse Tonight v2 mockups: my notes (" + a.length + ")\n\n" + a.map(function (n, i) { return (i + 1) + ". [" + where(n) + "]\n" + n.x; }).join("\n\n"); }
  function notesUI(host, here) {   // here: the screen a new note is filed under; null on the index (list only)
    var box = doc.createElement("div"); box.className = "rvn";
    box.innerHTML = (here ? '<label class="rvn-h" for="rvn-t">Your note on this screen<small></small></label><textarea id="rvn-t" rows="3" placeholder="For example: the yellow times feel too loud here"></textarea>' : "") +
      '<div class="rvn-r">' + (here ? '<button type="button" class="rvn-s">Save note</button>' : "") + '<button type="button" class="rvn-c"></button>' + (navigator.share ? '<button type="button" class="rvn-sh">Share</button>' : "") + (here ? '<button type="button" class="rvn-q">Close</button>' : "") + '</div>' +
      '<p class="rvn-m" role="status"></p><textarea class="rvn-o" readonly rows="5" hidden aria-label="All notes as text"></textarea><ol class="rvn-l"></ol>' + (here ? "" : '<div class="rvn-r"><button type="button" class="rvn-d">Delete all notes</button></div>');
    host.appendChild(box);
    var q = function (c) { return box.querySelector(c); }, ta = q("#rvn-t"), msg = q(".rvn-m"), list = q(".rvn-l"), cbtn = q(".rvn-c"), out = q(".rvn-o"), sh = q(".rvn-sh"), del = q(".rvn-d");
    if (here) q(".rvn-h small").textContent = where(here);
    function say(t) { msg.textContent = t; }
    function draw() {
      var a = notes();
      cbtn.textContent = "Copy all notes (" + a.length + ")"; cbtn.disabled = !a.length; if (sh) sh.disabled = !a.length; if (del) del.disabled = !a.length;
      list.innerHTML = "";
      if (!a.length && !here) { var e = doc.createElement("li"); e.style.border = "0"; e.textContent = "No notes yet. Open a screen and tap Note in the bar at the bottom."; list.appendChild(e); }
      a.forEach(function (n, i) {
        var li = doc.createElement("li"), s = doc.createElement("span"), x = doc.createElement("span"), d = doc.createElement("button");
        s.className = "rvn-w"; s.textContent = (i + 1) + ". " + where(n); x.className = "rvn-x"; x.textContent = n.x;
        d.type = "button"; d.textContent = "Delete"; d.setAttribute("aria-label", "Delete note " + (i + 1));
        d.onclick = function () { var b = notes(); b.splice(i, 1); keep(b); say("Deleted."); };
        li.appendChild(s); li.appendChild(x); li.appendChild(d); list.appendChild(li);
      });
    }
    onNotes.push(draw);
    if (here) q(".rvn-s").onclick = function () {
      var t = ta.value.replace(/^\s+|\s+$/g, ""); if (!t) { say("Type a note first."); ta.focus(); return; }
      var a = notes(); a.push({ t: Date.now(), f: here.f, n: here.n, l: here.l, th: here.th, w: here.w, x: t });
      var ok = keep(a); ta.value = "";
      say(ok ? "Saved on this phone. When you're done, tap Copy all notes and paste them into the chat with Claude." : "Saved for now, but this browser won't keep it after you leave the page. Copy your notes before you go.");
    };
    cbtn.onclick = function () {
      var text = asText(notes());
      function fallback() { out.hidden = false; out.value = text; out.focus(); out.select(); say("Couldn't copy by itself. The text is selected below: copy it, then paste it into the chat with Claude."); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { say("Copied. Paste it into the chat with Claude."); }, fallback); else fallback();
    };
    if (sh) sh.onclick = function () { navigator.share({ text: asText(notes()) }).catch(function () { }); };
    if (del) del.onclick = function () { if (confirm("Delete all " + notes().length + " notes on this device?")) { keep([]); say("All notes deleted."); } };
    draw();
    return { box: box, focus: function () { if (ta) ta.focus(); }, close: q(".rvn-q") };
  }

  function bar(host) {
    var i = Math.max(0, PAGES.map(function (p) { return p.file; }).indexOf(file)), n = PAGES.length, prev = PAGES[(i - 1 + n) % n], next = PAGES[(i + 1) % n];
    var nar = innerWidth / k < 600, tight = innerWidth / k < 420, cur = LOOKS.filter(function (o) { return o[0] === look; })[0] || LOOKS[0];
    var el = doc.createElement("div"); el.id = "rv"; el.setAttribute("role", "region"); el.setAttribute("aria-label", "Review tools, not part of the design");
    el.innerHTML = '<span class="rv-t">Review tool · ' + (i + 1) + " of " + n + " · " + (PAGES[i] ? PAGES[i].name : file) + "</span>" +
      seg("Look", LOOKS, look, function (l) { return url(file, theme, w, l); }, "rv-lk", nar) +
      '<button class="rv-n rv-c" type="button" aria-expanded="false">💬 Note<b></b></button><span class="rv-br"></span>' +
      '<a class="rv-n" href="' + url(prev.file, theme, w) + '" aria-label="Previous screen">‹</a><a class="rv-n" href="' + url("index.html", theme, w) + '"' + (tight ? ' aria-label="All screens">All' : ">All screens") + "</a>" +
      seg("Theme", THEMES, theme, function (t) { return url(file, t, w); }) + '<a class="rv-n" href="' + url(next.file, theme, w) + '" aria-label="Next screen">›</a>' +
      seg("Width", WIDTHS, w, function (ww) { return url(file, theme, ww); }, "rv-w") +
      '<button class="rv-x" type="button" aria-label="Hide or show the review tool">⌄</button>';
    if (nar) el.className = "nar";
    var z = k > 1 ? k : 1; if (z > 1) el.style.zoom = z;
    host.appendChild(el);

    // the note sheet opens at the top of the screen, so the phone keyboard never covers it
    var sheet = doc.createElement("div"); sheet.id = "rvp"; sheet.hidden = true; sheet.setAttribute("role", "dialog"); sheet.setAttribute("aria-label", "Notes for Claude");
    if (z > 1) sheet.style.zoom = z;
    host.appendChild(sheet);
    var here = { f: file, n: PAGES[i] ? PAGES[i].name : file, l: cur[1], th: theme || "auto theme", w: w ? w + " px" : "device width" };
    var ui = notesUI(sheet, here), nb = el.querySelector(".rv-c"), badge = nb.querySelector("b");
    function count() { var c = notes().length; badge.textContent = c ? c : ""; }
    function show(on) { sheet.hidden = !on; nb.setAttribute("aria-expanded", on ? "true" : "false"); if (on) ui.focus(); }
    nb.onclick = function () { show(sheet.hidden); };
    ui.close.onclick = function () { show(false); nb.focus(); };
    onNotes.push(count); count();

    // Netlify's deploy-preview toolbar is a fixed strip across the bottom of the screen. Sit above it.
    var nd = doc.querySelector("[data-netlify-deploy-id]"), up = 0, x = el.querySelector(".rv-x"), key = "rvmin";
    function place() {
      var min = el.classList.contains("min");
      el.style.bottom = ((up + (min ? 8 : 0)) / z) + "px";
      if (host === doc.body) doc.body.style.paddingBottom = (up + (min ? 0 : el.offsetHeight * z)) + "px"; else if (window.__fit) window.__fit();
    }
    function lift() {
      var h = 0;
      if (nd) { var r = (nd.querySelector("iframe") || nd).getBoundingClientRect(); if (r.height > 0 && r.height < innerHeight * .5 && r.bottom > innerHeight - 4) h = Math.ceil(r.height); }
      if (h !== up) { up = h; el.setAttribute("data-up", up); place(); }
    }
    function set(min) { el.classList.toggle("min", min); x.textContent = min ? "Review ⌃" : "⌄"; if (min) show(false); place(); }
    x.onclick = function () { var m = !el.classList.contains("min"); try { sessionStorage.setItem(key, m ? "1" : ""); } catch (e) { } set(m); };
    var m = false; try { m = sessionStorage.getItem(key) === "1"; } catch (e) { }
    el.lift = function () { return up; };
    set(m); lift();
    if (nd) { [300, 800, 1500, 3000, 6000, 12000].forEach(function (t) { setTimeout(lift, t); }); addEventListener("resize", lift); if (window.ResizeObserver) new ResizeObserver(lift).observe(nd); if (window.MutationObserver) new MutationObserver(lift).observe(nd, { childList: true, subtree: true, attributes: true }); }
    return el;
  }
  function stage() {   // desktop: the browser ignores the viewport tag, so show the page in a frame of the chosen width, scaled to fit
    fetch(location.pathname).then(function (r) { return r.text(); }).then(function (html) {
      html = html.replace(/<div data-netlify-deploy-id[\s\S]*?<\/div>/i, "")   // Netlify's toolbar belongs to the outer page, not the frame
        .replace(/<head>/i, '<head><base target="_top"><script>window.__rv=' + JSON.stringify({ theme: theme, w: w, file: file, look: look, dir: DIR, origin: ORIGIN }) + "<\/script>");
      var nd = doc.querySelector("[data-netlify-deploy-id]");
      doc.body.className = ""; doc.body.innerHTML = ""; doc.body.style.paddingBottom = "";
      if (nd) doc.body.appendChild(nd);
      var box = doc.createElement("div"); box.id = "rvstage";
      var fr = doc.createElement("iframe"); fr.title = "Mockup at " + w + " pixels wide"; fr.srcdoc = html;
      box.appendChild(fr); doc.body.appendChild(box);
      var b = bar(box);
      window.__fit = function () {
        var bh = (b.classList.contains("min") ? 0 : b.offsetHeight) + b.lift(), s = Math.min(1, innerWidth / w), h = (innerHeight - bh) / s;
        fr.style.width = w + "px"; fr.style.height = h + "px"; fr.style.transform = "scale(" + s + ")"; fr.style.marginLeft = Math.max(0, (innerWidth - w * s) / 2) + "px";
      };
      window.__fit(); addEventListener("resize", window.__fit);
    });
  }
  function ready() {
    force();
    var st = doc.createElement("style"); st.textContent = CSS; doc.head.appendChild(st);
    if (staged) { links(); return; }
    if (w && !isIndex) {
      if (Math.abs(innerWidth - w) > 4) { stage(); return; }   // the viewport tag had no effect: this is a desktop browser
      mobile = true; k = w / (Math.min(screen.width, screen.height) || w); if (k < 1.05) k = 1;
    }
    links();
    if (isIndex) {   // the index page draws its own switches from the same options
      [].forEach.call(doc.querySelectorAll("[data-rv]"), function (el) {
        var t = el.getAttribute("data-rv");
        if (t === "notes") { notesUI(el, null); return; }
        el.innerHTML = t === "look" ? LOOKS.map(function (o) { return '<a href="' + url("index.html", theme, w, o[0]) + '"' + (o[0] === look ? ' aria-current="true"' : "") + ">" + o[1] + "</a>"; }).join("")
          : t === "theme" ? THEMES.map(function (o) { return '<a href="' + url("index.html", o[0], w) + '"' + (o[0] === theme ? ' aria-current="true"' : "") + ">" + o[1] + "</a>"; }).join("")
          : WIDTHS.map(function (o) { return '<a href="' + url("index.html", theme, o[0]) + '"' + (o[0] === w ? ' aria-current="true"' : "") + ">" + (o[0] ? o[1] + " px" : o[1]) + "</a>"; }).join("");
      });
      [].forEach.call(doc.querySelectorAll(".lkprev"), function (s) { var a = s.querySelector("a[data-look]"); if (a && a.getAttribute("data-look") === look) s.classList.add("sel"); });
      return;
    }
    bar(doc.body);
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", ready); else ready();
})();
