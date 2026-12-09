/* Clubhouse Extras watch guide: the planner, live. The page is prerendered by extras/make.py (default plan, night
   numbers instead of dates); this script loads /extras/data/watch.json, applies saved or linked choices, turns night
   numbers into dates from today, and re-renders the ticket, itinerary, leaderboard and numbers on every change.
   Math lives in plan.js (tested against scripts/extras/plan.py). */
(function(){
var $=function(id){return document.getElementById(id)},esc=CTX.esc,N=CTX.fmt,D,by={};
var S={f:"all",rec:true,pace:2,nights:5,st:true};
try{var saved=JSON.parse(localStorage.getItem("hwg")||"{}");["f","rec","pace","nights","st"].forEach(function(k){if(k in saved)S[k]=saved[k]})}catch(e){}
var Q=new URLSearchParams(location.search);
if(Q.has("start"))S.rec=Q.get("start")!=="s1";
if(+Q.get("pace")>=1&&+Q.get("pace")<=6)S.pace=+Q.get("pace");
if(+Q.get("nights")>=1&&+Q.get("nights")<=7)S.nights=+Q.get("nights");
if(Q.has("time"))S.st=Q.get("time")!=="tv";
var T0=new Date();T0.setHours(0,0,0,0);
var Y=T0.getFullYear(),MON=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
function day(n){var d=new Date(T0);d.setDate(d.getDate()+n);return d}
function fd(d,yr){return MON[d.getMonth()]+" "+d.getDate()+(yr||d.getFullYear()!==Y?", "+d.getFullYear():"")}
function H(h){return h>=100?N(Math.round(h)):h.toFixed(1)}
function span(a,b){return a===b?fd(day(a)):fd(day(a))+" – "+fd(day(b))}
function nl(a,b){return a===b?"Night "+a:"Nights "+N(a)+"–"+N(b)}
function when(r){return '<time data-d0="'+r.firstDay+'" data-d1="'+r.lastDay+'">'+nl(r.firstNight,r.lastNight)+"</time>"}
function dot(k){return '<i class="dot" style="background:var(--fr-'+k+')" aria-hidden="true"></i>'}
var STAR='<span class="star">Iconic</span>';
function dates(root){root.querySelectorAll("[data-d0]").forEach(function(t){t.textContent=span(+t.dataset.d0,+t.dataset.d1)});
 root.querySelectorAll("[data-d]").forEach(function(t){t.textContent=fd(day(+t.dataset.d),true)})}
function ticket(p){
 var fin='<strong data-d="'+p.finishDay+'"></strong>';
 if(S.f==="all")return '<p class="tk-name">The whole Housewives universe</p><p class="tk-sub">'+D.length+' US franchises, in the order we’d watch them</p><div class="big"><div><span>Episodes</span><strong>'+N(p.episodes)+'</strong></div><div><span>Hours</span><strong>'+H(p.hours)+'</strong></div><div><span>Watch nights</span><strong>'+N(p.nights)+'</strong></div><div><span>You’d finish</span>'+fin+'</div></div><p class="why">'+(S.rec?"Start small with Rhode Island, take the fresh New York reboot next, then work through the big four. Save Ultimate Girls Trip until you know the casts.":"Every season of every franchise, in our suggested order. Pack snacks.")+"</p>";
 var f=by[S.f],start=S.rec?f.start:1,why=S.rec||f.start===1?f.why:(f.alt&&f.alt.season===1?f.alt.reason:"Every season from the very first episode.");
 return '<p class="tk-name">'+esc(f.n)+'</p><p class="tk-sub">'+esc(f.st)+" · streaming: "+esc(f.stream)+'</p><div class="big"><div><span>Start at</span><strong>Season '+start+'</strong></div><div><span>Episodes</span><strong>'+N(p.episodes)+'</strong></div><div><span>Hours</span><strong>'+H(p.hours)+'</strong></div><div><span>You’d finish</span>'+fin+'</div></div><p class="why">'+esc(why)+"</p>"+(S.rec&&f.alt?'<p class="alt">Other way in: Season '+f.alt.season+". "+esc(f.alt.reason)+"</p>":"")+'<a class="btn" href="/extras/watch/'+f.k+'/">'+esc(f.a)+" guide: every season, eras and trips</a>";
}
function itin(p){
 var seas={};D.forEach(function(f){f.s.forEach(function(s){seas[f.k+"-"+s[0]]=s})});
 return p.keys.map(function(k){var f=by[k],rows=p.rows.filter(function(r){return r.k===k});
  var lis=rows.map(function(r){var s=seas[k+"-"+r.season];return "<li><b>S"+s[0]+"</b><span>"+s[2].slice(0,4)+" · "+s[1]+" eps"+(s[5]?" · still airing":"")+(f.ic.indexOf(s[0])>=0?" "+STAR:"")+"</span>"+when(r)+"</li>"}).join("");
  var a=rows[0],b=rows[rows.length-1],eps=rows.reduce(function(x,r){return x+r.episodes},0);
  var one=p.keys.length===1;
  return "<details"+(one?" open":"")+"><summary>"+dot(k)+"<b>"+esc(f.n)+"</b><span>"+rows.length+" season"+(rows.length!==1?"s":"")+" · "+N(eps)+" eps</span>"+when({firstNight:a.firstNight,lastNight:b.lastNight,firstDay:a.firstDay,lastDay:b.lastDay})+'</summary><ol class="stops">'+lis+"</ol></details>"}).join("");
}
function hrs(f){return f.s.reduce(function(a,s){return a+s[1]*(S.st?s[4]:s[6])},0)/60}
function bars(){
 var all=D.map(function(f){return{f:f,h:hrs(f)}}).sort(function(a,b){return b.h-a.h}),mx=all[0].h;
 $("lb-sub").textContent="Every season, "+(S.st?"streaming time without ads":"TV time slots with ads")+". Tap a city to plan it.";
 $("bars").innerHTML=all.map(function(x){return '<button type="button" class="bar" data-k="'+x.f.k+'" aria-pressed="'+(S.f===x.f.k)+'"><span>'+esc(x.f.n)+'</span><span class="t"><i style="width:'+(x.h/mx*100).toFixed(1)+'%"></i></span><b>'+H(x.h)+" h</b></button>"}).join("");
}
function facts(){
 var o={pace:S.pace,nights:S.nights,st:S.st},every=XPlan.plan(D,Object.assign({},o,{f:"all",rec:false})),rec=XPlan.plan(D,Object.assign({},o,{f:"all",rec:true}));
 var big=null,nS=0;D.forEach(function(f){f.s.forEach(function(s){nS++;if(!big||s[1]>big[1][1])big=[f,s]})});
 var live=D.filter(function(f){return f.s.some(function(s){return s[5]})}).map(function(f){return f.a}).join(", ");
 var F=[[N(every.episodes),"episodes across "+nS+" seasons and "+D.length+" US franchises"],[(every.hours/24).toFixed(0)+" days","of nonstop viewing ("+N(Math.round(every.hours))+" hours) to see every one"],[((every.finishDay+1)/365.25).toFixed(1)+" years","to watch it all at "+S.pace+" a night, "+S.nights+" nights a week"],[N(Math.round(rec.hours))+" hours","if you take every recommended start point instead"],[big[1][1]+" episodes","in the longest single season: "+big[0].a+" Season "+big[1][0]]];
 if(live)F.push([live,"are still airing, so those totals will grow"]);
 $("facts").innerHTML=F.map(function(x){return '<div class="fact"><strong>'+esc(x[0])+"</strong><p>"+esc(x[1])+"</p></div>"}).join("");
}
function save(){try{localStorage.setItem("hwg",JSON.stringify(S))}catch(e){}
 var q=new URLSearchParams({f:S.f,start:S.rec?"rec":"s1",pace:S.pace,nights:S.nights,time:S.st?"stream":"tv"});try{history.replaceState(null,"","?"+q+location.hash)}catch(e){}}
var sayT;
function render(announce){
 var p=XPlan.plan(D,S);
 $("ticket").innerHTML=ticket(p);$("itin").innerHTML=itin(p);dates($("ticket"));dates($("itin"));
 $("itin-note").textContent="Plan shown: "+S.pace+" episode"+(S.pace>1?"s":"")+" a night, "+S.nights+" night"+(S.nights>1?"s":"")+" a week, starting tonight.";
 document.querySelectorAll("#chips [data-k]").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.k===S.f)});
 document.querySelectorAll("#tl .tr").forEach(function(r){r.classList.toggle("on",r.dataset.k===S.f)});
 $("p-rec").setAttribute("aria-pressed",S.rec);$("p-one").setAttribute("aria-pressed",!S.rec);$("m-st").setAttribute("aria-pressed",S.st);$("m-tv").setAttribute("aria-pressed",!S.st);
 $("pace").value=S.pace;$("nights").value=S.nights;$("pace-v").textContent=S.pace;$("nights-v").textContent=S.nights;
 bars();facts();save();
 if(announce){clearTimeout(sayT);sayT=setTimeout(function(){$("say").textContent=(S.f==="all"?"Every franchise":by[S.f].n)+": "+N(p.episodes)+" episodes, "+H(p.hours)+" hours. You'd finish "+fd(day(p.finishDay),true)+"."},350)}
}
function now(){var tl=document.querySelector("#tl .tl"),m=tl&&tl.querySelector(".now");if(!m)return;
 var y0=+tl.dataset.y0,y1=+tl.dataset.y1,ty=Y+(T0-new Date(Y,0,1))/31557600000;if(ty<y0||ty>y1)return;
 var lab=tl.querySelector(".tl-lab").getBoundingClientRect().width,pad=12;
 m.style.left="calc("+(pad+lab)+"px + "+((ty-y0)/(y1-y0))+" * (100% - "+(2*pad+lab)+"px))";m.hidden=false}
function pick(k,from){S.f=k;render(true);if(from){var b=document.querySelector(from+' [data-k="'+k+'"]');if(b)b.focus({preventScroll:true})}
 if(from!=="#chips")$("plan").scrollIntoView({behavior:CTX.reduced?"auto":"smooth",block:"start"})}
function start(data){D=data;D.forEach(function(f){by[f.k]=f;
  f.s.forEach(function(s){if(s[5]&&s[3]){var p=s[3].split("-");if(new Date(+p[0],p[1]-1,+p[2])<T0)s[5]=0}});
  if(/^Airing now/.test(f.st)&&!f.s.some(function(s){return s[5]}))f.st="Between seasons"});
 if(Q.has("f")&&(Q.get("f")==="all"||by[Q.get("f")]))S.f=Q.get("f");
 if(S.f!=="all"&&!by[S.f])S.f="all";
 $("chips").addEventListener("click",function(e){var b=e.target.closest("[data-k]");if(b)pick(b.dataset.k,"#chips")});
 $("bars").addEventListener("click",function(e){var b=e.target.closest("[data-k]");if(b)pick(b.dataset.k,"#bars")});
 $("tl").addEventListener("click",function(e){var b=e.target.closest(".tl-lab");if(b)pick(b.dataset.k,"#tl")});
 $("p-rec").onclick=function(){S.rec=true;render(true)};$("p-one").onclick=function(){S.rec=false;render(true)};
 $("m-st").onclick=function(){S.st=true;render(true)};$("m-tv").onclick=function(){S.st=false;render(true)};
 $("pace").oninput=function(e){S.pace=+e.target.value;render(true)};$("nights").oninput=function(e){S.nights=+e.target.value;render(true)};
 render(false);now();addEventListener("resize",now);
}
function go(){fetch("/extras/data/watch.json").then(function(r){return r.json()}).then(start).catch(function(){dates(document)})}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();
})();
