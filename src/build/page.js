"use strict";
/* The parts every v2 page shares: the bar at the top and the footer (DESIGN 4.1). Build-time only; the browser never loads this.
   Phase 2 uses it for the homepage. Each later phase's pages take the same two functions. */

const AREAS = [["Tonight", "/", "tonight"], ["Extras", "/extras/", "extras"]];

/** The sticky bar: the mark, "Clubhouse", the Tonight / Extras switch and this page's section jumps.
    o: {area: "tonight" | "extras", jumps: [[label, "#id"], ...], wide: true for the full-width pages} */
function header(o) {
  const jumps = o.jumps && o.jumps.length ? `<nav class="jumps" aria-label="On this page">${o.jumps.map(j => `<a href="${j[1]}" data-track="nav">${j[0]}</a>`).join("")}</nav>` : "";
  return `<header class="bar"><div class="wrap${o.wide ? " wide" : ""} bar-in"><a class="brand" href="/" aria-label="Clubhouse Tonight home" data-track="nav"><i aria-hidden="true"></i>Clubhouse</a>` +
    `<nav class="area" aria-label="Site">${AREAS.map(a => `<a href="${a[1]}"${a[2] === o.area ? ' aria-current="page"' : ""} data-track="nav">${a[0]}</a>`).join("")}</nav>${jumps}</div></header>`;
}

const LINKS = [
  ["Tonight", "/"], ["WWHL", "/wwhl"], ["Extras", "/extras/"], ["Christmas episodes", "/extras/watch/christmas/"], ["iPhone widget", "/widget"],
  ["About", "/about"], ["Send a schedule fix", "/about#contact"], ["Holiday schedule", "/holiday-schedule"], ["Calendar feed", "/calendar.ics"],
  ["For developers", "/developers"], ["Privacy", "/about#privacy"],
];

/** The footer. data-nosnippet keeps it out of search snippets (check N22). o: {wide} */
function footer(o) {
  return `<footer class="foot" data-nosnippet><div class="wrap${o && o.wide ? " wide" : ""}"><nav aria-label="Site links">${LINKS.map(f => `<a href="${f[1]}">${f[0]}</a>`).join("")}</nav>` +
    `<p>Fan-made. All times Eastern. Updated every morning. Not affiliated with Bravo, NBCUniversal or Peacock; show names and trademarks belong to their owners. Episode details are summarized in our own words, with links to official sources. Bravo's own schedule comes first; anything not confirmed by Bravo is tagged. Listings are cross-checked with data from <a href="https://www.tvmaze.com">TVmaze</a> (CC BY-SA).</p>` +
    `<p><b>Designed and built by <a href="/about">Brent Unkrich</a> · Vibe coded with Claude</b> · <a href="https://github.com/bunkrich/clubhouse-tonight">How it's made</a></p></div></footer>`;
}

/** Fill a template's {{slots}}. A slot the template names but the page did not supply stops the build. */
function fill(template, slots) {
  return template.replace(/\{\{(\w+)\}\}/g, (m, k) => {
    if (!(k in slots)) throw new Error(`the template has a {{${k}}} slot the page did not fill`);
    return slots[k];
  });
}

module.exports = { header, footer, fill, LINKS };
