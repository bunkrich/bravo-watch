// Candidate looks for the Phase D review. Brent asked for options after seeing the first mockups (Dec 7).
// Each look is the same markup with different tokens (light + dark) and a few component rules.
// Review material only: the look Brent picks is folded into ui.css and the others are deleted.
// Rule for this file: anything that differs between light and dark is a token, so the .lt / .dk sample
// boxes on the review pages can hold one theme, and so the contrast check below can read every colour.
const ROUND = 'ui-rounded,"SF Pro Rounded",system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif';

const LOOKS = {
  /* ------------------------------------------------------------------ 1. Neon Night */
  neon: {
    name: "Neon Night",
    pitch: "The live site's look, polished. A violet-navy night sky, the cyan-to-violet switch, pink Tonight, a slow glowing ring, glossy show tiles and rounded yellow times.",
    light: {
      bg: "#f4f0ff", solid: "#ffffff", card: "rgba(255,255,255,.74)", card2: "rgba(255,255,255,.6)",
      ink: "#1a1033", mute: "#574c78", faint: "#5f5482",
      line: "rgba(52,28,110,.11)", line2: "rgba(52,28,110,.22)", track: "rgba(74,40,150,.08)",
      accent: "#c2187a", accent2: "#6b3fe0", fill1: "#4dc9ff", fill2: "#a67aff", "on-fill": "#140b24",
      gold: "#ffd21a", g1: "#ffe000", g2: "#ffa800", "gold-edge": "#e6a700", "on-gold": "#1a1200", "gold-tint": "#fff2cc", "gold-line": "#e0bd5b", "gold-text": "#6f4b00",
      ok: "#11663a", "ok-bg": "#dff3e7", bad: "#ad2440", "bad-bg": "#fde6ec", focus: "#5b3fd6", "badge-ink": "#111114",
      thumb: "#fff", shadow: "inset 0 1px 0 rgba(255,255,255,.9),0 10px 30px rgba(60,30,120,.10)",
      time: "#1a1033", link: "#006f7a", dn: "#5b3fd6", pkc: "#2a1d4d", bar: "rgba(244,240,255,.72)",
      mesh1: "#ff4fae", mesh2: "#4dc9ff", mesh3: "#a67aff", w1: "20%", w2: "20%", w3: "18%",
      pkm1: "#ff4fae", pkm2: "#ffbe00", pkm3: "#ff8c00", pkw: "18%", hm1: "#e63246", hm2: "#1eaa6e", hw: "16%", lw1: "18%", lw2: "12%",
      now1: "rgba(255,79,174,.10)", sheen1: "rgba(255,255,255,0)", glow: ".35", tile: "0 4px 10px -5px var(--c2)",
    },
    dark: {
      bg: "#07041a", solid: "#151227", card: "rgba(26,20,54,.56)", card2: "rgba(255,255,255,.1)",
      ink: "#f7f3ff", mute: "#beb4da", faint: "#aba1cb",
      line: "rgba(255,255,255,.11)", line2: "rgba(255,255,255,.2)", track: "rgba(255,255,255,.07)",
      accent: "#ff4fae", accent2: "#b48cff", fill1: "#4dc9ff", fill2: "#a67aff", "on-fill": "#140b24",
      gold: "#ffd21a", g1: "#ffe000", g2: "#ffa800", "gold-edge": "#ffa800", "on-gold": "#1a1200", "gold-tint": "rgba(255,224,0,.10)", "gold-line": "rgba(255,224,0,.38)", "gold-text": "#ffe000",
      ok: "#4be8a0", "ok-bg": "rgba(75,232,160,.13)", bad: "#ffa3b6", "bad-bg": "rgba(255,112,144,.15)", focus: "#4dc9ff", "badge-ink": "#111114",
      thumb: "#fff", shadow: "inset 0 1px 0 rgba(255,255,255,.16),0 12px 32px rgba(0,0,0,.28)",
      time: "#ffd25a", link: "#3ee6ea", dn: "#cdbdff", pkc: "#ddd3f5", bar: "rgba(7,4,26,.6)",
      mesh1: "#ff4fae", mesh2: "#4dc9ff", mesh3: "#a67aff", w1: "30%", w2: "20%", w3: "22%",
      pkm1: "#ff4fae", pkm2: "#ffc800", pkm3: "#ff8c00", pkw: "18%", hm1: "#e63246", hm2: "#1eaa6e", hw: "24%", lw1: "20%", lw2: "26%",
      now1: "rgba(255,79,174,.16)", sheen1: "rgba(255,255,255,0)", glow: ".8", tile: "0 0 14px -4px var(--c1)",
    },
    css: L => `
${L}{--num:${ROUND};--r:22px}
${L} .mesh{inset:0;height:auto;opacity:1;filter:none;background:
  radial-gradient(42vmax 42vmax at 6% -4%,color-mix(in srgb,var(--mesh1) var(--w1),transparent),transparent 62%),
  radial-gradient(40vmax 40vmax at 104% 18%,color-mix(in srgb,var(--mesh2) var(--w2),transparent),transparent 62%),
  radial-gradient(46vmax 46vmax at 60% 112%,color-mix(in srgb,var(--mesh3) var(--w3),transparent),transparent 62%)}
${L} .pkview{--mesh1:var(--pkm1);--mesh2:var(--pkm2);--mesh3:var(--pkm3);--w1:var(--pkw);--w2:var(--pkw);--w3:var(--pkw)}
${L} .holiday{--mesh1:var(--hm1);--mesh2:var(--hm2);--mesh3:var(--hm1);--w1:var(--hw);--w2:var(--hw);--w3:var(--hw)}
${L} .lit{--mesh3:var(--mesh1);--w1:var(--lw1);--w2:var(--lw2);--w3:var(--lw1)}
${L} .card{-webkit-backdrop-filter:blur(22px) saturate(160%);backdrop-filter:blur(22px) saturate(160%)}
${L} .bar{background:var(--bar)}
${L} .brand{font-weight:800}
${L} .brand i{background:linear-gradient(135deg,#ff4fae,#ffd25a);box-shadow:0 0 14px -4px rgba(255,79,174,var(--glow))}
${L} .area,${L} .seg{background:var(--track);border:1px solid var(--line2);box-shadow:inset 0 1px 0 rgba(255,255,255,.12)}
${L} .area a[aria-current],${L} .seg [aria-pressed=true],${L} .seg [aria-current]{background:linear-gradient(90deg,var(--fill1),var(--fill2));color:var(--on-fill);box-shadow:0 0 16px -4px var(--fill2),inset 0 1px 0 rgba(255,255,255,.5)}
${L} .seg .pkopt[aria-pressed=true],${L} .seg .pkopt[aria-current]{background:linear-gradient(90deg,var(--g1),var(--g2));color:var(--on-gold);box-shadow:0 0 16px -4px var(--g2),inset 0 1px 0 rgba(255,255,255,.5)}
${L} .seg button,${L} .seg a{font-weight:800}
${L} .title,${L} h2.sec{font-weight:780}
${L} .btn{background:var(--card);border-color:var(--line2);box-shadow:inset 0 1px 0 rgba(255,255,255,.12)}
${L} .btn.p{background:linear-gradient(90deg,var(--fill1),var(--fill2));color:var(--on-fill);border-color:transparent;box-shadow:0 0 16px -4px var(--fill2)}
${L} .chip[aria-pressed=true],${L} .chip[aria-current]{background:linear-gradient(90deg,var(--fill1),var(--fill2));color:var(--on-fill);border-color:transparent}
${L} .day h3 .dn{color:var(--dn)}
${L} .day.now h3 .dn{background:linear-gradient(90deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
${L} .day.now{position:relative;border:1px solid transparent;background:linear-gradient(160deg,var(--now1),transparent 55%),var(--card);box-shadow:var(--shadow),0 0 34px -16px var(--fill2)}
${L} .day.now::before{content:"";position:absolute;inset:-1px;border-radius:inherit;padding:1.5px;pointer-events:none;
  background:conic-gradient(from var(--spin,0deg),var(--fill1),var(--fill2),#ff4fae,var(--fill1));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask:linear-gradient(#000 0 0) content-box exclude,linear-gradient(#000 0 0);
  animation:lkring 9s linear infinite}
${L} .pkview .day.now{background:linear-gradient(160deg,color-mix(in srgb,var(--g2) 12%,transparent),transparent 55%),var(--card);box-shadow:var(--shadow),0 0 34px -16px var(--g2)}
${L} .pkview .day.now::before{background:conic-gradient(from var(--spin,0deg),var(--g1),var(--g2),#ff4fae,var(--g1))}
${L} .pkview .day.now h3 .dn{background:none;-webkit-text-fill-color:currentColor;color:var(--gold-text)}
${L} .row{position:relative}
${L} .row:has(>[aria-expanded=true])::before{content:"";position:absolute;left:-11px;top:10px;bottom:12px;width:3px;border-radius:3px;background:var(--c1);box-shadow:0 0 10px var(--c1)}
${L} .tm{font-family:var(--num);font-weight:760;color:var(--time)}
${L} .optA .tm{color:var(--ink)}
${L} .tm .ap{font-size:.72em;font-weight:700;color:var(--mute)}
${L} .tm small{font-family:var(--font)}
${L} .count b,${L} .next .big{font-family:var(--num)}
${L} .badge{padding-bottom:0;border-radius:32%;color:var(--badge-ink);background:var(--c1);
  background:linear-gradient(145deg,color-mix(in srgb,var(--c1) 76%,#fff) 0%,var(--c1) 46%,color-mix(in srgb,var(--c1) 64%,var(--c2)) 100%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.6),inset 0 -8px 14px rgba(0,0,0,.13),0 0 0 1px rgba(255,255,255,.12),var(--tile)}
${L} .dot{background:var(--c1);box-shadow:0 0 0 1px rgba(255,255,255,.14),var(--tile)}
${L} .pk{background:var(--card2);border-color:var(--line);color:var(--pkc)}
${L} .pk.live{background:linear-gradient(90deg,var(--g1),var(--g2));border-color:transparent;color:var(--on-gold);box-shadow:0 0 16px -4px var(--g2)}
${L} .pk.pko{background:var(--gold-tint);border-color:var(--gold-line);color:var(--gold-text)}
${L} .txt{color:var(--link)}
${L} .next{box-shadow:var(--shadow),0 0 34px -16px var(--c1)}
`,
  },

  /* ------------------------------------------------------------------ 2. Liquid Glass */
  glass: {
    name: "Liquid Glass",
    pitch: "Brighter and glassier. Thick frosted panes with lit edges float over big soft colour, the header floats too, and show tiles look like app icons.",
    light: {
      bg: "#eef1fb", solid: "#ffffff", card: "rgba(255,255,255,.62)", card2: "rgba(255,255,255,.58)",
      ink: "#15142b", mute: "#45466a", faint: "#4b4c70",
      line: "rgba(30,30,90,.10)", line2: "rgba(30,30,90,.18)", track: "rgba(40,40,110,.08)",
      accent: "#c0167a", accent2: "#5a3fe0", fill1: "#6fd3ff", fill2: "#b79bff", "on-fill": "#12102a",
      gold: "#ffd43b", g1: "#ffe36a", g2: "#ffbf1a", "gold-edge": "#d9a100", "on-gold": "#1a1200", "gold-tint": "#fff3cf", "gold-line": "#e0bd5b", "gold-text": "#6f4b00",
      ok: "#0b5a32", "ok-bg": "rgba(18,150,84,.14)", bad: "#9a1e3a", "bad-bg": "rgba(214,40,80,.12)", focus: "#3355e0", "badge-ink": "#111114",
      thumb: "#fff", shadow: "inset 0 1px 0 rgba(255,255,255,.95),inset 0 0 0 1px rgba(255,255,255,.5),0 22px 44px -20px rgba(70,60,160,.30)",
      time: "#15142b", link: "#2548c8", dn: "#15142b", pkc: "#1d1c3a", bar: "rgba(255,255,255,.6)",
      mesh1: "#ff8fc7", mesh2: "#7fb2ff", mesh3: "#b79bff", mesh4: "#7fe3d4", w1: "58%", w2: "58%", w3: "50%", w4: "46%",
      pkm1: "#ffd166", pkm2: "#ff8fc7", pkm3: "#ffb347", pkm4: "#b79bff", pkw: "50%", hm1: "#ff8f9c", hm2: "#7fdcae", hw: "52%", lw1: "22%", lw2: "11%",
      now1: "rgba(183,155,255,.16)", now2: "rgba(255,143,199,.10)", sheen1: "rgba(255,255,255,0)",
      rim: "rgba(255,255,255,.8)", sheen: "linear-gradient(180deg,rgba(255,255,255,.7),rgba(255,255,255,0) 42%)", tile: "0 6px 12px -6px color-mix(in srgb,var(--c2) 70%,transparent)",
      nowglow: "0 30px 60px -32px rgba(120,90,255,.55)", capsule: "rgba(255,255,255,.66)",
    },
    dark: {
      bg: "#090a16", solid: "#1a1b2e", card: "rgba(22,23,44,.66)", card2: "rgba(255,255,255,.10)",
      ink: "#fbfbff", mute: "#c6c6dc", faint: "#b8b8d2",
      line: "rgba(255,255,255,.10)", line2: "rgba(255,255,255,.2)", track: "rgba(255,255,255,.09)",
      accent: "#ff7ac6", accent2: "#b9a8ff", fill1: "#6fd3ff", fill2: "#b79bff", "on-fill": "#12102a",
      gold: "#ffd43b", g1: "#ffe36a", g2: "#ffbf1a", "gold-edge": "#ffbf1a", "on-gold": "#1a1200", "gold-tint": "rgba(255,212,59,.12)", "gold-line": "rgba(255,212,59,.4)", "gold-text": "#ffe07a",
      ok: "#7df0bb", "ok-bg": "rgba(95,230,168,.14)", bad: "#ffadbe", "bad-bg": "rgba(255,120,150,.16)", focus: "#8ecbff", "badge-ink": "#111114",
      thumb: "#fff", shadow: "inset 0 1px 0 rgba(255,255,255,.28),inset 0 0 0 1px rgba(255,255,255,.07),0 24px 48px -20px rgba(0,0,0,.7)",
      time: "#fbfbff", link: "#a3d5ff", dn: "#fbfbff", pkc: "#eeeefc", bar: "rgba(24,25,46,.55)",
      mesh1: "#ff3d9a", mesh2: "#3d7bff", mesh3: "#8a5cff", mesh4: "#19c7c0", w1: "38%", w2: "40%", w3: "36%", w4: "24%",
      pkm1: "#ffb31a", pkm2: "#ff3d9a", pkm3: "#ff8a1a", pkm4: "#8a5cff", pkw: "24%", hm1: "#e63246", hm2: "#1a9a64", hw: "30%", lw1: "22%", lw2: "34%",
      now1: "rgba(183,155,255,.10)", now2: "rgba(255,61,154,.08)", sheen1: "rgba(255,255,255,.07)",
      rim: "rgba(255,255,255,.2)", sheen: "linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,0) 40%)", tile: "0 6px 14px -6px var(--c1)",
      nowglow: "0 30px 60px -30px rgba(150,110,255,.75)", capsule: "rgba(255,255,255,.12)",
    },
    css: L => `
${L}{--num:${ROUND};--r:28px;--r2:20px}
${L} .mesh{inset:-12vh -12vw auto;height:124vh;opacity:1;filter:blur(64px);background:
  radial-gradient(40% 34% at 10% 12%,color-mix(in srgb,var(--mesh1) var(--w1),transparent),transparent 70%),
  radial-gradient(38% 32% at 90% 8%,color-mix(in srgb,var(--mesh2) var(--w2),transparent),transparent 70%),
  radial-gradient(36% 34% at 72% 58%,color-mix(in srgb,var(--mesh3) var(--w3),transparent),transparent 70%),
  radial-gradient(36% 30% at 16% 80%,color-mix(in srgb,var(--mesh4,var(--mesh1)) var(--w4),transparent),transparent 70%)}
${L} .pkview{--mesh1:var(--pkm1);--mesh2:var(--pkm2);--mesh3:var(--pkm3);--mesh4:var(--pkm4);--w1:var(--pkw);--w2:var(--pkw);--w3:var(--pkw);--w4:var(--pkw)}
${L} .holiday{--mesh1:var(--hm1);--mesh2:var(--hm2);--mesh3:var(--hm1);--mesh4:var(--hm2);--w1:var(--hw);--w2:var(--hw);--w3:var(--hw);--w4:var(--hw)}
${L} .lit{--w1:var(--lw1);--w2:var(--lw2);--w3:var(--lw1);--w4:var(--lw2)}
${L} .card{background:var(--sheen),var(--card);border:1px solid var(--rim);-webkit-backdrop-filter:blur(30px) saturate(185%);backdrop-filter:blur(30px) saturate(185%)}
/* the header floats */
${L} .bar{top:8px;margin:8px max(10px,calc(var(--edge) - 6px)) 0;border:1px solid var(--rim);border-radius:26px;background:var(--sheen),var(--bar);box-shadow:var(--shadow);-webkit-backdrop-filter:blur(30px) saturate(185%);backdrop-filter:blur(30px) saturate(185%)}
${L} .bar .wrap{padding:0 14px}
${L} .brand{font-weight:750}
${L} .brand i{border-radius:32%;background:linear-gradient(135deg,#ff7ac6,#a996ff 55%,#6fd3ff);box-shadow:inset 0 1px 0 rgba(255,255,255,.7),0 4px 10px -4px #a996ff}
${L} .area,${L} .seg{background:var(--track);box-shadow:inset 0 1px 2px rgba(0,0,0,.12),inset 0 0 0 1px var(--line)}
${L} .area a[aria-current],${L} .seg [aria-pressed=true],${L} .seg [aria-current]{background:linear-gradient(135deg,var(--fill1),var(--fill2) 62%,#ff9ad5);color:var(--on-fill);box-shadow:inset 0 1px 0 rgba(255,255,255,.75),0 6px 14px -6px var(--fill2)}
${L} .seg .pkopt[aria-pressed=true],${L} .seg .pkopt[aria-current]{background:linear-gradient(180deg,var(--g1),var(--g2));color:var(--on-gold);box-shadow:inset 0 1px 0 rgba(255,255,255,.75),0 6px 14px -6px var(--g2)}
${L} .title{font-weight:760;letter-spacing:-.045em}
${L} .btn,${L} .chip,${L} .pk{background:var(--capsule);border:1px solid var(--rim);box-shadow:inset 0 1px 0 rgba(255,255,255,.35),0 6px 14px -10px rgba(0,0,0,.4);-webkit-backdrop-filter:blur(16px) saturate(170%);backdrop-filter:blur(16px) saturate(170%)}
${L} .pk{color:var(--pkc)}
${L} .btn.p,${L} .chip[aria-pressed=true],${L} .chip[aria-current]{background:linear-gradient(135deg,var(--fill1),var(--fill2) 62%,#ff9ad5);color:var(--on-fill);border-color:transparent}
${L} .day{padding-bottom:10px}
${L} .day h3 .dn{color:var(--dn)}
${L} .day.now h3 .dn{background:linear-gradient(90deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
${L} .day.now{border:1px solid var(--rim);background:var(--sheen),linear-gradient(140deg,var(--now1),var(--now2)),var(--card);box-shadow:var(--shadow),var(--nowglow)}
${L} .pkview .day.now{background:var(--sheen),linear-gradient(140deg,color-mix(in srgb,var(--g2) 14%,transparent),transparent),var(--card);box-shadow:var(--shadow),0 30px 60px -32px var(--g2)}
${L} .pkview .day.now h3 .dn{background:none;-webkit-text-fill-color:currentColor;color:var(--gold-text)}
${L} .tm{font-family:var(--num);font-weight:740;color:var(--time)}
${L} .tm .ap{font-size:.72em;font-weight:700;color:var(--mute)}
${L} .tm small{font-family:var(--font)}
${L} .count b,${L} .next .big{font-family:var(--num)}
${L} .badge{padding-bottom:0;border-radius:30%;color:var(--badge-ink);background:var(--c1);
  background:radial-gradient(130% 80% at 50% -18%,rgba(255,255,255,.7),rgba(255,255,255,0) 62%),linear-gradient(165deg,color-mix(in srgb,var(--c1) 90%,#fff),color-mix(in srgb,var(--c1) 80%,var(--c2)));
  box-shadow:inset 0 1px 0 rgba(255,255,255,.85),inset 0 0 0 1px rgba(255,255,255,.3),var(--tile)}
${L} .dot{background:var(--c1);box-shadow:inset 0 1px 0 rgba(255,255,255,.7),0 0 0 1px rgba(255,255,255,.25)}
${L} .pk.live{background:linear-gradient(180deg,var(--g1),var(--g2));border-color:transparent;color:var(--on-gold);box-shadow:inset 0 1px 0 rgba(255,255,255,.75),0 8px 18px -8px var(--g2)}
${L} .pk.pko{background:var(--gold-tint);border-color:var(--gold-line);color:var(--gold-text)}
${L} .txt{color:var(--link)}
${L} .st{box-shadow:inset 0 0 0 1px var(--line)}
${L} .next{border:1px solid var(--rim);background:var(--sheen),linear-gradient(140deg,color-mix(in srgb,var(--c1) 16%,transparent),transparent),var(--card);box-shadow:var(--shadow),0 30px 60px -32px var(--c1)}
`,
  },

  /* ------------------------------------------------------------------ 3. Marquee */
  marquee: {
    name: "Marquee",
    pitch: "The shows are the colour. Every row is lit in its show's own colour, the times are huge, the headings are heavy, and everything else goes quiet.",
    light: {
      bg: "#faf9f6", solid: "#ffffff", card: "#ffffff", card2: "#f1f0ec",
      ink: "#0c0b10", mute: "#4f4d59", faint: "#5d5b67",
      line: "rgba(12,11,16,.09)", line2: "rgba(12,11,16,.2)", track: "rgba(12,11,16,.07)",
      accent: "#c8155f", accent2: "#5b3fd6", fill1: "#0c0b10", fill2: "#0c0b10", "on-fill": "#ffffff",
      gold: "#ffcd45", g1: "#ffcd45", g2: "#ffcd45", "gold-edge": "#c79a1c", "on-gold": "#1a1200", "gold-tint": "#fff2cc", "gold-line": "#e0bd5b", "gold-text": "#6f4b00",
      ok: "#11663a", "ok-bg": "#e0f2e7", bad: "#a8231f", "bad-bg": "#fbe7e6", focus: "#0b5fd0", "badge-ink": "#111114",
      thumb: "#0c0b10", shadow: "0 1px 0 rgba(12,11,16,.04),0 10px 26px -14px rgba(12,11,16,.22)",
      time: "#0c0b10", link: "#c8155f", dn: "#0c0b10", pkc: "#0c0b10", bar: "rgba(250,249,246,.86)",
      mesh1: "#ff4fae", mesh2: "#5b3fd6", w1: "9%", w2: "7%", pkm1: "#f5b301", pkm2: "#ff4fae", pkw: "10%", hm1: "#d62839", hm2: "#0b6e4f", hw: "9%", lw1: "10%", lw2: "7%",
      now1: "rgba(255,255,255,0)", sheen1: "rgba(255,255,255,0)", slab: "20%", slabnow: "30%", barmix: "0%", nowglow: "0 0 0 0 transparent",
    },
    dark: {
      bg: "#0b0a10", solid: "#16151d", card: "#16151d", card2: "#22212b",
      ink: "#ffffff", mute: "#bab8c8", faint: "#a6a4b6",
      line: "rgba(255,255,255,.09)", line2: "rgba(255,255,255,.2)", track: "rgba(255,255,255,.09)",
      accent: "#ff5cb3", accent2: "#b08cff", fill1: "#ffffff", fill2: "#ffffff", "on-fill": "#0b0a10",
      gold: "#ffd25a", g1: "#ffd25a", g2: "#ffd25a", "gold-edge": "#ffd25a", "on-gold": "#1a1200", "gold-tint": "#3a2f0c", "gold-line": "#7a6220", "gold-text": "#ffd25a",
      ok: "#3ddc6a", "ok-bg": "#12301c", bad: "#ff7a72", "bad-bg": "#3a1614", focus: "#4aa8ff", "badge-ink": "#111114",
      thumb: "#ffffff", shadow: "0 1px 0 rgba(255,255,255,.04) inset,0 14px 30px -16px rgba(0,0,0,.8)",
      time: "#ffffff", link: "#ff7cc2", dn: "#ffffff", pkc: "#ffffff", bar: "rgba(11,10,16,.82)",
      mesh1: "#ff4fae", mesh2: "#7a5cff", w1: "16%", w2: "12%", pkm1: "#ffc21a", pkm2: "#ff4fae", pkw: "12%", hm1: "#e63246", hm2: "#1a9a64", hw: "14%", lw1: "14%", lw2: "16%",
      now1: "rgba(255,255,255,0)", sheen1: "rgba(255,255,255,0)", slab: "17%", slabnow: "24%", barmix: "100%", nowglow: "0 0 44px -18px #ff4fae",
    },
    css: L => `
${L}{--num:${ROUND};--r:18px;--r2:14px}
${L} .mesh{inset:0;height:auto;opacity:1;filter:none;background:
  radial-gradient(60vmax 44vmax at 50% -12%,color-mix(in srgb,var(--mesh1) var(--w1),transparent),transparent 66%),
  radial-gradient(50vmax 40vmax at 100% 0%,color-mix(in srgb,var(--mesh2) var(--w2),transparent),transparent 66%)}
${L} .pkview{--mesh1:var(--pkm1);--mesh2:var(--pkm2);--w1:var(--pkw);--w2:var(--pkw)}
${L} .holiday{--mesh1:var(--hm1);--mesh2:var(--hm2);--w1:var(--hw);--w2:var(--hw)}
${L} .lit{--w1:var(--lw1);--w2:var(--lw2)}
${L} .tool .em{background:var(--track);box-shadow:inset 0 0 0 1px var(--line)}
${L} .bar{background:var(--bar)}
${L} .brand{font-weight:900;letter-spacing:-.04em;font-size:18px}
${L} .brand i{border-radius:6px;background:linear-gradient(135deg,#ff4fae,#7a5cff)}
${L} .area,${L} .seg{border-radius:12px}
${L} .area a,${L} .seg button,${L} .seg a{border-radius:9px;font-weight:800}
${L} .area a[aria-current],${L} .seg [aria-pressed=true],${L} .seg [aria-current]{background:var(--thumb);color:var(--on-fill);box-shadow:none}
${L} .seg .pkopt[aria-pressed=true],${L} .seg .pkopt[aria-current]{background:var(--gold);color:var(--on-gold);box-shadow:none}
${L} .title{font-weight:900;letter-spacing:-.055em;font-size:clamp(34px,5.6vw,56px);line-height:1}
${L} .hero h1{font-weight:900;letter-spacing:-.055em}
${L} h2.sec{font-weight:900;letter-spacing:-.045em}
${L} .lede{font-weight:500}
${L} .btn,${L} .chip,${L} .pk,${L} .st{border-radius:10px}
${L} .btn{font-weight:700;background:var(--card2);border-color:transparent}
${L} .btn.p,${L} .chip[aria-pressed=true],${L} .chip[aria-current]{background:var(--thumb);color:var(--on-fill);border-color:transparent}
${L} .pk{background:var(--card2);border-color:transparent;color:var(--pkc);font-weight:700}
${L} .pk.live{background:var(--gold);color:var(--on-gold);border-color:var(--gold-edge)}
${L} .pk.pko{background:var(--gold-tint);border-color:var(--gold-line);color:var(--gold-text)}
${L} .txt{color:var(--link);font-weight:700}
/* day cards: heavy names, the Tonight card is the poster */
${L} .day h3{font-size:24px;font-weight:900;letter-spacing:-.045em}
${L} .day h3 .dn{color:var(--dn)}
${L} .day.now{border:2px solid transparent;background:linear-gradient(var(--card),var(--card)) padding-box,linear-gradient(120deg,#ff4fae,#7a5cff 55%,#4dc9ff) border-box;box-shadow:var(--shadow),var(--nowglow)}
${L} .day.now h3{font-size:clamp(34px,6vw,44px);line-height:1;text-transform:uppercase;letter-spacing:-.05em}
${L} .day.now h3 .dn{background:linear-gradient(90deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
${L} .pkview .day.now{background:linear-gradient(var(--card),var(--card)) padding-box,linear-gradient(120deg,var(--gold),var(--gold-edge)) border-box}
${L} .pkview .day.now h3 .dn{background:none;-webkit-text-fill-color:currentColor;color:var(--gold-text)}
${L} .day>header{align-items:flex-end}
/* rows: a slab of the show's colour, a colour bar, a huge time */
${L} .row{position:relative;border-top:0;margin:6px -8px;padding:0 8px 0 14px;border-radius:14px;background:linear-gradient(90deg,color-mix(in srgb,var(--c1) var(--slab),transparent),color-mix(in srgb,var(--c1) 4%,transparent) 72%)}
${L} .day.now .row{background:linear-gradient(90deg,color-mix(in srgb,var(--c1) var(--slabnow),transparent),color-mix(in srgb,var(--c1) 6%,transparent) 78%)}
${L} .row::before{content:"";position:absolute;left:0;top:0;bottom:0;width:5px;border-radius:14px 0 0 14px;background:color-mix(in srgb,var(--c1) var(--barmix),var(--c2))}
${L} .day .k+.row>button,${L} .day .k+.nopk>.row:first-child>button{padding-top:11px}
${L} .tm{font-family:var(--num);font-weight:800;font-size:25px;letter-spacing:-.04em;color:var(--time);line-height:1}
${L} .tm .ap{display:block;font-size:11px;font-weight:800;letter-spacing:.04em;color:var(--mute);margin-top:3px}
${L} .tm small{font-family:var(--font);margin-top:1px}
${L} .what b{font-weight:800;letter-spacing:-.03em}
${L} .count b,${L} .next .big{font-family:var(--num);font-weight:900}
${L} .badge{padding-bottom:0;border-radius:9px;color:var(--bt,#fff);background:linear-gradient(var(--c1) 0 4px,var(--c2) 4px);font-weight:900}
${L} .dot{border-radius:3px;background:var(--c2);box-shadow:inset 0 3px 0 var(--c1)}
${L} .lu-it .tm,${L} .ep .when .tm,${L} .next .tm{font-size:inherit;letter-spacing:-.02em}
${L} .lu-it .tm .ap,${L} .ep .when .tm .ap,${L} .next .tm .ap{display:inline;font-size:.72em;margin:0}
${L} .next{border-width:2px}
@media (min-width:1440px){${L} .row .tm{font-size:21px}${L} .row .tm .ap{display:inline;margin-left:1px}${L} .row{padding-left:12px}${L} .day.now h3{font-size:26px}}
`,
  },
};
const ORDER = Object.keys(LOOKS);
const vars = o => Object.entries(o).map(([k, v]) => `--${k}:${v}`).join(";");

function css() {
  let out = `/* REVIEW ONLY: candidate looks for the Phase D mockups. Generated by src/looks.js.
   One look is chosen by a class on <html> (set by review.js from ?look=). No class = the first mockups ("Quiet").
   The same class on any box shows that look inside the box (the samples on the index page).
   The look Brent picks is folded into ui.css; this file is then deleted. */
.ic{display:none;width:1.05em;height:1.05em;flex:none;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
[class*="look-"] .ic{display:inline}
[data-only]{display:none}
html:not([class*="look-"]) [data-only~="quiet"]{display:revert}
@property --spin{syntax:"<angle>";inherits:false;initial-value:0deg}
@keyframes lkring{to{--spin:360deg}}
`;
  for (const id of ORDER) {
    const k = LOOKS[id], L = ".look-" + id;
    out += `\n/* ===== ${k.name} ===== */\n${L},${L} .lt{color-scheme:light;${vars(k.light)}}\n${L} .dk{color-scheme:dark;${vars(k.dark)}}\n@media (prefers-color-scheme:dark){${L}{color-scheme:dark;${vars(k.dark)}}}\n${k.css(L).trim()}\n${L} [data-only~="${id}"]{display:revert}\n${L} .banner .btn{background:rgba(255,255,255,.18);border-color:rgba(255,255,255,.55);color:#fff;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none}\n`;
  }
  return out;
}

/* ---------- contrast: every look, both themes, worst case ----------
   Text on a translucent card can sit over the brightest part of the colour wash, so each pair is checked over the
   plain page AND over every wash colour at its full strength, and the lowest ratio is the one reported. */
const hex = h => { h = h.replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
const parse = c => { c = String(c).trim(); if (c[0] === "#") return [...hex(c), 1]; const m = c.match(/rgba?\(([^)]+)\)/); if (!m) throw new Error("not a plain colour: " + c); const p = m[1].split(",").map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
const over = (top, bot) => { const a = top[3]; return [0, 1, 2].map(i => top[i] * a + bot[i] * (1 - a)).concat(1); };
const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
const pct = s => parseFloat(s) / 100;

// Backdrops a card or page text can sit on: the plain page, plus each colour of the wash at its full strength.
// Default palette, the Peacock view, the holiday preset, and show pages (lit by each show's bright and deep colour).
function backdrops(t, shows) {
  const bg = parse(t.bg), out = [bg], add = (col, w) => { if (col && w) out.push(over([...hex(col), pct(w)], bg)); };
  [1, 2, 3, 4].forEach(i => add(t["mesh" + i], t["w" + i]));
  [1, 2, 3, 4].forEach(i => add(t["pkm" + i], t.pkw));
  add(t.hm1, t.hw); add(t.hm2, t.hw);
  for (const [, c1, c2] of shows) { add(c1, t.lw1); add(c2, t.lw2); }
  add("#00a7a0", t.lw2);   // the beta page's fourth colour
  return out;
}
function check(shows) {   // shows: [[code, c1, c2]]
  const rows = [];
  for (const id of ORDER) for (const th of ["light", "dark"]) {
    const t = LOOKS[id][th], backs = backdrops(t, shows), card = parse(t.card), sheen = parse(t.sheen1), now = parse(t.now1);
    const min = (fg, surf) => Math.min(...backs.map(b => { const s = surf(b); return ratio(over(parse(fg), s), s); }));
    const page = b => b, onCard = b => over(sheen, over(card, b)), onNow = b => over(sheen, over(now, over(card, b))), pill = col => b => over(parse(col), onNow(b));
    const pairs = [
      ["Main text on the page", t.ink, page, 4.5], ["Second-line text on the page", t.mute, page, 4.5], ["Fine print on the page", t.faint, page, 4.5],
      ["Main text on a card", t.ink, onCard, 4.5], ["Second-line text on a card", t.mute, onCard, 4.5], ["Fine print on a card", t.faint, onCard, 4.5],
      ["Second-line text on the Tonight card", t.mute, onNow, 4.5], ["Air time on the Tonight card", t.time, onNow, 4.5], ["Text link on the Tonight card", t.link, onNow, 4.5],
      ["Day name on a card (large)", t.dn, onCard, 3], ["Tonight heading, gradient start (large)", t.accent, onNow, 3], ["Tonight heading, gradient end (large)", t.accent2, onNow, 3],
      ["Status: Confirmed", t.ok, pill(t["ok-bg"]), 4.5], ["Status: Unconfirmed", t.bad, pill(t["bad-bg"]), 4.5], ["Status: Listing, Reported", t.mute, pill(t.track), 4.5],
      ["Peacock: coming pill", t.pkc, pill(t.card2), 4.5], ["Peacock: Watch in a list (tinted gold)", t["gold-text"], pill(t["gold-tint"]), 4.5],
    ].map(([name, fg, surf, need]) => ({ name, need, r: min(fg, surf) }));
    const flat = (name, fg, bgc, need = 4.5) => pairs.push({ name, need, r: ratio(parse(fg), parse(bgc)) });
    flat("Switch: selected, gradient start", t["on-fill"], t.fill1); flat("Switch: selected, gradient end", t["on-fill"], t.fill2);
    flat("Peacock: Watch on Peacock, gold start", t["on-gold"], t.g1); flat("Peacock: Watch on Peacock, gold end", t["on-gold"], t.g2);
    if (t.slabnow) {   // Marquee: a row is a slab of the show's colour over the card
      const slab = fg => Math.min(...shows.map(([, c1]) => { const s = over([...hex(c1), pct(t.slabnow)], over(card, parse(t.bg))); return ratio(over(parse(fg), s), s); }));
      pairs.push({ name: "Row slab (Tonight): show name", need: 4.5, r: slab(t.ink) }, { name: "Row slab (Tonight): second line", need: 4.5, r: slab(t.mute) }, { name: "Row slab (Tonight): air time", need: 4.5, r: slab(t.time) });
    }
    rows.push({ id, name: LOOKS[id].name, theme: th, pairs, low: pairs.reduce((a, b) => (b.r / b.need < a.r / a.need ? b : a)), fails: pairs.filter(p => p.r < p.need) });
  }
  return rows;
}
// show tiles: which letter colour each look uses, and the lowest ratio under the letters
function tiles(shows) {   // shows: [[code, c1, c2]]
  const INK = [17, 17, 20, 1], WHITE = [255, 255, 255, 1], mix = (a, b, p) => [0, 1, 2].map(i => a[i] * p + b[i] * (1 - p)).concat(1);
  return shows.map(([code, c1h, c2h]) => {
    const c1 = [...hex(c1h), 1], c2 = [...hex(c2h), 1], white = ratio(WHITE, c2) >= 4.5;
    return { code, c1: c1h, c2: c2h, bt: white ? "#fff" : "#111114",
      neon: Math.min(ratio(INK, c1), ratio(INK, mix(c1, c2, .9))),        // letters sit between c1 and c1 with about 10% of c2
      glass: Math.min(ratio(INK, c1), ratio(INK, mix(c1, c2, .9))),
      marquee: ratio(white ? WHITE : INK, c2) };
  });
}
module.exports = { LOOKS, ORDER, css, vars, check, tiles, ratio, parse };
