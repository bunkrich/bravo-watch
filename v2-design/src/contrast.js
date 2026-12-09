// WCAG 2.x contrast for the mockups, worked out from the tokens in ui.css when the pages are built.
// Cards are see-through, so text on a card can sit over the brightest part of the glow. Each pair is therefore
// measured over the plain page AND over every glow colour at its full strength (the default glow, the Peacock
// view, the Christmas page, every show's two colours on its own page), and the lowest ratio is the one reported.
const hex = h => { h = h.replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
const parse = c => { c = String(c).trim(); if (c[0] === "#") return [...hex(c), 1]; const m = c.match(/rgba?\(([^)]+)\)/); if (!m) throw new Error("not a plain colour: " + c); const p = m[1].split(",").map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
const over = (top, bot) => { const a = top[3]; return [0, 1, 2].map(i => top[i] * a + bot[i] * (1 - a)).concat(1); };
const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
const pct = s => parseFloat(s) / 100;

// One theme's surfaces. t: that theme's tokens; shows: [[code, bright colour, deep colour]]; hol: the Christmas page's accents.
function theme(t, shows, hol) {
  const bg = parse(t.bg), washes = list => [bg, ...list.filter(([c, w]) => c && w).map(([c, w]) => over([...hex(c), pct(w)], bg))];
  const all = washes([[t.mesh1, t.w1], [t.mesh2, t.w2], [t.mesh3, t.w3], [t.pkm1, t.pkw], [t.pkm2, t.pkw], [t.pkm3, t.pkw], [t.hm1, t.hw], [t.hm2, t.hw],
    ...shows.flatMap(([, c1, c2]) => [[c1, t.lw1], [c2, t.lw2]]), ["#00a7a0", t.lw2]]);   // the last one is the beta page's fourth colour
  const xmas = washes([[t.hm1, t.hw], [t.hm2, t.hw]]);
  const card = parse(t.card), now = parse(t.now1);
  const page = b => b, onCard = b => over(card, b), onNow = b => over(now, over(card, b));
  return {
    t, hol, page, onCard, onNow, xmas,
    pill: col => b => over(parse(col), onNow(b)),                       // a pill sits on a card; the Tonight card is the brighter one
    tint: (col, a) => b => over([...parse(col).slice(0, 3), a], onCard(b)),
    min: (fg, surf, backs) => Math.min(...(backs || all).map(b => { const s = surf(b); return ratio(over(parse(fg), s), s); })),
    flat: (fg, bgc) => ratio(parse(fg), parse(bgc)),
  };
}

// LT, DK: light and dark tokens. Returns [{ what, need, l, d }] in reading order.
function check(LT, DK, shows) {
  const A = theme(LT, shows, { accent: "#b3122b", accent2: "#a3147a" }), B = theme(DK, shows, { accent: "#ff6a7c", accent2: "#ff8ad8" }), rows = [];
  const add = (what, need, f) => rows.push({ what, need, l: f(A), d: f(B) });
  add("Main text on the page", 4.5, x => x.min(x.t.ink, x.page));
  add("Second-line text on the page", 4.5, x => x.min(x.t.mute, x.page));
  add("Fine print on the page (footer, notes)", 4.5, x => x.min(x.t.faint, x.page));
  add("Main text on a card", 4.5, x => x.min(x.t.ink, x.onCard));
  add("Second-line text on a card (episode, guests)", 4.5, x => x.min(x.t.mute, x.onCard));
  add("Fine print on a card", 4.5, x => x.min(x.t.faint, x.onCard));
  add("Air time on a day card", 4.5, x => x.min(x.t.time, x.onCard));
  add("Air time on the Tonight card", 4.5, x => x.min(x.t.time, x.onNow));
  add("Second-line text on the Tonight card", 4.5, x => x.min(x.t.mute, x.onNow));
  add("Text link on a card (All episodes, All guests)", 4.5, x => x.min(x.t.link, x.onCard));
  add("Text link on the Tonight card", 4.5, x => x.min(x.t.link, x.onNow));
  add("Day name on a card (large text)", 3, x => x.min(x.t.dn, x.onCard));
  add("Tonight heading, pink end (large text)", 3, x => x.min(x.t.accent, x.onNow));
  add("Tonight heading, violet end (large text)", 3, x => x.min(x.t.accent2, x.onNow));
  add("Gradient headline word, pink end (large text)", 3, x => x.min(x.t.accent, x.page));
  add("Gradient headline word, violet end (large text)", 3, x => x.min(x.t.accent2, x.page));
  add("Status: ✓ Confirmed", 4.5, x => x.min(x.t.ok, x.pill(x.t["ok-bg"])));
  add("Status: Listing, Reported, Guests: Listing", 4.5, x => x.min(x.t.mute, x.pill(x.t.track)));
  add("Status: Unconfirmed", 4.5, x => x.min(x.t.bad, x.pill(x.t["bad-bg"])));
  add("Peacock: ▶ Watch on Peacock and the Peacock switch, gold start", 4.5, x => x.flat(x.t["on-gold"], x.t.g1));
  add("Peacock: ▶ Watch on Peacock and the Peacock switch, gold end", 4.5, x => x.flat(x.t["on-gold"], x.t.g2));
  add("Peacock: Watch in a list and ▶ Peacock (tinted gold)", 4.5, x => x.min(x.t["gold-text"], x.pill(x.t["gold-tint"])));
  add("Peacock: coming pill (Peacock · Tue 6 AM)", 4.5, x => x.min(x.t.pkc, x.pill(x.t.card2)));
  add("Peacock: “On Peacock now” tag", 4.5, x => x.min(x.t["gold-text"], x.onNow));
  add("Switch, main button and picked chip, cyan end", 4.5, x => x.flat(x.t["on-fill"], x.t.fill1));
  add("Switch, main button and picked chip, violet end", 4.5, x => x.flat(x.t["on-fill"], x.t.fill2));
  add("★ Iconic chip", 4.5, x => x.min(x.t.accent, x.tint(x.t.accent, .08)));
  add("Christmas page: red headline end (large text)", 3, x => x.min(x.hol.accent, x.page, x.xmas));
  add("Christmas page: pink headline end (large text)", 3, x => x.min(x.hol.accent2, x.page, x.xmas));
  add("Christmas pick: second-line text over the show's colour wash (lowest show)", 4.5, x => Math.min(...shows.map(([, c1]) => x.min(x.t.mute, x.tint(c1, .13), x.xmas))));
  add("Christmas banner on the Extras hub: white text, lighter end", 4.5, x => x.flat("#ffffff", "#c2163a"));   // the banner's two colours are fixed in ui.css
  add("Christmas page: ★ Iconic chip, red", 4.5, x => { const s = b => over([...parse(x.hol.accent).slice(0, 3), .08], x.onCard(b)); return x.min(x.hol.accent, s, x.xmas); });
  add("Keyboard focus ring against the page", 3, x => x.min(x.t.focus, x.page));
  return rows;
}

// Show tiles: dark letters on a glossy tile that runs from the show's bright colour to the same with about 10% of its deep colour.
function tiles(shows, ink) {
  const INK = parse(ink), mix = (a, b, p) => [0, 1, 2].map(i => a[i] * p + b[i] * (1 - p)).concat(1);
  return shows.map(([code, c1h, c2h]) => { const c1 = [...hex(c1h), 1], c2 = [...hex(c2h), 1]; return { code, c1: c1h, c2: c2h, r: Math.min(ratio(INK, c1), ratio(INK, mix(c1, c2, .9))) }; }).sort((a, b) => a.r - b.r);
}

module.exports = { check, tiles, ratio, parse };
