/* 共有する画像の絵。ツールごとに別の絵を描く（js/share.js が、使うときだけ読み込む）。
   TDArt.draw({ art: "絵の名前", ... }) → Promise<canvas>（1200×630） */
(function () {
  "use strict";
  const W = 1200, H = 630, TAU = Math.PI * 2;
  const DELA = '"Dela Gothic One"', POP = '"Mochiy Pop One"', FUDE = '"Yuji Syuku"', MIN = '"Shippori Mincho B1"', MARU = '"Zen Maru Gothic"';
  const BACK = ',"Hiragino Sans","Yu Gothic",Meiryo,sans-serif';
  const CSS = { [DELA]: "Dela+Gothic+One", [POP]: "Mochiy+Pop+One", [FUDE]: "Yuji+Syuku", [MIN]: "Shippori+Mincho+B1:wght@700", [MARU]: "Zen+Maru+Gothic:wght@700" };
  const comma = (n) => Math.round(n).toLocaleString("ja-JP");
  const url = () => "tooldock.github.io" + location.pathname.replace(/index\.html$/, "");
  let g;

  /* 毎回同じ並びになる乱数 */
  function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

  function text(t, x, y, size, font, color, o = {}) {
    const w = font === MIN || font === MARU ? 700 : 400;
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
    const wd = (s) => { g.font = `${font === MIN ? 700 : 400} ${s}px ${font}${BACK}`; const a = g.measureText(num).width; g.font = `${font === MIN ? 700 : 400} ${s * .5}px ${font}${BACK}`; return [a, g.measureText(unit).width]; };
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
  function rays(cx, cy, n, c) { g.fillStyle = c; for (let i = 0; i < n; i++) { const a = i / n * TAU; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + 1500 * Math.cos(a), cy + 1500 * Math.sin(a)); g.lineTo(cx + 1500 * Math.cos(a + Math.PI / n), cy + 1500 * Math.sin(a + Math.PI / n)); g.fill(); } }
  function stamp(t, x, y, rot, size, color, font = DELA) {
    at(x, y, rot, () => {
      g.font = `400 ${size}px ${font}${BACK}`; const w = g.measureText(t).width + size * .9, h = size * 1.6;
      g.strokeStyle = color; g.lineWidth = size * .12; rr(-w / 2, -h / 2, w, h, size * .25); g.stroke();
      g.lineWidth = 2; rr(-w / 2 + size * .15, -h / 2 + size * .15, w - size * .3, h - size * .3, size * .15); g.stroke();
      text(t, 0, 2, size, font, color);
    });
  }

  /* ---- 小さい絵 ---- */
  const heart = (r) => { g.beginPath(); g.moveTo(0, r * .9); g.bezierCurveTo(-r * 1.6, -r * .2, -r * .8, -r * 1.2, 0, -r * .4); g.bezierCurveTo(r * .8, -r * 1.2, r * 1.6, -r * .2, 0, r * .9); g.fill(); };
  const star = (r) => { g.beginPath(); for (let i = 0; i < 10; i++) { const q = i % 2 ? r * .45 : r, a = i * Math.PI / 5 - Math.PI / 2; g.lineTo(q * Math.cos(a), q * Math.sin(a)); } g.closePath(); g.fill(); };
  const plum = (r) => { for (let i = 0; i < 5; i++) { const a = i / 5 * TAU - Math.PI / 2; g.beginPath(); g.arc(r * .55 * Math.cos(a), r * .55 * Math.sin(a), r * .45, 0, TAU); g.fill(); } };
  const bat = (r) => { g.beginPath(); g.moveTo(0, -r * .3); g.quadraticCurveTo(r * .5, -r * .9, r * 1.5, -r * .5); g.quadraticCurveTo(r * 1.2, 0, r * 1.1, r * .4); g.quadraticCurveTo(r * .7, 0, r * .45, r * .4); g.quadraticCurveTo(r * .2, r * .2, 0, r * .7); g.quadraticCurveTo(-r * .2, r * .2, -r * .45, r * .4); g.quadraticCurveTo(-r * .7, 0, -r * 1.1, r * .4); g.quadraticCurveTo(-r * 1.2, 0, -r * 1.5, -r * .5); g.quadraticCurveTo(-r * .5, -r * .9, 0, -r * .3); g.fill(); };
  const wave = (r) => { g.lineWidth = r * .16; g.strokeStyle = g.fillStyle; for (const k of [1, .66, .33]) { g.beginPath(); g.arc(0, 0, r * k, Math.PI, TAU); g.stroke(); } };
  function sakura(r, c, core) {
    g.fillStyle = c;
    for (let i = 0; i < 5; i++) { g.save(); g.rotate(i / 5 * TAU); g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(r * .62, -r * .3, r * .5, -r * .95, r * .16, -r); g.lineTo(0, -r * .82); g.lineTo(-r * .16, -r); g.bezierCurveTo(-r * .5, -r * .95, -r * .62, -r * .3, 0, 0); g.fill(); g.restore(); }
    g.fillStyle = core; g.beginPath(); g.arc(0, 0, r * .17, 0, TAU); g.fill();
  }

  /* ---- ジャンボ宝くじ：券 ---- */
  const JUMBO = {
    nenmatsu: { bg: ["#8f1219", "#c8202b"], paper: ["#fff6dc", "#ffe39a"], ink: "#b5121b", sub: "#5b2a12", deco: "#e8b93c", d: plum },
    valentine: { bg: ["#b3245f", "#f06a9b"], paper: ["#fff3f6", "#ffd0dd"], ink: "#c2185b", sub: "#5a2036", deco: "#f59ab8", d: heart },
    halloween: { bg: ["#2b1450", "#5b2a92"], paper: ["#fff1dc", "#ffc277"], ink: "#d35400", sub: "#3b1f5e", deco: "#8e5cc4", d: bat },
    summer: { bg: ["#0277a8", "#29b6e8"], paper: ["#f2fcff", "#b9ebfa"], ink: "#0068a8", sub: "#0d3b56", deco: "#5cc6e6", d: wave },
    dream: { bg: ["#0e7a4b", "#3dbb7a"], paper: ["#f7fff0", "#cdf2b8"], ink: "#0b7a45", sub: "#1c4a30", deco: "#f2c230", d: star }
  };
  function ticket(d) {
    const p = JUMBO[Object.keys(JUMBO).find((k) => d.id.startsWith(k)) || "dream"], R = rng(7);
    g.fillStyle = grad(0, 0, W, H, ...p.bg); g.fillRect(0, 0, W, H);
    rays(W / 2, H / 2, 18, "rgba(255,255,255,.07)");
    at(W / 2, H / 2 - 6, -.025, () => {
      const w = 1090, h = 500, x = -w / 2, y = -h / 2, cut = x + w - 290;
      const path = () => { g.beginPath(); g.moveTo(x, y); g.lineTo(cut - 18, y); g.arc(cut, y, 18, Math.PI, 0, true); g.lineTo(x + w, y); g.lineTo(x + w, y + h); g.lineTo(cut + 18, y + h); g.arc(cut, y + h, 18, 0, Math.PI, true); g.lineTo(x, y + h); g.closePath(); };
      shadow(true, 36, 16, "rgba(0,0,0,.4)"); g.fillStyle = grad(x, y, x + w, y + h, ...p.paper); path(); g.fill(); shadow(false);
      g.save(); path(); g.clip();
      g.globalAlpha = .3; g.fillStyle = p.deco;
      for (let i = 0; i < 12; i++) for (let j = 0; j < 6; j++) at(x + 40 + i * 96 + (j % 2) * 48, y + 42 + j * 88, (R() - .5) * .5, () => { g.fillStyle = p.deco; p.d(22); });
      g.globalAlpha = 1; g.restore();
      g.strokeStyle = p.ink; g.lineWidth = 5; g.strokeRect(x + 22, y + 22, cut - x - 48, h - 44);
      g.lineWidth = 1.5; g.strokeRect(x + 31, y + 31, cut - x - 66, h - 62);
      g.setLineDash([4, 11]); g.lineCap = "round"; g.lineWidth = 5; g.strokeStyle = p.sub; g.beginPath(); g.moveTo(cut, y + 30); g.lineTo(cut, y + h - 26); g.stroke(); g.setLineDash([]); g.lineCap = "butt";
      const cx = (x + cut) / 2 - 2, mw = cut - x - 110;
      g.fillStyle = p.ink; g.fillRect(x + 31, y + 31, cut - x - 66, 96);
      text(d.name, cx, y + 80, 58, DELA, "#fff", { max: mw });
      text("当せん金", cx, y + 178, 38, DELA, p.sub);
      big(comma(d.win), "円", cx, y + 282, 150, DELA, p.ink, { max: mw, line: "#fff", lw: 14 });
      text(d.wins || "当せんなし", cx, y + 398, 34, MARU, p.sub, { max: mw });
      text("買ってみたシミュレーター　" + url(), cx, y + 446, 22, MARU, p.sub, { max: mw });
      const sx = cut + 145;
      text(d.word === "口" ? "買った口数" : "買った枚数", sx, y + 62, 24, MARU, p.sub);
      big(comma(d.n), d.word || "枚", sx, y + 112, 60, DELA, p.sub, { max: 230 });
      text(d.how ? d.how.replace(/で$/, "") + "・" + comma(d.cost) + "円" : comma(d.cost) + "円", sx, y + 164, 24, MARU, p.sub, { max: 240 });
      text("収支", sx, y + 226, 24, MARU, p.sub);
      text((d.net > 0 ? "+" : d.net < 0 ? "−" : "") + comma(Math.abs(d.net)) + "円", sx, y + 270, 46, DELA, d.net < 0 ? "#1f5fa8" : "#d0101c", { max: 240 });
      stamp(d.net > 0 ? "黒字！" : d.win ? "残念賞" : "はずれ", sx, y + 396, -.2, 46, d.net > 0 ? "#d0101c" : "rgba(60,60,70,.75)");
    });
  }

  /* ---- ロト：数字の玉 ---- */
  function balls(d) {
    const seven = d.id === "loto7", mini = d.id === "miniloto";
    g.fillStyle = seven ? grad(0, 0, 0, H, "#fff7e0", "#ffd98a") : mini ? grad(0, 0, 0, H, "#eefbe9", "#b9e8b0") : grad(0, 0, 0, H, "#eaf6ff", "#a9d8ff"); g.fillRect(0, 0, W, H);
    const R = rng(d.win + 11), col = [["#ff8a80", "#d6202c"], ["#ffd180", "#f08a00"], ["#fff08a", "#e6b800"], ["#a5e6a0", "#2e9e44"], ["#90caf9", "#1976d2"], ["#ce9cf0", "#7b2fb5"], ["#ffb0d0", "#d63384"]];
    const ball = (x, y, r, t, i, a = 1) => { g.globalAlpha = a; const c = col[i % col.length], k = g.createRadialGradient(x - r * .35, y - r * .4, r * .1, x, y, r); k.addColorStop(0, "#fff"); k.addColorStop(.25, c[0]); k.addColorStop(1, c[1]); shadow(a === 1, 18, 10, "rgba(0,0,0,.28)"); g.fillStyle = k; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); shadow(false); if (t) { g.fillStyle = "#fff"; g.beginPath(); g.arc(x, y, r * .66, 0, TAU); g.fill(); text(t, x, y + r * .04, r * .95, DELA, "#222"); } g.globalAlpha = 1; };
    for (let i = 0; i < 26; i++) ball(R() * W, i % 2 ? 560 + R() * 70 : R() * 60, 26 + R() * 26, "", i, .22);
    const ink = seven ? "#7a3d00" : mini ? "#1d5c2a" : "#0b3f73";
    text(`${d.name}を${comma(d.n)}口買ってみた`, W / 2, 106, 58, DELA, ink, { max: 1060 });
    text("当せん金", W / 2, 188, 34, MARU, ink);
    const s = comma(d.win), ds = s.replace(/,/g, "").length, cs = s.length - ds;
    const r = Math.min(76, 1000 / (ds * 2.12 + cs * .5 + 1.4)); let x = W / 2 - (ds * 2.12 * r + cs * .5 * r + 1.4 * r) / 2, i = 0;
    for (const c of s) { if (c === ",") { text(",", x + r * .25, 312 + r * .38, r * 1.1, DELA, ink); x += r * .5; } else { ball(x + r * 1.06, 312, r, c, i++); x += r * 2.12; } }
    text("円", x + r * .75, 312 + r * .3, r * 1.05, DELA, ink);
    text(d.wins ? "当せん：" + d.wins : "当せんなし", W / 2, 444, 36, MARU, ink, { max: 1060 });
    text(`買った額 ${comma(d.cost)}円　収支 ${d.net < 0 ? "−" : "+"}${comma(Math.abs(d.net))}円`, W / 2, 500, 36, MARU, d.net < 0 ? "#1f5fa8" : "#d0101c", { max: 1060 });
    text(url(), W / 2, 578, 26, MARU, ink);
  }

  /* ---- ナンバーズ：回転する数字 ---- */
  function reels(d) {
    g.fillStyle = grad(0, 0, 0, H, "#0c5b4d", "#063a34"); g.fillRect(0, 0, W, H); rays(W / 2, 330, 24, "rgba(255,255,255,.035)");
    text(`${d.name.replace(/（.*/, "")}を${comma(d.n)}口買ってみた`, W / 2, 84, 56, DELA, "#fff", { max: 1080 });
    text((d.name.match(/（(.*)）/) || ["", ""])[1], W / 2, 146, 28, MARU, "#a9e5d6", { max: 1000 });
    const s = comma(d.win).split(""), dg = s.filter((c) => c !== ",").length, w = Math.min(132, 960 / (dg + .22 * (s.length - dg) + .7)), all = dg * w + (s.length - dg) * w * .22; let x = W / 2 - (all + w * .7) / 2;
    shadow(true, 30, 12); g.fillStyle = grad(0, 180, 0, 420, "#ffe28a", "#c98f1c"); rr(x - 26, 184, all + 52, 232, 26); g.fill(); shadow(false);
    for (const c of s) {
      if (c === ",") { text(",", x + w * .11, 352, w * .5, DELA, "#5a3a00"); x += w * .22; continue; }
      g.save(); rr(x + 4, 204, w - 8, 192, 12); g.fillStyle = grad(0, 204, 0, 396, "#9b9b9b", "#fff", "#fff", "#9b9b9b"); g.fill(); g.clip();
      const v = Number(c); text(String((v + 9) % 10), x + w / 2, 196, w * .8, DELA, "rgba(0,0,0,.2)"); text(String((v + 1) % 10), x + w / 2, 406, w * .8, DELA, "rgba(0,0,0,.2)");
      text(c, x + w / 2, 302, w * .92, DELA, "#c4121f"); g.restore(); x += w;
    }
    text("円", x + 26 + w * .42, 356, w * .62, DELA, "#ffe28a");
    text(d.wins ? "当せん：" + d.wins : "当せんなし", W / 2, 468, 36, MARU, "#fff", { max: 1080 });
    text(`買った額 ${comma(d.cost)}円　収支 ${d.net < 0 ? "−" : "+"}${comma(Math.abs(d.net))}円`, W / 2, 522, 34, MARU, "#ffe28a", { max: 1080 });
    text(url(), W / 2, 588, 26, MARU, "#a9e5d6");
  }

  /* ---- ビンゴ5：いちばん良かった等級のライン数だけそろったカード ---- */
  const LINES = { 0: [2, 3], 1: [3, 5], 2: [1, 3, 5, 7], 3: [0, 1, 3, 5, 7, 8], 4: [0, 2, 5, 6, 7, 8], 5: [1, 2, 3, 5, 6, 7, 8], 6: [0, 2, 3, 5, 6, 7, 8], 8: [0, 1, 2, 3, 5, 6, 7, 8] };
  function bingo(d) {
    g.fillStyle = "#ffd84d"; g.fillRect(0, 0, W, H); g.fillStyle = "rgba(255,255,255,.35)"; for (let i = 0; i < 26; i++) for (let j = 0; j < 14; j++) { g.beginPath(); g.arc(i * 48 + (j % 2) * 24, j * 48, 8, 0, TAU); g.fill(); }
    const on = LINES[d.lines] || LINES[0];
    at(300, 315, -.05, () => {
      shadow(true, 26, 12); g.fillStyle = "#fff"; rr(-215, -260, 430, 520, 24); g.fill(); shadow(false);
      g.fillStyle = "#e8324a"; rr(-215, -260, 430, 88, [24, 24, 0, 0]); g.fill(); text("ビンゴ5", 0, -214, 50, POP, "#fff");
      const R = rng(d.win + d.n);
      for (let i = 0; i < 9; i++) {
        const x = -130 + (i % 3) * 130, y = -96 + Math.floor(i / 3) * 130, k = i < 4 ? i : i - 1;
        g.strokeStyle = "#f0b8c0"; g.lineWidth = 3; g.strokeRect(x - 62, y - 62, 124, 124);
        text(i === 4 ? "FREE" : String(k * 5 + 1 + Math.floor(R() * 5)), x, y + 2, i === 4 ? 32 : 62, POP, "#444");
        if (i === 4 || on.includes(i)) { g.fillStyle = "rgba(232,50,74,.5)"; g.beginPath(); g.arc(x + (R() - .5) * 8, y + (R() - .5) * 8, 52, 0, TAU); g.fill(); }
      }
    });
    const x = 850;
    text(`${comma(d.n)}口買ってみた`, x, 104, 50, POP, "#5a3500", { max: 600 });
    text("当せん金", x, 184, 32, MARU, "#5a3500");
    big(comma(d.win), "円", x, 274, 124, POP, "#e8324a", { max: 610, line: "#fff", lw: 18 });
    text((d.wins || "当せんなし").replace(/（\d+ライン）/g, ""), x, 384, 32, MARU, "#5a3500", { max: 620 });
    text(`買った額 ${comma(d.cost)}円`, x, 442, 32, MARU, "#5a3500", { max: 620 });
    text(`収支 ${d.net < 0 ? "−" : "+"}${comma(Math.abs(d.net))}円`, x, 492, 38, MARU, d.net < 0 ? "#1f5fa8" : "#d0101c", { max: 620 });
    text(url(), x, 574, 26, MARU, "#5a3500");
  }

  /* ---- ガチャ：レア度の色のカード ---- */
  function gacha(d) {
    const k = g.createRadialGradient(W / 2, 330, 40, W / 2, 330, 800); k.addColorStop(0, "#7a4dff"); k.addColorStop(.5, "#2a1470"); k.addColorStop(1, "#0b0726"); g.fillStyle = k; g.fillRect(0, 0, W, H);
    rays(W / 2, 350, 20, "rgba(255,255,255,.07)"); const R = rng(5); for (let i = 0; i < 60; i++) { g.globalAlpha = .25 + R() * .7; at(R() * W, R() * H, 0, () => { g.fillStyle = "#fff"; star(2 + R() * 7); }); } g.globalAlpha = 1;
    text(`${comma(d.pulls)}回引いた結果`, W / 2, 74, 58, POP, "#fff", { max: 1080 });
    const C = [["#ff7ac3", "#ffe45c", "#6ff0ff"], ["#fff3a8", "#f2a900", "#fff3a8"], ["#f4f7ff", "#9fb0c9", "#f4f7ff"], ["#ffd6b8", "#c0713a", "#ffd6b8"], ["#b8e0ff", "#3f7fc4", "#b8e0ff"]];
    const list = d.tiers.slice(0, 5), n = list.length, w0 = Math.min(250, 1080 / (n + .3) - 24), gap = w0 + 24;
    list.map((t, i) => [t, i]).reverse().forEach(([t, i]) => {
      const w = i ? w0 : w0 * 1.12, h = i ? 340 : 390, x = W / 2 + (i - (n - 1) / 2) * gap, y = 335 + Math.abs(i - (n - 1) / 2) * 6;
      at(x, y, (i - (n - 1) / 2) * .03, () => {
        g.shadowColor = C[i][1]; g.shadowBlur = i ? 24 : 60; g.fillStyle = grad(-w / 2, -h / 2, w / 2, h / 2, ...C[i]); rr(-w / 2, -h / 2, w, h, 20); g.fill(); g.shadowBlur = 0; g.shadowColor = "transparent";
        g.fillStyle = "rgba(16,10,44,.86)"; rr(-w / 2 + 11, -h / 2 + 11, w - 22, h - 22, 13); g.fill();
        const st = Math.max(1, 5 - i); for (let q = 0; q < st; q++) at((q - (st - 1) / 2) * w * .15, -h / 2 + 52, 0, () => { g.fillStyle = C[i][1]; star(w * .07); });
        const nm = [...t.name], two = nm.length > 7, mid = Math.ceil(nm.length / 2);
        (two ? [nm.slice(0, mid).join(""), nm.slice(mid).join("")] : [t.name]).forEach((v, q) => text(v, 0, -h / 2 + (two ? 94 + q * 34 : 108), two ? 28 : 34, POP, "#fff", { max: w - 40 }));
        big(comma(t.num), "枚", 0, 34, i ? 96 : 116, POP, C[i][i ? 0 : 1], { max: w - 40 });
        text("排出率 " + t.rate, 0, h / 2 - 48, 22, MARU, "rgba(255,255,255,.75)", { max: w - 36 });
      });
    });
    text("ガチャシミュレーター　" + url(), W / 2, 594, 26, MARU, "#d9ccff");
  }

  /* ---- 人生の残り回数：あと見られる回数ぶんの桜 ---- */
  function sakuraArt(d) {
    g.fillStyle = grad(0, 0, 0, H, "#fffaf7", "#fde3ea"); g.fillRect(0, 0, W, H);
    const n = Math.max(0, Math.min(150, d.n)), R = rng(3), pt = [], r = Math.min(46, 268 / Math.sqrt(n || 1));
    for (let tries = 0; pt.length < n && tries < 90000; tries++) {
      const x = 610 + R() * 560, y = 40 + R() * 545, m = tries < 30000 ? r * 1.95 : tries < 60000 ? r * 1.6 : r * 1.1;
      if (((x - 885) / (285 - r)) ** 2 + ((y - 315) / (300 - r)) ** 2 < 1 && pt.every((q) => Math.hypot(q[0] - x, q[1] - y) > m)) pt.push([x, y]);
    }
    const c = ["#f7a8bf", "#f9bccd", "#f493b0", "#fccfdb"];
    pt.forEach(([x, y], i) => at(x, y, R() * TAU, () => sakura(r * (.88 + R() * .2), c[i % 4], "#c2466c")));
    text(`${d.life}歳まで生きるとしたら`, 80, 112, 38, MIN, "#6b4350", { align: "left", max: 500 });
    text("桜は、あと", 80, 212, 60, MIN, "#3b2028", { align: "left" });
    big(comma(d.n), "回", 74, 344, 210, MIN, "#c2466c", { align: "left", max: 500 });
    text(`お正月は、あと${comma(d.ny)}回`, 80, 478, 38, MIN, "#6b4350", { align: "left", max: 500 });
    text(url(), 80, 566, 25, MARU, "#a07682", { align: "left" });
  }

  /* ---- 厄年：絵馬 ---- */
  function ema(d) {
    g.fillStyle = grad(0, 0, 0, H, "#b3261e", "#8c1712"); g.fillRect(0, 0, W, H);
    g.strokeStyle = "rgba(255,255,255,.08)"; g.lineWidth = 4; for (let j = 0; j < 9; j++) for (let i = 0; i < 14; i++) for (const q of [44, 30, 16]) { g.beginPath(); g.arc(i * 96 + (j % 2) * 48 - 20, j * 80 + 20, q, Math.PI, TAU); g.stroke(); }
    const p = () => { g.beginPath(); g.moveTo(190, 175); g.lineTo(600, 62); g.lineTo(1010, 175); g.lineTo(1010, 575); g.lineTo(190, 575); g.closePath(); };
    shadow(true, 40, 18, "rgba(0,0,0,.45)"); g.fillStyle = "#e9c48c"; p(); g.fill(); shadow(false);
    g.save(); p(); g.clip(); const R = rng(9); for (let i = 0; i < 60; i++) { const y = 60 + i * 9; g.strokeStyle = `rgba(150,95,40,${.07 + R() * .13})`; g.lineWidth = 1 + R() * 3; g.beginPath(); g.moveTo(180, y); g.bezierCurveTo(430, y + R() * 26 - 13, 760, y + R() * 26 - 13, 1020, y + R() * 8); g.stroke(); } g.restore();
    g.strokeStyle = "#8a4f1d"; g.lineWidth = 12; p(); g.stroke();
    g.strokeStyle = "#f3f0e8"; g.lineWidth = 11; g.beginPath(); g.moveTo(580, 122); g.quadraticCurveTo(540, 40, 575, -10); g.moveTo(620, 122); g.quadraticCurveTo(660, 40, 625, -10); g.stroke();
    g.fillStyle = "#5a3212"; for (const x of [580, 620]) { g.beginPath(); g.arc(x, 124, 9, 0, TAU); g.fill(); }
    text(`${d.year}年の厄年`, W / 2, 218, 50, FUDE, "#3a1f0c");
    text(d.v, W / 2, 342, 150, FUDE, d.bad ? "#b3121b" : "#1f1208", { max: 740 });
    text(d.who, W / 2, 464, 38, FUDE, "#3a1f0c", { max: 740 });
    text(url(), W / 2, 536, 24, MARU, "#7a4a1e");
    if (!d.bad) stamp("安心", 932, 236, .16, 36, "#c8202b", FUDE);
  }

  /* ---- お年玉付年賀はがき ---- */
  function hagaki(d) {
    g.fillStyle = "#1e6b5a"; g.fillRect(0, 0, W, H); g.fillStyle = "rgba(255,255,255,.07)"; for (let i = 0; i < 17; i++) for (let j = 0; j < 9; j++) if ((i + j) % 2) g.fillRect(i * 72, j * 72, 72, 72);
    at(W / 2, 312, -.02, () => {
      const x = -500, y = -270, w = 1000, h = 540, red = "#d2232e";
      shadow(true, 34, 14); g.fillStyle = "#fffdf7"; g.fillRect(x, y, w, h); shadow(false);
      g.strokeStyle = red; g.lineWidth = 4; for (let i = 0; i < 7; i++) g.strokeRect(x + 470 + i * 66 + (i > 2 ? 14 : 0), y + 34, 50, 62);
      g.fillStyle = red; rr(x + 38, y + 34, 128, 158, 8); g.fill(); g.strokeStyle = "#fff"; g.lineWidth = 3; g.setLineDash([6, 6]); g.strokeRect(x + 48, y + 44, 108, 138); g.setLineDash([]);
      text("年", x + 102, y + 84, 54, FUDE, "#fff"); text("賀", x + 102, y + 144, 54, FUDE, "#fff");
      text(`年賀状${comma(d.n)}枚で運だめし`, 40, y + 152, 42, FUDE, "#333", { max: 740 });
      text(d.v, 0, y + 274, 140, FUDE, d.hit ? red : "#444", { max: 900 });
      text(d.sub || "", 0, y + 376, 38, FUDE, "#333", { max: 900 });
      g.strokeStyle = red; g.lineWidth = 2; g.beginPath(); g.moveTo(x + 34, y + 430); g.lineTo(x + w - 34, y + 430); g.stroke();
      text("お年玉", x + 100, y + 484, 38, FUDE, red);
      text(d.hit ? "おめでとうございます" : "また来年", x + 175, y + 484, 32, FUDE, "#555", { align: "left" });
      text(url(), x + w - 40, y + 484, 25, MARU, "#777", { align: "right" });
    });
  }

  /* ---- お年玉：ポチ袋 ---- */
  function pochi(d) {
    g.fillStyle = "#fff3dc"; g.fillRect(0, 0, W, H); g.save(); g.beginPath(); g.arc(300, 330, 285, 0, TAU); g.fillStyle = "#f04a3e"; g.fill(); g.restore();
    const n = Math.min(5, d.kids), C = [["#fff", "#d62839"], ["#ffd24a", "#c03221"], ["#2a9d8f", "#fff"], ["#f7a1b5", "#fff"], ["#457b9d", "#fff"]], D = [plum, star, wave, heart, plum];
    for (let q = n - 1; q >= 0; q--) { const k = q - (n - 1) / 2;
      at(300 + k * (n > 3 ? 50 : 74), 335 + Math.abs(k) * 12, k * (n > 3 ? .1 : .13), () => {
        shadow(true, 20, 8); g.fillStyle = C[q][0]; rr(-112, -190, 224, 380, 10); g.fill(); shadow(false);
        g.save(); rr(-112, -190, 224, 380, 10); g.clip(); g.globalAlpha = q ? .3 : .2; for (let i = 0; i < 4; i++) for (let j = 0; j < 7; j++) at(-90 + i * 60 + (j % 2) * 30, -165 + j * 58, 0, () => { g.fillStyle = C[q][1]; D[q](15); }); g.globalAlpha = 1;
        g.fillStyle = "rgba(0,0,0,.09)"; g.fillRect(-112, -190, 224, 46); g.restore();
        g.fillStyle = q ? "rgba(255,255,255,.92)" : "#d62839"; rr(-44, -118, 88, 262, 8); g.fill();
        ["お", "年", "玉"].forEach((t, i) => text(t, 0, -68 + i * 80, 62, POP, q ? "#d62839" : "#fff"));
      }); }
    const x = 865; text("お年玉の合計", x, 118, 52, POP, "#5a2c16");
    big(comma(d.total), "円", x, 256, 146, POP, "#d62839", { max: 580, line: "#fff", lw: 18 });
    d.list.slice(0, 4).forEach((t, i) => text(t, x, 372 + i * 48, 34, MARU, "#5a2c16", { max: 560 }));
    text(url(), x, 588, 26, MARU, "#a0694a");
  }

  /* ---- 恵方：方位盤 ---- */
  function compass(d) {
    g.fillStyle = grad(0, 0, W, H, "#123a2c", "#0b231b"); g.fillRect(0, 0, W, H); g.strokeStyle = "rgba(214,178,90,.12)"; g.lineWidth = 3; for (let i = -10; i < 26; i++) { g.beginPath(); g.moveTo(i * 60, 0); g.lineTo(i * 60 + 360, H); g.moveTo(i * 60 + 360, 0); g.lineTo(i * 60, H); g.stroke(); }
    at(315, 315, 0, () => {
      shadow(true, 30, 12); g.fillStyle = "#1a1a1a"; g.beginPath(); g.arc(0, 0, 268, 0, TAU); g.fill(); shadow(false);   /* 海苔 */
      g.fillStyle = "#fffaf0"; g.beginPath(); g.arc(0, 0, 246, 0, TAU); g.fill();                                       /* ごはん */
      g.strokeStyle = "#c9a24a"; g.lineWidth = 3; g.beginPath(); g.arc(0, 0, 168, 0, TAU); g.stroke();
      for (let i = 0; i < 72; i++) { g.save(); g.rotate(i * 5 * Math.PI / 180); g.fillStyle = i % 9 ? "#c9b88a" : "#5a3a12"; g.fillRect(-1.5, -236, i % 9 ? 3 : 5, i % 9 ? 10 : 18); g.restore(); }
      ["北", "北東", "東", "南東", "南", "南西", "西", "北西"].forEach((t, i) => { const a = i * Math.PI / 4; text(t, 197 * Math.sin(a), -197 * Math.cos(a), i % 2 ? 26 : 42, FUDE, i ? "#333" : "#b3121b"); });
      at(0, 0, d.deg * Math.PI / 180, () => { shadow(true, 10, 4); g.fillStyle = "#d2232e"; g.beginPath(); g.moveTo(0, -160); g.lineTo(46, -62); g.lineTo(20, -72); g.lineTo(20, 118); g.lineTo(-20, 118); g.lineTo(-20, -72); g.lineTo(-46, -62); g.closePath(); g.fill(); shadow(false); });
      g.fillStyle = "#e3b94f"; g.beginPath(); g.arc(0, 0, 17, 0, TAU); g.fill();
    });
    const x = 885; text(`${d.year}年の恵方`, x, 160, 60, FUDE, "#f0d894");
    text(d.v, x, 292, 100, FUDE, "#fff", { max: 560 }); text("この向きで恵方巻をどうぞ", x, 408, 38, FUDE, "#f0d894", { max: 560 });
    text(url(), x, 540, 26, MARU, "#b9a874");
  }

  const ART = { ticket: [ticket, DELA, MARU], balls: [balls, DELA, MARU], reels: [reels, DELA, MARU], bingo: [bingo, POP, MARU], gacha: [gacha, POP, MARU], sakura: [sakuraArt, MIN, MARU], ema: [ema, FUDE, MARU], hagaki: [hagaki, FUDE, MARU], pochi: [pochi, POP, MARU], compass: [compass, FUDE, MARU] };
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
    await wait(Promise.all(Object.entries(used).map(([f, t]) => document.fonts.load(`${f === MIN || f === MARU ? 700 : 400} 40px ${f}`, t))), 4000);
    return paint();
  }
  window.TDArt = { draw };
})();
