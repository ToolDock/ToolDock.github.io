/* 顔文字のページ（/kaomoji-okoru/ など）の共通の動き。
   押すとコピー・最近使ったもの・もっと見る（kaomoji/data/*.json を押されたときだけ読む）・探す・メーカーとガチャ。
   ページは scripts/pages/p_kaomoji.py が作る。window.KAO = { mood, parts } を先に置く */
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id), KEY = "td-kao-recent", STEP = 60;
  const norm = (s) => s.normalize("NFKC").toLowerCase().replace(/[\s\u3000]/g, "").replace(/[ァ-ヶ]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 96));

  /* --- コピー --- */
  let timer = 0;
  function toast(t, ok) {
    const e = $("toast"); e.textContent = ok ? t + "　をコピーしました" : "コピーできませんでした。長押しで選んでください";
    e.hidden = false; clearTimeout(timer); timer = setTimeout(() => { e.hidden = true; }, 1600);
  }
  async function copy(t) {
    let ok = false;
    try { await navigator.clipboard.writeText(t); ok = true; } catch (e) {
      const a = document.createElement("textarea"); a.value = t; a.readOnly = true; a.style.cssText = "position:fixed;top:0;left:0;opacity:0;font-size:16px";
      document.body.append(a); a.select(); a.setSelectionRange(0, t.length);
      try { ok = document.execCommand("copy"); } catch (e2) { /* できない端末 */ }
      a.remove();
    }
    toast(t, ok); if (ok) remember(t);
  }
  let recent = [];
  try { recent = JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { /* 保存できない設定 */ }
  const chip = (t) => { const b = document.createElement("button"); b.type = "button"; b.className = "k"; b.textContent = t; return b; };
  function drawRecent() { $("recent").hidden = !recent.length; $("recentList").replaceChildren(...recent.map(chip)); }
  function remember(t) {
    recent = [t, ...recent.filter((x) => x !== t)].slice(0, 12);
    try { localStorage.setItem(KEY, JSON.stringify(recent)); } catch (e) { /* 同上 */ }
    drawRecent();
  }
  drawRecent();
  document.addEventListener("click", (e) => { const b = e.target.closest("button.k"); if (b) copy(b.dataset.t || b.textContent); });

  /* --- もっと見る・探す --- */
  let data = null;
  const load = () => data || (data = fetch(`/kaomoji/data/${KAO.mood}.json`).then((r) => { if (!r.ok) throw 0; return r.json(); }).catch((e) => { data = null; throw e; }));
  document.querySelectorAll(".lv").forEach((box) => {
    const btn = box.querySelector(".more"), list = box.querySelector(".chips"); if (!btn) return;
    const lv = +box.dataset.lv, shown = new Set([...document.querySelectorAll("#levels .k")].map((c) => norm(c.textContent)));
    let rest = null;
    btn.addEventListener("click", async () => {
      btn.disabled = true;
      try {
        rest = rest || (await load()).filter((r) => (!lv || r[2] === lv) && !shown.has(norm(r[0]))).sort((a, b) => a[1] - b[1]);
        list.append(...rest.splice(0, STEP).map((r) => chip(r[0])));
        btn.textContent = `もっと見る（あと${rest.length.toLocaleString()}個）`; btn.hidden = !rest.length;
      } catch (e) { btn.textContent = "読み込めませんでした。もう一度押す"; }
      btn.disabled = false;
    });
  });
  let hits = [], n = 0;
  if ($("q")) {
  const showHits = () => { $("hitList").append(...hits.splice(0, STEP).map((r) => chip(r[0]))); $("hitMore").hidden = !hits.length; };
  $("q").addEventListener("input", async () => {
    const q = norm($("q").value), me = ++n; $("hit").hidden = !q; $("levels").hidden = !!q; if (!q) return;
    try {
      const d = await load(); if (me !== n) return;
      hits = d.filter((r) => norm(r[0]).includes(q)); $("hitNote").textContent = hits.length ? `${hits.length.toLocaleString()}個見つかりました` : "見つかりませんでした。「ぷん」「むか」のように短くすると見つかりやすくなります";
      $("hitList").replaceChildren(); showHits();
    } catch (e) { $("hitNote").textContent = "読み込めませんでした"; }
  });
  $("hitMore").addEventListener("click", showHits);
  }

  /* --- メーカーとガチャ --- */
  let P = {}, sel = {};
  const pick = (a) => a[Math.floor(Math.random() * a.length)];
  const build = (s) => {
    const [l, r] = s.rin, [el, er] = s.me, [hl, hr] = s.te, c = s.hoho;
    return hl + l + (c[0] || "") + el + s.kuchi + er + (c[1] || "") + r + hr + s.ato;
  };
  const draw = () => {
    $("made").textContent = build(sel);
    document.querySelectorAll("#parts button").forEach((b) => b.setAttribute("aria-pressed", String(P[b.dataset.p].list[b.dataset.i] === sel[b.dataset.p])));
  };
  function setParts(parts) {
    P = parts; sel = {}; $("parts").replaceChildren();
    for (const [k, v] of Object.entries(P)) {
      sel[k] = v.list[0];
      const row = document.createElement("div"); row.className = "prow"; row.innerHTML = `<span class="pn">${v.name}</span><div class="ps"></div>`;
      v.list.forEach((x, i) => {
        const b = document.createElement("button"); b.type = "button"; b.dataset.p = k; b.dataset.i = i;
        b.textContent = (Array.isArray(x) ? x.join(k === "me" ? " " : "　") : x).trim() || "なし";
        b.addEventListener("click", () => { sel[k] = x; draw(); }); row.lastChild.append(b);
      });
      $("parts").append(row);
    }
    draw();
  }
  function gacha() {
    for (const [k, v] of Object.entries(P)) sel[k] = Math.random() < (v.nashi || 0) ? v.list[0] : pick(v.list);
    draw(); $("made").animate?.([{ transform: "scale(.8)" }, { transform: "scale(1)" }], 160);
  }
  $("gacha").addEventListener("click", gacha);
  $("copyMade").addEventListener("click", () => copy($("made").textContent));
  setParts(KAO.parts);
  window.TDKao = { chip, norm, setParts, gacha, STEP };
})();
