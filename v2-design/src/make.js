// Builds the Phase D design mockups into /v2-design/.  Run: node v2-design/src/make.js
// Throwaway review tooling, NOT the v2 build pipeline. Everything under /v2-design/ is deleted at cutover.
const L = require("./lib");
const { fs, path, OUT } = L;

const made = {};
for (const mod of ["home", "schedule", "extras", "pages", "reviewpages"]) {
  const f = path.join(__dirname, mod + ".js");
  if (fs.existsSync(f)) Object.assign(made, require(f)(made) || {});
}
// the candidate looks (review only): one stylesheet, chosen by a class on <html>
fs.writeFileSync(path.join(OUT, "looks.css"), require("./looks").css());
// the review tool gets the list of screens for its previous / next buttons
const order = L.PAGES.filter(p => p.file !== "index.html");
fs.writeFileSync(path.join(OUT, "review.js"), fs.readFileSync(path.join(__dirname, "review.tpl.js"), "utf8")
  .replace("/*PAGES*/[]", JSON.stringify(order.map(p => ({ file: p.file, name: p.name })))));
console.log("built " + L.PAGES.length + " pages: " + L.PAGES.map(p => p.file).join(" "));
