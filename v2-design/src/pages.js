// The editorial / utility template (About), the beta page (The Receipts) and the widget page.
const L = require("./lib");
const { D, esc, add, dow, md, dmd, t12, st, PLUS } = L;

function about() {
  const sec = (h, inner, id) => `<section class="pad card prose"${id ? ` id="${id}"` : ""} style="padding-bottom:20px"><h2>${h}</h2>${inner}</section>`;
  const body = `<div class="wrap read top"><p class="eyebrow"><a class="txt" href="home.html">← Tonight's schedule</a></p><h1 class="title">About Clubhouse <span class="g">Tonight</span></h1><p class="lede">A free, fan-made guide to what's new on Bravo each night.</p></div>
<div class="wrap read stack">
${sec("What it is", `<p>Every new Bravo episode for the next 7 nights, with air times, WWHL guests, After Shows, premieres and reunions, plus exactly when each episode drops on Peacock. One page, no clutter, built to check in a few seconds.</p><p class="soft">Only new episodes that premiere on Bravo are listed. Shows that stream on Peacock first and get a later Bravo run (like Married at First Sight), reruns and NBC News specials aren't included.</p>`)}
${sec("How it stays accurate", `<p>The schedule is checked every morning. Bravo's own schedule and announcements come first, then Peacock and TV listings. Anything Bravo hasn't confirmed is tagged, and every date on the radar links to its source.</p><p style="display:flex;flex-wrap:wrap;gap:6px">${st("ok")}${st("li")}${st("rep")}${st("chk")}</p><p class="soft">Clubhouse Tonight launched in November 2026. Episodes of the current seasons that aired before then were added from Peacock's episode pages and checked against TV listings. An air time is only shown when it was confirmed for that episode.</p><p>Spot something wrong? Send a fix below and it'll get corrected.</p>`)}
${sec("Who made it", `<p>Made by Brent Unkrich in New York City, for anyone who'd rather not dig through five sites to find out what's on tonight. Designed and built by Brent, vibe coded with Claude.</p><div class="acts"><a class="btn" href="https://www.tiktok.com/@bunkrich">Follow @bunkrich on TikTok</a><a class="txt" href="https://github.com/bunkrich/bravo-watch">See how it's made</a></div>`)}
${sec("Contact", `<p>Schedule fix, show request, idea or just a hello. Leave your email only if you'd like a reply.</p>
<form onsubmit="return false" aria-label="Contact (mockup, does not send)">
<label class="field"><span class="lab">Name (optional)</span><input class="inp" type="text" autocomplete="name"></label>
<label class="field"><span class="lab">Email (optional, for a reply)</span><input class="inp" type="email" autocomplete="email"></label>
<label class="field"><span class="lab">What's it about?</span><select class="inp"><option>Schedule fix</option><option>Show or feature request</option><option>Idea or feedback</option><option>Something else</option></select></label>
<label class="field"><span class="lab">Message</span><textarea class="inp" rows="5"></textarea></label>
<p style="margin-top:16px"><button class="btn p" type="submit">Send</button></p></form>`, "contact")}
${sec("Privacy", `<p>No cookies, and no cookie banner, because there's nothing to consent to.</p><p>Visits and taps are counted anonymously with Cloudflare Web Analytics and Umami, just to see which parts of the site people use. Neither one uses cookies or identifies you, and the data is never sold.</p><p>Messages sent through the form go only to Brent and are used only to reply or fix the site.</p><p class="soft">Listings are cross-checked with data from <a href="https://www.tvmaze.com">TVmaze</a>, licensed <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.</p>`, "privacy")}
</div>`;
  L.page({ file: "about.html", name: "About (editorial and utility template)", group: "Utility pages", title: "About", area: "tonight", body, note: "One reading column. The same template serves Privacy, For developers and the guides." });
}

function beta() {
  const s = L.read("beta/slc-receipts/index.html"), js = s.slice(s.indexOf("const bravo="), s.indexOf("const cut="));
  const { receipts, stages } = new Function(js + ";return {receipts,stages};")();
  const opts = [...s.matchAll(/<option value="(\w+)">(.*?)<\/option>/g)].map(m => [m[1], m[2]]);
  const fmt = d => { const x = new Date(d + "T12:00:00Z"); return L.MON[x.getUTCMonth()] + " " + x.getUTCDate() + ", " + x.getUTCFullYear(); };
  const body = `<div class="wrap read top"><p class="eyebrow">${L.dot("RHOSLC")}<span>Salt Lake City · Season 4</span><span class="st">Unlisted beta</span></p><h1 class="title">The <span class="g">Receipts</span></h1><p class="lede">A fan’s history of the Bermuda trip, one reveal at a time.</p></div>
<div class="wrap read">
<div class="filters card" style="padding:16px 18px"><label class="field" style="margin:0"><span class="lab" style="font-size:15px;color:var(--ink)">How far have you watched?</span><select class="inp" id="cut">${opts.map(o => `<option value="${o[0]}" data-end="${stages[o[0]][0]}" data-sum="${esc(stages[o[0]][1])}"${o[0] === "all" ? " selected" : ""}>${o[1]}</option>`).join("")}</select></label><p class="note" style="margin-top:8px">The timeline stops at the end of your selected broadcast. Source sites may contain later spoilers.</p></div>
<section class="band" aria-labelledby="story"><p class="eyebrow">Storyline</p><h2 class="sec" id="story" style="margin-top:4px">The Bermuda phone call</h2><p class="sub" id="cutsum" style="margin-top:6px">${esc(stages.all[1])}</p>
<div class="tl" aria-live="polite">${receipts.map(r => `<article class="card" data-date="${r.date}"><p class="rowk"><time datetime="${r.date}">${fmt(r.date)}</time><span class="st">${esc(r.kind)}</span></p><h3>${esc(r.title)}</h3><p>${esc(r.body)}</p><details><summary>${PLUS}Check the receipt</summary><p>${esc(r.detail)}</p><a href="${esc(r.link)}">${esc(r.source)}</a></details></article>`).join("")}</div>
<p style="margin-top:16px;display:flex;flex-wrap:wrap;gap:10px;align-items:center"><button class="btn" type="button">Copy this timeline</button><a class="txt" href="show.html">RHOSLC show guide</a></p></section>
</div>`;
  L.page({ file: "beta.html", name: "Beta page · The Receipts", group: "Utility pages", title: "The Receipts", area: "extras", body, bodyStyle: `--mesh1:${L.sh("RHOSLC")[1]};--mesh2:${L.sh("RHOSLC")[2]};--mesh3:${L.sh("RHOSLC")[1]};--mesh4:#00a7a0`,
    credits: "<p>Independent fan archive. Unlisted beta: not in the site menus or the sitemap.</p>", note: "The one-off icy dark look is gone: the beta now uses the shared system, lit in the show's blue. Shown with the full archive selected; the live page still opens at the premiere." });
}

function widgetRows(view) {   // what the iPhone widget shows, from the same frozen data
  const out = [];
  for (let i = 0; i < 4; i++) {
    const d = add(L.TODAY, i), it = view === "peacock" ? L.peacockDay(d, L.TODAY) : L.bravoNight(d, { today: L.TODAY });
    if (!it.length) continue;
    out.push(`<p class="dl${i === 0 ? " t" : ""}">${i === 0 ? (view === "peacock" ? "TODAY" : "TONIGHT") : dow(d).toUpperCase() + " · " + md(d).toUpperCase()}</p>` + it.map(x => `<div class="wr"><span class="cd" style="--c:${L.sh(x.k)[1]}">${L.sh(x.k)[0]}</span><span class="wt">${view === "peacock" ? "6:00 AM" : x.tm}</span><span class="wn">${x.k === "WWHL" ? "WWHL: " + x.sub : x.title + " · " + x.sub.replace(/^S\d+ /, "")}</span></div>`).join(""));
  }
  return out;
}
function widget() {
  const rows = widgetRows("bravo"), code = L.read("widget.js").split("\n").slice(0, 9).join("\n");
  const wd = (cls, r, tag) => `<div class="wdg${cls}" role="img" aria-label="Preview of the iPhone widget with the next new episodes"><div class="hd"><i></i>Clubhouse <em>Tonight</em><span>${tag}</span></div>${r.join("")}<p class="ft">Updated ${md(L.TODAY)} · times ET</p></div>`;
  const step = (h, inner) => `<section class="pad card prose" style="padding-bottom:20px"><h2>${h}</h2>${inner}</section>`;
  const body = `<div class="wrap top"><p class="eyebrow"><a class="txt" href="home.html">← Tonight's schedule</a></p><h1 class="title">Bravo on your <span class="g">home screen</span></h1><p class="lede">A free iPhone widget that shows the next new episodes (or Peacock drops) at a glance. Tap it to open the full schedule. It updates itself.</p></div>
<div class="wrap cols">
<div class="stack" style="justify-items:center">${wd("", rows.slice(0, 3), "Bravo")}${wd(" md", rows.slice(0, 1), "Bravo")}<p class="note" style="text-align:center;margin:0">Large and Medium sizes, drawn with tonight's real schedule. The widget is always dark, like a night on the couch.</p></div>
<div class="stack">
${step("1. Get the free Scriptable app", `<p>Scriptable is a free, well-known iPhone app that runs small widgets like this one.</p><div class="acts"><a class="btn" href="https://apps.apple.com/us/app/scriptable/id1405459188">Open in the App Store</a></div>`)}
${step("2. Copy the widget", `<p><button class="btn p" type="button">Copy widget code</button></p><ol class="steps"><li>Open Scriptable and tap <b>+</b> (top right).</li><li>Paste the code, then tap the title at the top and name it <b>Clubhouse Tonight</b>.</li><li>Tap ▶ to preview it, then <b>Done</b>.</li></ol><pre class="code" tabindex="0" aria-label="The first lines of the widget code">${esc(code)}</pre>`)}
${step("3. Add it to your home screen", `<ol class="steps"><li>Long-press an empty spot on your home screen, tap <b>Edit → Add Widget</b>.</li><li>Search <b>Scriptable</b>, pick the <b>Large</b> (most nights) or <b>Medium</b> size, and tap <b>Add Widget</b>.</li><li>Long-press the new widget → <b>Edit Widget</b> → set <b>Script</b> to Clubhouse Tonight.</li><li>Set <b>When Interacting</b> to Open URL and <b>URL</b> to <code>https://clubhousetonight.com</code> so a tap opens the schedule.</li></ol>`)}
${step("Peacock person?", `<p>In Edit Widget, type <code>peacock</code> in <b>Parameter</b>. The widget switches to Peacock drop times (6:00 AM the morning after). You can add one of each.</p>`)}
</div></div>`;
  L.page({ file: "widget.html", name: "Widget page", group: "Utility pages", title: "iPhone widget", area: "tonight", body, credits: "<p>Times are Eastern. Not affiliated with Scriptable.</p>", note: "The widget itself is not redesigned in Phase D. The page around it moves to the shared system." });
}
module.exports = function () { about(); beta(); widget(); };
