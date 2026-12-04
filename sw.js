/* Clubhouse Tonight service worker: makes moving between pages instant, like an app.
   build.py fills in BUILD and PAGES and writes sw.js. Every build gets its own cache, so a cached page
   always matches one published build (never a mix). When a new build deploys, sw.js changes, the
   browser installs the new worker in the background, and open pages reload once onto the new build. */
const BUILD="d0fd53fb8a81";
const CACHE="ct-"+BUILD;
const PAGES=["/", "/southern-charm", "/rhop", "/below-deck", "/rhony", "/rhoslc", "/small-town-trouble-texas", "/wife-swap-rh-edition", "/rhonj", "/wwhl", "/holiday-schedule", "/about", "/widget", "/developers"];           /* clean URLs of every page, e.g. "/", "/rhony" */
const ASSETS=["/icon.svg","/apple-touch-icon.png","/site.webmanifest"];

self.addEventListener("install",e=>{
  e.waitUntil(caches.open(CACHE).then(c=>Promise.all(PAGES.concat(ASSETS).map(u=>
    fetch(u,{cache:"reload"}).then(r=>{if(r.ok&&!r.redirected)return c.put(u,r)}).catch(()=>{})
  ))).then(()=>self.skipWaiting()));
});

self.addEventListener("activate",e=>{
  e.waitUntil((async()=>{
    const keys=await caches.keys();
    const hadOld=keys.some(k=>k.startsWith("ct-")&&k!==CACHE);
    await Promise.all(keys.filter(k=>k.startsWith("ct-")&&k!==CACHE).map(k=>caches.delete(k)));
    await self.clients.claim();
    if(hadOld)(await self.clients.matchAll({type:"window"})).forEach(c=>c.postMessage({type:"ct-build",build:BUILD}));
  })());
});

self.addEventListener("fetch",e=>{
  const req=e.request;
  if(req.method!=="GET")return;
  const url=new URL(req.url);
  if(url.origin!==location.origin)return;                       /* analytics etc. go straight to the network */

  if(req.mode==="navigate"){
    /* ?v=<build> is the page's own "a newer build is live" reload: always go to the network for it */
    if(url.searchParams.has("v")){e.respondWith(fetch(req).catch(()=>caches.match(url.pathname)));return}
    e.respondWith((async()=>{
      const c=await caches.open(CACHE);
      const hit=await c.match(url.pathname);
      if(hit)return hit;                                          /* instant: this build's copy */
      try{
        const r=await fetch(req);
        if(r.ok&&!r.redirected&&PAGES.includes(url.pathname))c.put(url.pathname,r.clone());
        return r;
      }catch(err){
        return (await c.match("/"))||Response.error();            /* offline: show the schedule */
      }
    })());
    return;
  }

  if(ASSETS.includes(url.pathname)){
    e.respondWith(caches.match(url.pathname).then(r=>r||fetch(req)));
  }
  /* everything else (version.txt, schedule.json, calendar.ics…) stays live from the network */
});
