// Show page (RHOSLC) and the WWHL page.
const L = require("./lib");
const { D, H, esc, add, dow, md, dmd, t12, st, badge, PLUS } = L;
const back = `<p class="eyebrow"><a class="txt" href="home.html">← Tonight's schedule</a></p>`;
const rail = d => `<p class="d"><b>${dow(d)}</b>${md(d)}</p>`;   // the date column of an episode row
const lit = k => `--mesh1:${L.sh(k)[1]};--mesh2:${L.sh(k)[2]};--mesh3:${L.sh(k)[1]};--mesh4:${L.sh(k)[2]}`;

function showPage(k) {
  const eps = L.allEps().filter(e => e[2] === k).sort((a, b) => a[0] < b[0] ? -1 : 1);
  const up = eps.filter(e => e[0] >= L.TODAY), past = eps.filter(e => e[0] < L.TODAY).reverse(), n = up[0], t = L.parseTitle(n[3]), sn = t.se.split(" ")[0].slice(1), en = t.se.split(" ")[1].slice(1);
  const epRow = (e, aired) => { const x = L.parseTitle(e[3]), when = (e[1] ? `<span class="tm">${t12(e[1])} ET</span>` : aired ? "" : `<span>Time not announced yet</span>`) + (aired ? "" : st(e[4]));
    return `<div class="ep dr">${rail(e[0])}<div>${when ? `<p class="when">${when}</p>` : ""}<h4>${esc(x.se)}${x.name ? " · " + esc(x.name) : ""}</h4>${e[5] ? `<p>${esc(e[5])}</p>` : x.name ? "" : `<p>Title not announced yet.</p>`}<div class="acts">${aired ? L.pkWatch(e[7] || L.seasonUrl(k, x.se.split(" ")[0]), "pko", `Watch ${k} ${x.se} on Peacock`) : L.pkComing(L.seasonUrl(k, x.se.split(" ")[0]), e[0])}</div></div></div>`; };
  const cast = D.CAST[k], re = D.REUNIONS.find(r => r[0] === k);
  const body = `<div class="wrap top">${back}
<div class="showtop">${badge(k, "lg")}<div><h1 class="title" style="margin:0">${k}</h1><p class="full">${esc(L.full(k))}</p></div></div>
<p class="answer"><b>Next new episode: ${dmd(n[0])} at ${t12(n[1])} ET on Bravo.</b> Season ${sn}, Episode ${en}${t.name ? ` (“${esc(t.name)}”)` : ""}. It lands on Peacock ${dmd(add(n[0], 1))} at 6:00 AM ET.</p>
</div>
<div class="wrap cols">
<div class="stack">
<article class="next card" style="${L.cvars(k)}"><p class="k">Next episode ${st(n[4])}</p><p class="big">${dmd(n[0])} · <span class="tm" style="font-size:inherit;letter-spacing:inherit">${t12(n[1])} ET</span></p><h3>${esc(t.se)} · ${esc(t.name)}</h3><p>${esc(n[5])}</p><div class="acts">${L.pkComing(L.seasonUrl(k, "S" + sn), n[0])}<a class="txt" href="${esc(D.TRAILERS[k])}">Season trailer</a></div></article>
${up.length > 1 ? `<section class="pad card"><h2>Coming Up</h2>${up.slice(1).map(e => epRow(e)).join("")}</section>` : ""}
<section class="pad card"><h2>Season ${sn} So Far</h2>${past.slice(0, 4).map(e => epRow(e, 1)).join("")}<details class="drawer"><summary>${PLUS}${past.length - 4} earlier episodes</summary>${past.slice(4).map(e => epRow(e, 1)).join("")}</details></section>
</div>
<div class="stack">
<section class="pad card prose" style="padding-bottom:18px"><h2>Season ${cast.season} Cast</h2><p>${cast.cast.map(esc).join(", ")}.</p>${cast.friends ? `<p class="soft">Friends: ${cast.friends.map(esc).join(", ")}.</p>` : ""}<p class="note">From <a href="${esc(cast.src)}">Bravo's cast announcement</a>. Checked ${md(cast.checked)}.</p></section>
${re ? `<section class="pad card prose" style="padding-bottom:18px"><h2>Reunion</h2><p>${esc(re[2])}. ${st(re[3])}</p><p class="note"><a href="${esc(re[4])}">Bravo: everything to know</a></p></section>` : ""}
<section class="pad card"><h2>Quick Answers</h2>${L.qa(L.faq(k.toLowerCase() + ".html"))}</section>
<section><h2 class="sec" style="font-size:22px;margin:6px 0 12px">More Bravo Schedules</h2>${L.moreShows()}</section>
</div>
</div>`;
  L.page({ file: "show.html", name: "Show page · RHOSLC", group: "Schedule pages", title: k, area: "tonight", body, bodyStyle: lit(k), note: "The page is lit with the show's own colours. Next episode first, then the season so far." });
}

function wwhlPage() {
  const k = "WWHL", nights = Object.keys(D.WWHL.airings).filter(d => d >= L.TODAY).sort(), n0 = nights[0], w0 = L.wwhlAt(n0);
  const pastN = [...new Set([...Object.keys(H.wwhl), ...Object.keys(D.WWHL.airings)])].filter(d => d < L.TODAY && L.wwhlAt(d)).sort().reverse();
  const night = d => { const w = L.wwhlAt(d); return `<div class="ep dr">${rail(d)}<div><p class="when"><span class="tm">${t12(w.time)} ET</span>${w.late ? `<span>late ${dow(d)} night, airs ${dow(w.date)}</span>` : ""}</p><h4${w.guests ? "" : ' class="tba"'}>${w.guests ? esc(w.guests) + " " + L.guestPill(w) : "Guests not announced yet"}</h4><p class="meta">Episode ${w.ep} · ${d < L.TODAY ? "on Peacock now" : `Peacock ${dow(add(d, 1))}, 6:00 AM ET`}</p></div></div>`; };
  const off = D.WWHL.off[0];
  const body = `<div class="wrap top">${back}
<div class="showtop">${badge(k, "lg")}<div><h1 class="title" style="margin:0">WWHL</h1><p class="full">${L.full(k)}</p></div></div>
<p class="answer"><b>Next WWHL: late ${dow(n0)} night, ${dow(w0.date)} ${t12(w0.time)} ET.</b> Guests ${esc(w0.guests)} (from TV listings).</p>
<p class="note">Bravo moves WWHL around night to night, sometimes past midnight, so every time here is copied from Bravo's own schedule.</p>
</div>
<div class="wrap cols">
<div class="stack">
<article class="next card" style="${L.cvars(k)}"><p class="k">Tonight's episode ${st(w0.st)}</p><p class="big">Late tonight · <span class="tm" style="font-size:inherit;letter-spacing:inherit">${t12(w0.time)} ET</span></p><h3>${esc(w0.guests)} ${L.guestPill(w0)}</h3><p>${dmd(n0)} · late night, airs ${dow(w0.date)} ${t12(w0.time)} ET · Episode ${w0.ep}. On Peacock ${dmd(add(n0, 1))} at 6:00 AM ET.</p><div class="acts">${L.pkComing(D.WWHL.peacock, n0)}</div></article>
<section class="pad card"><h2>WWHL Nights &amp; Guests</h2>${nights.slice(1).map(night).join("")}</section>
<section class="pad card"><h2>Recent Guests</h2>${pastN.slice(0, 4).map(night).join("")}<details class="drawer"><summary>${PLUS}${pastN.length - 4} earlier nights</summary>${pastN.slice(4).map(night).join("")}</details><div class="acts" style="padding-bottom:10px">${L.pkWatch(D.WWHL.peacock, "pko", "Watch WWHL on Peacock")}</div></section>
</div>
<div class="stack">
<section class="pad card"><h2>Quick Answers</h2>${L.qa(L.faq("wwhl.html"))}</section>
<section class="pad card prose" style="padding-bottom:18px"><h2>Weeks Off</h2><p>${md(off[0])} to ${md(off[1])}: ${esc(off[2])}. ${st(off[3])}</p></section>
<section><h2 class="sec" style="font-size:22px;margin:6px 0 12px">More Bravo Schedules</h2>${L.moreShows()}</section>
</div>
</div>`;
  L.page({ file: "wwhl.html", name: "WWHL page", group: "Schedule pages", title: "WWHL", area: "tonight", body, bodyStyle: lit(k), note: "Same template as a show page. Late-night times say which night they belong to." });
}
module.exports = function () { showPage("RHOSLC"); wwhlPage(); };
