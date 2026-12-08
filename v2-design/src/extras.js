// Extras screens: the hub, the Christmas guide, Trip Atlas. Copy and facts come from the Extras sources as they are today.
const L = require("./lib");
const { esc, st, dot, PLUS, CHEV } = L;
const JUMPS = cur => [["All Extras", "extras.html"], ["Watch guide", "#"], ["Christmas", "christmas.html"], ["Trips", "trips.html"], ["Episodes", "#"]].map(j => [j[0], j[1], j[0] === cur]);
const all = (s, re) => [...s.matchAll(re)].map(m => m.slice(1));
const noDot = s => s.replace(/\.$/, "");
const KEY = c => ({ "New Jersey": "RHONJ", "New York City": "RHONY", "New York": "RHONY", "Atlanta": "RHOA", "Potomac": "RHOP", "Orange County": "RHOC", "Beverly Hills": "RHOBH", "Salt Lake City": "RHOSLC", "Miami": "RHOM", "Dallas": "RHOD" })[c];

function hub() {
  const s = L.read("extras/src/hub.html");
  const tiles = all(s, /<div class="tile glass"><div class="k">(.*?)<\/div><div class="v"[^>]*>(.*?)<\/div><div class="s">(.*?)<\/div><\/div>/g);
  const tools = all(s, /<a class="card glass tool[^"]*" href="(.*?)"><span class="ic"[^>]*>(.*?)<\/span><span class="stat">(.*?)<\/span><h3>(.*?)<\/h3><p>(.*?)<\/p><span class="go">(.*?)<\/span><\/a>/g);
  const iconic = all(s, /<a class="card glass" href="[^"]*"><span class="code">(.*?)<\/span><h3>(.*?)<\/h3><p>(.*?)<\/p>/g);
  const lede = s.match(/<p class="lede">(.*?)<\/p>/)[1], season = s.match(/<a class="season glass"[^>]*><span><b>(.*?)<\/b><span class="s">(.*?)<\/span><\/span><span class="btn">(.*?)<\/span>/);
  const href = u => /christmas/.test(u) ? "christmas.html" : /trips/.test(u) ? "trips.html" : "#";
  const body = `<header class="hero wrap"><p class="eyebrow">From Clubhouse Tonight</p><h1>Clubhouse <span class="g">Extras</span></h1><p class="lede">${lede}</p></header>
<div class="wrap"><div class="tiles">${tiles.map(t => `<div class="tile card"><div class="k">${t[0]}</div><div class="v">${t[1]}</div><div class="s">${t[2]}</div></div>`).join("")}</div></div>
<section class="band"><div class="wrap"><a class="banner" href="christmas.html"><h2>${season[1]}</h2><p>${season[2]}</p><span class="btn">${season[3]}</span></a></div></section>
<section class="band"><div class="wrap"><h2 class="sec">The tools</h2><p class="sub">Four ways in. Every one works on your phone and remembers your choices.</p>
<div class="tools">${tools.map(t => `<a class="tool card" href="${href(t[0])}"><span class="em" aria-hidden="true">${t[1]}</span><span class="k">${t[2]}</span><h3>${t[3]}</h3><p>${t[4]}</p><span class="go">${t[5]}</span></a>`).join("")}</div></div></section>
<section class="band"><div class="wrap"><h2 class="sec">Iconic episodes</h2><p class="sub">The ones fans still quote. A star means iconic, everywhere in Extras.</p>
<div class="hscroll">${iconic.map(i => `<a class="mini card" href="christmas.html"><span class="k">${dot(KEY(i[0].split(" · ")[0]))} ${i[0]}</span><h3>${i[1]}</h3><p>${i[2]}</p><span class="star">Iconic</span></a>`).join("")}</div></div></section>`;
  L.page({ file: "extras.html", name: "Extras hub", group: "Extras", title: "Clubhouse Extras", area: "extras", jumps: JUMPS("All Extras"), body, note: "Same bar, cards and type as the schedule. The star chip is brand pink now, not gold." });
}

function christmas() {
  const s = L.read("extras/src/christmas.html");
  const picks = all(s, /<article class="pick glass rv" id="pick-\d+">\s*<div class="pick-top"><span class="pick-n"[^>]*>(\d+)<\/span><p class="pick-meta"><i style="background:var\(--fr-(\w+)\)"[^>]*><\/i>(.*?)<span class="sep"> · <\/span><span class="aired">(.*?)<\/span><\/p><\/div>\s*<h3>(.*?)<\/h3>\s*<p class="pick-b">(.*?)<\/p>\s*<div class="pick-foot"><a class="pkw" href="(.*?)" aria-label="(.*?)">[\s\S]*?<\/a><p class="src">Sources: (.*?)<\/p>/g);
  const list = all(s, /<li><span class="n">(\d+)<\/span><div><b>(.*?)<\/b><span class="m">(.*?)<\/span><span class="d">(.*?)<\/span><\/div><\/li>/g);
  const head = s.match(/<header[\s\S]*?<\/header>/)[0], h1 = head.match(/<h1>([\s\S]*?)<\/h1>/)[1].replace(/<[^>]+>/g, ""), lede = head.match(/<p class="lede">([\s\S]*?)<\/p>/)[1], eye = head.match(/<p class="eyebrow">([\s\S]*?)<\/p>/)[1];
  const words = noDot(h1.trim()).split(" "), last = words.pop();
  const body = `<header class="hero wrap"><p class="eyebrow">${eye}</p><h1>${words.join(" ")} <span class="g">${last}</span></h1><p class="lede">${lede}</p></header>
<section class="band" aria-label="The eight to start with"><div class="wrap read"><div class="picks">${picks.map(p => `<article class="pick card" id="pick-${+p[0]}" style="${L.cvars(p[1].toUpperCase())}"><span class="no" aria-hidden="true">${p[0]}</span><div class="ph">${L.badge(p[1].toUpperCase())}<p class="k"><span>${p[2]}</span><span>${p[3]}</span></p></div><h3>${p[4]}</h3><p class="blurb">${p[5]}</p><div class="acts"><a class="pk pko" href="${p[6]}" aria-label="${p[7]}">${L.PLAY}Watch on Peacock</a></div><p class="srcs">Sources: ${p[8]}</p></article>`).join("")}</div></div></section>
<section class="band" id="all"><div class="wrap read"><details class="fold card"><summary><span class="ic" aria-hidden="true">🎄</span><span><b>All ${list.length} holiday episodes</b><span>Every Christmas, holiday party and New Year’s episode, ranked.</span></span>${CHEV}</summary><div class="in"><ol class="rank">${list.map(i => `<li><b>${i[0]}</b><div><h4>${i[1]}</h4><p class="k">${KEY(i[2].split(" · ")[0]) ? dot(KEY(i[2].split(" · ")[0])) + " " : ""}${i[2]}</p><p>${i[3]}</p></div></li>`).join("")}</ol></div></details></div></section>
<section class="band"><div class="wrap read"><div class="pad card"><h2>Quick Answers</h2>${L.qa(L.faq("extras/watch/christmas/index.html"))}</div></div></section>
<section class="band"><div class="wrap read"><h2 class="sec" style="font-size:22px">Keep going</h2><div class="chips" style="margin-top:12px"><a class="chip" href="extras.html">All Extras</a><a class="chip" href="trips.html">Trip Atlas</a><a class="chip" href="#">Watch guide</a><a class="chip" href="home.html">Tonight on Bravo</a></div></div></section>`;
  L.page({ file: "christmas.html", name: "Christmas guide", group: "Extras", title: "Housewives Christmas episodes", area: "extras", cls: "holiday", jumps: JUMPS("Christmas"), body, credits: "", note: "Editorial template: one reading column, big numbers, one Peacock action per pick. Red and green come from a preset, not new components." });
  return { picks: picks.length, ranked: list.length };
}

// ---- Trip Atlas: a drawn map (the real page keeps loading world.json after first paint) ----
const W = 1000, LAT1 = 76, LAT0 = -57, Hh = Math.round((LAT1 - LAT0) / 360 * W);
const px = (lng, lat) => [(lng + 180) / 360 * W, (LAT1 - lat) / 360 * W];
function worldPath() {
  const g = JSON.parse(L.read("extras/data/world.json")); let d = "";
  for (const f of g.features) {
    const polys = f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates;
    for (const poly of polys) for (const ring of poly) {
      const pts = []; let last = null;
      for (const c of ring) { if (c[1] < LAT0 - 4) continue; const p = px(c[0], c[1]); if (!last || Math.hypot(p[0] - last[0], p[1] - last[1]) > 1.6) { pts.push(p); last = p; } }
      if (pts.length < 4) continue;
      const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]); if ((Math.max(...xs) - Math.min(...xs)) * (Math.max(...ys) - Math.min(...ys)) < 6) continue;
      d += "M" + pts.map(p => p[0].toFixed(1) + " " + p[1].toFixed(1)).join("L") + "Z";
    }
  }
  return d;
}
// Pins the Extras build note calls doubtful. v2 flags them unverified and hides them by default (R-12).
const DOUBT = [["RHOA", 6, /mexico/i], ["RHONY", 9, /mexico|tequila/i], ["RHONY", 6, /montana|missoula/i], ["RHOC", 6, /seattle/i]];
function trips() {
  const T = JSON.parse(L.read("extras/data/trips.json")).trips, src = L.read("extras/src/trips.html");
  const conf = T.filter(t => t.status === "confirmed"), hidden = [];
  const pins = [];
  for (const t of conf) for (const sp of t.stops) {
    if (DOUBT.some(d => d[0] === t.franchise && d[1] === t.season && (d[2].test(t.destination) || d[2].test(sp.name)))) { hidden.push(`${t.franchise} S${t.season} ${sp.name}`); continue; }
    pins.push({ t, sp });
  }
  const shows = [...new Set(conf.map(t => t.franchise))], countries = new Set(conf.map(t => t.country));
  const sel = conf.find(t => t.franchise === "RHOSLC" && /Bermuda/.test(t.destination));
  const by = k => { const m = {}; conf.forEach(t => { const v = k(t); if (v) m[v] = (m[v] || 0) + 1; }); return Object.entries(m).sort((a, b) => b[1] - a[1]); };
  const fr = by(t => t.franchise), abroad = by(t => t.country === "USA" ? "" : t.country).slice(0, 6);
  const bars = (rows, lab) => `<ul>${rows.map(r => `<li><span>${lab(r[0])}</span><i class="bar" style="--w:${Math.round(r[1] / rows[0][1] * 100)}%"></i><b>${r[1]}</b></li>`).join("")}</ul>`;
  const newest = [...conf].sort((a, b) => b.year - a.year || b.season - a.season).slice(0, 6);
  const tripCard = (t, big) => `<article class="trip card"><p class="fr">${dot(t.franchise)}${L.CITY[t.franchise]} · Season ${t.season} · ${t.year}</p><${big ? "h3" : "h4"}>${esc(t.destination)}</${big ? "h3" : "h4"}><p class="hook">${esc(t.hook)}</p>${big ? `<ul class="stops">${t.stops.map(s => `<li><span>${esc(s.name)}<small>${s.precision === "venue" ? "Named venue" : "Town or region"}</small></span>${st(s.status === "confirmed" ? "ok" : "chk")}</li>`).join("")}</ul>` : ""}<p class="meta"><span>${t.stops.length} ${t.stops.length === 1 ? "stop" : "stops"}${t.episodes ? " · " + esc(t.episodes) : ""}</span><a class="txt" href="${esc(t.source)}">Source</a></p></article>`;
  const lede = src.match(/<p class="lede">([\s\S]*?)<\/p>/)[1];
  const svg = `<svg viewBox="0 0 ${W} ${Hh}" role="img" aria-label="World map with ${pins.length} pins. Every pin is also in the list below."><path class="land" d="${worldPath()}"/>${pins.map(p => { const [x, y] = px(p.sp.lng, p.sp.lat), k = L.sh(p.t.franchise); return `<circle class="pin${p.t === sel ? " sel" : ""}" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${p.t === sel ? 5.5 : 3.6}" style="fill:${k[1]};stroke:${k[2]}"><title>${esc(p.sp.name)} · ${p.t.franchise} S${p.t.season}</title></circle>`; }).join("")}</svg>`;
  const body = `<div class="wrap top"><p class="eyebrow">Clubhouse Extras · Trip Atlas</p><h1 class="title">Where the Housewives <span class="g">went</span></h1><p class="lede">${noDot(lede.split(". ")[0])}. One source per trip, linked.</p></div>
<div class="wrap"><div class="tiles"><div class="tile card"><div class="k">Trips</div><div class="v">${conf.length}</div><div class="s">across ${shows.length} shows</div></div><div class="tile card"><div class="k">Countries</div><div class="v">${countries.size}</div><div class="s">US territories count as US</div></div><div class="tile card"><div class="k">Pins</div><div class="v">${pins.length}</div><div class="s">${hidden.length} under review, hidden</div></div><div class="tile card"><div class="k">Confirmed</div><div class="v">100%</div><div class="s">of the trips in view</div></div></div></div>
<section class="band"><div class="wrap"><div class="filters card"><div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center"><div class="seg" role="group" aria-label="Which trips"><button type="button" data-pick aria-pressed="true">Confirmed</button><button type="button" data-pick aria-pressed="false">+ Unverified</button></div><label style="flex:1 1 220px"><span class="sr">Search trips</span><input class="inp" type="search" placeholder="Search a place or a show"></label></div>
<div class="chips scroll" role="group" aria-label="Show"><button class="chip" type="button" data-pick aria-pressed="true">All shows</button>${shows.map(k => `<button class="chip" type="button" data-pick aria-pressed="false">${dot(k)}${L.CITY[k]}</button>`).join("")}</div></div></div></section>
<section class="band"><div class="wrap"><h2 class="sec">The atlas</h2><p class="sub">Tap a pin to open the trip; drag to move, pinch or scroll to zoom. Every pin is also in the list further down.</p>
<div class="cols" style="margin-top:14px"><div><div class="atlas card">${svg}<div class="zoom"><button type="button" aria-label="Zoom in">+</button><button type="button" aria-label="Zoom out">−</button><button type="button" aria-label="Show the whole map">⤢</button></div><p class="credit">Shapes: Natural Earth</p></div><p class="legend"><span>Each pin wears its show's colour:</span>${shows.map(k => `<span>${dot(k)}${L.sh(k)[0]}</span>`).join("")}</p></div>
<div>${tripCard(sel, 1)}</div></div></div></section>
<section class="band"><div class="wrap"><h2 class="sec">By the numbers</h2><p class="sub">Every chart follows the filters above, so you can compare one franchise against the rest.</p>
<div class="grid2" style="margin-top:14px"><div class="bars card"><p class="k">Trips by franchise</p><h3>${L.CITY[fr[0][0]]} travels most</h3>${bars(fr, k => dot(k) + L.CITY[k])}</div><div class="bars card"><p class="k">Favorite countries abroad</p><h3>${esc(abroad[0][0])} leads</h3>${bars(abroad, c => esc(c))}</div></div></div></section>
<section class="band"><div class="wrap"><h2 class="sec">All trips</h2><p class="sub">Newest first.</p><div class="grid2 grid3" style="margin-top:14px">${newest.map(t => tripCard(t)).join("")}</div><p style="margin-top:16px;text-align:center"><button class="btn" type="button">Show all ${conf.length} trips</button></p></div></section>`;
  L.page({ file: "trips.html", name: "Trip Atlas", group: "Extras", title: "Trip Atlas", area: "extras", jumps: JUMPS("Trips"), body,
    credits: `<p>Country shapes: <a href="https://www.naturalearthdata.com/">Natural Earth</a> (public domain). Confirmed means a season guide or article names the trip. Town and region pins sit on the town, never on a home. Public places only.</p>`,
    note: "Pins use each show's schedule colour. The mockup map is a still drawing: zoom and pan are not wired." });
  return { trips: conf.length, countries: countries.size, pins: pins.length, hidden };
}
module.exports = function () { hub(); const c = christmas(), t = trips(); console.log("christmas", JSON.stringify(c), "trips", JSON.stringify(t)); };
