// Bot + feed counter (Analytics phase 1, Dec 8, 2026).
//
// Why: AI crawlers, search bots, the iPhone widget and calendar apps never run JavaScript, so the page's Umami
// and Cloudflare scripts can't see them. This edge function counts them on the server instead.
//
// What it counts:
//   - "feed" events: every request for a machine-readable file (schedule.json, history.json, tonight.txt,
//     llms.txt, weekly*.md, calendar.ics, sitemap.xml, robots.txt), tagged with which kind of client asked.
//   - "bot" events: HTML pages, but ONLY when the user agent is a known AI or search crawler. People are skipped.
//
//   (version.txt is skipped: open pages check it every few minutes, so it would only count people.)
//
// Privacy and speed rules:
//   - No cookies, no IP addresses, nothing added to the page. The response is never changed or delayed:
//     the count is sent after the page is already on its way (context.waitUntil).
//   - Events go to a SEPARATE Umami website (env var UMAMI_BOTS_ID), so the human visitor numbers stay clean.
//     If UMAMI_BOTS_ID isn't set, this function does nothing at all.
//   - Any error is swallowed. This can never break the site.

const FEED = /\.(json|txt|md|ics|xml)$/i;

// Order matters: the first match wins. kind = ai (AI assistants and their crawlers), search, social, other.
const BOTS = [
  ["GPTBot", "ai"], ["OAI-SearchBot", "ai"], ["ChatGPT-User", "ai"],
  ["ClaudeBot", "ai"], ["Claude-User", "ai"], ["Claude-SearchBot", "ai"], ["anthropic-ai", "ai"],
  ["PerplexityBot", "ai"], ["Perplexity-User", "ai"],
  ["Google-CloudVertexBot", "ai"],
  ["Applebot-Extended", "ai"], ["Meta-ExternalAgent", "ai"], ["meta-externalfetcher", "ai"],
  ["MistralAI-User", "ai"], ["cohere-ai", "ai"], ["DuckAssistBot", "ai"], ["YouBot", "ai"],
  ["Bytespider", "ai"], ["CCBot", "ai"], ["Amazonbot", "ai"], ["Diffbot", "ai"],
  ["Googlebot", "search"], ["Google-InspectionTool", "search"], ["Storebot-Google", "search"],
  ["bingbot", "search"], ["Applebot", "search"], ["DuckDuckBot", "search"], ["YandexBot", "search"],
  ["Baiduspider", "search"], ["Yeti", "search"], ["SeznamBot", "search"],
  ["facebookexternalhit", "social"], ["Twitterbot", "social"], ["Slackbot", "social"], ["Discordbot", "social"],
  ["LinkedInBot", "social"], ["WhatsApp", "social"], ["TelegramBot", "social"], ["Pinterestbot", "social"],
  ["AhrefsBot", "other"], ["SemrushBot", "other"], ["MJ12bot", "other"], ["DotBot", "other"],
];

// Non-bot clients that read the feeds.
const CLIENTS = [
  [/Scriptable/i, "widget"],
  [/Google-Calendar-Importer|Google-Calendar/i, "google-calendar"],
  [/dataaccessd|iOS\/.*\bCalendar|CalendarAgent|macOS.*Calendar/i, "apple-calendar"],
  [/Microsoft Outlook|Outlook-iOS|Outlook-Android|MSOffice/i, "outlook"],
  [/Feedly|Inoreader|NewsBlur|Feedbin/i, "feed-reader"],
  [/curl|wget|python-requests|python-urllib|node-fetch|undici|axios|Go-http-client|okhttp|Deno/i, "script"],
  [/Mozilla\//, "browser"],
];

export function classify(path, ua) {
  ua = ua || "";
  const bot = BOTS.find(([name]) => ua.toLowerCase().includes(name.toLowerCase()));
  const file = (path.split("/").pop() || "").toLowerCase();
  if (FEED.test(path)) {
    let client = bot ? bot[0] : "unknown";
    if (!bot) for (const [re, name] of CLIENTS) if (re.test(ua)) { client = name; break; }
    return { name: "feed", data: { file, client, kind: bot ? bot[1] : "client" } };
  }
  if (bot) return { name: "bot", data: { bot: bot[0], kind: bot[1], page: path === "/" ? "/" : path.replace(/\.html$/i, "") } };
  return null; // a person on a normal page: not counted here (the page's own Umami script handles people)
}

function env(key) {
  try { return globalThis.Netlify && Netlify.env.get(key); } catch (_) { return undefined; }
}

export default async (request, context) => {
  try {
    const site = env("UMAMI_BOTS_ID");
    if (!site) return;
    const url = new URL(request.url);
    const hit = classify(url.pathname, request.headers.get("user-agent"));
    if (!hit) return;
    const body = JSON.stringify({
      type: "event",
      payload: { website: site, hostname: url.hostname, url: url.pathname, name: hit.name, data: hit.data, language: "", screen: "", title: "", referrer: "" },
    });
    // Umami drops requests whose user agent looks like a bot, so the counter sends its own fixed one.
    // The real client is recorded in the event data above.
    const send = fetch("https://cloud.umami.is/api/send", {
      method: "POST",
      headers: { "content-type": "application/json", "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36 ClubhouseTonightCounter/1" },
      body,
    }).catch(() => {});
    context.waitUntil(send);
  } catch (_) {
    // never break the site
  }
  return; // continue to the normal static file, unchanged
};

export const config = {
  path: "/*",
  excludedPath: ["/version.txt", "/*.png", "/*.jpg", "/*.jpeg", "/*.svg", "/*.ico", "/*.webp", "/*.js", "/*.css", "/*.webmanifest", "/*.woff2", "/logs/*", "/prefetch/*", "/tests/*"],
};
