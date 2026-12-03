// Reads Bravo's own schedule (https://www.bravotv.com/schedule) in headless Chromium, one date tab at a time,
// and prints the rows as JSON. The date tabs are built by JavaScript, so a plain page fetch only ever sees today.
//
//   node bravo_grid.js            -> NETWORK PREMIERE rows for every date tab Bravo shows (about 16 days)
//   node bravo_grid.js --all      -> every row, reruns included
//   node bravo_grid.js --days 3   -> only the first 3 date tabs
//
// Each row: {night, date, time, end, runtime, show, season, episode, title, premiere, synopsis}
//   date/time = Bravo's listed airtime in ET (24h). night = the viewing night it belongs to
//   (an airing before 6 AM counts as the previous night, the same rule data.js uses for WWHL).
//   runtime = minutes until the row's end time on Bravo's grid.
// Read-only: it only reads bravotv.com. Needs Playwright with Chromium (preinstalled in Claude's cloud sessions)
// and network access to www.bravotv.com. Exits 1 with a message if the page can't be read.
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const ALL = args.includes('--all');
const di = args.indexOf('--days');
const DAYS = di >= 0 ? parseInt(args[di + 1], 10) : Infinity;

const et = ts => {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', {
    timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
  }).formatToParts(new Date(ts * 1000)).map(x => [x.type, x.value]));
  return { date: `${p.year}-${p.month}-${p.day}`, time: `${p.hour}:${p.minute}` };
};
const prevDay = d => {
  const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() - 1);
  return x.toISOString().slice(0, 10);
};

(async () => {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    const res = await page.goto('https://www.bravotv.com/schedule', { waitUntil: 'domcontentloaded', timeout: 45000 });
    if (!res || res.status() >= 400) throw new Error(`bravotv.com/schedule returned HTTP ${res ? res.status() : 'none'}`);
    await page.waitForSelector('a.schedule-nav__item[data-date]', { timeout: 30000 });
    const dates = (await page.$$eval('a.schedule-nav__item[data-date]', els => els.map(e => e.dataset.date))).slice(0, DAYS);
    const rows = [];
    const seen = new Set();
    for (const d of dates) {
      await page.click(`a.schedule-nav__item[data-date="${d}"]`);
      await page.waitForSelector(`.schedule__date[data-date="${d}"] li.schedule__item`, { timeout: 20000 });
      const items = await page.$$eval(`.schedule__date[data-date="${d}"] li.schedule__item`, lis => lis.map(li => {
        const q = s => (li.querySelector(s)?.textContent || '').replace(/\s+/g, ' ').trim();
        return {
          start: +li.dataset.timestamp, end: +li.dataset.endTimestamp,
          show: q('.schedule-item__title'), info: q('.schedule__episode-info'), title: q('.schedule__episode-title'),
          premiere: !!li.querySelector('.schedule__premiere'), synopsis: q('.schedule-item-info__synopsis')
        };
      }));
      for (const it of items) {
        if (seen.has(it.start)) continue; // a tab can repeat a slot that spans midnight
        seen.add(it.start);
        if (!ALL && !it.premiere) continue;
        const s = et(it.start), e = it.end ? et(it.end) : null;
        const m = it.info.match(/S(\d+)\s*-\s*E(\d+)/i);
        rows.push({
          night: s.time < '06:00' ? prevDay(s.date) : s.date, date: s.date, time: s.time,
          end: e ? e.time : null, runtime: it.end ? Math.round((it.end - it.start) / 60) : null,
          show: it.show, season: m ? +m[1] : null, episode: m ? +m[2] : null, title: it.title,
          premiere: it.premiere, synopsis: it.synopsis
        });
      }
    }
    rows.sort((a, b) => (a.date + a.time).localeCompare(b.date + b.time));
    console.log(JSON.stringify({ source: 'https://www.bravotv.com/schedule', read_at: new Date().toISOString(), tabs: dates, rows }, null, 1));
  } finally {
    await browser.close();
  }
})().catch(err => { console.error('bravo_grid: could not read Bravo schedule: ' + err.message); process.exit(1); });
