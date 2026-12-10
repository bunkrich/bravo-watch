"""Draw a built homepage in headless Chrome at a frozen moment, in each of its views (PLAN 6.1, 6.4).

    states = draw(build_dir, "2026-12-08T15:00:00-05:00")
    states["peacock"]        the page opened at /?view=peacock
    states["bravo"]          after tapping Bravo
    states["bravo-past"]     after tapping Past 7 days
    states["peacock-past"]   after tapping Peacock again

Each value is the <body> as the browser held it. The same four taps are made on main's build and on v2's, so the two
can be compared view by view. No code on either side is edited: the build folder is served from memory by a small
local server, which pastes the frozen clock (freeze/clock.js) into the top of the homepage it serves and a short
list of taps into the bottom. Nothing is written into the build folder.

Standard library only. Needs a headless Chrome on PATH (the same one v1's pre-render used).
"""
import html
import http.server
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
CHROMES = ("google-chrome", "chromium", "chromium-browser", "google-chrome-stable")
STATES = ("peacock", "bravo", "bravo-past", "peacock-past")
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".json": "application/json", ".txt": "text/plain; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png",
         ".webmanifest": "application/manifest+json", ".ics": "text/calendar"}

# What the page is asked to do once it has loaded. The taps are the page's own controls, on both sides.
TAPS = r"""
(function(){
  var d=document,out={},i=0;
  function snap(n){out[n]=d.body.outerHTML}
  function tap(sel){var el=d.querySelector(sel);if(!el){out.error=(out.error||"")+"nothing matches "+sel+"; ";return}el.click()}
  var steps=[
    function(){snap("peacock");tap('.seg [data-v="bravo"]')},
    function(){snap("bravo");tap("#pastB")},
    function(){snap("bravo-past");tap('.seg [data-v="peacock"]')},
    function(){snap("peacock-past")}
  ];
  function next(){
    if(i<steps.length){try{steps[i++]()}catch(e){out.error=(out.error||"")+String(e)+"; "}setTimeout(next,600);return}
    var pre=d.createElement("pre");pre.id="ct-parity";pre.textContent=JSON.stringify(out);d.body.appendChild(pre);
  }
  addEventListener("error",function(e){out.error=(out.error||"")+"page error: "+e.message+"; "});
  addEventListener("load",function(){setTimeout(next,400)});
})();
"""

# A page test's steps (tests/test_events.py, tests/test_home.py): run each step, wait, then read a note back.
# plan is JavaScript: [[name, function to do, optional function whose answer is kept as the step's note], ...]
# before is JavaScript that runs first, ahead of the page's own (deferred) scripts: a stand-in, a stored choice.
# Links are stopped from leaving the page, after the page's own code has seen the tap.
STEPS = r"""
(function(){
  var d=document,got=[],steps=[],i=0,out={steps:steps};
  __BEFORE__
  addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a");if(a)e.preventDefault()},true);
  function q(s){var el=d.querySelector(s);if(!el)throw new Error("nothing matches "+s);return el}
  function tap(s){q(s).click()}
  var plan=__PLAN__;
  function next(){
    if(i>0){var p=plan[i-1],note="";try{note=p[2]?String(p[2]()):""}catch(e){out.error=(out.error||"")+p[0]+": "+String(e)+"; "}steps.push({name:p[0],events:got.splice(0),note:note})}
    if(i<plan.length){try{plan[i][1]()}catch(e){out.error=(out.error||"")+plan[i][0]+": "+String(e)+"; "}i++;setTimeout(next,__WAIT__);return}
    var pre=d.createElement("pre");pre.id="ct-parity";pre.textContent=JSON.stringify(out);d.body.appendChild(pre);
  }
  addEventListener("error",function(e){out.error=(out.error||"")+"page error: "+e.message+"; "});
  addEventListener("load",function(){setTimeout(next,500)});
})();
"""


def steps(plan, before="", wait=500):
    """The script for a list of steps. Half a second between steps by default: a change of view is drawn inside a
    view transition, which headless Chrome finishes on the page's own 350 ms fallback."""
    return STEPS.replace("__BEFORE__", before).replace("__PLAN__", plan).replace("__WAIT__", str(int(wait)))


def notes(got):
    """{step name: its note} from what draw() returned for a steps() script."""
    return {s["name"]: s["note"] for s in got["steps"]}


class DrawError(Exception):
    pass


def browser(path=None):
    for name in CHROMES:
        p = shutil.which(name, path=path)
        if p:
            return p
    return None


def millis(now):
    """An instant with a UTC offset (CT_NOW's format) as milliseconds since 1970."""
    return int(dt.datetime.fromisoformat(now.replace("Z", "+00:00")).timestamp() * 1000)


def frozen_page(page, ms, taps=TAPS):
    """The homepage with the frozen clock as the first thing it runs and the taps as the last."""
    with open(os.path.join(HERE, "freeze", "clock.js"), encoding="utf-8") as f:
        clock = f.read()
    # no service worker in a drawing: it would start saving pages in the background while the taps run
    head = "<script>" + clock + "\nfreezeClock(window, %d);try{delete Navigator.prototype.serviceWorker}catch(e){}</script>" % ms
    m = re.search(r"<head\b[^>]*>", page, re.I)
    page = page[:m.end()] + head + page[m.end():] if m else head + page
    tail = "<script>" + taps + "</script>"
    n = page.lower().rfind("</body>")
    return page[:n] + tail + page[n:] if n >= 0 else page + tail


def serve(base, ms, taps=TAPS):
    """A local server for one build folder. Returns (server, port). The homepage is served frozen; the rest as it is."""
    with open(os.path.join(base, "index.html"), encoding="utf-8") as f:
        home = frozen_page(f.read(), ms, taps).encode("utf-8")
    root = os.path.realpath(base)

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            path = self.path.split("?", 1)[0].split("#", 1)[0]
            if path in ("/", "/index.html"):
                body, kind = home, TYPES[".html"]
            else:
                full = os.path.realpath(os.path.join(root, path.lstrip("/")))
                if not os.path.isfile(full) and os.path.isfile(full + ".html"):
                    full += ".html"                                   # /about is about.html, as on Netlify
                if not full.startswith(root + os.sep) or not os.path.isfile(full):
                    self.send_response(404)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                with open(full, "rb") as f:
                    body = f.read()
                kind = TYPES.get(os.path.splitext(full)[1], "application/octet-stream")
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


# Nothing a drawing does may leave this machine: every host name answers from here, and no proxy is used.
# So a page told it is on the live hostname (host="clubhousetonight.com") still talks only to the local server,
# and its analytics scripts are asked for and never arrive: no test can send a visit to the real analytics.
LOCAL_ONLY = ("--host-resolver-rules=MAP * 127.0.0.1", "--no-proxy-server")


def draw(base, now, path=None, start="/?view=peacock", taps=TAPS, budget=6000, host="127.0.0.1", flags=()):
    """The homepage of the build in base, drawn at now. Returns {state: body html}. Raises DrawError if it could not.
    host is the name the page believes it is served from; whatever it is, the page is served from this machine."""
    chrome = browser(path)
    if chrome is None:
        raise DrawError("no headless Chrome was found (looked for " + ", ".join(CHROMES) + ")")
    srv, port = serve(base, millis(now), taps)
    profile = tempfile.mkdtemp(prefix="ct-draw-")
    try:
        r = subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                            "--disable-component-update", "--disable-background-networking", "--disable-sync", "--disable-extensions",
                            *LOCAL_ONLY, *flags, f"--user-data-dir={profile}", f"--virtual-time-budget={budget}", "--dump-dom", f"http://{host}:{port}{start}"],
                           capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        raise DrawError("headless Chrome did not finish drawing the page in 120 seconds")
    finally:
        srv.shutdown()
        srv.server_close()
        shutil.rmtree(profile, ignore_errors=True)
    m = re.search(r'<pre id="ct-parity">(.*)</pre>', r.stdout, re.S)
    if not m:
        raise DrawError("the page never finished its taps, so nothing was drawn. Chrome said: " + (r.stderr or r.stdout).strip()[-300:])
    out = json.loads(html.unescape(m.group(1)))
    if out.get("error"):
        raise DrawError("the page hit a problem while it was drawn: " + out["error"])
    return out


if __name__ == "__main__":
    import sys
    got = draw(sys.argv[1], sys.argv[2])
    for name in got:
        dest = os.path.join(sys.argv[3], name + ".html")
        with open(dest, "w", encoding="utf-8") as f:
            f.write(got[name])
        print(name, len(got[name]), "->", dest)
