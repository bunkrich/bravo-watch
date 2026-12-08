// Review pages: states and parts, the two side-by-side options, the design note (with the contrast table and
// the weight estimate) and the index. Also writes review.css (forced light / dark sample boxes).
const zlib = require("zlib");
const L = require("./lib");
const K = require("./looks");
const QLOOK = { name: "Quiet", pitch: "The first mockups, kept here to compare. Calm frosted cards, one typeface, grey switches, plain times, no icons. It is the Extras look the plan asked for." };
const { fs, path, OUT, ROOT, D, esc, add, dow, md, dmd, t12, st, badge } = L;

// ---- tokens straight from ui.css, so the samples and the contrast table can't drift from the stylesheet ----
const css = fs.readFileSync(path.join(OUT, "ui.css"), "utf8").replace(/\/\*[\s\S]*?\*\//g, "");
const vars = b => Object.fromEntries(b.split(";").map(x => x.trim()).filter(x => x.startsWith("--")).map(x => [x.slice(2, x.indexOf(":")), x.slice(x.indexOf(":") + 1).trim()]));
const roots = [...css.matchAll(/:root\{([^}]*)\}/g)].map(m => vars(m[1]));   // light, dark, map light, map dark
const LT = { ...roots[0], ...roots[2] }, DK = { ...LT, ...roots[1], ...roots[3] };
const decl = o => Object.entries(o).map(([k, v]) => `--${k}:${v}`).join(";");
fs.writeFileSync(path.join(OUT, "review.css"), `/* REVIEW ONLY: sample boxes that hold one theme whatever the device says. Generated from ui.css. Not part of the design. */
.lt{${decl(LT)};color-scheme:light}
.dk{${decl(DK)};color-scheme:dark}
.lt,.dk{color:var(--ink);background:var(--bg)}
.sw{border-radius:22px;padding:16px;border:1px solid var(--line2);overflow:hidden;position:relative}
.sw>.tag{display:block;font-size:12px;font-weight:700;color:var(--mute);margin-bottom:10px}
.pair{display:grid;gap:12px}
@media (min-width:760px){.pair{grid-template-columns:1fr 1fr}}
.parts{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.dk .optB .tm,.dk.optB .tm{color:#ffd25a}
.hdframe{border:1px solid var(--line2);border-radius:18px;overflow:hidden;background:var(--bg)}
.hdframe.ph{max-width:430px}
.hdframe .bar{position:static}
.hdframe .wrap{padding:0 16px}
.tw{overflow-x:auto;-webkit-overflow-scrolling:touch}
table.ct{width:100%;border-collapse:collapse;font-size:14px;min-width:520px}table.ct.fit{min-width:0}.ct.fit .n{white-space:normal;min-width:76px}@media (max-width:599.98px){table.ct{min-width:0;font-size:13px}.ct th,.ct td{padding:8px 6px}.ct th:first-child,.ct td:first-child{padding-left:2px}}
.ct th,.ct td{padding:9px 10px;border-top:1px solid var(--line);text-align:left;vertical-align:top}
.ct th{font-size:12px;color:var(--mute);border-top:0}
.ct .n{font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.pass{color:var(--ok);font-weight:700}.fail{color:var(--bad);font-weight:700}
.idx{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr))}
.idx .tool{padding:16px 18px}.idx .tool h3{font-size:19px}
.seg.fit{display:flex}.seg.fit a{flex:1;justify-content:center;padding:0 6px;font-size:14px;min-height:44px}
.prose h3{font-size:18px;font-weight:700;letter-spacing:-.02em;margin-top:18px}
.prose li{font-size:16px}
.lkgrid{display:grid;gap:14px;margin-top:16px}
@media (min-width:900px){.lkgrid{grid-template-columns:1fr 1fr}}
.lkprev{position:relative;isolation:isolate;overflow:hidden;border-radius:26px;padding:18px 16px 16px;background:var(--bg);color:var(--ink);border:1px solid var(--line2);display:grid;gap:12px;align-content:start;justify-items:start}
.lkprev>.mesh{position:absolute!important;inset:0!important;height:auto!important}
.lkprev>.day{width:100%;justify-self:stretch;margin:0}
.lkname{font-size:27px;font-weight:800;letter-spacing:-.035em;line-height:1.1}
.lkpitch{font-size:15px;line-height:1.4;color:var(--mute);margin:0;max-width:52ch}
.seg.fit[data-rv=look]{display:grid;grid-template-columns:1fr 1fr;border-radius:20px}
.seg.fit[data-rv=look] a{border-radius:16px}
.lkprev.sel{outline:3px solid var(--accent);outline-offset:2px}
`);

// ---- colour maths (WCAG 2.x contrast) ----
const rgb = v => { v = v.trim(); if (v[0] === "#") { let h = v.slice(1); if (h.length === 3) h = h.split("").map(c => c + c).join(""); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)).concat(1); } const m = v.match(/rgba?\(([^)]+)\)/)[1].split(",").map(Number); return [m[0], m[1], m[2], m[3] == null ? 1 : m[3]]; };
const over = (f, b) => [0, 1, 2].map(i => f[i] * f[3] + b[i] * (1 - f[3])).concat(1);
const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
const cr = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
function contrast() {
  const rows = [], T = t => { const bg = rgb(t.bg), card = over(rgb(t.card), bg), solid = rgb(t.solid); return { t, bg, card, solid, card2: over(rgb(t.card2), card), track: over(rgb(t.track), card), c: k => rgb(t[k]) }; };
  const A = T(LT), B = T(DK), HL = { accent: "#b3122b", accent2: "#0b6e4f" }, HD = { accent: "#ff6a7c", accent2: "#3fd39a" };
  const add = (what, f, b, need) => rows.push({ what, need, l: cr(f(A), b(A)), d: cr(f(B), b(B)) });
  add("Air time, on a day card", x => x.c("ink"), x => x.card, 4.5);
  add("Air time, on the Tonight card", x => x.c("ink"), x => x.solid, 4.5);
  add("Main text on the page", x => x.c("ink"), x => x.bg, 4.5);
  add("Second-line text on a card (episode, guests)", x => x.c("mute"), x => x.card, 4.5);
  add("Second-line text on the page", x => x.c("mute"), x => x.bg, 4.5);
  add("Fine print on the page (footer, notes)", x => x.c("faint"), x => x.bg, 4.5);
  add("Fine print on a card", x => x.c("faint"), x => x.card, 4.5);
  add("Status: ✓ Confirmed", x => x.c("ok"), x => x.c("ok-bg"), 4.5);
  add("Status: Listing, Reported, Guests: Listing", x => x.c("mute"), x => x.track, 4.5);
  add("Status: Unconfirmed", x => x.c("bad"), x => x.c("bad-bg"), 4.5);
  add("Peacock: ▶ Watch on Peacock (main, solid gold)", x => x.c("on-gold"), x => x.c("gold"), 4.5);
  add("Peacock: Watch in a list and ▶ Peacock (tinted gold)", x => x.c("gold-text"), x => x.c("gold-tint"), 4.5);
  add("Peacock: coming pill (Peacock · Tue 6 AM)", x => x.c("ink"), x => x.card2, 4.5);
  add("Peacock: “On Peacock now” tag", x => x.c("gold-text"), x => x.solid, 4.5);
  add("Peacock: the view switch when Peacock is picked", x => x.c("on-gold"), x => x.c("gold"), 4.5);
  add("Primary button, pink end", x => x.c("on-fill"), x => x.c("fill1"), 4.5);
  add("Primary button, violet end", x => x.c("on-fill"), x => x.c("fill2"), 4.5);
  add("Links and “All episodes” on a card", x => x.c("accent"), x => x.card, 4.5);
  add("Links on the page", x => x.c("accent"), x => x.bg, 4.5);
  add("Selected chip", x => x.bg, x => x.c("ink"), 4.5);
  add("★ Iconic chip", x => x.c("accent"), x => over(rgb(x.t.accent).slice(0, 3).concat(.12), x.card), 4.5);
  add("Gradient headline word, pink end (large text)", x => x.c("accent"), x => x.bg, 3);
  add("Gradient headline word, violet end (large text)", x => x.c("accent2"), x => x.bg, 3);
  rows.push({ what: "Christmas page: red link and headline end", need: 4.5, l: cr(rgb(HL.accent), A.bg), d: cr(rgb(HD.accent), B.bg) });
  rows.push({ what: "Christmas page: green headline end (large text)", need: 3, l: cr(rgb(HL.accent2), A.bg), d: cr(rgb(HD.accent2), B.bg) });
  add("Keyboard focus ring against the page", x => x.c("focus"), x => x.bg, 3);
  const ink = rgb(LT["badge-ink"]), shows = [...Object.keys(D.SHOWS), ...Object.keys(L.EXTRA).filter(k => k !== "RHUGT")].map(k => ({ k, code: L.sh(k)[0], c1: L.sh(k)[1], r: cr(ink, rgb(L.sh(k)[1])) })).sort((a, b) => a.r - b.r);
  return { rows, shows };
}
const C = contrast();
const fx = n => n.toFixed(2), mark = (n, need) => `<span class="${n >= need ? "pass" : "fail"}">${fx(n)}</span>`;

// ---- weight estimate ----
const gz = b => zlib.gzipSync(Buffer.from(b), { level: 9 }).length;
function weight(homeHtml) {
  const v1 = fs.readFileSync(path.join(ROOT, "index.html"), "utf8"), head = v1.slice(0, v1.indexOf("</head>"));
  const meta = head.replace(/<style[\s\S]*?<\/style>/g, "").replace(/<script(?![^>]*ld\+json)[\s\S]*?<\/script>/g, "");
  const v1js = [...v1.matchAll(/<script(?![^>]*(?:ld\+json|src=))[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]).join("\n");
  const dataJs = fs.readFileSync(path.join(__dirname, "frozen/data.js"), "utf8");
  const w = { html: gz(homeHtml), css: gz(fs.readFileSync(path.join(OUT, "ui.css"))), js: gz(fs.readFileSync(path.join(OUT, "ui.js"))), v1: gz(v1), v1meta: gz(meta), v1js: gz(v1js), data: gz(dataJs) };
  w.mock = w.html + w.css + w.js;
  const raw = fs.readFileSync(path.join(OUT, "ui.css"), "utf8"), i = raw.indexOf("/* ---------- Extras:"), j = raw.indexOf("/* ---------- states:");
  w.cssCore = gz(raw.slice(0, i) + raw.slice(j)); w.budget = 42000; w.old = 36000; w.left = w.budget - w.mock; w.est = Math.round((w.mock + 1000 + w.v1js) / 100) * 100; w.v1head = gz(meta);
  return w;
}

module.exports = function (made) {
  const today = L.TODAY, tonight = L.bravoNight(today, { today });
  const sw = (cls, tag, inner) => `<div class="sw ${cls}"><span class="tag">${tag}</span>${inner}</div>`;
  const both = inner => `<div class="pair">${sw("lt", "Light", inner)}${sw("dk", "Dark", inner)}</div>`;
  const sec = (h, sub, inner) => `<section class="band"><div class="wrap"><h2 class="sec">${h}</h2>${sub ? `<p class="sub">${sub}</p>` : ""}${inner}</div></section>`;
  const tonightCard = (o = {}) => L.dayCard({ title: "Tonight", date: `${dmd(today)} · times ET`, items: tonight, now: true, ...o });

  // ---------- states and parts ----------
  const onNow = tonight.map((i, n) => n ? i : { ...i, small: `<span class="on" style="${L.cvars(i.k)}">On now</span>` });
  const quiet = add(today, 4), prem = D.PREMIERES[1], sun = add(today, 6);
  const skRow = `<div class="row"><div style="display:grid;grid-template-columns:70px 40px minmax(0,1fr);gap:12px;padding:12px 0;align-items:center"><span class="sk" style="height:16px"></span><span class="sk" style="height:40px;border-radius:12px"></span><span><span class="sk" style="height:16px;width:55%"></span><span class="sk" style="height:12px;width:85%;margin-top:8px"></span></span></div></div>`;
  const pk = [L.pkComing(L.seasonUrl("Below Deck", "S13"), today), L.pkWatch("#", "live"), L.pkWatch("#", "pko"), L.pkWatch("#", "pko lpk")];
  const pkLab = ["Coming", "Watch, main action", "Watch, in a list", "Compact (lineup only)"];
  const allShows = [...Object.keys(D.SHOWS), ...Object.keys(L.EXTRA).filter(k => k !== "RHUGT")];
  const states = `<div class="wrap top"><p class="eyebrow">Review page</p><h1 class="title">States and parts</h1><p class="lede">Every state the plan asks for, and each part of the kit in both themes side by side. Real data, frozen at ${L.CLOCK}.</p></div>
${sec("Day cards", "A day card is the same part everywhere. Only its state changes.", `<div class="grid2 grid3">
<div><p class="note" style="margin:0 0 8px">Tonight, rows closed</p>${tonightCard()}</div>
<div><p class="note" style="margin:0 0 8px">Tonight, first row open</p>${tonightCard({ open: [0] })}</div>
<div><p class="note" style="margin:0 0 8px">On now (simulated 8:20 PM)</p>${tonightCard({ items: onNow })}</div>
<div><p class="note" style="margin:0 0 8px">Nothing new tonight (simulated ${dmd(quiet)}). Full screen: <a href="home-quiet.html">home-quiet</a></p>${L.dayCard({ title: "Tonight", date: `${dmd(quiet)} · times ET`, items: [], now: true, quietWord: "Nothing new tonight" })}</div>
<div><p class="note" style="margin:0 0 8px">A quiet day later in the week</p>${L.dayCard({ title: dowl(quiet), date: md(quiet), items: [] })}</div>
<div><p class="note" style="margin:0 0 8px">Empty: guests not announced yet (${dmd(sun)})</p>${L.dayCard({ title: L.dowl(sun), date: md(sun), items: L.bravoNight(sun, { today }) })}</div>
<div><p class="note" style="margin:0 0 8px">Empty: time not announced yet (${dmd(prem.date)})</p>${L.dayCard({ title: L.dowl(prem.date), date: md(prem.date), items: L.bravoNight(prem.date, { today }) })}</div>
<div><p class="note" style="margin:0 0 8px">Loading. The schedule is pre-built, so this only shows where data arrives late: Past 7 days and Trip Atlas.</p><article class="day card" aria-busy="true"><header><h3><span class="sk" style="width:120px;height:22px"></span></h3><span class="sk" style="width:60px;height:12px"></span></header>${skRow}${skRow}</article></div>
<div><p class="note" style="margin:0 0 8px">Loading: Trip Atlas map</p><div class="card" aria-busy="true" style="padding:14px"><span class="sk" style="height:180px;border-radius:14px"></span><span class="sk" style="height:14px;width:50%;margin-top:12px"></span></div></div>
</div>`)}
${sec("Messages and empty results", "", `<div class="grid2 grid3">
<div class="empty card"><p class="note" style="margin:0 0 10px">Trip Atlas search with no results (example search)</p><h3>No trips match “Aspenn”</h3><p>Check the spelling, or clear the filters to see all 143 trips.</p><button class="btn" type="button">Clear filters</button></div>
<div class="card" style="padding:18px"><p class="toast" role="status">Thanks, your message was sent! 💌</p><p class="note">After the contact form sends.</p></div>
<div class="card" style="padding:18px"><p class="toast" role="status">Couldn't copy. Select the link and copy it:</p><input class="inp" style="margin-top:10px" readonly value="webcal://clubhousetonight.com/calendar.ics" aria-label="Calendar link"><p class="note">When the Copy link button can't reach the clipboard.</p></div>
</div>`)}
${sec("Peacock buttons", "Gold means Peacock and nothing else. Four states, one look each.", both(`<div class="parts">${pk.map((b, i) => `<span style="display:grid;gap:6px;justify-items:start"><span class="note" style="margin:0">${pkLab[i]}</span>${b}</span>`).join("")}</div><div class="parts" style="margin-top:14px"><div class="seg"><a href="#">Bravo</a><a class="pkopt" href="#" aria-current="true">Peacock</a></div><span class="live-tag" style="margin:0">On Peacock now</span></div>`))}
${sec("Status pills", "How sure we are. Never gold.", both(`<div class="parts">${st("ok")}${st("li")}${st("rep")}${st("chk")}<span class="st">Guests: Listing</span></div>`))}
${sec("Show badges", "A show's colour is its name tag: bright fill, dark letters, a base stripe in the show's deep colour. The same in both themes.", both(`<div class="parts">${allShows.map(k => badge(k)).join("")}</div><div class="parts" style="margin-top:12px">${allShows.slice(9, 15).map(k => `<span class="chip">${L.dot(k)}${esc(k)}</span>`).join("")}</div>`))}
${sec("Buttons and controls", "Every control is at least 44 px tall to tap. Tab to one to see the focus ring.", both(`<div class="parts"><a class="btn p" href="#">Apple Calendar</a><a class="btn" href="#">Google Calendar</a><a class="btn sm" href="#">Past 7 days</a><a class="txt" href="#">All episodes</a></div><div class="parts" style="margin-top:12px"><div class="seg"><a href="#" aria-current="true">Bravo</a><a class="pkopt" href="#">Peacock</a></div><span class="chip" aria-pressed="true">All shows</span><span class="chip">${L.dot("RHOSLC")}Salt Lake City</span><span class="star">Iconic</span></div><label class="field"><span class="lab">Email (optional, for a reply)</span><input class="inp" type="email"></label>`))}`;
  L.page({ file: "states.html", name: "States and parts", group: "Review pages", title: "States and parts", area: "tonight", review: true, body: states, note: "Day-card states, loading, empty, messages, and every part in light and dark side by side." });

  // ---------- options: the two real choices ----------
  const optCard = cls => `<div class="${cls}">${tonightCard()}</div>`;
  const hd = (h, area) => L.header({ header: h, area, jumps: area === "extras" ? [["All Extras", "#", 1], ["Watch guide", "#"], ["Christmas", "#"], ["Trips", "#"], ["Episodes", "#"]] : [["This week", "#"], ["Lineup", "#"], ["Coming up", "#"], ["More", "#"]] });
  const hdSet = h => `<div class="pair"><div class="hdframe ph">${hd(h, "tonight")}</div><div class="hdframe ph">${hd(h, "extras")}</div></div><div class="hdframe" style="margin-top:12px">${hd(h, "tonight")}</div>`;
  const options = `<div class="wrap top"><p class="eyebrow">Review page</p><h1 class="title">Two things to pick</h1><p class="lede">The plan asks for side-by-side options only where there is a real choice. There are two.</p></div>
${sec("1. Air times (D-12)", "You already chose A on Dec 7. B is here so you can see what was turned down.", `<h3 class="sec" style="font-size:19px;margin:6px 0 10px">A · Plain bold in the main text colour, in both themes (used on every screen)</h3><div class="pair">${sw("lt", "Light", optCard("optA"))}${sw("dk", "Dark", optCard("optA"))}</div>
<h3 class="sec" style="font-size:19px;margin:22px 0 10px">B · Yellow in dark only</h3><div class="pair">${sw("lt", "Light (same as A)", optCard("optB"))}${sw("dk", "Dark", optCard("optB"))}</div>
<p class="note">Why A: gold already means Peacock. In B the 8:00 PM and the Peacock button share a colour, and the two themes read differently.</p>
<p class="note" data-only="neon"><b>In the Neon Night look</b> every screen uses B: yellow times in dark, plain in light, as the live site does in dark. Picking Neon Night means changing the D-12 choice to B.</p>
<p class="note" data-only="glass marquee"><b>In this look</b> every screen uses A, as D-12 says.</p>`)}
${sec("2. The shared header (D-06)", "Both put “Tonight” and “Extras” one tap apart on every page. Each is shown on the schedule, on Extras, and wide.", `<h3 class="sec" style="font-size:19px;margin:6px 0 10px">A · “Clubhouse” plus a Tonight / Extras switch (used on every screen)</h3>${hdSet("A")}
<p class="note">The name and the switch read together as “Clubhouse Tonight” or “Clubhouse Extras”. One bar, and it always shows where you are.</p>
<h3 class="sec" style="font-size:19px;margin:22px 0 10px">B · The full name plus two plain links</h3>${hdSet("B")}
<p class="note">Closer to v1. The name changes with the section and the links sit at the far right.</p>`)}`;
  L.page({ file: "options.html", name: "Two things to pick", group: "Review pages", title: "Options", area: "tonight", review: true, body: options, note: "Air times (D-12) and the shared header (D-06), side by side." });

  // ---------- design note ----------
  const w = weight(made.home), worst = C.shows[0], fails = C.rows.filter(r => r.l < r.need || r.d < r.need).length + C.shows.filter(s => s.r < 4.5).length;
  const table = `<div class="tw"><table class="ct"><thead><tr><th>Pair</th><th class="n">Needs</th><th class="n">Light</th><th class="n">Dark</th></tr></thead><tbody>${C.rows.map(r => `<tr><td>${r.what}</td><td class="n">${r.need}:1</td><td class="n">${mark(r.l, r.need)}</td><td class="n">${mark(r.d, r.need)}</td></tr>`).join("")}</tbody></table></div>`;
  const btable = `<div class="tw"><table class="ct"><thead><tr><th>Show badge (dark letters on the show's colour)</th><th>Colour</th><th class="n">Needs</th><th class="n">Both themes</th></tr></thead><tbody>${C.shows.map(s => `<tr><td>${badge(s.k, "sm")} <span style="vertical-align:8px;margin-left:6px">${esc(s.k)}</span></td><td><code>${s.c1}</code></td><td class="n">4.5:1</td><td class="n">${mark(s.r, 4.5)}</td></tr>`).join("")}</tbody></table></div>`;
  const shows3 = Object.values({ ...L.D.SHOWS, ...L.EXTRA }).map(x => [x[0], x[1], x[2]]);
  const LC = K.check(shows3), LT3 = K.tiles(shows3), lookFails = LC.reduce((a, r) => a + r.fails.length, 0);
  const lcss = K.css(), lookGz = {};
  K.ORDER.forEach((id, i) => { const a = lcss.indexOf(`/* ===== ${K.LOOKS[id].name} =====`), nx = K.ORDER[i + 1], b = nx ? lcss.indexOf(`/* ===== ${K.LOOKS[nx].name} =====`) : lcss.length; lookGz[id] = Math.round(gz(lcss.slice(a, b)) / 10) * 10; });
  const ltable = `<div class="tw"><table class="ct fit"><thead><tr><th>Look</th><th>Theme</th><th>Closest pair</th><th class="n">Ratio</th></tr></thead><tbody>${LC.map(r => `<tr><td>${r.name}</td><td>${r.theme === "light" ? "Light" : "Dark"}</td><td>${r.low.name} (needs ${r.low.need}:1)</td><td class="n">${mark(r.low.r, r.low.need)}</td></tr>`).join("")}${K.ORDER.map(id => { const lo = LT3.reduce((a, b) => (b[id] < a[id] ? b : a)); return `<tr><td>${K.LOOKS[id].name}</td><td>Both</td><td>Show badge letters, lowest of ${LT3.length} shows (${esc(lo.code)})</td><td class="n">${mark(lo[id], 4.5)}</td></tr>`; }).join("")}</tbody></table></div>`;
  const looksNote = `<section class="pad card prose" style="padding-bottom:20px"><h2>Four looks to choose from (added Dec 8)</h2>
<p>Brent's first reaction to the mockups, on Dec 7: he liked the live site's colours, gradients, glow and icons better, and expected the rebuild to look better, not flatter. Fair. The first mockups followed the plan's wording (B-02, “the Extras look”) and some cautious calls of mine: grey switches, one typeface, flat badges, no icons. So there are now three more looks next to that one. Layout, words and data are identical in all four. Flip between them with the look switch in the bar at the bottom of any screen, or from the samples on the <a href="index.html">index page</a>.</p>
<h3>1. Neon Night</h3><p>${esc(K.LOOKS.neon.pitch)}</p><ul>
<li><b>Back from the live site:</b> the navy sky with pink, cyan and violet light, the cyan-to-violet switch with its glow, the pink-to-amber logo mark, the slow ring on tonight's card, glossy show tiles, the rounded number face, yellow air times in dark, cyan links, and small line icons on buttons.</li>
<li><b>New:</b> the v2 layout (time first), and a light theme. The live site has never had one, so Neon Night in light is a first draft worth a hard look.</li>
<li><b>Know before picking:</b> yellow times in dark are option B of D-12, where the choice so far is A (plain). The pink-to-amber logo mark sits close to Peacock gold. Both are small; both would be recorded as changes.</li></ul>
<h3>2. Liquid Glass</h3><p>${esc(K.LOOKS.glass.pitch)}</p><ul>
<li><b>From the live site:</b> glass, gradients, glow and icons, pushed further. The switch is a three-colour gradient; the top bar floats as its own pane.</li>
<li><b>Know before picking:</b> this is the heaviest look to draw. Every card blurs what is behind it, as the live site's cards do, but over a much bigger colour field. It was not timed on a phone here. Air times stay plain (D-12 as is).</li></ul>
<h3>3. Marquee</h3><p>${esc(K.LOOKS.marquee.pitch)}</p><ul>
<li><b>From the live site:</b> the show colours and the icons. The pink-to-violet brand colour stays on the Tonight heading and ring only.</li>
<li><b>Know before picking:</b> the furthest from the live site. Switches are plain black or white, not gradient. A show's colour now tints its whole row; it still never carries meaning. Cards are solid, so it is the cheapest look to draw.</li></ul>
<h3>4. Quiet</h3><p>${esc(QLOOK.pitch)} The rest of this note, from “Colour” down, describes Quiet.</p>
<h3>The same in every look</h3><ul>
<li>Gold is Peacock and nothing else. Status pills keep green, grey and red. No Bravo or Peacock logos, key art or cast photos. No downloaded fonts.</li>
<li>Every control is at least 44 px to tap. The theme follows the device, with no switch. Day cards are one column or the 7-day strip.</li></ul>
<h3>Contrast, per look</h3><p>Same test as the table further down, but harder: cards are see-through, so every pair is measured over the plain page and again over each colour of the look's glow at full strength (the default glow, the Peacock view, the Christmas page, and every show's colours on its own page). The table shows each look's closest call. ${lookFails ? `<b class="fail">${lookFails} pair(s) fail.</b>` : `<b class="pass">Every pair passes in all three new looks, light and dark.</b>`}</p>${ltable}
<h3>Weight, per look</h3><p>Only the look you pick ships. Its rules alone compress to about <b>${lookGz.neon.toLocaleString()}</b> bytes (Neon Night), <b>${lookGz.glass.toLocaleString()}</b> (Liquid Glass) or <b>${lookGz.marquee.toLocaleString()}</b> (Marquee). Some of that replaces Quiet's rules instead of adding to them, so the real cost is lower, but not known until the look is folded into the stylesheet. The homepage estimate below is about ${(w.budget - w.est).toLocaleString()} bytes under the 42,000 limit before any of this, so even the heaviest look fits on paper, with roughly ${(Math.floor((w.budget - w.est - Math.max(lookGz.neon, lookGz.glass, lookGz.marquee)) / 100) * 100).toLocaleString()} to spare. That is tight, and it is an estimate. Phase 1 measures it. (The mockup homepage itself grew by about 200 bytes for the icons and the split AM/PM.)</p>
<p class="soft">Picking a look changes two written decisions: B-02 (“the Extras look”) and D-13 item 9 (one design direction). Neither is changed until Brent picks.</p></section>`;
  const note = `<div class="wrap read top"><p class="eyebrow">Phase D · design note · updated Dec 8</p><h1 class="title">The look, and why</h1><p class="lede">There are four looks to choose from now. The first one, Quiet, is a calm glass timetable: time first, one typeface, soft colour behind frosted cards.</p></div>
<div class="wrap read stack">
${looksNote}
<section class="pad card prose" style="padding-bottom:20px"><h2>Colour</h2><ul>
<li><b>Quiet neutrals.</b> Light is Apple grey (<code>${LT.bg}</code>) with near-black text; dark is true black with off-white text. The theme follows the device, no switch.</li>
<li><b>One brand gradient: pink to violet.</b> It is on the logo mark, the Tonight card's ring, the one primary button and a headline word. Nothing else.</li>
<li><b>Gold is Peacock, only.</b> Solid gold for the main Watch button, a soft gold tint in lists, gold on the Peacock view switch. No amber anywhere else on the site.</li>
<li><b>A show's colour is its name tag.</b> The badge, the dot, and the glow on that show's own page. It never carries meaning.</li>
<li><b>Status is green, grey or red.</b> Confirmed is green, Listing and Reported are grey, Unconfirmed is red.</li>
</ul></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>Type</h2><ul>
<li><b>One family:</b> the system font (San Francisco on Apple devices, Segoe or Roboto elsewhere). No web font to download.</li>
<li><b>Air times</b> are bold, in the main text colour, with tabular numerals so a column of times lines up (D-12).</li>
<li><b>Headings</b> are heavy and tight; body is 17 px on a phone. Small labels never go under 11 px.</li>
<li>Times always read like <code>9:00 PM ET</code>.</li>
</ul></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>What changed from v1, and why</h2><ul>
<li><b>Time moves to the front of each row.</b> A schedule is a timetable; the eye runs down the times first. v1 put the time in the middle of the row.</li>
<li><b>Air times lose the yellow.</b> Yellow now only ever means Peacock (D-12).</li>
<li><b>Amber and the pink-to-amber gradient are gone.</b> Listing and Reported pills were amber in v1; next to a gold Peacock button they looked related. They are grey now.</li>
<li><b>Lighter glass.</b> Cards are translucent with no blur; only the top bar blurs, because only it has things scrolling under it. Cheaper to draw, same look.</li>
<li><b>One typeface instead of two</b> (v1 mixed in a rounded display face).</li>
<li><b>A real light theme.</b> Both themes are designed together and proven for contrast, instead of dark first.</li>
<li><b>Between a phone and a wide screen</b> (900 to 1439 px) the day cards stay one column and the calendar and premieres sit beside them. From 1440 px you get the 7-day strip. Never anything in between.</li>
</ul></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>What changed from the Extras prototype, and why</h2><ul>
<li><b>Extras shares the bar, the cards, the buttons and the footer</b> with the schedule, so it feels like one site (D-06).</li>
<li><b>The gold “★ Iconic” star becomes brand pink</b>, and the hub copy changes from “Gold star” to “A star”. Gold is Peacock's.</li>
<li><b>Headings drop the trailing full stop</b> (“The tools.” becomes “The tools”).</li>
<li><b>A show keeps one colour everywhere.</b> Trip Atlas pins now use the schedule's show colours instead of a second palette. Five shows that only exist in Extras needed a colour; those five are proposals.</li>
<li><b>Doubtful pins are hidden</b> in the default view, with the count shown (R-12).</li>
<li><b>The Receipts beta</b> drops its one-off icy dark look and uses the shared kit, lit in Salt Lake City blue.</li>
</ul></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>Contrast (WCAG AA)</h2><p>Worked out from the colours in <code>ui.css</code> when these pages are built. Normal text needs 4.5:1; large text and focus rings need 3:1. ${fails ? `<b class="fail">${fails} pair(s) fail.</b>` : `<b class="pass">Every pair passes in both themes.</b>`} Cards are see-through, so each pair is measured on the card laid over the page colour; the soft colour field behind shifts that by under 3%.</p>${table}<p style="margin-top:18px">Badges look the same in both themes. Lowest: <b>${esc(worst.k)}</b> at ${fx(worst.r)}:1.</p>${btable}</section>
<section class="pad card prose" style="padding-bottom:20px"><h2>Homepage weight (rough)</h2><p>Budget: <b>${w.budget.toLocaleString()}</b> bytes compressed for the homepage HTML plus the shared CSS and JS (D-13). It was ${w.old.toLocaleString()} when these mockups were made; Brent raised it on Dec 7 after reading this estimate (D-16). v1 today: <b>${w.v1.toLocaleString()}</b>.</p>
<div class="tw"><table class="ct fit"><tbody>
<tr><td>Mockup homepage HTML (all 7 nights, every “More” section)</td><td class="n">${w.html.toLocaleString()}</td></tr>
<tr><td>Shared stylesheet <code>ui.css</code> (the whole site, Extras included)</td><td class="n">${w.css.toLocaleString()}</td></tr>
<tr><td>Shared script <code>ui.js</code></td><td class="n">${w.js.toLocaleString()}</td></tr>
<tr><td><b>Mockup total</b></td><td class="n"><b>${w.mock.toLocaleString()}</b></td></tr>
<tr><td>Room left under ${w.budget.toLocaleString()} for everything the mockup doesn't have</td><td class="n">${w.left.toLocaleString()}</td></tr>
<tr><td>Still to come: head tags and structured data (v1's are ${w.v1head.toLocaleString()})</td><td class="n">about 1,000</td></tr>
<tr><td>Still to come: the schedule data and the code that redraws at 6:00 AM and on a view switch (v1's script and data together are <b>${w.v1js.toLocaleString()}</b>)</td><td class="n">unknown until Phase 2</td></tr>
</tbody></table></div>
<p><b>Plain answer: it should fit now, without much to spare.</b> If v2 carried v1's script over unchanged, the homepage would land near ${w.est.toLocaleString()}. That is about ${(w.budget - w.est).toLocaleString()} under the new budget. Under the old ${w.old.toLocaleString()} it was about ${(w.est - w.old).toLocaleString()} over, which is why the budget moved. Two levers are still there if the page grows: v2's browser code only has to redraw, not build the first view, so it should be smaller than v1's; and the shared sheet shrinks to ${w.cssCore.toLocaleString()} (saving ${(w.css - w.cssCore).toLocaleString()}) if the Extras-only styles move to their own file.</p>
<p class="soft">This is an estimate, not a measurement of v2. Phase 1 measures the shared files and Phase 2 the whole homepage. The budget moved once, on Brent's say. It is not loosened again without him (plan risk 4 stays open until the real page is measured). Sizes on this page come from Node's gzip, which reads about 0.3% higher than the build's own check does for the same file.</p></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>Honest limits</h2><ul>
<li>These are still pictures made by a throwaway script, not the v2 build. Only row open and close, the beta's episode picker and chip presses work.</li>
<li>The Trip Atlas map is a still drawing. Zoom, pan, search and the charts' filters are not wired.</li>
<li>The three new looks got the same scripted checks (sideways scroll, tap size, script errors) on every screen at all three widths in both themes. By eye, the main screens were checked at phone width and the homepage at iPad width; not every screen at every width.</li>
<li>Checked in Chromium only, at 430, 1180 and 1920 px, light and dark. Not checked on a real iPhone or in Safari. That is your phone check.</li>
<li>The width switch shrinks the page on a phone; on a desktop it shows the page in a frame.</li>
</ul></section>
</div>`;
  L.page({ file: "note.html", name: "Design note, contrast and weight", group: "Review pages", title: "Design note", area: "tonight", review: true, body: note, note: "The look in a few words, colour and type, what changed and why, the contrast table and the weight estimate." });

  // ---------- index ----------
  const groups = {}; for (const p of L.PAGES) (groups[p.group] = groups[p.group] || []).push(p);
  const order = ["Review pages", "Homepage", "Schedule pages", "Extras", "Utility pages"];
  const names = { "Review pages": "Start here" };
  const tagOf = { neon: " · closest to the live site", "": " · the one you saw first" };
  const lookBox = (id, n) => { const k = id ? K.LOOKS[id] : QLOOK; return `<section class="lkprev${id ? " look-" + id : ""}"><div class="mesh" aria-hidden="true"></div><p class="eyebrow">Look ${n} of 4${tagOf[id] || ""}</p><h3 class="lkname">${k.name}</h3><p class="lkpitch">${esc(k.pitch)}</p><div class="seg" role="group" aria-label="Sample switch"><a href="#" aria-current="true">Bravo</a><a class="pkopt" href="#">Peacock</a></div>${tonightCard({ open: [0] })}<a class="btn p" data-look="${id}" href="home-open.html">Open every screen in ${k.name} →</a></section>`; };
  const looksBand = `<section class="band"><div class="wrap"><h2 class="sec">Pick a look</h2><p class="sub">New on Dec 8. Four looks for the same screens: same layout, same words, same real data. Each sample is live and follows the Theme switch above. Open one, then use the <b>Quiet / Neon / Glass / Marquee</b> switch in the bar at the bottom of any screen to flip between them.</p><div class="lkgrid">${["neon", "glass", "marquee", ""].map((id, i) => lookBox(id, i + 1)).join("")}</div><p class="note" style="margin-top:14px">The same in all four: gold is only ever Peacock, status pills keep their colours, no logos or photos, no downloaded fonts, every control is 44 px to tap, and the theme follows your device. What each look changes, and what to know before picking, is in the <a href="note.html">design note</a>.</p></div></section>`;
  const index = `<div class="wrap top"><p class="eyebrow"><span>Clubhouse Tonight v2 · Phase D</span><span class="st">Not public · noindex</span></p><h1 class="title">Design <span class="g">mockups</span></h1><p class="lede">Every screen uses real data, frozen at ${L.CLOCK}. Pick a look, a theme and a width, then open a screen. Your picks follow you from screen to screen.</p>
<div class="card" style="padding:16px;margin-top:16px;display:grid;gap:12px;max-width:560px"><div><span class="lab">Theme</span><div class="seg fit" data-rv="theme" role="group" aria-label="Theme"></div></div><div><span class="lab">Width</span><div class="seg fit" data-rv="width" role="group" aria-label="Width"></div></div><div><span class="lab">Look the screens open in</span><div class="seg fit" data-rv="look" role="group" aria-label="Look"></div></div><p class="note" style="margin:0">These switches are a review tool. The real site follows your device and has no switch. On a phone, 1180 and 1920 shrink the page to fit; pinch to zoom in.</p></div>
<div class="card" style="padding:16px;margin-top:14px;display:grid;gap:10px;max-width:560px"><span class="lab">Your notes</span><p class="note" style="margin:0">Tap <b>💬 Note</b> in the bar at the bottom of any screen to write a comment about it. Notes stay on this device. When you're done, tap <b>Copy all notes</b> here and paste them into the chat with Claude.</p><div data-rv="notes"></div></div></div>
${looksBand}
${order.map(g => `<section class="band"><div class="wrap"><h2 class="sec">${names[g] || g}</h2><div class="idx" style="margin-top:14px">${(g === "Review pages" ? [...groups[g]].reverse() : groups[g]).map(p => `<a class="tool card" href="${p.file}"><h3>${esc(p.name.replace(/^Homepage · /, "").replace(/^./, c => c.toUpperCase()))}</h3><p>${esc(p.note)}</p><span class="go">Open →</span></a>`).join("")}</div></div></section>`).join("\n")}`;
  L.page({ file: "index.html", name: "All screens", group: "Index", title: "All screens", bare: true, review: true, body: index + `<div class="wrap"><p class="note" style="margin:28px 0 60px">Built by <code>v2-design/src/make.js</code> from frozen copies of <code>data.js</code> and <code>history.json</code> and the Extras sources. This folder is deleted at cutover.</p></div>` });
  return { contrast: C, weight: w, fails };
};
const dowl = L.dowl;
