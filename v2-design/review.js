/* REVIEW TOOL for the v2 design mockups only (PLAN R-15). It is not part of the design.
   The real site follows the device theme and has no switch (D-11). This file is deleted with /v2-design/.
   ?theme=light|dark forces a theme by rewriting the prefers-color-scheme media rules.
   ?w=430|1180|1920 shows the page at that width: on a phone by changing the viewport, on a desktop inside a scaled frame.
   ?look=neon|glass|marquee shows the same screen in another candidate look (a class on <html>; the rules are in looks.css). */
(function () {
  var PAGES = [{"file":"home.html","name":"Homepage · Tonight and the 7 nights"},{"file":"home-open.html","name":"Homepage · rows open"},{"file":"home-peacock.html","name":"Homepage · Peacock view"},{"file":"home-quiet.html","name":"Homepage · nothing new tonight"},{"file":"show.html","name":"Show page · RHOSLC"},{"file":"wwhl.html","name":"WWHL page"},{"file":"extras.html","name":"Extras hub"},{"file":"christmas.html","name":"Christmas guide"},{"file":"trips.html","name":"Trip Atlas"},{"file":"about.html","name":"About (editorial and utility template)"},{"file":"beta.html","name":"Beta page · The Receipts"},{"file":"widget.html","name":"Widget page"},{"file":"states.html","name":"States and parts"},{"file":"options.html","name":"Two things to pick"},{"file":"note.html","name":"Design note, contrast and weight"}];
  var doc = document, root = doc.documentElement, inj = window.__rv, q = new URLSearchParams(location.search);
  var theme = inj ? inj.theme : (q.get("theme") || ""), w = inj ? inj.w : (+q.get("w") || 0), staged = !!inj;
  var file = inj ? inj.file : (location.pathname.split("/").pop() || "index");
  file = file.replace(/\.html$/, "") + ".html";   // works whether the host serves /home.html or the pretty /home
  if (theme !== "light" && theme !== "dark") theme = "";
  if ([430, 1180, 1920].indexOf(w) < 0) w = 0;
  var LOOKS = [["", "Quiet"], ["neon", "Neon Night"], ["glass", "Liquid Glass"], ["marquee", "Marquee"]];
  var look = inj ? inj.look : (q.get("look") || "");
  if (!LOOKS.some(function (o) { return o[0] === look; })) look = "";
  var isIndex = file === "index.html";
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

  function links() {   // carry the switches from screen to screen
    [].forEach.call(doc.querySelectorAll("a[href]"), function (a) {
      var h = a.getAttribute("href");
      if (/^(https?:|mailto:|webcal:|\/)/.test(h)) { if (staged) a.target = "_blank"; return; }
      if (h.charAt(0) === "#") { if (staged) a.addEventListener("click", function (e) { e.preventDefault(); var t = h.length > 1 && doc.getElementById(h.slice(1)); if (t) t.scrollIntoView(); }); return; }
      var lk = a.getAttribute("data-look");   // a link that opens a named look ("" = the first mockups)
      a.setAttribute("href", url(h, theme, w, lk === null ? undefined : lk));
    });
  }
  function seg(label, opts, cur, make) {
    return '<span class="rv-g" role="group" aria-label="' + label + '">' + opts.map(function (o) { return '<a href="' + make(o[0]) + '"' + (String(o[0]) === String(cur) ? ' aria-current="true"' : "") + ">" + o[1] + "</a>"; }).join("") + "</span>";
  }
  var THEMES = [["", "Auto"], ["light", "Light"], ["dark", "Dark"]], WIDTHS = [[0, "Device"], [430, "430"], [1180, "1180"], [1920, "1920"]];
  var CSS = "#rv{position:fixed;left:0;right:0;bottom:0;z-index:1000;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px 10px;padding:8px 10px calc(8px + env(safe-area-inset-bottom));background:rgba(22,22,26,.94);color:#fff;font:600 13px/1 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;letter-spacing:0;border-top:1px solid rgba(255,255,255,.18)}" +
    "#rv a,#rv button{all:unset;box-sizing:border-box;cursor:pointer;min-height:38px;padding:0 11px;border-radius:10px;display:inline-flex;align-items:center;color:#fff;white-space:nowrap}" +
    "#rv a:focus-visible,#rv button:focus-visible{outline:2px solid #4aa8ff;outline-offset:1px}" +
    "#rv .rv-g{display:inline-flex;background:rgba(255,255,255,.12);border-radius:12px;padding:2px}#rv .rv-g a[aria-current]{background:#fff;color:#111}" +
    "#rv .rv-n{background:rgba(255,255,255,.12)}#rv .rv-l{background:linear-gradient(90deg,#ff4fae,#a67aff);color:#140b24;font-weight:700}#rv .rv-t{flex:1 1 100%;text-align:center;font-weight:500;font-size:12px;color:#c9c9d1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}" +
    "#rv.nar .rv-t{display:none}#rv.nar{gap:6px 8px}" +
    "#rv.min{left:auto;right:8px;bottom:8px;border-radius:12px;padding:2px;border:1px solid rgba(255,255,255,.18)}#rv.min>:not(.rv-x){display:none}" +
    "#rvstage{position:fixed;inset:0;background:#3a3a40;overflow:hidden}#rvstage iframe{border:0;background:#fff;transform-origin:0 0;display:block;box-shadow:0 10px 50px rgba(0,0,0,.5)}";
  function bar(host) {
    var i = Math.max(0, PAGES.map(function (p) { return p.file; }).indexOf(file)), n = PAGES.length, prev = PAGES[(i - 1 + n) % n], next = PAGES[(i + 1) % n];
    var li = LOOKS.map(function (o) { return o[0]; }).indexOf(look), curLook = LOOKS[li], nextLook = LOOKS[(li + 1) % LOOKS.length];
    var el = doc.createElement("div"); el.id = "rv"; el.setAttribute("role", "region"); el.setAttribute("aria-label", "Review tools, not part of the design");
    el.innerHTML = '<span class="rv-t">Review tool · ' + (i + 1) + " of " + n + " · " + (PAGES[i] ? PAGES[i].name : file) + "</span>" +
      '<a class="rv-n" href="' + url(prev.file, theme, w) + '" aria-label="Previous screen">‹</a><a class="rv-n" href="' + url("index.html", theme, w) + '">All screens</a>' +
      seg("Theme", THEMES, theme, function (t) { return url(file, t, w); }) + '<a class="rv-n" href="' + url(next.file, theme, w) + '" aria-label="Next screen">›</a>' +
      seg("Width", WIDTHS, w, function (ww) { return url(file, theme, ww); }) +
      '<a class="rv-n rv-l" href="' + url(file, theme, w, nextLook[0]) + '" aria-label="Look: ' + curLook[1] + '. Tap for the next look, ' + nextLook[1] + '">Look: ' + curLook[1] + ' ›</a>' +
      '<button class="rv-x" type="button" aria-label="Hide or show the review tool">⌄</button>';
    if (innerWidth / k < 600) el.className = "nar";
    var x = el.querySelector(".rv-x"), key = "rvmin";
    function set(min) { el.classList.toggle("min", min); x.textContent = min ? "Review ⌃" : "⌄"; pad(); }
    function pad() { if (host === doc.body) doc.body.style.paddingBottom = el.classList.contains("min") ? "" : (el.offsetHeight * (parseFloat(el.style.zoom) || 1)) + "px"; else if (window.__fit) window.__fit(); }
    x.onclick = function () { var m = !el.classList.contains("min"); try { sessionStorage.setItem(key, m ? "1" : ""); } catch (e) { } set(m); };
    if (k > 1) el.style.zoom = k;
    host.appendChild(el);
    var m = false; try { m = sessionStorage.getItem(key) === "1"; } catch (e) { }
    set(m);
    return el;
  }
  function stage() {   // desktop: the browser ignores the viewport tag, so show the page in a frame of the chosen width, scaled to fit
    fetch(location.pathname).then(function (r) { return r.text(); }).then(function (html) {
      html = html.replace(/<head>/i, '<head><base target="_top"><script>window.__rv=' + JSON.stringify({ theme: theme, w: w, file: file, look: look }) + "<\/script>");
      doc.body.className = ""; doc.body.innerHTML = ""; doc.body.style.paddingBottom = "";
      var box = doc.createElement("div"); box.id = "rvstage";
      var fr = doc.createElement("iframe"); fr.title = "Mockup at " + w + " pixels wide"; fr.srcdoc = html;
      box.appendChild(fr); doc.body.appendChild(box);
      var b = bar(box);
      window.__fit = function () {
        var bh = b.classList.contains("min") ? 0 : b.offsetHeight, s = Math.min(1, innerWidth / w), h = (innerHeight - bh) / s;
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
        el.innerHTML = t === "look" ? LOOKS.map(function (o) { return '<a href="' + url("index.html", theme, w, o[0]) + '"' + (o[0] === look ? ' aria-current="true"' : "") + ">" + o[1] + "</a>"; }).join("")
          : t === "theme" ? THEMES.map(function (o) { return '<a href="' + url("index.html", o[0], w) + '"' + (o[0] === theme ? ' aria-current="true"' : "") + ">" + o[1] + "</a>"; }).join("")
          : WIDTHS.map(function (o) { return '<a href="' + url("index.html", theme, o[0]) + '"' + (o[0] === w ? ' aria-current="true"' : "") + ">" + (o[0] ? o[1] + " px" : o[1]) + "</a>"; }).join("");
      });
      return;
    }
    bar(doc.body);
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", ready); else ready();
})();
