/* Clubhouse Extras shared helpers: theme toggle, reveal on scroll, count-up numbers. */
(function(){
  var root=document.documentElement;root.classList.remove("no-js");
  var KEY="ct-extras-theme";
  function get(){try{return localStorage.getItem(KEY)||""}catch(e){return""}}
  function apply(t){if(t)root.setAttribute("data-theme",t);else root.removeAttribute("data-theme")}
  apply(get());
  var ICON={"":'<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor"/></svg>',
    light:'<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="currentColor"/><g stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></g></svg>',
    dark:'<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z" fill="currentColor"/></svg>'};
  var NAME={"":"Theme: match my phone",light:"Theme: light",dark:"Theme: dark"};
  function paint(b){var t=get();b.innerHTML=ICON[t];b.setAttribute("aria-label",NAME[t]+". Tap to change.");b.title=NAME[t]}
  document.addEventListener("DOMContentLoaded",function(){
    var b=document.querySelector(".themebtn");
    if(b){paint(b);b.addEventListener("click",function(){var order=["","dark","light"],t=order[(order.indexOf(get())+1)%3];try{t?localStorage.setItem(KEY,t):localStorage.removeItem(KEY)}catch(e){}apply(t);paint(b);document.dispatchEvent(new CustomEvent("themechange"))})}
    var els=document.querySelectorAll(".rv");
    if("IntersectionObserver" in window){var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add("in");io.unobserve(x.target)}})},{threshold:.06});els.forEach(function(el){io.observe(el)})}
    else els.forEach(function(el){el.classList.add("in")});
  });
  var RM=matchMedia("(prefers-reduced-motion: reduce)").matches;
  window.CTX={
    reduced:RM,
    esc:function(s){return String(s==null?"":s).replace(/[&<>"']/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})},
    fmt:function(n){return Number(n).toLocaleString("en-US")},
    count:function(el,to,suf){suf=suf||"";var from=+el.dataset.v||0;el.dataset.v=to;var f=CTX.fmt;
      if(RM||from===to){el.textContent=f(to)+suf;return}var t0=performance.now(),d=700;
      (function step(t){var p=Math.min(1,(t-t0)/d),e=1-Math.pow(1-p,3);el.textContent=f(Math.round(from+(to-from)*e))+suf;if(p<1)requestAnimationFrame(step)})(t0)}
  };
})();
/* The site's existing cookie-free analytics (same as every other page; /me turns it off). No new trackers. */
(function(){var me=false;try{me=!!localStorage.getItem("umami.disabled")}catch(e){}
  var LIVE=["clubhousetonight.com","www.clubhousetonight.com"].indexOf(location.hostname)>=0;if(me||!LIVE)return;
  function load(){var c=document.createElement("script");c.defer=true;c.src="https://static.cloudflareinsights.com/beacon.min.js";c.dataset.cfBeacon=JSON.stringify({token:"e327c2f1f9b24f13bec12fed2dfbdeb0"});document.head.appendChild(c);
    var s=document.createElement("script");s.defer=true;s.src="https://cloud.umami.is/script.js";s.dataset.websiteId="cfb9dce1-a6ac-41b5-8f97-0c982d277fe9";s.dataset.domains="clubhousetonight.com,www.clubhousetonight.com";document.head.appendChild(s)}
  if(document.prerendering)document.addEventListener("prerenderingchange",load,{once:true});else load();})();
