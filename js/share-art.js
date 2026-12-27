/* 共有する画像の絵。ツールごとに別の絵を描く（js/share.js が、使うときだけ読み込む）。
   TDArt.draw({ art: "絵の名前", ... }) → Promise<canvas>（1200×630） */
(function () {
  "use strict";
  const W = 1200, H = 630, TAU = Math.PI * 2;
  const FUDE = '"Yuji Syuku"', MIN = '"Shippori Mincho B1"', MARU = '"Zen Maru Gothic"';
  const BACK = ',"Hiragino Sans","Yu Gothic",Meiryo,sans-serif';
  const CSS = { [FUDE]: "Yuji+Syuku", [MIN]: "Shippori+Mincho+B1:wght@800", [MARU]: "Zen+Maru+Gothic:wght@700" };
  const comma = (n) => Math.round(n).toLocaleString("ja-JP");
  const url = () => "tooldock.github.io" + location.pathname.replace(/index\.html$/, "");
  const weight = (f) => f === MIN ? 800 : f === MARU ? 700 : 400;
  let g;

  /* 毎回同じ並びになる乱数 */
  function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

  function text(t, x, y, size, font, color, o = {}) {
    const w = weight(font);
    const set = () => { g.font = `${w} ${size}px ${font}${BACK}`; };
    set();
    if (o.max) while (g.measureText(t).width > o.max && size > 14) { size -= 2; set(); }
    g.textAlign = o.align || "center"; g.textBaseline = "middle";
    if (o.line) { g.lineJoin = "round"; g.lineWidth = o.lw || size * .16; g.strokeStyle = o.line; g.strokeText(t, x, y); }
    g.fillStyle = color; g.fillText(t, x, y);
    return g.measureText(t).width;
  }
  /* 数字を大きく、後ろの単位を小さく */
  function big(num, unit, x, y, size, font, color, o = {}) {
    const wd = (s) => { g.font = `${weight(font)} ${s}px ${font}${BACK}`; const a = g.measureText(num).width; g.font = `${weight(font)} ${s * .5}px ${font}${BACK}`; return [a, g.measureText(unit).width]; };
    let [a, b] = wd(size);
    while (o.max && a + b + size * .06 > o.max && size > 24) { size -= 2; [a, b] = wd(size); }
    const all = a + b + size * .06, left = o.align === "left" ? x : x - all / 2;
    const p = { align: "left", line: o.line, lw: o.lw };
    text(num, left, y, size, font, color, p);
    text(unit, left + a + size * .06, y + size * .17, size * .5, font, color, p);
  }
  function rr(x, y, w, h, r) { g.beginPath(); g.roundRect ? g.roundRect(x, y, w, h, r) : g.rect(x, y, w, h); }
  function grad(x0, y0, x1, y1, ...c) { const k = g.createLinearGradient(x0, y0, x1, y1); c.forEach((v, i) => k.addColorStop(i / (c.length - 1), v)); return k; }
  function shadow(on, b = 24, y = 10, c = "rgba(0,0,0,.3)") { g.shadowColor = on ? c : "transparent"; g.shadowBlur = on ? b : 0; g.shadowOffsetY = on ? y : 0; }
  function at(x, y, rot, fn, sc = 1) { g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc); fn(); g.restore(); }
  /* ---- 小さい絵 ---- */
  const star = (r) => { g.beginPath(); for (let i = 0; i < 10; i++) { const q = i % 2 ? r * .45 : r, a = i * Math.PI / 5 - Math.PI / 2; g.lineTo(q * Math.cos(a), q * Math.sin(a)); } g.closePath(); g.fill(); };

  /* ---- 質感 ---- */
  let grain;
  function noise(alpha, mode = "overlay") {      /* 紙や布のざらつき */
    if (!grain) { const n = document.createElement("canvas"); n.width = n.height = 256; const q = n.getContext("2d"), im = q.createImageData(256, 256), R = rng(77); for (let i = 0; i < im.data.length; i += 4) { im.data[i] = im.data[i + 1] = im.data[i + 2] = 90 + R() * 130; im.data[i + 3] = 255; } q.putImageData(im, 0, 0); grain = n; }
    g.save(); g.globalAlpha = alpha; g.globalCompositeOperation = mode; g.fillStyle = g.createPattern(grain, "repeat"); g.fillRect(-W, -H, W * 3, H * 3); g.restore();
  }
  function glow(x, y, r, c) { const k = g.createRadialGradient(x, y, 0, x, y, r); k.addColorStop(0, c); k.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = k; g.fillRect(x - r, y - r, r * 2, r * 2); }
  function vignette(a = .55) { const k = g.createRadialGradient(W / 2, H / 2, 220, W / 2, H / 2, 760); k.addColorStop(0, "rgba(0,0,0,0)"); k.addColorStop(1, `rgba(0,0,0,${a})`); g.fillStyle = k; g.fillRect(0, 0, W, H); }
  const gold = (y, h) => { const k = g.createLinearGradient(0, y - h / 2, 0, y + h / 2); [[0, "#fff3c4"], [.28, "#f0cd76"], [.5, "#b98527"], [.56, "#fbe7a6"], [.8, "#d9a93f"], [1, "#8f6118"]].forEach((c) => k.addColorStop(...c)); return k; };
  const goldH = (x0, x1) => grad(x0, 0, x1, 0, "#9c6f1e", "#f6dd94", "#c4922f", "#fff0bd", "#b07d22", "#efcf7e", "#8f6118");
  function fibers(n, c, x, y, w, h) { const R = rng(21); g.lineCap = "round"; for (let i = 0; i < n; i++) { const a = R() * TAU, l = 14 + R() * 44, px = x + R() * w, py = y + R() * h; g.strokeStyle = c; g.globalAlpha = .15 + R() * .5; g.lineWidth = .5 + R() * 1.1; g.beginPath(); g.moveTo(px, py); g.quadraticCurveTo(px + l * .6 * Math.cos(a + .5), py + l * .6 * Math.sin(a + .5), px + l * Math.cos(a), py + l * Math.sin(a)); g.stroke(); } g.globalAlpha = 1; g.lineCap = "butt"; }
  function flakes(n, seed) { const R = rng(seed); for (let i = 0; i < n; i++) { const s = 2 + R() * R() * 15; at(...((x, y) => [x > 560 && y > 80 ? x - 560 : x, y])(R() * W, R() * H), R() * TAU, () => { g.globalAlpha = .35 + R() * .6; g.fillStyle = grad(-s, -s, s, s, "#fff0b8", "#c99534", "#f5d98c"); g.beginPath(); g.moveTo(-s, -s * R()); g.lineTo(s * R(), -s); g.lineTo(s, s * R()); g.lineTo(-s * R(), s); g.closePath(); g.fill(); }); } g.globalAlpha = 1; }
  function waves(c, r = 46) { g.strokeStyle = c; g.lineWidth = 1.4; for (let j = 0; j < H / (r * .5) + 3; j++) for (let i = -1; i < W / (r * 2) + 1; i++) for (const q of [1, .74, .48, .22]) { g.beginPath(); g.arc(i * r * 2 + (j % 2) * r, j * r * .5, r * q, Math.PI * 1.17, Math.PI * 1.83); g.stroke(); } }
  /* 紙幣のような、細い線を重ねた模様 */
  function rosette(cx, cy, r, c, k = 12, a = 1) { g.save(); g.globalAlpha = a; g.strokeStyle = c; g.lineWidth = .9; for (let m = 0; m < 14; m++) { const ph = m / 14 * TAU; g.beginPath(); for (let i = 0; i <= 360; i++) { const t = i / 360 * TAU, q = r * (.68 + .3 * Math.sin(k * t + ph)) * (1 - .018 * m); g.lineTo(cx + q * Math.cos(t), cy + q * Math.sin(t)); } g.stroke(); } g.restore(); }
  function braid(x, y, w, h, c) { g.strokeStyle = c; g.lineWidth = 1; for (let m = 0; m < 9; m++) { g.beginPath(); for (let i = 0; i <= w; i += 4) g.lineTo(x + i, y + h / 2 * Math.sin(i / 25 + m / 9 * TAU)); g.stroke(); } }
  /* 金の箔押しの数字 */
  function foil(num, unit, x, y, size, o = {}) {
    const B = (dx, dy, c) => big(num, unit, x + dx, y + dy, size, MIN, c, { max: o.max, align: o.align });
    g.shadowColor = "rgba(0,0,0,.55)"; g.shadowBlur = 16; g.shadowOffsetY = 7; B(0, 0, "#7a4f10"); shadow(false);
    B(0, 3, "#6d470f"); B(0, -1.5, "#fff8dc"); B(0, 0, gold(y, size * .86));
  }

  /* ---- ジャンボ宝くじ：券 ---- */
  const JUMBO = {
    nenmatsu: { bg: ["#7c0d18", "#3a0409"], ink: "#9c1220", sub: "#4c2413", line: "#c98a4a", paper: ["#fffaf0", "#f6e6c6"], k: 12 },
    valentine: { bg: ["#a83562", "#4d0f2c"], ink: "#a3204f", sub: "#54203a", line: "#dc8fa9", paper: ["#fffafa", "#f8dfe5"], k: 8 },
    halloween: { bg: ["#4a2a78", "#170a2c"], ink: "#b2500f", sub: "#3a2150", line: "#d9a066", paper: ["#fffaf0", "#f7e0c0"], k: 7 },
    summer: { bg: ["#0f6c95", "#062a42"], ink: "#0b5684", sub: "#123c54", line: "#7fbcd4", paper: ["#fbffff", "#dbeef4"], k: 16 },
    dream: { bg: ["#1b6b48", "#07281a"], ink: "#17603f", sub: "#1e4030", line: "#90bd93", paper: ["#fdfff8", "#e3efd6"], k: 10 }
  };
  function ticket(d) {
    const p = JUMBO[Object.keys(JUMBO).find((k) => d.id.startsWith(k)) || "dream"];
    const k = g.createRadialGradient(W * .4, 200, 50, W / 2, H / 2, 760); k.addColorStop(0, p.bg[0]); k.addColorStop(1, p.bg[1]); g.fillStyle = k; g.fillRect(0, 0, W, H);
    waves("rgba(255,220,150,.13)"); noise(.35);
    at(W / 2, H / 2, -.018, () => {
      const w = 1080, h = 506, x = -w / 2, y = -h / 2, cut = x + 800;
      const path = () => { g.beginPath(); g.rect(x, y, w, h); };
      shadow(true, 46, 24, "rgba(0,0,0,.6)"); g.fillStyle = grad(x, y, x + w, y + h, ...p.paper); path(); g.fill(); shadow(false);
      g.save(); path(); g.clip();
      rosette(x + 400, y + 292, 330, p.line, p.k, .34); rosette(x + 400, y + 292, 190, p.line, p.k * 2, .3); rosette(cut + 140, y + 250, 190, p.line, p.k, .3);
      for (const q of [[x, y], [cut, y], [x, y + h], [cut, y + h]]) rosette(q[0], q[1], 120, p.line, p.k, .4);
      fibers(70, p.line, x, y, w, h); noise(.28);
      g.fillStyle = grad(x, y, x + w, y + h * .6, "rgba(255,255,255,.5)", "rgba(255,255,255,0)", "rgba(120,80,30,.09)"); g.fillRect(x, y, w, h); g.restore();
      /* 枠 */
      g.strokeStyle = p.ink; g.lineWidth = 2.5; g.strokeRect(x + 22, y + 22, 756, h - 44); g.lineWidth = 1; g.strokeRect(x + 40, y + 40, 720, h - 80);
      g.save(); g.beginPath(); g.rect(x + 23, y + 23, 754, 16); g.rect(x + 23, y + h - 39, 754, 16); g.clip(); braid(x + 23, y + 31, 754, 14, p.ink); braid(x + 23, y + h - 31, 754, 14, p.ink); g.restore();
      /* 切り取り線の穴 */
      for (let q = y + 9; q < y + h; q += 17) { g.fillStyle = "rgba(0,0,0,.5)"; g.beginPath(); g.arc(cut, q, 3.6, 0, TAU); g.fill(); g.fillStyle = "rgba(255,255,255,.7)"; g.beginPath(); g.arc(cut + .8, q + 1.8, 3, 0, Math.PI); g.fill(); g.fillStyle = p.bg[1]; g.beginPath(); g.arc(cut, q, 2.8, 0, TAU); g.fill(); }
      const cx = x + 400;
      text(d.name, cx, y + 98, 66, MIN, p.ink, { max: 660 });
      g.fillStyle = goldH(cx - 300, cx + 300); g.fillRect(cx - 300, y + 143, 600, 3);
      text("当　せ　ん　金", cx, y + 184, 26, MIN, p.sub);
      big(comma(d.win), "円", cx + 2, y + 291, 158, MIN, "rgba(0,0,0,.16)", { max: 660 });
      big(comma(d.win), "円", cx, y + 287, 158, MIN, grad(0, y + 220, 0, y + 350, p.ink, p.bg[1]), { max: 660 });
      text(d.wins || "当せんなし", cx, y + 392, 32, MIN, p.sub, { max: 650 });
      text(url(), cx, y + 440, 20, MARU, p.sub, { max: 640 });
      const sx = cut + 140, row = (a, b, yy, c, s = 40) => { text(a, sx, yy, 20, MIN, p.sub); text(b, sx, yy + 39, s, MIN, c, { max: 236 }); };
      row(d.word === "口" ? "口数" : "枚数", `${comma(d.n)}${d.word || "枚"}${d.how ? "・" + d.how.replace(/で$/, "") : ""}`, y + 62, p.sub);
      row("買った額", comma(d.cost) + "円", y + 158, p.sub);
      row("収支", (d.net > 0 ? "＋" : d.net < 0 ? "−" : "") + comma(Math.abs(d.net)) + "円", y + 254, d.net < 0 ? "#234f86" : "#b3121b", 46);
      g.strokeStyle = p.line; g.lineWidth = 1; for (const q of [138, 234, 334]) { g.beginPath(); g.moveTo(sx - 112, y + q); g.lineTo(sx + 112, y + q); g.stroke(); }
      /* 朱印 */
      at(sx, y + 416, -.14, () => { const c = d.net > 0 ? "#c0141c" : "rgba(150,30,30,.72)", t = d.net > 0 ? ["大", "吉"] : d.win ? ["残", "念"] : ["は", "ず", "れ"]; g.strokeStyle = c; g.lineWidth = 5; g.beginPath(); g.arc(0, 0, 58, 0, TAU); g.stroke(); g.lineWidth = 1.5; g.beginPath(); g.arc(0, 0, 50, 0, TAU); g.stroke(); if (t.length === 2) t.forEach((v, i) => text(v, 0, -22 + i * 44, 44, FUDE, c)); else text(t.join(""), 0, 2, 32, FUDE, c); });
    });
    vignette(.4);
  }

  /* ---- ロト：抽せんの玉 ---- */
  function balls(d) {
    const th = d.id === "loto7" ? ["#5a3508", "#170b02", "#ffc861"] : d.id === "miniloto" ? ["#0f5a37", "#031a10", "#8ff0b4"] : ["#123f78", "#030d20", "#7dbdff"];
    const k = g.createRadialGradient(W / 2, 250, 30, W / 2, 300, 820); k.addColorStop(0, th[0]); k.addColorStop(1, th[1]); g.fillStyle = k; g.fillRect(0, 0, W, H);
    g.save(); g.globalCompositeOperation = "screen";
    for (const [x, a] of [[170, .3], [430, .11], [770, -.11], [1030, -.3]]) at(x, -60, -a, () => { const q = grad(0, 0, 0, 560, "rgba(255,255,255,.2)", "rgba(255,255,255,0)"); g.fillStyle = q; g.beginPath(); g.moveTo(-14, 0); g.lineTo(14, 0); g.lineTo(130, 560); g.lineTo(-130, 560); g.fill(); });
    const R = rng(8); for (let i = 0; i < 34; i++) { g.globalAlpha = .1 + R() * .3; glow(R() * W, R() * 420, 8 + R() * 34, th[2]); } g.restore();
    g.fillStyle = grad(0, 384, 0, H, "rgba(0,0,0,.12)", "rgba(0,0,0,.5)"); g.fillRect(0, 384, W, H - 384);
    g.fillStyle = grad(0, 0, W, 0, "rgba(255,255,255,0)", "rgba(255,255,255,.5)", "rgba(255,255,255,0)"); g.fillRect(0, 383, W, 1.5);
    const C = [["#ff5a4d", "#a30b12", "#3f0205"], ["#ffa63d", "#c95a00", "#4d1f00"], ["#ffe04a", "#c99700", "#4f3700"], ["#58d06b", "#137a30", "#022e0e"], ["#55a8ff", "#0f55b5", "#021f4a"], ["#b07cf5", "#5a24a8", "#1e0744"], ["#ff83b5", "#bd1f63", "#470521"]];
    const ball = (x, y, r, t, i) => {
      const c = C[i % 7], q = g.createRadialGradient(x - r * .32, y - r * .42, r * .04, x, y, r); q.addColorStop(0, "#fff"); q.addColorStop(.16, c[0]); q.addColorStop(.62, c[1]); q.addColorStop(1, c[2]);
      g.fillStyle = q; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
      g.save(); g.beginPath(); g.arc(x, y, r, 0, TAU); g.clip(); g.fillStyle = grad(0, y + r * .5, 0, y + r, "rgba(255,255,255,0)", "rgba(255,255,255,.28)"); g.fillRect(x - r, y + r * .5, r * 2, r * .5); g.restore();
      const w = g.createRadialGradient(x - r * .15, y - r * .2, 0, x, y, r * .64); w.addColorStop(0, "#fff"); w.addColorStop(.8, "#f1ede4"); w.addColorStop(1, "#bdb5a5"); g.fillStyle = w; g.beginPath(); g.arc(x, y + r * .02, r * .62, 0, TAU); g.fill();
      text(t, x, y + r * .06, r * .98, MIN, "#17171b");
      g.save(); g.globalAlpha = .75; g.fillStyle = grad(0, y - r * .92, 0, y - r * .5, "rgba(255,255,255,.95)", "rgba(255,255,255,0)"); g.beginPath(); g.ellipse(x - r * .1, y - r * .7, r * .44, r * .2, -.12, 0, TAU); g.fill(); g.restore();
    };
    text(`${d.name}を${comma(d.n)}口買ってみた`, W / 2, 84, 52, MIN, "#fff", { max: 1080 });
    text("当　せ　ん　金", W / 2, 150, 26, MIN, th[2]);
    const s = comma(d.win), ds = s.replace(/,/g, "").length, cs = s.length - ds, r = Math.min(86, 1040 / (ds * 2.06 + cs * .42 + 1.2)), base = 392;
    const all = (ds * 2.06 + cs * .42 + 1.2) * r, y = base - r;
    const row = () => { let x = W / 2 - all / 2, i = 0; for (const c of s) { if (c === ",") { text(",", x + r * .21, y + r * .5, r * .95, MIN, "#fff"); x += r * .42; } else { ball(x + r * 1.03, y, r, c, i++); x += r * 2.06; } } text("円", x + r * .62, y + r * .42, r * .95, MIN, "#fff"); };
    for (let q = 0; q < 12; q++) { g.save(); g.beginPath(); g.rect(0, base + q * 6, W, 6); g.clip(); g.translate(0, base * 2); g.scale(1, -1); g.globalAlpha = .3 * (1 - q / 12); row(); g.restore(); }   /* 床への映り込み */
    row();
    text(d.wins || "当せんなし", W / 2, 500, 36, MIN, "#fff", { max: 1080 });
    text(`買った額 ${comma(d.cost)}円　　収支 ${d.net < 0 ? "−" : "＋"}${comma(Math.abs(d.net))}円`, W / 2, 550, 30, MIN, d.net < 0 ? "#cfe0f5" : "#ffd66b", { max: 1080 });
    text(url(), W / 2, 600, 20, MARU, "rgba(255,255,255,.6)");
  }

  /* ---- お年玉：ポチ袋 ---- */
  function pochi(d) {
    const k = g.createRadialGradient(330, 260, 40, 560, 320, 860); k.addColorStop(0, "#a81a26"); k.addColorStop(1, "#4c050d"); g.fillStyle = k; g.fillRect(0, 0, W, H);
    fibers(260, "#ff9c8f", 0, 0, W, H); noise(.45); flakes(110, 4); glow(320, 300, 420, "rgba(255,190,110,.22)");
    const n = Math.min(5, d.kids), P = [["#fffdf6", "#efe5d0"], ["#b61e2c", "#7a0a16"], ["#1f3a5f", "#0d1d36"], ["#d9b45c", "#a87b22"], ["#2c6650", "#12382a"]];
    const cord = (y, c) => { g.lineCap = "round"; for (let i = 0; i < 5; i++) { const q = y + i * 5; g.strokeStyle = "rgba(0,0,0,.28)"; g.lineWidth = 4.6; g.beginPath(); g.moveTo(-121, q + 2); g.lineTo(121, q + 2); g.stroke(); g.strokeStyle = c(i); g.lineWidth = 4; g.beginPath(); g.moveTo(-121, q); g.lineTo(121, q); g.stroke(); }
      for (const m of [-1, 1]) for (let i = 0; i < 5; i++) { const e = i * 5; for (const [lw, col, o] of [[4.8, "rgba(0,0,0,.25)", 2], [4, c(i), 0]]) { g.lineWidth = lw; g.strokeStyle = col; g.beginPath(); g.moveTo(0, y + 10 + o); g.bezierCurveTo(m * (62 + e), y - 74 - e + o, m * (112 + e), y + 6 + o, m * 8, y + 12 + o); g.stroke(); g.beginPath(); g.moveTo(m * 4, y + 14 + o); g.quadraticCurveTo(m * (30 + e), y + 34 + o, m * (46 + e * 1.4), y + 82 - e + o); g.stroke(); } }
      g.fillStyle = c(0); rr(-13, y - 3, 26, 28, 8); g.fill(); g.strokeStyle = "rgba(0,0,0,.25)"; g.lineWidth = 1; g.stroke(); g.lineCap = "butt"; };
    for (let q = n - 1; q >= 0; q--) { const m = q - (n - 1) / 2;
      at(318 + m * (n > 3 ? 48 : 66), 322 + Math.abs(m) * 10, m * .1 + (n === 1 ? -.05 : 0), () => {
        const w = 244, h = 430, x = -w / 2, y = -h / 2;
        shadow(true, 30, 16, "rgba(0,0,0,.55)"); g.fillStyle = grad(x, y, x + w, y + h, ...P[q]); g.fillRect(x, y, w, h); shadow(false);
        g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); fibers(60, q ? "#fff" : "#c9b48a", x, y, w, h);
        g.fillStyle = "rgba(0,0,0,.1)"; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.lineTo(x + w, y + 44); g.lineTo(x, y + 44); g.fill(); g.fillStyle = "rgba(255,255,255,.45)"; g.fillRect(x, y + 44, w, 1.5);
        g.fillStyle = goldH(x, x + w); g.fillRect(x + w - 42, y, 3, h); g.fillRect(x + w - 34, y, 1.5, h);
        g.fillStyle = grad(x, 0, x + w, 0, "rgba(255,255,255,.22)", "rgba(255,255,255,0)", "rgba(0,0,0,.12)"); g.fillRect(x, y, w, h); g.restore();
        ["お", "年", "玉"].forEach((t, i) => text(t, 0, y + 92 + i * 60, 56, FUDE, q ? "#fdf0cf" : "#1c1512"));
        cord(56, (i) => i > 2 ? "#c9983a" : (q === 1 ? "#fff6e0" : i ? "#d8323c" : "#e9c263"));
      }); }
    const x = 850; text("お年玉の合計", x, 128, 46, MIN, "#fbe9c4");
    g.fillStyle = goldH(x - 260, x + 260); g.fillRect(x - 260, 172, 520, 2);
    foil(comma(d.total), "円", x, 272, 150, { max: 590 });
    d.list.slice(0, 4).forEach((t, i) => text(t, x, 394 + i * 44, 30, MIN, "#fff4e2", { max: 560 }));
    text(url(), x, 588, 20, MARU, "rgba(255,240,215,.7)"); vignette(.45);
  }

  /* ---- 厄年：絵馬 ---- */
  function ema(d) {
    const b = g.createRadialGradient(W / 2, 260, 60, W / 2, 330, 800); b.addColorStop(0, "#54301c"); b.addColorStop(1, "#0d0605"); g.fillStyle = b; g.fillRect(0, 0, W, H);
    const R = rng(14); g.save(); g.globalCompositeOperation = "screen"; for (let i = 0; i < 46; i++) { g.globalAlpha = .15 + R() * .4; glow(R() * W, R() * H, 24 + R() * 70, ["#ff8a2b", "#ffca6b", "#c2331b"][i % 3]); } g.restore();
    g.fillStyle = grad(0, 0, 0, 40, "#5e3318", "#2b1408"); g.fillRect(0, 0, W, 34); g.fillStyle = "rgba(0,0,0,.4)"; g.fillRect(0, 34, W, 5);
    const p = () => { g.beginPath(); g.moveTo(196, 196); g.lineTo(600, 92); g.lineTo(1004, 196); g.lineTo(1004, 588); g.lineTo(196, 588); g.closePath(); };
    const cord = (x0, x1) => { for (const [lw, c] of [[17, "rgba(0,0,0,.35)"], [14, "#8d1019"], [11, "#c9222d"]]) { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); g.moveTo(x0, 146); g.quadraticCurveTo(x0 + (x1 - x0) * .2, 60, x1, 6); g.stroke(); } for (let t = 0; t < 1; t += .07) { const u = 1 - t, m = x0 + (x1 - x0) * .2, px = u * u * x0 + 2 * u * t * m + t * t * x1, py = u * u * 146 + 2 * u * t * 60 + t * t * 6; g.strokeStyle = "rgba(70,0,8,.55)"; g.lineWidth = 2; g.beginPath(); g.moveTo(px - 6, py + 4); g.lineTo(px + 6, py - 5); g.stroke(); } };
    g.save(); g.translate(0, 9); g.fillStyle = "#6b3d17"; shadow(true, 50, 26, "rgba(0,0,0,.75)"); p(); g.fill(); g.restore(); shadow(false);
    g.fillStyle = grad(0, 92, 0, 588, "#f1d3a0", "#dcae6d", "#cf9a55"); p(); g.fill();
    g.save(); p(); g.clip();
    for (let i = 0; i < 240; i++) { const y = 60 + i * 2.3, a = Math.sin(i * .21) * 9; g.strokeStyle = `rgba(${110 + R() * 40},${62 + R() * 26},24,${.04 + R() * R() * .3})`; g.lineWidth = .5 + R() * 1.9; g.beginPath(); g.moveTo(180, y + a); for (let x = 180; x <= 1020; x += 30) { const dx = (x - 860) / 95, bump = 34 * Math.exp(-dx * dx) * Math.sign(y - 470) * Math.exp(-Math.abs(y - 470) / 60); g.lineTo(x, y + a + Math.sin(x / 170 + i * .05) * 7 + bump); } g.stroke(); }
    noise(.3); g.fillStyle = grad(196, 92, 1004, 588, "rgba(255,245,215,.4)", "rgba(255,255,255,0)", "rgba(70,30,0,.28)"); g.fillRect(180, 60, 840, 540);
    g.strokeStyle = "rgba(90,45,10,.35)"; g.lineWidth = 16; p(); g.stroke(); g.restore();
    g.strokeStyle = "rgba(255,240,205,.75)"; g.lineWidth = 1.6; p(); g.stroke();
    for (const x of [574, 626]) { g.fillStyle = "#1d0d05"; g.beginPath(); g.arc(x, 148, 10, 0, TAU); g.fill(); g.strokeStyle = "rgba(255,235,190,.6)"; g.lineWidth = 1.5; g.beginPath(); g.arc(x, 149, 10.5, .2, Math.PI - .2); g.stroke(); } cord(574, 560); cord(626, 640);
    const ink = (t, y, s, c, m) => { text(t, W / 2, y + 1.5, s, FUDE, "rgba(255,240,205,.5)", { max: m }); text(t, W / 2, y, s, FUDE, c, { max: m }); };
    ink(`${d.year}年の厄年`, 234, 44, "#2a160a", 700); ink(d.v, 356, 152, d.bad ? "#a30d16" : "#170c06", 750); ink(d.who, 474, 36, "#2a160a", 740);
    text(url(), W / 2, 546, 20, MARU, "#6b3f17");
    at(918, 500, .08, () => { g.fillStyle = "rgba(178,22,28,.88)"; rr(-36, -36, 72, 72, 6); g.fill(); const t = d.bad ? ["厄", "除"] : ["安", "心"]; t.forEach((v, i) => text(v, 0, -16 + i * 33, 32, FUDE, "#f7dfb5")); });
    vignette(.35);
  }

  /* ---- ナンバーズ：回転する数字 ---- */
  function reels(d) {
    const k = g.createRadialGradient(W / 2, 280, 40, W / 2, 310, 800); k.addColorStop(0, "#1c5a50"); k.addColorStop(1, "#03110f"); g.fillStyle = k; g.fillRect(0, 0, W, H); rosette(W / 2, 300, 560, "#8fe0cd", 18, .1); noise(.3);
    const kind = (d.name.match(/（([^・）]*)/) || ["", ""])[1];
    text(`${d.name.replace(/（.*/, "")}${kind ? "（" + kind + "）" : ""}を${comma(d.n)}口買ってみた`, W / 2, 84, 50, MIN, "#fff", { max: 1080 }); text("当　せ　ん　金", W / 2, 150, 26, MIN, "#e7c778");
    const s = comma(d.win).split(""), dg = s.filter((c) => c !== ",").length, cm = s.length - dg, w = Math.min(138, 950 / (dg + .24 * cm + .75)), all = dg * w + cm * w * .24, x0 = W / 2 - (all + w * .75) / 2, y0 = 200, h = 210; let x = x0;
    shadow(true, 44, 22, "rgba(0,0,0,.7)"); g.fillStyle = gold(y0 + h / 2, h + 60); rr(x0 - 30, y0 - 30, all + 60, h + 60, 22); g.fill(); shadow(false);
    g.fillStyle = grad(0, y0 - 14, 0, y0 + h + 14, "#3d2806", "#120b02", "#5c4012"); rr(x0 - 14, y0 - 14, all + 28, h + 28, 12); g.fill();
    for (const c of s) {
      if (c === ",") { text(",", x + w * .12, y0 + h * .68, w * .62, MIN, "#f3d995"); x += w * .24; continue; }
      g.save(); rr(x + 3, y0, w - 6, h, 6); g.clip(); g.fillStyle = "#fbf6e8"; g.fillRect(x, y0, w, h);
      const v = Number(c); text(String((v + 9) % 10), x + w / 2, y0 - 4, w * .86, MIN, "#5c564b"); text(String((v + 1) % 10), x + w / 2, y0 + h + 8, w * .86, MIN, "#5c564b"); text(c, x + w / 2, y0 + h / 2 + 2, w * 1.06, MIN, "#a10f1b");
      g.fillStyle = grad(0, y0, 0, y0 + h, "rgba(0,0,0,.88)", "rgba(0,0,0,.18)", "rgba(255,255,255,.3)", "rgba(0,0,0,0)", "rgba(0,0,0,.22)", "rgba(0,0,0,.9)"); g.fillRect(x, y0, w, h); g.restore(); x += w;
    }
    g.fillStyle = "rgba(200,20,30,.75)"; g.fillRect(x0 - 26, y0 + h / 2 - 1, 14, 3); g.fillRect(x0 + all + 12, y0 + h / 2 - 1, 14, 3);
    text("円", x0 + all + 34 + w * .32, y0 + h * .68, w * .58, MIN, gold(y0 + h * .68, w * .58));
    text(d.wins || "当せんなし", W / 2, 492, 34, MIN, "#fff", { max: 1080 });
    text(`買った額 ${comma(d.cost)}円　　収支 ${d.net < 0 ? "−" : "＋"}${comma(Math.abs(d.net))}円`, W / 2, 544, 30, MIN, d.net < 0 ? "#c3e5dc" : "#ffd66b", { max: 1080 });
    text(url(), W / 2, 598, 20, MARU, "rgba(255,255,255,.55)"); vignette(.4);
  }

  /* ---- ビンゴ5：いちばん良かった等級のライン数だけそろったカード ---- */
  const LINES = { 0: [2, 3], 1: [3, 5], 2: [1, 3, 5, 7], 3: [0, 1, 3, 5, 7, 8], 4: [0, 2, 5, 6, 7, 8], 5: [1, 2, 3, 5, 6, 7, 8], 6: [0, 2, 3, 5, 6, 7, 8], 8: [0, 1, 2, 3, 5, 6, 7, 8] };
  function bingo(d) {
    const k = g.createRadialGradient(320, 250, 40, 560, 320, 860); k.addColorStop(0, "#2f6a4a"); k.addColorStop(1, "#07231a"); g.fillStyle = k; g.fillRect(0, 0, W, H); noise(.6); fibers(420, "#0b2e20", 0, 0, W, H); glow(310, 200, 460, "rgba(255,240,190,.16)");
    const on = LINES[d.lines] || LINES[0], R = rng(d.win + d.n);
    at(318, 318, -.045, () => {
      const x = -222, y = -272, w = 444, h = 544;
      for (const q of [10, 5]) { shadow(true, 24, 12, "rgba(0,0,0,.5)"); g.fillStyle = "#d8cdb4"; g.fillRect(x + q, y + q, w, h); } shadow(false);
      g.fillStyle = grad(x, y, x + w, y + h, "#fffcf3", "#f1e6cc"); g.fillRect(x, y, w, h); g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); fibers(60, "#b89b66", x, y, w, h); noise(.3); g.restore();
      g.strokeStyle = "#8f1a28"; g.lineWidth = 2; g.strokeRect(x + 14, y + 14, w - 28, h - 28); g.fillStyle = "#8f1a28"; g.fillRect(x + 22, y + 22, w - 44, 84); text("ビンゴ5", 0, y + 66, 46, MIN, "#fbeecb");
      const token = (tx, ty) => { g.save(); g.globalAlpha = .84; shadow(true, 10, 6, "rgba(0,0,0,.5)"); const q = g.createRadialGradient(tx - 15, ty - 18, 3, tx, ty, 54); q.addColorStop(0, "#ff9a90"); q.addColorStop(.35, "#cf2533"); q.addColorStop(1, "#75060f"); g.fillStyle = q; g.beginPath(); g.arc(tx, ty, 51, 0, TAU); g.fill(); shadow(false); g.strokeStyle = "rgba(255,255,255,.35)"; g.lineWidth = 2; g.beginPath(); g.arc(tx, ty, 41, 0, TAU); g.stroke(); g.restore(); };
      for (let i = 0; i < 9; i++) {
        const tx = -132 + (i % 3) * 132, ty = -88 + Math.floor(i / 3) * 134, m = i < 4 ? i : i - 1, hit = i === 4 || on.includes(i), t = i === 4 ? "FREE" : String(m * 5 + 1 + Math.floor(R() * 5));
        g.strokeStyle = "#b99a78"; g.lineWidth = 1.5; g.strokeRect(tx - 64, ty - 64, 128, 128);
        if (hit) token(tx + (R() - .5) * 9, ty + (R() - .5) * 9);
        text(t, tx, ty + 2, i === 4 ? 30 : 64, MIN, hit ? "#fff" : "#2a211c");
      }
    });
    const x = 872; text(`${comma(d.n)}口買ってみた`, x, 118, 46, MIN, "#fff", { max: 560 });
    g.fillStyle = goldH(x - 260, x + 260); g.fillRect(x - 260, 160, 520, 2); text("当　せ　ん　金", x, 200, 24, MIN, "#e7c778");
    foil(comma(d.win), "円", x, 292, 142, { max: 570 });
    text((d.wins || "当せんなし").replace(/（\d+ライン）/g, ""), x, 408, 32, MIN, "#fff", { max: 570 });
    text(`買った額 ${comma(d.cost)}円`, x, 462, 28, MIN, "#cfe5d6", { max: 570 }); text(`収支 ${d.net < 0 ? "−" : "＋"}${comma(Math.abs(d.net))}円`, x, 506, 32, MIN, d.net < 0 ? "#cfe5d6" : "#ffd66b", { max: 570 });
    text(url(), x, 588, 20, MARU, "rgba(255,255,255,.55)"); vignette(.4);
  }

  /* ---- ガチャ：レア度の色のカード ---- */
  function gacha(d) {
    const k = g.createRadialGradient(W / 2, 320, 20, W / 2, 320, 780); k.addColorStop(0, "#6b4ab8"); k.addColorStop(.35, "#2c1a66"); k.addColorStop(1, "#05030f"); g.fillStyle = k; g.fillRect(0, 0, W, H);
    const R = rng(5); g.save(); g.globalCompositeOperation = "screen";
    at(W / 2, 330, .1, () => { for (let i = 0; i < 46; i++) { const a = R() * TAU, q = .008 + R() * .035, r = g.createRadialGradient(0, 0, 60, 0, 0, 760); r.addColorStop(0, `rgba(255,225,160,${.1 + R() * .25})`); r.addColorStop(1, "rgba(120,80,255,0)"); g.fillStyle = r; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 780, a, a + q); g.fill(); } });
    for (let i = 0; i < 90; i++) { g.globalAlpha = .2 + R() * .8; const px = R() * W, py = R() * H, s = 3 + R() * R() * 26; glow(px, py, s, "rgba(255,240,205,.95)"); if (s > 15) { g.fillStyle = "rgba(255,250,230,.9)"; g.fillRect(px - s * 1.3, py - .6, s * 2.6, 1.2); g.fillRect(px - .6, py - s * 1.3, 1.2, s * 2.6); } } g.restore();
    text(`${comma(d.pulls)}回引いた結果`, W / 2, 66, 48, MIN, "#fff", { max: 1080 });
    const C = [["#ff8fc8", "#ffe38a", "#8af0e0", "#b69bff", "#ff8fc8"], ["#8f6118", "#fff0bd", "#c4922f", "#ffeeb0", "#8f6118"], ["#6d7686", "#ffffff", "#9aa5b8", "#f3f6fb", "#6d7686"], ["#6e3b1c", "#f5c49c", "#a5633a", "#edb58a", "#6e3b1c"], ["#23415f", "#a9cfee", "#48759c", "#9cc4e6", "#23415f"]], A = ["#ffe9a8", "#f3cf74", "#e6ecf5", "#eeb58c", "#a9cfee"];
    const list = d.tiers.slice(0, 5), n = list.length, w0 = Math.min(236, 1080 / (n + .3) - 22), gap = w0 + 26;
    list.map((t, i) => [t, i]).reverse().forEach(([t, i]) => {
      const m = i - (n - 1) / 2, w = i ? w0 : w0 * 1.12, h = i ? 356 : 404, x = -w / 2, y = -h / 2;
      at(W / 2 + m * gap, 328 + Math.abs(m) * 7, m * .028, () => {
        if (!i) { g.save(); g.globalCompositeOperation = "screen"; glow(0, 0, 330, "rgba(255,215,130,.55)"); g.restore(); }
        shadow(true, 34, 20, "rgba(0,0,0,.65)"); g.fillStyle = grad(x, y, x + w, y + h, ...C[i]); rr(x, y, w, h, 14); g.fill(); shadow(false);
        const q = g.createRadialGradient(0, -30, 10, 0, 0, h * .62); q.addColorStop(0, "#3a2f63"); q.addColorStop(1, "#0b0819"); g.fillStyle = q; rr(x + 9, y + 9, w - 18, h - 18, 8); g.fill();
        g.save(); rr(x + 9, y + 9, w - 18, h - 18, 8); g.clip(); rosette(0, 18, w * .5, A[i], 8 + i * 2, .22);
        g.fillStyle = grad(x, y, x + w, y + h * .7, "rgba(255,255,255,.2)", "rgba(255,255,255,0)", "rgba(255,255,255,.07)", "rgba(255,255,255,0)"); g.fillRect(x, y, w, h); g.restore();
        g.strokeStyle = A[i]; g.globalAlpha = .55; g.lineWidth = 1; rr(x + 17, y + 17, w - 34, h - 34, 5); g.stroke(); g.globalAlpha = 1;
        const st = Math.max(1, 5 - i); for (let e = 0; e < st; e++) at((e - (st - 1) / 2) * w * .135, y + 50, 0, () => { g.fillStyle = grad(0, -14, 0, 14, "#fff", A[i]); star(w * .056); });
        const nm = [...t.name], two = nm.length > 7, mid = Math.ceil(nm.length / 2);
        (two ? [nm.slice(0, mid).join(""), nm.slice(mid).join("")] : [t.name]).forEach((v, e) => text(v, 0, y + (two ? 90 + e * 31 : 104), two ? 25 : 31, MIN, "#fff", { max: w - 46 }));
        foil(comma(t.num), "枚", 0, 34, i ? 100 : 124, { max: w - 48 });
        text(t.rate, 0, y + h - 46, 22, MIN, A[i], { max: w - 46 });
      });
    });
    text("ガチャシミュレーター　" + url(), W / 2, 600, 20, MARU, "rgba(255,255,255,.6)"); vignette(.35);
  }

  /* ---- 人生の残り回数：あと見られる回数ぶんの桜 ---- */
  function bloom(r, tint) {      /* 花びら1枚ずつに濃淡をつけた桜 */
    for (let i = 0; i < 5; i++) { g.save(); g.rotate(i / 5 * TAU); const q = g.createLinearGradient(0, 0, 0, -r); q.addColorStop(0, "#d96a8e"); q.addColorStop(.32, tint[0]); q.addColorStop(1, tint[1]); g.fillStyle = q; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(r * .66, -r * .28, r * .56, -r * .92, r * .15, -r); g.lineTo(0, -r * .84); g.lineTo(-r * .15, -r); g.bezierCurveTo(-r * .56, -r * .92, -r * .66, -r * .28, 0, 0); g.fill(); g.strokeStyle = "rgba(190,80,115,.28)"; g.lineWidth = Math.max(.6, r * .022); g.stroke(); g.restore(); }
    for (let i = 0; i < 11; i++) { const a = i / 11 * TAU, q = r * (i % 2 ? .4 : .31); g.strokeStyle = "rgba(180,50,90,.75)"; g.lineWidth = Math.max(.6, r * .025); g.beginPath(); g.moveTo(0, 0); g.lineTo(q * Math.cos(a), q * Math.sin(a)); g.stroke(); g.fillStyle = "#f2c14a"; g.beginPath(); g.arc(q * Math.cos(a), q * Math.sin(a), r * .05, 0, TAU); g.fill(); }
  }
  function sakuraArt(d) {
    g.fillStyle = grad(0, 0, W, H, "#141a33", "#2c2646", "#5d3a58"); g.fillRect(0, 0, W, H);
    glow(905, 250, 520, "rgba(255,190,205,.28)"); glow(880, 210, 150, "rgba(255,246,220,.5)"); g.fillStyle = grad(0, 110, 0, 320, "#fffbea", "#f6dfb8"); g.beginPath(); g.arc(885, 215, 104, 0, TAU); g.fill(); noise(.25);
    /* 枝。花はこの近くに咲かせる */
    const R = rng(3), seg = [];
    const branch = (x, y, a, l, w, k) => { let px = x, py = y; for (let i = 0; i < 7; i++) { a += (R() - .5) * .34; const nx = px + l / 7 * Math.cos(a), ny = py + l / 7 * Math.sin(a); g.strokeStyle = "#1a0f16"; g.lineCap = "round"; g.lineWidth = w * (1 - i / 9); g.beginPath(); g.moveTo(px, py); g.lineTo(nx, ny); g.stroke(); g.strokeStyle = "rgba(255,205,190,.16)"; g.lineWidth = Math.max(.5, w * .16); g.beginPath(); g.moveTo(px, py - w * .25); g.lineTo(nx, ny - w * .2); g.stroke(); if (w < 22) seg.push([nx, ny]); if (k && i > 0 && i % 2) branch(nx, ny, a + (i % 4 === 1 ? .75 : -.75), l * .56, w * .5, k - 1); px = nx; py = ny; } g.lineCap = "butt"; };
    branch(1235, 560, -2.55, 640, 34, 2); branch(1230, 330, -2.75, 520, 22, 2); branch(1225, 640, -2.98, 560, 24, 2);
    const n = Math.max(0, Math.min(150, d.n)), r = Math.min(38, 262 / Math.sqrt(n || 1)), pt = [], ok = (x, y) => x > 590 + r && x < W - r - 6 && y > r + 8 && y < H - r - 8 && ((x - 940) / 350) ** 2 + ((y - 310) / 330) ** 2 < 1;
    const sp = seg.filter((q) => ok(...q));
    for (let t = 0; pt.length < n && t < 60000; t++) { const q = sp[Math.floor(R() * sp.length)], far = t < 20000 ? 1.4 : 3.2, x = q[0] + (R() - .5) * r * far * 2, y = q[1] + (R() - .5) * r * far * 2; if (ok(x, y) && pt.every((e) => Math.hypot(e[0] - x, e[1] - y) > r * (t < 40000 ? 1.75 : 1.35))) pt.push([x, y]); }
    const T = [["#f7c3d3", "#fff3f6"], ["#f3aec4", "#fde3ea"], ["#fbd6e0", "#ffffff"]];
    pt.forEach(([x, y], i) => at(x, y, R() * TAU, () => { shadow(true, 8, 3, "rgba(20,5,20,.45)"); g.fillStyle = "#f3b9cb"; g.beginPath(); g.arc(0, 0, r * .4, 0, TAU); g.fill(); shadow(false); bloom(r * (.92 + R() * .16), T[i % 3]); }));
    text(`${d.life}歳まで生きるとしたら`, 78, 128, 34, MIN, "#e9cfd8", { align: "left", max: 480 }); text("桜は、あと", 78, 212, 54, MIN, "#fff", { align: "left" });
    big(comma(d.n), "回", 70, 346, 220, MIN, grad(0, 250, 0, 440, "#fff", "#f7b7c9"), { align: "left", max: 500 });
    g.fillStyle = "rgba(247,183,201,.6)"; g.fillRect(80, 462, 300, 1.5); text(`お正月は、あと${comma(d.ny)}回`, 78, 500, 34, MIN, "#e9cfd8", { align: "left", max: 480 });
    text(url(), 78, 580, 20, MARU, "rgba(255,255,255,.55)", { align: "left" });
    return pt.length;
  }

  /* ---- お年玉付年賀はがき ---- */
  function hagaki(d) {
    const R = rng(31); g.fillStyle = grad(0, 0, 0, H, "#5a3a22", "#2c190d"); g.fillRect(0, 0, W, H);      /* 木の机 */
    for (let i = 0; i < 300; i++) { const y = i * 2.2; g.strokeStyle = `rgba(${R() > .5 ? "20,8,2" : "190,130,80"},${R() * .2})`; g.lineWidth = .5 + R() * 2; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(400, y + R() * 16 - 8, 800, y + R() * 16 - 8, W, y + R() * 10 - 5); g.stroke(); } noise(.35); glow(420, 160, 620, "rgba(255,225,170,.2)");
    const card = (fn) => { shadow(true, 34, 16, "rgba(0,0,0,.6)"); g.fillStyle = grad(-500, -270, 500, 270, "#fffefa", "#f3ecdd"); g.fillRect(-500, -262, 1000, 524); shadow(false); if (fn) { g.save(); g.beginPath(); g.rect(-500, -262, 1000, 524); g.clip(); fn(); g.restore(); } };
    at(622, 326, .055, () => card()); at(590, 318, .02, () => card());
    at(598, 312, -.018, () => card(() => {
      const x = -500, y = -262, w = 1000, h = 524, red = "#c22832"; fibers(60, "#cdbf9f", x, y, w, h);
      /* 初日の出と雲 */
      g.save(); g.beginPath(); g.rect(x, y, w, 418); g.clip(); const q = g.createRadialGradient(330, 30, 10, 330, 30, 230); q.addColorStop(0, "rgba(214,40,40,.3)"); q.addColorStop(1, "rgba(214,40,40,.13)"); g.fillStyle = q; g.beginPath(); g.arc(330, 40, 205, 0, TAU); g.fill();
      for (const [cx, cy, l] of [[170, 70, 300], [250, 108, 260], [360, 146, 220]]) { g.fillStyle = goldH(cx, cx + l); g.globalAlpha = .45; rr(cx, cy, l, 11, 6); g.fill(); g.globalAlpha = 1; } g.restore();
      g.strokeStyle = red; g.lineWidth = 2.5; for (let i = 0; i < 7; i++) g.strokeRect(x + 520 + i * 60 + (i > 2 ? 12 : 0), y + 34, 46, 58);
      /* 切手の部分 */
      g.fillStyle = grad(x + 40, y + 32, x + 160, y + 190, "#c9303a", "#8d121d"); g.fillRect(x + 40, y + 32, 124, 156); g.fillStyle = "#fffdf6"; for (let i = 0; i <= 12; i++) for (const yy of [y + 32, y + 188]) { g.beginPath(); g.arc(x + 40 + i * 10.33, yy, 3, 0, TAU); g.fill(); } for (let i = 0; i <= 15; i++) for (const xx of [x + 40, x + 164]) { g.beginPath(); g.arc(xx, y + 32 + i * 10.4, 3, 0, TAU); g.fill(); }
      g.strokeStyle = "#f0cd76"; g.lineWidth = 1.5; g.strokeRect(x + 51, y + 43, 102, 134); text("年", x + 102, y + 81, 52, FUDE, "#fbe9b8"); text("賀", x + 102, y + 140, 52, FUDE, "#fbe9b8");
      text(`年賀状${comma(d.n)}枚で運だめし`, 30, y + 152, 38, FUDE, "#2a2320", { max: 680 }); text(d.v, 0, y + 270, 146, FUDE, d.hit ? "#a8141f" : "#2f2926", { max: 880 }); text(d.sub || "", 0, y + 372, 36, FUDE, "#2a2320", { max: 880 });
      g.save(); g.beginPath(); g.rect(x + 30, y + 418, w - 60, 12); g.clip(); braid(x + 30, y + 424, w - 60, 10, red); g.restore();
      text("お年玉", x + 100, y + 474, 36, FUDE, red); text(d.hit ? "おめでとうございます" : "来年もよろしくお願いします", x + 172, y + 474, 28, FUDE, "#4a403a", { align: "left" }); text(url(), x + w - 40, y + 476, 20, MARU, "#8a7d70", { align: "right" });
    })); vignette(.45);
  }

  /* ---- 恵方：方位盤 ---- */
  function compass(d) {
    const k = g.createRadialGradient(320, 280, 40, 560, 320, 880); k.addColorStop(0, "#1d3d56"); k.addColorStop(1, "#040c14"); g.fillStyle = k; g.fillRect(0, 0, W, H); waves("rgba(225,195,120,.13)", 52); noise(.35);
    at(322, 315, 0, () => {
      const ring = (r, f) => { g.fillStyle = f; g.beginPath(); g.arc(0, 0, r, 0, TAU); g.fill(); };
      shadow(true, 46, 24, "rgba(0,0,0,.75)"); ring(276, "#7a5316"); shadow(false); ring(276, grad(-276, -276, 276, 276, "#fff0bd", "#a87421", "#f3d587", "#7c5414", "#e2b95c")); ring(256, grad(-250, -250, 250, 250, "#6b4712", "#e9c878", "#8a5f1b")); ring(248, "#10202c");
      const q = g.createRadialGradient(-60, -80, 20, 0, 0, 246); q.addColorStop(0, "#fffdf4"); q.addColorStop(1, "#e7d8b4"); ring(243, q); rosette(0, 0, 150, "#a88748", 16, .35);
      for (let i = 0; i < 180; i++) { g.save(); g.rotate(i * 2 * Math.PI / 180); const b = i % 45 === 0, m = i % 5 === 0; g.fillStyle = b ? "#8d121d" : "#4a3920"; g.fillRect(b ? -2 : -.7, -234, b ? 4 : 1.4, b ? 22 : m ? 15 : 8); g.restore(); }
      g.strokeStyle = "#8a6a35"; g.lineWidth = 1.2; for (const r of [208, 160, 154]) { g.beginPath(); g.arc(0, 0, r, 0, TAU); g.stroke(); }
      ["北", "北東", "東", "南東", "南", "南西", "西", "北西"].forEach((t, i) => { const a = i * Math.PI / 4; text(t, 184 * Math.sin(a), -184 * Math.cos(a), i % 2 ? 21 : 38, FUDE, i ? "#2a2018" : "#a30d16"); });
      const a = d.deg * Math.PI / 180; g.save(); g.rotate(a); g.fillStyle = "rgba(190,25,35,.16)"; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 208, -Math.PI / 2 - .1, -Math.PI / 2 + .1); g.fill(); g.restore();
      at(0, 0, a, () => { for (const [m, up, dn] of [[-1, "#e5414b", "#dfe3e8"], [1, "#8f0d18", "#8d949e"]]) { shadow(m < 0, 12, 7, "rgba(0,0,0,.45)"); g.fillStyle = up; g.beginPath(); g.moveTo(0, -150); g.lineTo(m * 21, 0); g.lineTo(0, 0); g.fill(); g.fillStyle = dn; g.beginPath(); g.moveTo(0, 132); g.lineTo(m * 21, 0); g.lineTo(0, 0); g.fill(); } shadow(false); });
      ring(17, grad(-17, -17, 17, 17, "#fff3c4", "#8f6118")); ring(6, "#4a3009");
      g.save(); g.beginPath(); g.arc(0, 0, 243, 0, TAU); g.clip(); g.fillStyle = grad(-200, -240, 60, 60, "rgba(255,255,255,.5)", "rgba(255,255,255,.04)", "rgba(255,255,255,0)"); g.beginPath(); g.ellipse(-60, -130, 250, 150, -.5, 0, TAU); g.fill(); g.restore();
    });
    const x = 888; text(`${d.year}年の恵方`, x, 176, 50, MIN, "#f1dfb0"); g.fillStyle = goldH(x - 250, x + 250); g.fillRect(x - 250, 222, 500, 2);
    text(d.v, x, 316, 104, MIN, gold(316, 96), { max: 560 }); text("恵方巻はこの向きで", x, 420, 34, MIN, "#fff", { max: 560 });
    text(url(), x, 560, 20, MARU, "rgba(255,255,255,.55)"); vignette(.4);
  }

  const ART = { ticket: [ticket, MIN, FUDE, MARU], balls: [balls, MIN, MARU], reels: [reels, MIN, MARU], bingo: [bingo, MIN, MARU], gacha: [gacha, MIN, MARU], sakura: [sakuraArt, MIN, MARU], ema: [ema, FUDE, MARU], hagaki: [hagaki, FUDE, MARU], pochi: [pochi, MIN, FUDE, MARU], compass: [compass, MIN, FUDE, MARU] };
  const linked = {};
  const wait = (p, ms) => Promise.race([p, new Promise((r) => setTimeout(r, ms))]).catch(() => {});
  function css(f) {
    return linked[f] || (linked[f] = new Promise((r) => { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = `https://fonts.googleapis.com/css2?family=${CSS[f]}&display=swap`; l.onload = l.onerror = r; document.head.appendChild(l); }));
  }
  /* 絵の中の文字を集めて、その書体が届いてから本番を描く（届かなければ端末の書体で描く） */
  async function draw(d) {
    const [fn, ...fonts] = ART[d.art];
    const paint = () => { const c = document.createElement("canvas"); c.width = W; c.height = H; g = c.getContext("2d"); fn(d); return c; };
    await wait(Promise.all(fonts.map(css)), 3000);
    const used = {}, real = CanvasRenderingContext2D.prototype.fillText;
    const c = document.createElement("canvas"); c.width = W; c.height = H; g = c.getContext("2d");
    g.fillText = function (t, x, y) { const f = fonts.find((k) => g.font.includes(k.slice(1, -1))); if (f) used[f] = (used[f] || "") + t; real.call(g, t, x, y); };
    fn(d);
    await wait(Promise.all(Object.entries(used).map(([f, t]) => document.fonts.load(`${weight(f)} 40px ${f}`, t))), 4000);
    return paint();
  }
  window.TDArt = { draw };
})();
