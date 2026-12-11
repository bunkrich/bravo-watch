"use strict";
/* Draws the Extras pages v2 builds (PLAN 8, Phase 4A): the hub, the Iconic page, the Christmas guide, the RHOBH
   Season 1 episode guide and Trip Atlas. Each is a template in src/pages/extras/ filled in here, on the shared bar,
   footer and stylesheet (src/build/page.js), plus /assets/extras.css. src/build/extras.py works out what each page
   says, from data/extras/ through scripts/extras/bundle.py (main's rules, unchanged), and hands it over as JSON.
   No browser is needed and no clock is read here. If anything throws, the build stops and nothing is published.

   From a shell:  node src/build/extras.js   with {"build": ..., "hub": {...}, "iconic": {...}, "christmas": {...},
                  "episodes": {...}, "trips": {...}} on stdin; prints {"<file>": "<html>", ...}.

   Every page carries the share tags and the site's script, which loads the analytics on the live hostname (checks
   N06, N07). A Peacock link reports the event "peacock" and a source link "source", two of the site's 19 (N08). */
const fs = require("fs"), path = require("path");
const page = require("./page.js"), assets = require("./assets.js"), pages = require("./pages.js");

const DIR = path.join(__dirname, "..", "pages", "extras");
const read = n => fs.readFileSync(path.join(DIR, n), "utf8");
const tpl = n => read(n).replace(/<!--[\s\S]*?-->\n?/g, "");
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const script = f => assets.js(read(f)).trim();
const SHOWS = JSON.parse(read("shows.json"));
const CHEV = '<svg class="chev" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 7.5l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const PLUS = '<svg class="plus" viewBox="0 0 18 18" aria-hidden="true"><path d="M9 3v12M3 9h12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
const PLAY = '<svg width="10" height="10" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 1.8v8.4L10 6z" fill="currentColor"/></svg>';

/** A show's two colours as the custom properties every component reads. A show with no colours stops the build. */
function cv(key) {
  const s = SHOWS[key];
  if (!Array.isArray(s)) throw new Error(`src/pages/extras/shows.json has no colours for the show "${key}"`);
  return `--c1:${s[1]};--c2:${s[2]}`;
}
const dot = key => `<i class="dot" style="${cv(key)}" aria-hidden="true"></i>`;
const badge = key => { const c = SHOWS[key] && SHOWS[key][0]; cv(key); return `<span class="badge${c.length > 3 ? " b4" : ""}" style="${cv(key)}" aria-hidden="true">${esc(c)}</span>`; };

/* The Extras pages, in the order the bar lists them. */
const NAV = [["All Extras", "/extras/", "hub"], ["Watch guide", "/extras/watch/", "watch"], ["Christmas", "/extras/watch/christmas/", "christmas"],
  ["Trips", "/extras/trips/", "trips"], ["Iconic", "/extras/iconic/", "iconic"], ["Episodes", "/extras/episodes/rhobh/season-1/", "episodes"]];
const header = cur => page.header({ area: "extras", jumps: NAV.map(n => [n[0], n[1], n[2] === cur]), jumpsLabel: "Clubhouse Extras" });

/** The <head>: the shared one every public v2 page has (src/build/pages.js), then what an Extras page adds. */
function head(build, p) {
  const more = `<link rel="stylesheet" href="/assets/extras.css?v=${build}">\n${p.more || ""}`;
  return pages.head({ build, slug: p.slug, title: p.title, og: p.title, desc: p.desc, ogdesc: p.desc }).replace("</head>", more + "</head>");
}
const shell = (build, cur, p) => ({ head: head(build, p), header: header(cur), footer: page.footer() });

/* ------------------------------------------------------------------------------------------------- the hub */
function hub(o) {
  const h = o.hub;
  const tile = (k, v, s) => `<div class="tile card"><div class="k">${k}</div><div class="v">${v}</div><div class="s">${s}</div></div>`;
  const tool = (href, em, k, name, words, go) => `<a class="tool card" href="${href}"><span class="em" aria-hidden="true">${em}</span><span class="k">${esc(k)}</span><h3>${name}</h3><p>${words}</p><span class="go">${go}</span></a>`;
  const checked = h.checked
    ? `<p class="checked" data-checked="${esc(h.checked)}" data-stale="${h.stale_after}">Data checked ${esc(h.checked_long)}</p>`
    : '<p class="checked old">Weekly data check: not run yet</p>';
  const out = page.fill(tpl("hub.html"), Object.assign(shell(o.build, "hub", {
    slug: "extras/", title: "Clubhouse Extras: Real Housewives Watch Guide, Trip Map & More",
    desc: "Everything between episodes: where to start each Real Housewives franchise, every cast trip on a map, the Christmas episodes ranked, and episode-by-episode fun facts.",
  }), {
    tiles: tile("Episodes counted", h.episodes_fmt, `${h.franchises} US franchises`) + tile("Hours of Housewives", h.hours_fmt, "streaming, no ads") +
      tile("Cast trips mapped", h.trips_fmt, `${h.trips_confirmed} confirmed`) + tile("Holiday episodes", h.holiday, `${h.holiday_franchises} franchises`),
    checked, picks: h.picks,
    tools: tool("/extras/watch/", "🗓️", `${h.franchises} franchises · ${h.episodes_fmt} episodes`, "Watch guide", "Where to start each city, how long it all takes, and the night you'd finish at your pace.", "Plan a binge →") +
      tool("/extras/watch/christmas/", "🎄", `${h.holiday} episodes · ${h.picks} to start with`, "Christmas episodes", `The ${h.picks_word} best holiday episodes, each with a Peacock link, plus all ${h.holiday} ranked.`, "See the picks →") +
      tool("/extras/trips/", "✈️", `${h.trips_fmt} trips · ${h.countries} countries`, "Trip Atlas", "Every cast trip on one map, from Scary Island to Santorini, each with its source.", "Open the map →") +
      tool("/extras/episodes/rhobh/season-1/", "🃏", h.card_label, "Episode cards", "Where they went, the drama in two sentences, and sourced fun facts for every episode.", "Start with Season 1 →"),
    rail: h.iconic.map(i => `<a class="mini card" href="${esc(i.href)}"><span class="k">${dot(i.key)}${esc(i.short)} · S${i.season} E${i.number} · ${i.year}</span><h3>${esc(i.title)}</h3><p>${esc(i.why)}</p><span class="star">Iconic</span></a>`).join(""),
    script: script("hub.js"),
  }));
  /* the words the banner changes to after Christmas Day ride along on the section, so the script holds no numbers */
  return out.replace('<section class="band" id="season">', `<section class="band" id="season" data-after="${h.holiday} holiday episodes, ranked, for the week between Christmas and New Year’s.">`);
}

/* ---------------------------------------------------------------------------------------------- Iconic episodes */
function iconic(o) {
  const x = o.iconic;
  const item = i => `<li class="mini card"><p class="k">${esc(i.code)} · ${i.year} <span class="star">Iconic</span></p><h3>${esc(i.title)}</h3><p>${esc(i.why)}</p><p class="go">${i.links.map(l => `<a href="${esc(l[0])}">${esc(l[1])}</a>`).join(" · ")}</p></li>`;
  return page.fill(tpl("iconic.html"), Object.assign(shell(o.build, "iconic", {
    slug: "extras/iconic/", title: "Iconic Real Housewives Episodes, Every Franchise",
    desc: "The Real Housewives episodes fans still quote, grouped by franchise: what happens, why it matters, and where each one sits in the watch guide.",
  }), {
    count: x.count, franchises: x.franchises,
    groups: x.groups.map(g => `<section class="band" aria-labelledby="ic-${g.key}"><div class="wrap"><h2 class="sec" id="ic-${g.key}">${dot(g.key)}<a class="shl" href="/extras/watch/${g.key}/">${esc(g.short)}</a> <span class="cnt">${g.items.length}</span></h2><ul class="icgrid">${g.items.map(item).join("")}</ul></div></section>`).join("\n"),
  }));
}

/* -------------------------------------------------------------------------------------------- the Christmas guide */
function christmas(o) {
  const x = o.christmas;
  const pick = r => {
    const act = r.watch ? `<div class="acts"><a class="pk pko" href="${esc(r.watch)}" aria-label="${esc(r.label)}" data-track="peacock">${PLAY}Watch on Peacock</a></div>` : "";
    return `<article class="pick card" id="pick-${r.rank}" style="${cv(r.key)}"><span class="no" aria-hidden="true">${String(r.rank).padStart(2, "0")}</span><div class="ph">${badge(r.key)}<p class="k"><span>${esc(r.short)} · Season ${r.season}, Episode ${r.number}</span><span>First aired ${esc(r.aired_long)}</span></p></div>` +
      `<h3>${esc(r.title)}</h3><p class="blurb">${esc(r.blurb)}</p>${act}<p class="srcs">Sources: ${r.sources.map(s => `<a href="${esc(s[0])}" data-track="source">${esc(s[1])}</a>`).join(" · ")}</p></article>`;
  };
  const row = r => `<li><b>${r.rank}</b><div><h3>${esc(r.title)}</h3><p class="k">${dot(r.key)}${esc(r.short)} · S${r.season} E${r.number} · ${esc(r.holiday)} · ${r.year}</p><p>${esc(r.hook)}</p></div></li>`;
  const ld = { "@context": "https://schema.org", "@type": "FAQPage", mainEntity: x.faq.map(q => ({ "@type": "Question", name: q.q, acceptedAnswer: { "@type": "Answer", text: q.a } })) };
  return page.fill(tpl("christmas.html"), Object.assign(shell(o.build, "christmas", {
    slug: "extras/watch/christmas/", title: `Real Housewives Christmas Episodes: ${x.picks.length} to Watch, Plus All ${x.count}`,
    desc: `The eight best Real Housewives Christmas episodes, each with what happens and a link to watch it on Peacock, plus every holiday episode across ${x.franchises} franchises.`,
    more: `<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, "\\u003c")}</script>\n`,
  }), {
    picks: x.picks.map(pick).join("\n"), count: x.count, chev: CHEV, rows: x.rows.map(row).join(""),
    faq: x.faq.map(q => `<details class="qa"><summary>${esc(q.q)}${PLUS}</summary><p>${esc(q.a)}</p></details>`).join(""),
  }));
}

/* ----------------------------------------------------------------------------------- the RHOBH Season 1 episode guide */
const KIND = { episode: "", reunion: "Reunion", special: "Special" }, KCLS = { reunion: "re", special: "sp" };
function episodes(o) {
  /* the page is close to its 12,000 bytes (N01), so words between tags are escaped as text needs (& < >) and no more */
  const t = x => String(x).replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
  const D = o.episodes, S = D.season, E = D.episodes, key = "rhobh";
  const top = E.reduce((a, b) => (b.viewersM > a.viewersM ? b : a));
  const src = ids => (ids || []).map(id => D.sources[id]).filter(Boolean).map(s => `<a href="${esc(s.url)}">${t(s.publisher)}</a>`).join(", ");   // plain links: the site's script counts a tap on one as "outbound"
  const st = s => (s && s !== "confirmed" ? ` <span class="st${s === "unconfirmed" || s === "conflict" ? " chk" : ""}" title="${esc(D.statusKey[s] || "")}">${esc(s === "cast claim" ? "says" : s)}</span>` : "");
  const city = e => { const l = e.locations.find(x => ["city", "state", "region"].includes(x.kind)); return l ? l.name.replace(/, [A-Z]{2}( area)?$/, "").replace(" area", "") : (e.type === "special" ? "Archive" : "Studio"); };
  const tile = (k, v, s) => `<div class="tile card"><div class="k">${k}</div><div class="v">${v}</div><div class="s">${s}</div></div>`;
  /* the chart: one bar an episode, each with its number in words. Plain HTML, so it needs no script. The bars are
     not links: 17 of them on a phone are 14 px wide each, too small to tap (the episode list is right below). */
  const max = 3;
  const svg = `<div class="vbars" role="group" aria-label="Viewers per episode in millions, rising from ${E[0].viewersM} to a ${top.viewersM} million peak at episode ${top.e}"><span aria-hidden="true"><span class="gl" style="--h:.333">1M</span><span class="gl" style="--h:.667">2M</span><span class="gl" style="--h:1">3M</span></span>` +
    E.map(e => `<span role="img" class="b${KCLS[e.type] ? " " + KCLS[e.type] : ""}" style="--h:${(e.viewersM / max).toFixed(2).replace(/^0/, "")}" aria-label="Episode ${e.e}: ${e.viewersM} million viewers">${e === top ? `<b aria-hidden="true">${e.viewersM}M</b>` : ""}<i></i>${e.e}</span>`).join("") + "</div>";
  const ep = e => {
    const tags = (KIND[e.type] ? `<span class="tag">${KIND[e.type]}</span>` : "") + (D.iconic[e.e] ? '<span class="star">Iconic</span>' : "");
    const places = e.locations.length
      ? `<ul class="places">${e.locations.map(l => `<li><b>${t(l.name)}${st(l.status)}</b><small>${t(l.note)}</small><p class="srcs">${src(l.src)}</p></li>`).join("")}</ul>`
      : '<p class="k">No filming locations for this one: it is clips and unseen footage.</p>';
    return `<details class="fold card epc" id="e${e.e}" data-track="section_open"><summary><b class="n">${e.e}</b><span class="w"><b>${t(e.title)}</b>${tags}<span>${esc(e.aired_fmt)} · ${esc(city(e))}</span><span class="log">${t(e.logline)}</span></span></summary><div class="in">` +
      `<div class="full"><p class="k">S${e.s} E${e.e}${KIND[e.type] ? " · " + KIND[e.type] : ""} · aired ${esc(e.aired_fmt)} · ${e.viewersM}M viewers</p>${D.iconic[e.e] ? `<p class="k">${t(D.iconic[e.e])}</p>` : ""}` +
      `<p class="acts"><a class="pk pko" href="${esc(e.peacock)}" data-track="peacock" aria-label="${e.peacockEpisode ? "Watch on Peacock: episode" : "Season on Peacock: the season of episode"} ${e.e}">${e.peacockEpisode ? PLAY + "Watch on Peacock ↗" : "Season on Peacock ↗"}</a><a class="txt" href="${esc(e.tvmaze)}">TVmaze listing ↗</a></p></div>` +
      `<div><h3>The drama</h3><p class="drama">${t(e.drama)}</p><p class="srcs">Sources: ${src(e.dramaSrc)}</p><h3>Fun facts</h3><ol class="fl">${e.facts.map(x => `<li>${t(x.text)}${st(x.status)}<p class="srcs">${src(x.src)}</p></li>`).join("")}</ol></div>` +
      `<div><h3>Where they went</h3>${places}<h3>Featuring</h3><ul class="people">${e.cast.map(c => `<li>${t(c)}</li>`).join("")}</ul>` +
      (e.guests.length ? `<h3>Also on screen</h3><ul class="people">${e.guests.map(c => `<li>${t(c)}</li>`).join("")}</ul>` : "") + (e.castNote ? `<p class="srcs">${t(e.castNote)}</p>` : "") + "</div></div></details>";
  };
  return page.fill(tpl("episodes.html"), Object.assign(shell(o.build, "episodes", {
    slug: "extras/episodes/rhobh/season-1/", title: "RHOBH Season 1 Episode Guide: Every Episode, Places, Fun Facts",
    desc: "All 17 episodes of The Real Housewives of Beverly Hills Season 1: where they went, the drama in two sentences, and sourced fun facts for each one.",
  }), {
    lit: cv(key) + `;--mesh1:${SHOWS[key][1]};--mesh2:${SHOWS[key][2]}`, years: esc(S.years),
    tiles: tile("Episodes", S.episodes, `${S.regular} + reunion + specials`) + tile("Aired", esc(S.years.replace("-", "–")), `Premiered ${esc(S.premiere_fmt)}`) +
      tile("Places", S.locations.length, "Sacramento to New York") + tile("Peak audience", `${top.viewersM}M`, `Episode ${top.e}, the finale`),
    chart_head: `From ${E[0].viewersM}M at the premiere to ${top.viewersM}M for the finale.`, chart: svg,
    episodes: E.map(ep).join("\n"),
    badges: Object.keys(D.statusKey).filter(k => k !== "confirmed").map(k => `<span>${st(k).trim()} ${esc(D.statusKey[k])}</span>`).join(""),
    cast: esc(S.cast.join(", ")), friends: esc(S.friends.join(", ")), filmed: esc(S.filmed), peacock: esc(S.peacock),
    script: script("episodes.js"),
  }));
}

/* ----------------------------------------------------------------------------------------------------- Trip Atlas */
function trips(o) {
  const t = o.trips;
  return page.fill(tpl("trips.html"), Object.assign(shell(o.build, "trips", {
    slug: "extras/trips/", title: "Real Housewives Trip Map: Every Cast Trip on One Map",
    desc: `Every Real Housewives cast trip we could pin, from Scary Island to Santorini: ${t.total} trips across ${t.shows} shows on one map, with sources, filters and charts.`,
  }), {
    trips: t.trips, shows: t.shows, countries: t.countries, pins: t.pins, venues: `${t.venues} named venues, the rest towns`,
    hidden: t.hidden ? `${t.hidden} unverified ${t.hidden === 1 ? "pin" : "pins"} hidden` : "",
    showsjson: JSON.stringify(Object.fromEntries(t.keys.map(k => { cv(k[1]); return [k[0], [SHOWS[k[1]][1], SHOWS[k[1]][2]]]; }))).replace(/</g, "\\u003c"),
    build: o.build,
  }));
}

const PAGES = {
  "extras/index.html": hub, "extras/iconic/index.html": iconic, "extras/watch/christmas/index.html": christmas,
  "extras/episodes/rhobh/season-1/index.html": episodes, "extras/trips/index.html": trips,
};

/** Every page, by file. A page that cannot be drawn throws, and the build stops. */
function render(o) {
  if (!/^[0-9a-f]{12}$/.test(o.build || "")) throw new Error("the Extras pages were given no build ID");
  const out = {};
  for (const f of Object.keys(PAGES)) out[f] = PAGES[f](o);
  return out;
}

if (require.main === module) process.stdout.write(JSON.stringify(render(JSON.parse(fs.readFileSync(0, "utf8")))));

module.exports = { render, PAGES, NAV, SHOWS };
