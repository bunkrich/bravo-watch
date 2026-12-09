// Homepage mockups: Tonight / 7 nights (Bravo view), Peacock view, rows open, nothing new tonight.
const L = require("./lib");
const { D, esc, add, dow, md, dmd, t12, st, badge, CHEV } = L;

const ic = d => `<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const IC = {
  changed: ic('<path d="M3.2 9a5.8 5.8 0 1 0 1.9-4.3M3 2.6v3.2h3.2"/>'), radar: ic('<circle cx="9" cy="9" r="6.2"/><circle cx="9" cy="9" r="2"/>'),
  after: ic('<path d="M3 4.5h12v7.5H8.5L5 15v-3H3z"/>'), reunion: ic('<circle cx="6.3" cy="6.5" r="2.3"/><circle cx="12.2" cy="7.2" r="1.9"/><path d="M2.2 14.5c.5-2.4 2-3.6 4.1-3.6s3.6 1.2 4.1 3.6M11.6 11c2 0 3.4 1 4 3.2"/>'),
  events: ic('<rect x="2.8" y="3.8" width="12.4" height="11.2" rx="2.2"/><path d="M2.8 7.4h12.4M6.2 2.4v2.6M11.8 2.4v2.6"/>'), history: ic('<path d="M9 2.6l1.9 4 4.3.6-3.1 3 .8 4.3L9 12.4l-3.9 2.1.8-4.3-3.1-3 4.3-.6z"/>'),
  sources: ic('<path d="M7.6 10.4a3 3 0 0 0 4.2 0l2.4-2.4a3 3 0 0 0-4.2-4.2l-.9.9M10.4 7.6a3 3 0 0 0-4.2 0L3.8 10a3 3 0 0 0 4.2 4.2l.9-.9"/>'),
  covered: ic('<rect x="2.8" y="2.8" width="5" height="5" rx="1.2"/><rect x="10.2" y="2.8" width="5" height="5" rx="1.2"/><rect x="2.8" y="10.2" width="5" height="5" rx="1.2"/><rect x="10.2" y="10.2" width="5" height="5" rx="1.2"/>'),
};
const strip = s => s.replace(/<[^>]+>/g, "");
const fold = (icon, title, sub, inner, open) => `<details class="fold card"${open ? " open" : ""}><summary><span class="ic">${IC[icon]}</span><span><b>${title}</b><span>${sub}</span></span>${CHEV}</summary><div class="in">${inner}</div></details>`;
const fact = (h, pill, p, links) => `<div class="ep"><h4>${h} ${pill}</h4><p>${p}</p>${links ? `<div class="acts">${links}</div>` : ""}</div>`;
const src = (u, t) => `<a class="txt" href="${esc(u)}">${t || "Source"}</a>`;

function countdown(p) {
  if (!p.time) { const n = L.days(L.TODAY, p.date); return `<div class="count c2" role="img" aria-label="${n} days away"><div><b>${Math.floor(n / 7)}</b><span>weeks</span></div><div><b>${n % 7}</b><span>${n % 7 === 1 ? "day" : "days"}</span></div></div>`; }
  const ms = new Date(p.date + "T" + p.time + ":00Z") - new Date(L.TODAY + "T18:30:00Z"), hrs = Math.floor(ms / 36e5), dd = Math.floor(hrs / 24);
  return `<div class="count" role="img" aria-label="${dd} days and ${hrs % 24} hours away"><div><b>${Math.floor(dd / 7)}</b><span>weeks</span></div><div><b>${dd % 7}</b><span>days</span></div><div><b>${hrs % 24}</b><span>hrs</span></div></div>`;
}
const premCard = p => `<article class="prem card"><header>${badge(p.show)}<div><h3>${L.showLink(p.show, esc(p.title))}</h3><p class="when">${dmd(p.date)} · ${p.time ? esc(p.when.replace(/^(\d+:\d\d [AP]M)/, "$1 ET")) : esc(p.when)} ${st(p.st)}</p></div></header>${countdown(p)}<ul class="kv">${p.eps.map(e => `<li><b>${esc(e[0])}</b><span>${esc(e[1])}</span></li>`).join("")}</ul></article>`;

function lineup() {
  const todayDow = dow(L.TODAY);
  return `<div class="lu card">${D.GRID.map(([d, items]) => `<div class="lu-day${d === todayDow ? " today" : ""}"><b>${d}</b><div>${items.length ? items.map(([time, k, s, note]) => {
    const after = s === "After Show", a = after && D.AFTERSHOWS.find(x => x.show === k);
    return `<div class="lu-it"><span class="tm">${t12(time)}</span><a class="nm" href="${after ? esc(a.url) : L.showHref(k)}">${esc(after ? k + " After Show" : (L.full(k) || k))}${after ? "" : ` <small>${s}</small>`}</a>${note ? `<span class="nt">${esc(note)}</span>` : ""}${L.pkWatch(after ? a.pkurl : L.seasonUrl(k, s), "pko lpk", `Watch ${k} on Peacock`)}</div>`;
  }).join("") : `<p class="lu-none">No new originals</p>`}</div></div>`).join("")}</div>`;
}

function more(open) {   // every fold, by name, so each one can sit with its topic
  const C = D.CHANGES, covered = [...new Set(D.GRID.flatMap(g => g[1]).map(x => x[1]))];
  return {
    changed: fold("changed", "What changed", esc(C[0][0] + " · " + strip(C[0][1])), `<ul class="log">${C.map(c => `<li><b>${c[0]}</b><span>${c[1]} ${st(c[2])} ${c[3] ? `<a href="${esc(c[3])}">Source</a>` : ""}</span></li>`).join("")}</ul>`, open),
    radar: fold("radar", "On the radar", esc(D.RADAR.map(r => r[0]).join(" · ")), D.RADAR.map(r => fact(esc(r[0]), st(r[2]), esc(r[1]) + (r[4] ? ` <span class="num">Checked ${md(r[4])}.</span>` : ""), src(r[3]))).join("")),
    after: fold("after", "After shows", esc(D.AFTERSHOWS.filter(a => a.on).map(a => a.title + " · " + a.when).join(" · ")), D.AFTERSHOWS.map(a => fact(esc(a.title), st(a.st), `${esc(a.when)} · ${esc(a.where)}. ${esc(a.note)}${a.next && a.next !== "—" ? " Next: " + esc(a.next) + "." : ""}`, a.url ? src(a.url, "How to watch") + (a.pkurl ? L.pkWatch(a.pkurl, "pko", a.title + " on Peacock") : "") : "")).join("")),
    reunion: fold("reunion", "Reunions", esc(D.REUNIONS.map(r => r[0]).join(" · ") + " taped"), D.REUNIONS.map(r => fact(esc(r[1]), st(r[3]), esc(r[2]), src(r[4]))).join("")),
    events: fold("events", "Events", esc(D.EVENTS.map(e => e[1]).join(" · ")), D.EVENTS.map(e => fact(esc(e[1]), st(e[3]), `${dmd(e[0])}${e[0] > "2027" ? ", 2027" : ""} · ${esc(e[2])}`, src(e[4]))).join("")),
    history: fold("history", "Recent premieres", `${D.HISTORY.length} premieres since January`, `<ul class="kv">${D.HISTORY.map(h => `<li><b>${md(h[0])}</b><span>${L.showLink(h[1], esc(h[1]))} · ${esc(h[2])} · ${esc(h[3])}</span></li>`).join("")}</ul>`),
    covered: fold("covered", "What's covered", `${covered.length} shows airing now, plus WWHL`, `<div class="chips" style="padding:4px 0 10px">${[...covered, "WWHL"].map(k => `<a class="chip" href="${L.showHref(k)}">${L.dot(k)}${esc(k)}</a>`).join("")}</div><p class="note" style="margin:0 0 8px">Only new episodes that premiere on Bravo are listed. Shows that stream on Peacock first and get a later Bravo run (like Married at First Sight), reruns and NBC News specials aren't included.</p>`),
    sources: fold("sources", "Sources", `${D.SOURCES.length} official pages and listings`, `<ul class="links">${D.SOURCES.map(s => `<li><a href="${esc(s[1])}">${esc(s[0])}</a></li>`).join("")}</ul>`),
  };
}

function quietExtra(today) {   // tonight has nothing new: say what is next, and what landed on Peacock this morning
  let next = null; for (let i = 1; i < 14 && !next; i++) { const d = add(today, i), it = L.bravoNight(d, { today }).filter(x => x.k !== "WWHL"); if (it.length) next = { d, it }; }
  const drops = L.peacockDay(today, today).map(i => ({ ...i, open: false }));
  return (next ? `<p class="k">Next new episode · ${dmd(next.d)}</p>${next.it.map(i => L.row({ ...i, small: dow(next.d) })).join("")}` : "") +
    (drops.length ? `<p class="k">New on Peacock this morning</p><div class="nopk">${drops.map(i => L.row(i)).join("")}</div>` : "");
}

function home(o) {   // o: {file, name, today, view, open, note, sim}
  const today = o.today, pk = o.view === "peacock", cards = [];
  for (let i = 0; i < 7; i++) {
    const d = add(today, i), items = pk ? L.peacockDay(d, today) : L.bravoNight(d, { today });
    const quiet = !items.filter(x => x.k !== "WWHL" || pk).length && !items.length;
    cards.push(L.dayCard({
      title: L.dayName(d, today, pk), now: i === 0, items,
      date: i === 0 ? (pk ? dmd(d) : `${dmd(d)} · times ET`) : md(d) + (pk ? " · 6:00 AM ET" : ""),
      tag: pk && i === 0 ? `<span class="live-tag">On Peacock now</span>` : "",
      quietWord: i === 0 ? (pk ? "Nothing new today" : "Nothing new tonight") : "Nothing new",
      open: o.open && i === 0 ? [0, 1] : null, extra: i === 0 && quiet && !pk ? quietExtra(today) : "",
    }));
  }
  const seg = `<div class="seg" role="group" aria-label="Where you watch"><a href="home.html"${pk ? "" : ' aria-current="true"'}>Bravo</a><a class="pkopt" href="home-peacock.html"${pk ? ' aria-current="true"' : ""}>Peacock</a></div>`;
  const M = more(o.open);
  const body = `<div class="wrap wide top" id="top">
<p class="eyebrow"><span>${dmd(today)}${o.sim ? " (simulated date, Dec 7 data)" : ""}</span><span class="st ok">✓ Updated ${md(L.TODAY)}</span></p>
<div class="viewbar"><h1 class="title">${pk ? "Next 7 Days on Peacock" : "Next 7 Nights on Bravo"}</h1>${seg}<a class="btn sm" href="#">${L.ICO.clock}Past 7 days</a></div>
<p class="lede">${pk ? "Every new Bravo episode lands on Peacock the next morning at 6:00 AM ET. Here is what you can watch, and when." : "Every new Bravo episode, WWHL guest and Peacock drop. Updated daily."}</p>
</div>
<div class="wrap wide split${pk ? " nopk" : ""}">
<section class="days" id="week" aria-label="${pk ? "The next 7 days on Peacock" : "The next 7 nights on Bravo"}">
${cards.join("\n")}
</section>
<aside>
<section aria-labelledby="calh"><h2 class="sec" id="calh">Put it in your calendar</h2><div class="cal card"><p>Every new episode and WWHL night, at Bravo's time, with the Peacock drop in the notes. It updates itself every morning.</p><div class="btns"><a class="btn" href="#">Apple Calendar</a><a class="btn" href="#">Google Calendar</a><button class="btn" type="button">Copy link</button></div><p class="note">Outlook and others: paste the link as a subscribed calendar. Times are Eastern. To stop, delete the calendar.</p></div></section>
<section class="a2" id="coming" aria-labelledby="comh"><h2 class="sec" id="comh">Coming Up</h2><div class="premgrid">${D.PREMIERES.map(premCard).join("")}</div><div class="folds">${M.radar}${M.reunion}${M.events}</div></section>
<section id="notes" aria-labelledby="noth"><h2 class="sec" id="noth">Schedule Notes</h2><div class="folds">${M.changed}${M.after}${M.history}</div></section>
</aside>
</div>
<section class="band" id="lineup"><div class="wrap wide"><h2 class="sec">Current Weekly Lineup</h2>${lineup()}<p class="note">WWHL airs Sunday to Thursday nights, but Bravo moves its time night to night (some nights after midnight), so check each night above.</p></div></section>
<section class="band" id="about"><div class="wrap wide lbl"><div><h2 class="sec">About This Schedule</h2><p class="sub">What this page covers, and where every fact comes from.</p></div><div class="folds">${M.covered}${M.sources}</div></div></section>`;
  return L.page({ file: o.file, name: o.name, group: "Homepage", note: o.note, title: o.name, cls: pk ? "pkview" : "", area: "tonight", wide: true, body,
    jumps: [["This week", "#week"], ["Coming up", "#coming"], ["Lineup", "#lineup"], ["Sources", "#about"]] });
}

module.exports = function () {
  module.exports.premCard = premCard;
  const out = {};
  out.home = home({ file: "home.html", name: "Homepage · Tonight and the 7 nights", today: L.TODAY, view: "bravo", note: "Bravo view, every row closed. Phone: Tonight first, then six nights. From 1440 px: the 7-day strip." });
  home({ file: "home-open.html", name: "Homepage · rows open", today: L.TODAY, view: "bravo", open: true, note: "Tonight's two rows and “What changed” open." });
  home({ file: "home-peacock.html", name: "Homepage · Peacock view", today: L.TODAY, view: "peacock", note: "Days are Peacock mornings. Today's drops are open with the gold Watch button." });
  home({ file: "home-quiet.html", name: "Homepage · nothing new tonight", today: "2026-12-11", view: "bravo", sim: true, note: "Simulated Fri, Dec 11 with the Dec 7 data: a real quiet night." });
  return out;
};
