/* The episode guide's one job for a script: an address that names an episode (#e9, from the Iconic page or the
   chart) opens that episode's fold and brings it into view. Everything else on the page is plain HTML. */
(function () {
  var d = document;
  function go() {
    var m = /^#e(\d+)$/.exec(location.hash), el = m && d.getElementById("e" + m[1]);
    if (!el) return;
    el.open = true;
    el.scrollIntoView({ block: "start" });
    var s = el.querySelector("summary");
    if (s) s.focus({ preventScroll: true });
  }
  addEventListener("hashchange", go);
  go();
})();
