/* Shared behaviour for the v2 mockups: rows open and close, plus small demo hooks. No libraries. */
(function () {
  var d = document, root = d.documentElement;
  // rows: tap anywhere on the row to open or close it
  d.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".row>button");
    if (b) b.setAttribute("aria-expanded", b.getAttribute("aria-expanded") === "true" ? "false" : "true");
    var t = e.target.closest && e.target.closest("[data-pick]");   // chips and segments that act as a single choice
    if (t) { [].forEach.call(t.parentNode.querySelectorAll("[data-pick]"), function (x) { x.setAttribute("aria-pressed", x === t ? "true" : "false"); }); }
    var pin = e.target.closest && e.target.closest(".pin");
    if (pin) { [].forEach.call(d.querySelectorAll(".pin.sel"), function (x) { x.classList.remove("sel"); }); pin.classList.add("sel"); }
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
  // beta: "How far have you watched?" hides everything after that broadcast
  var cut = d.getElementById("cut");
  if (cut) {
    var go = function () {
      var o = cut.options[cut.selectedIndex];
      [].forEach.call(d.querySelectorAll(".tl article"), function (a) { a.hidden = a.getAttribute("data-date") > o.getAttribute("data-end"); });
      d.getElementById("cutsum").textContent = o.getAttribute("data-sum");
    };
    cut.addEventListener("change", go); go();
  }
})();
