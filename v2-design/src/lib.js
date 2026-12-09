// Helpers for the Phase D mockup builder.
// Throwaway review tooling: this is NOT the v2 build. It is deleted with /v2-design/ at cutover.
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..", ".."), OUT = path.join(__dirname, "..");
const read = p => fs.readFileSync(path.join(ROOT, p), "utf8");

// ---- frozen data: copies of data.js and history.json as they were on Mon, Dec 7, 2026 ----
const D = {};
new Function("out", fs.readFileSync(path.join(__dirname, "frozen/data.js"), "utf8")
  .replace(/^(?:const|let|var)\s+([A-Z_]+)\s*=/gm, "out.$1 =") + ";")(D);
const H = JSON.parse(fs.readFileSync(path.join(__dirname, "frozen/history.json"), "utf8"));
const TODAY = D.UPDATED;                       // 2026-12-07
const CLOCK = "Mon, Dec 7, 2026 · 6:30 PM ET"; // the moment every screen is frozen at

// ---- dates and times ----
const DOW = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const DOWL = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const dt = s => new Date(s + "T12:00:00Z");
const add = (s, n) => { const d = dt(s); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const dow = s => DOW[dt(s).getUTCDay()], dowl = s => DOWL[dt(s).getUTCDay()];
const md = s => MON[dt(s).getUTCMonth()] + " " + dt(s).getUTCDate();
const dmd = s => dow(s) + ", " + md(s);
const t12 = hm => { let [h, m] = hm.split(":").map(Number); const ap = h >= 12 ? "PM" : "AM"; h = h % 12 || 12; return h + ":" + String(m).padStart(2, "0") + " " + ap; };
const days = (a, b) => Math.round((dt(b) - dt(a)) / 864e5);
const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

// ---- identity ----
// Shows that only exist in Extras today have no colour in data.js. These are PROPOSED for v2 so a show
// keeps one colour across the schedule and Extras (rule: one look per job).
const EXTRA = {
  RHOBH: ["BH", "#e0a8ff", "#7a1fa2"], RHOA: ["ATL", "#7ee0a1", "#17693a"], RHOC: ["OC", "#ff9e80", "#b23c17"],
  RHOM: ["MIA", "#4fd8d0", "#0f6e73"], RHOD: ["DAL", "#9aa8ff", "#3730a3"], RHUGT: ["UGT", "#f5c46b", "#8a5a12"],
};
const CITY = { RHOBH: "Beverly Hills", RHONY: "New York City", RHOA: "Atlanta", RHOSLC: "Salt Lake City", RHOP: "Potomac", RHOC: "Orange County", RHOM: "Miami", RHONJ: "New Jersey", RHOD: "Dallas", RHUGT: "Ultimate Girls Trip" };
const sh = k => D.SHOWS[k] || EXTRA[k];
// --bt: the letter colour for a tile drawn in the show's deep colour (white unless white would fail AA there)
const _lum = h => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; const c = [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
const cvars = k => `--c1:${sh(k)[1]};--c2:${sh(k)[2]}${1.05 / (_lum(sh(k)[2]) + .05) >= 4.5 ? "" : ";--bt:#111114"}`;
const badge = (k, cls) => { const c = sh(k)[0]; return `<span class="badge${c.length > 3 ? " b4" : ""}${cls ? " " + cls : ""}" style="${cvars(k)}" aria-hidden="true">${c}</span>`; };
const dot = k => `<i class="dot" style="${cvars(k)}" aria-hidden="true"></i>`;
const full = k => k === "WWHL" ? "Watch What Happens Live with Andy Cohen" : (D.FULL[k] && D.FULL[k] !== k ? D.FULL[k] : "");
const showHref = k => k === "RHOSLC" ? "show.html" : k === "WWHL" ? "wwhl.html" : "#";
// A show's name links to its page wherever that show has one on the live site (the file exists in the repo root).
const hasPage = k => fs.existsSync(path.join(ROOT, k.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") + ".html"));
const showLink = (k, label) => hasPage(k) ? `<a class="shl" href="${showHref(k)}">${label}</a>` : label;

// ---- meaning ----
const ST = { ok: ["ok", "✓ Confirmed"], li: ["", "Listing"], rep: ["", "Reported"], chk: ["chk", "Unconfirmed"] };
const st = (s, pre) => `<span class="st${ST[s][0] ? " " + ST[s][0] : ""}">${pre || ""}${ST[s][1]}</span>`;
const PLAY = '<svg width="10" height="10" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 1.8v8.4L10 6z" fill="currentColor"/></svg>';
const CHEV = '<svg class="chev" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 7.5l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const PLUS = '<svg class="plus" viewBox="0 0 18 18" aria-hidden="true"><path d="M9 3v12M3 9h12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
const ic = d => `<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
const ICO = { play: ic('<path d="M7.5 4.5v15l12-7.5z"/>'), list: ic('<path d="M8.5 6h12M8.5 12h12M8.5 18h12M3.6 6h.01M3.6 12h.01M3.6 18h.01"/>'), clock: ic('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>') };
const season = k => (D.GRID.flatMap(g => g[1]).find(x => x[1] === k && /^S\d/.test(x[2])) || [])[2];
const seasonUrl = (k, s) => sh(k)[4] + (s ? "/seasons/" + String(s).replace(/\D/g, "") : "");
// Peacock states (one look per job): coming = neutral, watch main = solid gold, watch in a list = tinted gold, compact = lineup only.
const pkComing = (url, night) => `<a class="pk" href="${esc(url)}">${ICO.play}Peacock · ${dow(add(night, 1))} 6 AM</a>`;
const pkWatch = (url, kind, label) => `<a class="pk ${kind || "live"}" href="${esc(url)}"${label ? ` aria-label="${esc(label)}"` : ""}>${PLAY}${kind === "pko lpk" ? "Peacock" : "Watch on Peacock"}</a>`;

// ---- schedule model ----
const parseTitle = t => { const p = t.split(" · "); return { se: p[0], name: p[1] || "", extra: p.slice(2).join(" · ") }; };
const allEps = () => { const seen = new Set(), out = []; for (const e of [...D.EPISODES, ...H.episodes]) { const k = e[0] + e[2] + e[3]; if (!seen.has(k)) { seen.add(k); out.push(e); } } return out; };
const wwhlAt = night => { const a = D.WWHL.airings[night] || (H.wwhl[night] && [H.wwhl[night].ep, H.wwhl[night].at, H.wwhl[night].st]); if (!a || !a[1]) return null;
  const g = D.WWHL.guests[night] || (H.wwhl[night] && H.wwhl[night].guests ? [H.wwhl[night].guests, H.wwhl[night].gst] : null);
  const [ad, at] = a[1].split(" "); return { ep: a[0], date: ad, time: at, st: a[2], late: ad !== night, guests: g && g[0], gst: g && g[1] }; };
const wwhlWhen = (night, w) => w.late ? `Late ${dow(night)} · airs ${dow(w.date)} ${t12(w.time)} ET` : `${dow(night)} · ${t12(w.time)} ET`;
const guestPill = w => w.guests ? (w.gst === "ok" ? st("ok") : `<span class="st">Guests: ${ST[w.gst][1]}</span>`) : st(w.st);

let uid = 0;
function row(o) {
  const id = "p" + (++uid);
  const tm = o.tm == null ? null : String(o.tm).replace(/ (AM|PM)$/, '<span class="ap"> $1</span>');
  return `<div class="row" style="${cvars(o.k)}"><button type="button" aria-expanded="${o.open ? "true" : "false"}" aria-controls="${id}">${tm == null ? "" : `<span class="tm${o.tmCls ? " " + o.tmCls : ""}">${tm}${o.small ? `<small>${o.small}</small>` : ""}</span>`}${badge(o.k)}<span class="what"><b>${o.title}</b><span class="s">${o.sub}</span>${o.pill || ""}</span>${CHEV}</button><div class="panel" id="${id}">${o.panel}</div></div>`;
}
// One night on Bravo: new episodes, the After Show, WWHL. Sorted by when they actually air.
function bravoNight(night, o = {}) {
  const items = [];
  for (const e of allEps().filter(e => e[0] === night)) {
    const [, time, k, title, s, sum, , pkurl, mins] = e, t = parseTitle(title), dropped = add(night, 1) <= (o.today || TODAY);
    items.push({ sort: night + " " + (time || "99"), tm: time ? t12(time) : "TBA", k, title: esc(k), sub: esc(t.se + (t.name ? " · " + t.name : "")), pill: st(s),
      panel: `${full(k) ? `<p class="full">${esc(full(k))}</p>` : ""}<p>${sum ? esc(sum) : t.name ? "No summary yet." : "Title not announced yet."}</p>` +
        `<p class="facts">${dmd(night)}${time ? " · " + t12(time) + " ET" : " · time not announced yet"}${mins ? " · " + mins + " min" : ""}${t.extra ? " · " + esc(t.extra) : ""}</p>` +
        `<div class="acts">${dropped ? pkWatch(pkurl || seasonUrl(k, t.se.split(" ")[0]), o.list ? "pko" : "live", `Watch ${k} ${t.se} on Peacock`) : pkComing(seasonUrl(k, t.se.split(" ")[0]), night)}<a class="txt" href="${showHref(k)}">${ICO.list}All episodes</a></div>` });
    const a = D.AFTERSHOWS.find(a => a.show === k && a.on && a.time);
    if (a) items.push({ sort: night + " " + a.time, tm: t12(a.time), small: "online", k, title: esc(k + " After Show"), sub: "Online only · BravoTV.com + YouTube", pkSub: esc(a.title.replace(k + " After Show ", "")), pill: st(a.st),
      panel: `<p class="full">${esc(a.title)}</p><p>${esc(a.note)}</p><p class="facts">${esc(a.when)} ET · ${esc(a.where)} ET</p><div class="acts">${pkComing(a.pkurl, night)}<a class="txt" href="${esc(a.url)}">Watch online</a></div>` });
  }
  const w = wwhlAt(night);
  if (w) items.push({ sort: w.date + " " + w.time, tm: t12(w.time), small: w.late ? "late night" : "", k: "WWHL", title: "WWHL", sub: w.guests ? esc(w.guests) : "Guests not announced yet", pill: guestPill(w),
    panel: `<p class="full">${full("WWHL")}</p><p>${wwhlWhen(night, w)} · Episode ${w.ep}${w.guests && w.gst !== "ok" ? ". Guests are from TV listings; Bravo hasn't confirmed them yet." : ""}</p>` +
      `<div class="acts">${add(night, 1) <= (o.today || TODAY) ? pkWatch(D.WWHL.peacock, o.list ? "pko" : "live", "Watch WWHL on Peacock") : pkComing(D.WWHL.peacock, night)}<a class="txt" href="wwhl.html">${ICO.list}All guests</a></div>` });
  return items.sort((a, b) => a.sort < b.sort ? -1 : 1);
}
// One morning on Peacock: everything that aired the night before drops at 6:00 AM ET.
function peacockDay(day, today) {
  const night = add(day, -1), live = day <= today;
  return bravoNight(night, { today }).map(i => ({ ...i, tm: null, sub: i.pkSub || i.sub,
    pill: live ? `<span class="st ok">✓ Streaming</span>` : i.pill, open: live }));
}
function dayCard(o) {   // o: {title, date, items, now, quietWord, extra}
  if (!o.items.length) return `<article class="day card none${o.now ? " now" : ""}"><header><h3><span class="dn">${o.title}</span><span class="quiet">${o.quietWord || "Nothing new"}</span></h3><span class="date">${o.date}</span></header>${o.extra || ""}</article>`;
  return `<article class="day card${o.now ? " now" : ""}"><header><h3><span class="dn">${o.title}</span>${o.tag || ""}</h3><span class="date">${o.date}</span></header>${o.items.map((i, n) => row({ ...i, open: i.open || (o.open && o.open.includes(n)) })).join("")}${o.extra || ""}</article>`;
}
const dayName = (d, today, pk) => d === today ? (pk ? "Today" : "Tonight") : d === add(today, 1) ? "Tomorrow" : dowl(d);

// ---- page shell ----
const AREAS = [["Tonight", "home.html", "tonight"], ["Extras", "extras.html", "extras"]];
function header(o) {
  const jumps = o.jumps && o.jumps.length ? `<nav class="jumps" aria-label="On this page">${o.jumps.map(j => `<a href="${j[1]}"${j[2] ? ' aria-current="true"' : ""}>${j[0]}</a>`).join("")}</nav>` : "";
  if (o.header === "B") return `<header class="bar"><div class="wrap${o.wide ? " wide" : ""} bar-in"><a class="brand" href="home.html"><i aria-hidden="true"></i>Clubhouse <span class="g w2">${o.area === "extras" ? "Extras" : "Tonight"}</span></a><nav class="area plain" aria-label="Site">${AREAS.map(a => `<a href="${a[1]}"${a[2] === o.area ? ' aria-current="page"' : ""}>${a[0]}</a>`).join("")}</nav>${jumps}</div></header>`;
  return `<header class="bar"><div class="wrap${o.wide ? " wide" : ""} bar-in"><a class="brand" href="home.html" aria-label="Clubhouse Tonight home"><i aria-hidden="true"></i>Clubhouse</a><nav class="area" aria-label="Site">${AREAS.map(a => `<a href="${a[1]}"${a[2] === o.area ? ' aria-current="page"' : ""}>${a[0]}</a>`).join("")}</nav>${o.end ? `<div class="end">${o.end}</div>` : ""}${jumps}</div></header>`;
}
const FOOT = [["Tonight", "home.html"], ["WWHL", "wwhl.html"], ["Extras", "extras.html"], ["Christmas episodes", "christmas.html"], ["iPhone widget", "widget.html"], ["About", "about.html"], ["Holiday schedule", "#"], ["For developers", "#"], ["Privacy", "about.html#privacy"]];
const footer = (o = {}) => `<footer class="foot"><div class="wrap${o.wide ? " wide" : ""}"><nav aria-label="Site links">${FOOT.map(f => `<a href="${f[1]}">${f[0]}</a>`).join("")}</nav>${o.credits || ""}<p>Fan-made. Not affiliated with Bravo, NBCUniversal or Peacock. Show names and trademarks belong to their owners. Episode details are summarized in our own words, with links to official sources.</p><p><b>Designed and built by Brent Unkrich · Vibe coded with Claude</b></p></div></footer>`;
const PAGES = [];
function page(o) {   // o: {file, name, group, title, body, cls, area, jumps, end, wide, header, bare, note}
  PAGES.push({ file: o.file, name: o.name, group: o.group, note: o.note || "" });
  const html = `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>${esc(o.title || o.name)} · v2 design mockup</title>
<meta name="theme-color" content="#f5f5f7" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<link rel="stylesheet" href="ui.css">${o.review ? '\n<link rel="stylesheet" href="review.css">' : ""}
<script src="review.js"></script>
</head><body${o.cls || o.bodyStyle ? ` class="${[o.cls, o.bodyStyle ? "lit" : ""].filter(Boolean).join(" ")}"` : ""}${o.bodyStyle ? ` style="${o.bodyStyle}"` : ""}>
<a class="skip" href="#main">Skip to content</a>
<div class="mesh" aria-hidden="true"></div>
${o.bare ? "" : header(o)}
<main id="main">
${o.body}
</main>
${o.bare ? "" : footer(o)}
<script src="ui.js" defer></script>
</body></html>
`;
  fs.writeFileSync(path.join(OUT, o.file), html);
  return html;
}

const faq = f => { const out = []; for (const m of read(f).matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) { try { for (const it of [].concat(JSON.parse(m[1]))) if (it["@type"] === "FAQPage") for (const q of it.mainEntity) out.push([q.name, q.acceptedAnswer.text]); } catch (e) { } } return out; };
const qa = list => list.map(([q, a]) => `<details class="qa"><summary>${esc(q)}${PLUS}</summary><p>${esc(a)}</p></details>`).join("");
const moreShows = () => `<div class="chips">${[...new Set(D.GRID.flatMap(g => g[1]).map(x => x[1])), "WWHL"].map(k => `<a class="chip" href="${showHref(k)}">${dot(k)}${esc(k)}</a>`).join("")}</div>`;
module.exports = { faq, qa, moreShows, fs, path, ROOT, OUT, read, D, H, TODAY, CLOCK, DOW, DOWL, MON, dt, add, dow, dowl, md, dmd, t12, days, esc, EXTRA, CITY, sh, cvars, badge, dot, full, showHref, hasPage, showLink,
  ST, st, PLAY, CHEV, PLUS, ICO, ic, season, seasonUrl, pkComing, pkWatch, parseTitle, allEps, wwhlAt, wwhlWhen, guestPill, row, bravoNight, peacockDay, dayCard, dayName, header, footer, page, PAGES };
