"use strict";
/* The parts every v2 page shares: the bar at the top and the footer (DESIGN 4.1). Build-time only; the browser never loads this.
   Phase 2 uses it for the homepage. Each later phase's pages take the same functions. */

const AREAS = [["Tonight", "/", "tonight"], ["Extras", "/extras/", "extras"]];

/** The sticky bar: the mark, "Clubhouse", the Tonight / Extras switch and this page's section jumps.
    o: {area: "tonight" | "extras", jumps: [[label, "#id"], ...], wide: true for the full-width pages}
    An Extras page lists the Extras pages there instead (Phase 4A): jumps: [[label, address, true on the page itself], ...]
    with jumpsLabel naming the list. */
function header(o) {
  const jumps = o.jumps && o.jumps.length ? `<nav class="jumps" aria-label="${o.jumpsLabel || "On this page"}">${o.jumps.map(j => `<a href="${j[1]}"${j[2] ? ' aria-current="page"' : ""} data-track="nav">${j[0]}</a>`).join("")}</nav>` : "";
  return `<header class="bar"><div class="wrap${o.wide ? " wide" : ""} bar-in"><a class="brand" href="/" aria-label="Clubhouse Tonight home" data-track="nav"><i aria-hidden="true"></i>Clubhouse</a>` +
    `<nav class="area" aria-label="Site">${AREAS.map(a => `<a href="${a[1]}"${a[2] === o.area ? ' aria-current="page"' : ""} data-track="nav">${a[0]}</a>`).join("")}</nav>${jumps}</div></header>`;
}

const LINKS = [
  ["Tonight", "/"], ["WWHL", "/wwhl"], ["Extras", "/extras/"], ["Christmas episodes", "/extras/watch/christmas/"], ["iPhone widget", "/widget"],
  ["About", "/about"], ["Send a schedule fix", "/about#contact"], ["Holiday schedule", "/holiday-schedule"], ["Calendar feed", "/calendar.ics"],
  ["For developers", "/developers"], ["Privacy", "/about#privacy"],
];

/** The footer. data-nosnippet keeps it out of search snippets (check N22). o: {wide}
    No personal name, "vibe coded" or AI-tool credit here: who made the site and how is on /about (main's PR 84, the BUNKRICH Stack rule). */
function footer(o) {
  return `<footer class="foot" data-nosnippet><div class="wrap${o && o.wide ? " wide" : ""}"><nav aria-label="Site links">${LINKS.map(f => `<a href="${f[1]}">${f[0]}</a>`).join("")}</nav>` +
    `<p>Fan-made. All times Eastern. Updated every morning. Not affiliated with Bravo, NBCUniversal or Peacock; show names and trademarks belong to their owners. Episode details are summarized in our own words, with links to official sources. Bravo's own schedule comes first; anything not confirmed by Bravo is tagged. Listings are cross-checked with data from <a href="https://www.tvmaze.com">TVmaze</a> (CC BY-SA).</p></div></footer>`;
}

/** The Source link every page uses. It names whose page it is (D-23): the name in front of the colon in the Sources
    list for that site ("Bravo: Winter 2026 schedule" gives Bravo), else the site's own address.
    sources is data.js's SOURCES; the function it returns takes (address, optional class). */
function sourceLink(sources) {
  const host = u => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch (e) { return ""; } };
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const names = {};
  sources.forEach(s => { const h = host(s[1]), i = s[0].indexOf(":"); if (h && i > 0 && !names[h]) names[h] = s[0].slice(0, i).trim(); });
  return (u, cls) => { const who = names[host(u)] || host(u); return `<a${cls ? ` class="${cls}"` : ""} href="${esc(u)}" data-fact="src" data-track="source">Source${who ? ": " + esc(who) : ""}</a>`; };
}

/** Fill a template's {{slots}}. A slot the template names but the page did not supply stops the build. */
function fill(template, slots) {
  return template.replace(/\{\{(\w+)\}\}/g, (m, k) => {
    if (!(k in slots)) throw new Error(`the template has a {{${k}}} slot the page did not fill`);
    return slots[k];
  });
}

module.exports = { header, footer, fill, sourceLink, LINKS };
