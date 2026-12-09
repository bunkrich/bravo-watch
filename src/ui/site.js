/* Clubhouse Tonight v2: the small script every page shares. No libraries, no cookies, no network requests.
   From the approved Phase D mockups, without their demo-only hooks. DESIGN.md sections 4.5 and 6.
   Phase 1: no page loads this file yet. Page behaviour (the Peacock switch, My Shows, the countdown) arrives
   with the page that first uses it, from Phase 2 on. */
(function () {
  var d = document, root = d.documentElement;
  // rows: tap anywhere on the row to open or close it
  d.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".row>button");
    if (b) b.setAttribute("aria-expanded", b.getAttribute("aria-expanded") === "true" ? "false" : "true");
  });
  // a mouse lights the edge of the card it is over: tell the card where the pointer is
  d.addEventListener("pointermove", function (e) {
    var c = e.pointerType === "mouse" && e.target.closest && e.target.closest(".card");
    if (c) { var r = c.getBoundingClientRect(); c.style.setProperty("--mx", e.clientX - r.left + "px"); c.style.setProperty("--my", e.clientY - r.top + "px"); }
  }, { passive: true });
  // the sticky bar's height feeds scroll offsets
  var bar = d.querySelector(".bar");
  function setBar() { if (bar) root.style.setProperty("--barH", bar.offsetHeight + "px"); }
  setBar(); addEventListener("resize", setBar);
})();
