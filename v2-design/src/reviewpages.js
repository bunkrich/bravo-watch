// Review pages: states and parts, the two side-by-side options, the design note (with the contrast table and
// the weight estimate) and the index. Also writes review.css (forced light / dark sample boxes).
const zlib = require("zlib");
const L = require("./lib");
const CT = require("./contrast");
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
.optA .tm{color:var(--ink)}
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
`);

// ---- contrast (WCAG 2.x): the maths is in contrast.js; the colours come from ui.css ----
function contrast() {
  const all = Object.values({ ...D.SHOWS, ...L.EXTRA }).map(x => [x[0], x[1], x[2]]);
  const keys = [...Object.keys(D.SHOWS), ...Object.keys(L.EXTRA).filter(k => k !== "RHUGT")];
  const shows = keys.map(k => { const x = L.sh(k); return { k, code: x[0], c1: x[1], r: CT.tiles([[x[0], x[1], x[2]]], LT["badge-ink"])[0].r }; }).sort((a, b) => a.r - b.r);
  return { rows: CT.check(LT, DK, all), shows };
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
  let states = `<div class="wrap top"><p class="eyebrow">Review page</p><h1 class="title">States and parts</h1><p class="lede">Every state the plan asks for, and each part of the kit in both themes side by side. Real data, frozen at ${L.CLOCK}.</p></div>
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
${sec("Show badges", "A show's colour is its name tag: a glossy tile in the show's bright colour, shading towards its deep colour, with dark letters. The same in both themes.", both(`<div class="parts">${allShows.map(k => badge(k)).join("")}</div><div class="parts" style="margin-top:12px">${allShows.slice(9, 15).map(k => `<span class="chip">${L.dot(k)}${esc(k)}</span>`).join("")}</div>`))}
${sec("Buttons and controls", "Every control is at least 44 px tall to tap. Tab to one to see the focus ring.", both(`<div class="parts"><a class="btn p" href="#">Copy widget code</a><a class="btn" href="#">Apple Calendar</a><a class="btn sm" href="#">Past 7 days</a><a class="txt" href="#">All episodes</a></div><div class="parts" style="margin-top:12px"><div class="seg"><a href="#" aria-current="true">Bravo</a><a class="pkopt" href="#">Peacock</a></div><span class="chip" aria-pressed="true">All shows</span><span class="chip">${L.dot("RHOSLC")}Salt Lake City</span><span class="star">Iconic</span></div><label class="field"><span class="lab">Email (optional, for a reply)</span><input class="inp" type="email"></label>`))}`;
  states += `${sec("Motion", "A mouse gets hover; a finger gets the press. Nothing moves the thing you are about to tap: only light, the show tile and the arrow move. All of it switches off when the device asks for less motion.", `<div class="grid2"><div class="pad card prose" style="padding-bottom:16px"><ul>
<li><b>A card's edge</b> lights up under the pointer, in the show's colour where the card has one.</li>
<li><b>A row:</b> its show tile tilts and glows, the show's light previews on the edge, and the arrow dips.</li>
<li><b>Opening:</b> a row's details fade and settle in. Folded sections and Quick Answers glide open and shut.</li>
<li><b>Links and Peacock:</b> a text link's underline rises into place; the play mark on a Peacock button nudges forward.</li>
<li><b>Page to page:</b> one page cross-fades into the next.</li>
<li><b>On a phone:</b> no hover. The show tile dips when you press a row, and the opening and cross-fade still play.</li>
</ul><p class="soft">The glide and the cross-fade use new browser features. A browser without them opens and changes page at once, as before.</p></div>${L.dayCard({ title: "Try it here", date: L.md(L.add(L.TODAY, 1)), items: L.bravoNight(L.add(L.TODAY, 1), { today: L.TODAY }) })}</div>`)}`;
  L.page({ file: "states.html", name: "States and parts", group: "Review pages", title: "States and parts", area: "tonight", review: true, body: states, note: "Day-card states, loading, empty, messages, and every part in light and dark side by side." });

  // ---------- options: the two real choices ----------
  const optCard = cls => `<div class="${cls}">${tonightCard()}</div>`;
  const hd = (h, area) => L.header({ header: h, area, jumps: area === "extras" ? [["All Extras", "#", 1], ["Watch guide", "#"], ["Christmas", "#"], ["Trips", "#"], ["Episodes", "#"]] : [["This week", "#"], ["Coming up", "#"], ["Lineup", "#"], ["Sources", "#"]] });
  const hdSet = h => `<div class="pair"><div class="hdframe ph">${hd(h, "tonight")}</div><div class="hdframe ph">${hd(h, "extras")}</div></div><div class="hdframe" style="margin-top:12px">${hd(h, "tonight")}</div>`;
  const options = `<div class="wrap top"><p class="eyebrow">Review page</p><h1 class="title">Two things you picked</h1><p class="lede">The plan asks for side-by-side options only where there is a real choice. There were two, and you picked on Dec 8. Both options stay here as the record.</p></div>
${sec("1. Air times (D-12)", "Picked on Dec 8: B. Yellow in dark, plain in light. This replaces the Dec 7 choice (A).", `<h3 class="sec" style="font-size:19px;margin:6px 0 10px">A · Plain in the main text colour, in both themes (the Dec 7 choice, replaced)</h3><div class="pair">${sw("lt", "Light", optCard("optA"))}${sw("dk", "Dark", optCard("optA"))}</div>
<h3 class="sec" style="font-size:19px;margin:22px 0 10px">B · Yellow in dark only <span class="st ok">✓ Your pick, Dec 8</span></h3><div class="pair">${sw("lt", "Light (same as A)", optCard("optB"))}${sw("dk", "Dark", optCard("optB"))}</div>
<p class="note">The trade-off, seen and accepted: gold means Peacock, and in B the 8:00 PM and the Peacock button are both warm yellow in dark. You saw the two side by side and kept the yellow. It is what the live site does in dark, and every screen shows it.</p>`)}
${sec("2. The shared header (D-06)", "Picked on Dec 8: A. Both put “Tonight” and “Extras” one tap apart on every page. Each is shown on the schedule, on Extras, and wide.", `<h3 class="sec" style="font-size:19px;margin:6px 0 10px">A · “Clubhouse” plus a Tonight / Extras switch <span class="st ok">✓ Your pick, Dec 8</span></h3>${hdSet("A")}
<p class="note">The name and the switch read together as “Clubhouse Tonight” or “Clubhouse Extras”. One bar, and it always shows where you are.</p>
<h3 class="sec" style="font-size:19px;margin:22px 0 10px">B · The full name plus two plain links (not picked)</h3>${hdSet("B")}
<p class="note">Closer to v1. The name changes with the section and the links sit at the far right.</p>`)}`;
  L.page({ file: "options.html", name: "Two things you picked", group: "Review pages", title: "Options", area: "tonight", review: true, body: options, note: "Air times (D-12) and the shared header (D-06): both options side by side, with the Dec 8 picks marked." });

  // ---------- design note ----------
  const w = weight(made.home), worst = C.shows[0], fails = C.rows.filter(r => r.l < r.need || r.d < r.need).length + C.shows.filter(s => s.r < 4.5).length;
  const table = `<div class="tw"><table class="ct"><thead><tr><th>Pair</th><th class="n">Needs</th><th class="n">Light</th><th class="n">Dark</th></tr></thead><tbody>${C.rows.map(r => `<tr><td>${r.what}</td><td class="n">${r.need}:1</td><td class="n">${mark(r.l, r.need)}</td><td class="n">${mark(r.d, r.need)}</td></tr>`).join("")}</tbody></table></div>`;
  const btable = `<div class="tw"><table class="ct"><thead><tr><th>Show tile (dark letters on the show's glossy colour)</th><th>Colour</th><th class="n">Needs</th><th class="n">Both themes</th></tr></thead><tbody>${C.shows.map(s => `<tr><td>${badge(s.k, "sm")} <span style="vertical-align:8px;margin-left:6px">${esc(s.k)}</span></td><td><code>${s.c1}</code></td><td class="n">4.5:1</td><td class="n">${mark(s.r, 4.5)}</td></tr>`).join("")}</tbody></table></div>`;
  const note = `<div class="wrap read top"><p class="eyebrow">Phase D · design note · updated Dec 8</p><h1 class="title">The look, and why</h1><p class="lede">Neon Night: the live site's night sky, glow and gradients, rebuilt on the v2 layout. Time first, glass cards, and a light theme for the first time.</p></div>
<div class="wrap read stack">
<section class="pad card prose" style="padding-bottom:20px"><h2>How we got here</h2><ul>
<li><b>Dec 7:</b> the first mockups followed the plan's wording (B-02, “the Extras look”): calm grey glass, one typeface, grey switches, plain times, no icons. Brent's reaction: he liked the live site's colours, gradients, glow and icons better, and expected the rebuild to look better, not flatter.</li>
<li><b>Dec 8:</b> four looks went up side by side (Neon Night, Liquid Glass, Marquee, and the first one, called Quiet). Same layout, words and data in all four.</li>
<li><b>Dec 8:</b> Brent picked <b>Neon Night</b>. The other three were taken out of the mockups; they are still in the branch's history. This changes B-02 and settles D-13 item 9 (one design direction). See D-17.</li>
<li><b>Dec 8, later:</b> Brent answered the open questions on an answer page (D-18). Yellow air times in dark, the pink-to-amber mark, the “Clubhouse” header with its switch, gold across the Peacock view, the yellow show tiles and the iPad-size layout all stay as shown. Two things changed because of his notes: status pills in light now use the dark theme’s bright colours, and the mark has the site icon’s TV drawn in it. Both were Claude’s reading of a note; Brent was shown three versions of each and picked these two the same day (D-19).</li>
<li><b>Dec 8, evening:</b> Brent left ten notes on the mockups and the design board. In answer: show names in Recent premieres link to their show page; the homepage’s “More” drawer is gone and each of its sections sits with its topic, one column wide; show and WWHL pages put the date in its own column and their text is a size up; the Christmas picks carry show tiles and colour; the calendar buttons are three equals; the Extras banner no longer blends red into green; on wide screens the lineup’s Peacock pill sits on the time’s line; and hover motion was added. How each note was read is Claude’s call until Brent says so.</li>
<li><b>Dec 8, night:</b> Brent approved the mockups: “let's go with this. it looks good!” (D-20). The final rules are now in <code>DESIGN.md</code> (v2). After that the stylesheet was tidied: rules left over from the first mockups, which later rules overrode, were merged into one rule each. No page looks different at rest. Two things behave better: “reduce transparency” now really turns the glass solid, and an open row keeps its full edge light under the mouse.</li>
</ul></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>Colour</h2><ul>
<li><b>A night sky.</b> Dark is violet-navy (<code>${DK.bg}</code>) with three soft lights behind everything: pink, cyan and violet. Light is pale lavender (<code>${LT.bg}</code>) with the same three lights, softer. The theme follows the device, no switch.</li>
<li><b>Cyan to violet is “picked”.</b> The Bravo / Peacock switch, the Tonight / Extras switch, the main button and a pressed chip all use it, with dark letters and a soft glow.</li>
<li><b>Pink to violet is the brand in words:</b> the Tonight heading and one headline word. The logo mark keeps the live site's pink-to-amber (Brent’s pick, Dec 8), now with the site icon’s TV and play button drawn in it in dark ink.</li>
<li><b>Tonight's card has a slow ring</b> of cyan, violet and pink. In the Peacock view the ring turns gold.</li>
<li><b>Gold is Peacock.</b> A gold gradient for the main Watch button and the Peacock side of the switch, a soft gold tint in lists. Three warm yellows sit near it, and Brent ruled on each on Dec 8: air times in dark stay yellow, the logo mark keeps its amber end, and yellow show tiles stay yellow. In the Peacock view the ring, the Today heading and the glow stay gold as well as the buttons.</li>
<li><b>A show's colour is its name tag.</b> A glossy tile, the dot, the light on an open row's edge, and the glow on that show's own page. It never carries meaning.</li>
<li><b>Status is green, grey or red.</b> Confirmed is a bright mint green, Listing and Reported are grey, Unconfirmed is a rose red. In dark the colour is the words, on a dim pill. In light the colour is the pill, with dark words on it: bright mint words on a pale card would be too faint to read. Light used a pale pill with dark green words until Dec 8, when Brent asked for the dark theme’s brighter colour.</li>
<li><b>Text links</b> (“All episodes”) are cyan-teal, as on the live site.</li>
</ul></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>Type</h2><ul>
<li><b>The system font</b> for words (San Francisco on Apple devices, Segoe or Roboto elsewhere). No web font to download.</li>
<li><b>A rounded number face</b> for air times and countdowns: SF Rounded on Apple devices, the system font elsewhere. It is built in, not downloaded.</li>
<li><b>Air times</b> are heavy, with a smaller grey AM or PM and tabular numerals so a column lines up. In dark they are yellow; in light they are the main text colour. That is option B of D-12, Brent’s pick on Dec 8; it replaces the Dec 7 choice of plain in both. See <a href="options.html">Two things you picked</a>.</li>
<li><b>Headings</b> are heavy and tight; body is 17 px on a phone. Small labels never go under 11 px.</li>
<li>Times always read like <code>9:00 PM ET</code>.</li>
</ul></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>What changed from v1, and why</h2><ul>
<li><b>Time moves to the front of each row.</b> A schedule is a timetable; the eye runs down the times first. v1 put the time in the middle of the row.</li>
<li><b>Kept from v1, because you asked:</b> the night sky and its glow, the cyan-to-violet switch, the pink-to-amber logo mark, the ring on tonight's card, glossy show tiles, the rounded number face, yellow times in dark, cyan links, frosted cards, and small line icons on buttons.</li>
<li><b>The “More” drawer is gone.</b> v1 keeps eight unrelated sections under “More”. Now what is still to come sits under Coming Up (On the radar, Reunions, Events), Schedule Notes holds What changed, After shows and Recent premieres, and About This Schedule holds What’s covered and Sources. Every folded section is one column wide.</li>
<li><b>Hover and motion.</b> Cards, rows, links and Peacock buttons answer the pointer, rows and folds open with a glide, and pages cross-fade. The list is on <a href="states.html">States and parts</a>.</li>
<li><b>Amber status pills are gone.</b> Listing and Reported were amber in v1; next to a gold Peacock button they looked related. They are grey now.</li>
<li><b>A light theme.</b> The live site has never had one, so Neon Night in light is a first draft and worth a hard look. Both themes are proven for contrast below.</li>
<li><b>Between a phone and a wide screen</b> (900 to 1439 px) the day cards stay one column and the calendar and premieres sit beside them. From 1440 px you get the 7-day strip. Never anything in between. Brent looked at the iPad size on Dec 8: good as shown.</li>
</ul></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>What changed from the Extras prototype, and why</h2><ul>
<li><b>Extras gets the schedule's look,</b> not the other way round. The prototype was calm grey glass; it now has the night sky, the glow and the same switch, so it feels like one site (D-06, D-17).</li>
<li><b>Extras shares the bar, the cards, the buttons and the footer</b> with the schedule.</li>
<li><b>The gold “★ Iconic” star becomes brand pink</b>, and the hub copy changes from “Gold star” to “A star”. Gold is Peacock's.</li>
<li><b>Headings drop the trailing full stop</b> (“The tools.” becomes “The tools”).</li>
<li><b>A show keeps one colour everywhere.</b> Trip Atlas pins now use the schedule's show colours instead of a second palette. Five shows that only exist in Extras needed a colour; those five are proposals.</li>
<li><b>Doubtful pins are hidden</b> in the default view, with the count shown (R-12).</li>
<li><b>The Receipts beta</b> drops its one-off icy dark look and uses the shared kit, lit in Salt Lake City blue.</li>
</ul></section>
<section class="pad card prose" style="padding-bottom:20px"><h2>Contrast (WCAG AA)</h2><p>Worked out from the colours in <code>ui.css</code> when these pages are built. Normal text needs 4.5:1; large text and focus rings need 3:1. ${fails ? `<b class="fail">${fails} pair(s) fail.</b>` : `<b class="pass">Every pair passes in both themes.</b>`} Cards are see-through, so every pair is measured over the plain page and again over each colour of the glow at full strength (the default glow, the Peacock view, the Christmas page, and every show's two colours on its own page). The number shown is the lowest.</p>${table}<p style="margin-top:18px">Show tiles look the same in both themes. The number is the lowest anywhere under the letters. Lowest: <b>${esc(worst.k)}</b> at ${fx(worst.r)}:1.</p>${btable}</section>
<section class="pad card prose" style="padding-bottom:20px"><h2>Homepage weight (rough)</h2><p>Budget: <b>${w.budget.toLocaleString()}</b> bytes compressed for the homepage HTML plus the shared CSS and JS (D-13). It was ${w.old.toLocaleString()} when these mockups were made; Brent raised it on Dec 7 after reading this estimate (D-16). v1 today: <b>${w.v1.toLocaleString()}</b>.</p>
<div class="tw"><table class="ct fit"><tbody>
<tr><td>Mockup homepage HTML (all 7 nights, every folded section)</td><td class="n">${w.html.toLocaleString()}</td></tr>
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
<li>Every screen got the scripted checks (sideways scroll, tap size, script errors) at all three widths in both themes. By eye, the main screens were checked at phone width and the homepage at iPad width; not every screen at every width.</li>
<li>The slow ring on tonight's card and the frosted cards were not timed on a phone. Frosted cards cost more to draw than plain ones.</li>
<li>Checked in Chromium only, at 430, 1180 and 1920 px, light and dark. Not checked on a real iPhone or in Safari. That is your phone check.</li>
<li>The width switch shrinks the page on a phone; on a desktop it shows the page in a frame.</li>
</ul></section>
</div>`;
  L.page({ file: "note.html", name: "Design note, contrast and weight", group: "Review pages", title: "Design note", area: "tonight", review: true, body: note, note: "The look in a few words, colour and type, what changed and why, the contrast table and the weight estimate." });

  // ---------- index ----------
  const groups = {}; for (const p of L.PAGES) (groups[p.group] = groups[p.group] || []).push(p);
  const order = ["Review pages", "Homepage", "Schedule pages", "Extras", "Utility pages"];
  const names = { "Review pages": "Start here" };
  const index = `<div class="wrap top"><p class="eyebrow"><span>Clubhouse Tonight v2 · Phase D</span><span class="st">Not public · noindex</span></p><h1 class="title">Design <span class="g">mockups</span></h1><p class="lede">Every screen uses real data, frozen at ${L.CLOCK}. The look is <b>Neon Night</b>, your pick on Dec 8, and you approved these mockups the same day (D-20). Pick a theme and a width, then open a screen. Your picks follow you from screen to screen.</p>
<div class="card" style="padding:16px;margin-top:16px;display:grid;gap:12px;max-width:560px"><div><span class="lab">Theme</span><div class="seg fit" data-rv="theme" role="group" aria-label="Theme"></div></div><div><span class="lab">Width</span><div class="seg fit" data-rv="width" role="group" aria-label="Width"></div></div><p class="note" style="margin:0">These switches are a review tool. The real site follows your device and has no switch. On a phone, 1180 and 1920 shrink the page to fit; pinch to zoom in.</p></div>
<div class="card" style="padding:16px;margin-top:14px;display:grid;gap:10px;max-width:560px"><span class="lab">Your notes</span><p class="note" style="margin:0">Tap <b>💬 Note</b> in the bar at the bottom of any screen to write a comment about it. Notes stay on this device. When you're done, tap <b>Copy all notes</b> here and paste them into the chat with Claude.</p><div data-rv="notes"></div></div></div>
${order.map(g => `<section class="band"><div class="wrap"><h2 class="sec">${names[g] || g}</h2><div class="idx" style="margin-top:14px">${(g === "Review pages" ? [...groups[g]].reverse() : groups[g]).map(p => `<a class="tool card" href="${p.file}"><h3>${esc(p.name.replace(/^Homepage · /, "").replace(/^./, c => c.toUpperCase()))}</h3><p>${esc(p.note)}</p><span class="go">Open →</span></a>`).join("")}</div></div></section>`).join("\n")}`;
  L.page({ file: "index.html", name: "All screens", group: "Index", title: "All screens", bare: true, review: true, body: index + `<div class="wrap"><p class="note" style="margin:28px 0 60px">Built by <code>v2-design/src/make.js</code> from frozen copies of <code>data.js</code> and <code>history.json</code> and the Extras sources. This folder is deleted at cutover.</p></div>` });
  return { contrast: C, weight: w, fails };
};
const dowl = L.dowl;
