/* =========================
   マイツール

   よく使うページを見る人が自分で登録し、どのページからでも開けるようにする。
   登録した内容はその人のブラウザ（localStorage の td-mytools）だけに残す。

   出す場所は4つ。
   1. 共通ヘッダーの「★ マイツール」ボタン → 一覧・並べ替え・追加の窓
   2. ツールのページのパンくずの横の「☆ 登録」
   3. 右レール（狭い画面では本文の下）のいちばん上。登録があるときだけ
   4. トップページの「マイツール」（枠は scripts/build_index.py が書く）

   各HTMLには書かず head.js から読み込む（トップ・about など head.js の無いページは直接読む）。
   直したら head.js の PARTS_VERSION と、直接読むページの ?v= を上げる
========================= */

(() => {

  "use strict";

  if (window.TDMyTools || !window.TOOLS) return;
  window.TDMyTools = true;

  const KEY = "td-mytools";
  const MAX = 30;
  const TOOLS_SHOWN = window.TOOLS.filter(t => !t.hidden);
  const byUrl = new Map(TOOLS_SHOWN.map(t => [t.url, t]));

  /* ---- 登録した内容 ----
     1件は { u: "/counter/" }。ツールの下のページ（選手の個別ページなど）は名前も持つ { u, t, s } */

  function load() {
    try {
      const list = JSON.parse(localStorage.getItem(KEY));
      return (Array.isArray(list) ? list : []).filter(x =>
        x && typeof x.u === "string" && /^\/[\w\-/.]*$/.test(x.u) && !x.u.startsWith("//") && (byUrl.has(x.u) || typeof x.t === "string"));
    } catch (e) { return []; }
  }

  let items = load();

  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(items)); return true; } catch (e) { return false; }
  }

  const nameOf = x => byUrl.has(x.u) ? byUrl.get(x.u).title : x.t;
  const noteOf = x => byUrl.has(x.u) ? "" : (x.s || "");
  const has = u => items.some(x => x.u === u);

  function toggle(entry) {
    const on = !has(entry.u);
    if (on && items.length >= MAX) { say(`登録できるのは${MAX}個までです。使わないものを外してください`); return; }
    items = on ? [...items, entry] : items.filter(x => x.u !== entry.u);
    const ok = save();
    draw();
    say(!ok ? "このブラウザでは保存できないため、ページを閉じると消えます" : on ? "マイツールに登録しました" : "マイツールから外しました");
  }

  /* ---- 今のページ ---- */

  function currentEntry() {
    const t = typeof CURRENT_TOOL !== "undefined" ? TOOLS_SHOWN.find(x => x.id === CURRENT_TOOL) : null;
    const path = location.pathname.replace(/index\.html$/, "");
    if (t && t.url === path) return { u: path };
    const nav = document.querySelector("nav.breadcrumb");
    if (!nav || !/^\/[\w\-/]+\/$/.test(path)) return null;
    /* ツールの下のページと、ブログの記事 */
    const last = nav.querySelector("span:last-child:not(.bc-sep)");
    const links = nav.querySelectorAll("a");
    if (!last || !last.textContent.trim() || links.length < 2) return null;
    const s = links[links.length - 1].textContent.trim().slice(0, 60), name = last.textContent.trim().slice(0, 80);
    /* 「2021年」だけでは何のページか分からないので、上のページの名前を付ける */
    return /^[\d年度代\-〜]+$/.test(name) ? { u: path, t: `${s} ${name}` } : { u: path, t: name, s };
  }

  /* ---- 部品 ---- */

  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    if (tag === "button") e.type = "button";
    return e;
  }

  function link(x) {
    const a = el("a", "td-my-link", nameOf(x));
    a.href = x.u;
    if (noteOf(x)) a.append(el("small", "", noteOf(x)));
    if (x.u === location.pathname) a.setAttribute("aria-current", "page");
    return a;
  }

  let sayTimer = 0, sayBox = null;
  function say(text) {
    if (!sayBox) { sayBox = el("div", "td-my-say"); sayBox.setAttribute("role", "status"); }
    /* 窓が開いているときは、窓の中に置かないと後ろに隠れる */
    (dialog && dialog.open ? dialog : document.body).append(sayBox);
    sayBox.textContent = text;
    sayBox.hidden = false;
    clearTimeout(sayTimer);
    sayTimer = setTimeout(() => { sayBox.hidden = true; }, 2200);
  }

  const norm = s => s.normalize("NFKC").toLowerCase().replace(/\s/g, "").replace(/[ァ-ヶ]/g, c => String.fromCharCode(c.charCodeAt(0) - 96));

  /* ---- 窓 ---- */

  let dialog = null, editing = false, here = null;

  function buildDialog() {
    dialog = el("dialog", "td-my");
    dialog.setAttribute("aria-label", "マイツール");
    dialog.innerHTML = `
      <div class="td-my-head"><b>マイツール</b><button type="button" class="td-my-edit">並べ替え・外す</button><button type="button" class="td-my-close" aria-label="閉じる">×</button></div>
      <div class="td-my-body">
        <button type="button" class="td-my-here"></button>
        <p class="td-my-empty">まだ登録がありません。下の一覧の ☆ を押すと、ここに並びます。</p>
        <ul class="td-my-list"></ul>
        <h3>ツールを追加する</h3>
        <input type="search" class="td-my-q" placeholder="名前で探す（宝くじ、文字数 など）" aria-label="ツールを探す" autocomplete="off">
        <ul class="td-my-all"></ul>
        <p class="td-my-note">登録した内容はこのブラウザだけに保存されます。ほかの端末には引き継がれません。</p>
      </div>`;
    const q = s => dialog.querySelector(s);
    q(".td-my-close").onclick = () => dialog.close();
    dialog.addEventListener("click", e => { if (e.target === dialog) dialog.close(); });
    dialog.addEventListener("close", () => { editing = false; document.documentElement.style.overflow = ""; });
    q(".td-my-edit").onclick = () => { editing = !editing; draw(); };
    q(".td-my-here").onclick = () => here && toggle(here);
    q(".td-my-q").oninput = drawAll;
    document.body.append(dialog);
  }

  function open() {
    if (!dialog) buildDialog();
    draw();
    drawAll();
    dialog.showModal();
    document.documentElement.style.overflow = "hidden";
    dialog.querySelector(".td-my-body").scrollTop = 0;
    dialog.querySelector(".td-my-close").focus();
  }

  function move(i, d) {
    const j = i + d;
    if (j < 0 || j >= items.length) return;
    [items[i], items[j]] = [items[j], items[i]];
    save();
    draw();
    const b = dialog.querySelectorAll(".td-my-list li")[j].querySelector(d < 0 ? ".up" : ".down");
    if (b) b.focus();
  }

  function drawDialog() {
    if (!dialog) return;
    const q = s => dialog.querySelector(s);
    if (!items.length) editing = false;
    q(".td-my-empty").hidden = !!items.length;
    q(".td-my-edit").hidden = !items.length;
    q(".td-my-edit").textContent = editing ? "完了" : "並べ替え・外す";
    const h = q(".td-my-here");
    h.hidden = !here;
    if (here) {
      h.textContent = has(here.u) ? "★ このページは登録ずみ（押すと外す）" : "☆ いま見ているページを登録する";
      h.classList.toggle("on", has(here.u));
    }
    q(".td-my-list").replaceChildren(...items.map((x, i) => {
      const li = el("li");
      li.append(link(x));
      if (editing) {
        for (const [cls, t, label, fn] of [["up", "↑", "上へ", () => move(i, -1)], ["down", "↓", "下へ", () => move(i, 1)], ["del", "×", "外す", () => toggle(x)]]) {
          const b = el("button", cls, t);
          b.setAttribute("aria-label", `${nameOf(x)}を${label}`);
          b.disabled = (cls === "up" && !i) || (cls === "down" && i === items.length - 1);
          b.onclick = fn;
          li.append(b);
        }
      }
      return li;
    }));
    dialog.querySelectorAll(".td-my-all button").forEach(star);
  }

  function star(b) {
    const on = has(b.dataset.u);
    b.setAttribute("aria-pressed", String(on));
    b.firstChild.textContent = on ? "★" : "☆";
  }

  /* 全ツール。カテゴリの見出しを付けて並べる */
  function drawAll() {
    const word = norm(dialog.querySelector(".td-my-q").value);
    const names = window.CATEGORY_NAMES || {}, out = [];
    for (const c of Object.keys(names)) {
      const list = TOOLS_SHOWN.filter(t => t.category === c && (!word || norm(t.title + (t.desc || "") + names[c]).includes(word)));
      if (!list.length) continue;
      out.push(el("li", "td-my-cat", names[c]));
      for (const t of list) {
        const li = el("li"), b = el("button");
        b.dataset.u = t.url;
        b.append(el("i", "", "☆"), el("span", "", t.title));
        b.onclick = () => toggle({ u: t.url });
        star(b);
        li.append(b);
        out.push(li);
      }
    }
    if (!out.length) out.push(el("li", "td-my-cat", "見つかりませんでした"));
    dialog.querySelector(".td-my-all").replaceChildren(...out);
  }

  /* ---- ヘッダーのボタン・登録ボタン・右レール・トップ ---- */

  let pageBtn = null, railBox = null;

  function mountHeader() {
    const inner = document.querySelector(".td-header-inner");
    if (!inner) return;
    const b = el("button", "td-my-open");
    b.append(el("i", "", "★"), el("span", "", "マイツール"));
    b.setAttribute("aria-haspopup", "dialog");
    b.onclick = open;
    inner.append(b);
  }

  function mountPage() {
    here = currentEntry();
    const nav = document.querySelector("nav.breadcrumb");
    if (!here || !nav) return;
    pageBtn = el("button", "td-my-star");
    pageBtn.onclick = () => toggle(here);
    nav.append(" ", pageBtn);
  }

  function drawPage() {
    if (!pageBtn) return;
    const on = has(here.u);
    /* スマホでは短くして、パンくずの行が増えないようにする（CSSで隠す） */
    pageBtn.replaceChildren(on ? "★ 登録ずみ" : "☆ ", ...(on ? [] : [el("span", "", "マイツールに"), "登録"]));
    pageBtn.setAttribute("aria-label", on ? "マイツールに登録ずみ（押すと外す）" : "このページをマイツールに登録");
    pageBtn.setAttribute("aria-pressed", String(on));
  }

  function drawRail() {
    if (!railBox) {
      const first = document.querySelector(".td-rail .td-box, .td-rail-inline .td-box");
      if (!first) return;
      railBox = el("div", "td-box td-box-my");
      railBox.append(el("h2", "", "マイツール"), el("ul"));
      first.parentNode.insertBefore(railBox, first);
    }
    railBox.hidden = !items.length;
    railBox.lastChild.replaceChildren(...items.map(x => {
      const li = el("li"), a = el("a", x.u === location.pathname ? "current" : "", nameOf(x));
      a.href = x.u;
      li.append(a);
      return li;
    }));
  }

  function drawHome() {
    const sec = document.getElementById("mytools");
    if (!sec) return;
    const b = sec.querySelector(".mt-add");
    b.onclick = open;
    b.textContent = items.length ? "追加・並べ替え" : "☆ ツールを選ぶ";
    sec.querySelector(".mt-empty").hidden = !!items.length;
    const ul = sec.querySelector(".tool-grid");
    ul.hidden = !items.length;
    ul.replaceChildren(...items.map(x => {
      const t = byUrl.get(x.u), li = el("li");
      const a = el("a", "tool-card c-" + ((t || TOOLS_SHOWN.filter(y => x.u.startsWith(y.url)).pop() || {}).category || "life"));
      a.href = x.u;
      a.append(el("span", "tc-title", nameOf(x)), el("span", "tc-desc", t ? t.desc : noteOf(x)));
      li.append(a);
      return li;
    }));
  }

  function draw() {
    drawPage();
    drawRail();
    drawHome();
    drawDialog();
  }

  function injectStyle() {
    const s = document.createElement("style");
    s.textContent = `
      .td-my, .td-my *, .td-my-open, .td-my-open *, .td-my-star, .td-my-say{ box-sizing:border-box; font-family:"Noto Sans JP","Hiragino Kaku Gothic ProN","Hiragino Sans",Meiryo,sans-serif; letter-spacing:normal; text-shadow:none; }
      .td-my [hidden], .td-my-say[hidden], .td-box-my[hidden]{ display:none !important; }

      .td-header button.td-my-open{ display:inline-flex; align-items:center; gap:4px; width:auto; min-height:32px; margin:0 0 0 auto; padding:4px 11px; border:1px solid #1c1d1f; border-radius:99px; background:#fff; color:#1c1d1f; font-size:13px; font-weight:700; line-height:1.2; white-space:nowrap; cursor:pointer; }
      .td-header button.td-my-open:hover{ background:#f4f3ef; }
      .td-header .td-my-open i{ color:#d08700; font-style:normal; font-size:14px; }
      /* スマホは、ロゴの行の右端に置いてカテゴリを2行目にする */
      @media (max-width:900px){ .td-header .td-header-nav{ order:2; flex-basis:100%; } }

      button.td-my-star{ display:inline-block; width:auto; margin:0 0 0 6px; padding:3px 10px; border:1px solid #c9c6bd; border-radius:99px; background:#fff; color:#1c1d1f; font-size:12px; font-weight:700; line-height:1.5; white-space:nowrap; cursor:pointer; vertical-align:middle; box-shadow:none; }
      button.td-my-star[aria-pressed="true"]{ border-color:#d08700; background:#fff6dd; }

      @media (max-width:600px){ button.td-my-star span{ display:none; } }

      .td-my-say{ position:fixed; left:50%; bottom:96px; transform:translateX(-50%); z-index:10001; width:max-content; max-width:88vw; padding:11px 18px; border-radius:10px; background:#1c1d1f; color:#fff; font-size:14px; font-weight:700; line-height:1.5; text-align:center; }

      dialog.td-my{ width:min(460px, calc(100vw - 24px)); max-width:none; height:min(720px, calc(100dvh - 40px)); max-height:none; margin:auto; padding:0; border:0; border-radius:12px; background:#fff; color:#1c1d1f; font-size:15px; line-height:1.6; text-align:left; overflow:hidden; }
      dialog.td-my[open]{ display:flex; flex-direction:column; }
      dialog.td-my::backdrop{ background:rgba(0,0,0,.5); }
      .td-my button{ width:auto; margin:0; box-shadow:none; font-weight:700; cursor:pointer; color:#1c1d1f; }
      .td-my-head{ flex:none; display:flex; align-items:center; gap:8px; padding:10px 10px 10px 16px; border-bottom:1px solid #d8d6cf; }
      .td-my-head b{ flex:1; font-size:17px; }
      .td-my-head .td-my-edit{ padding:6px 12px; border:1px solid #c9c6bd; border-radius:99px; background:#fff; font-size:13px; }
      .td-my-head .td-my-close{ width:40px; height:40px; padding:0; border:0; background:none; font-size:24px; line-height:1; }
      .td-my-body{ flex:1; overflow-y:auto; overscroll-behavior:contain; padding:14px 16px 20px; }
      .td-my .td-my-here{ display:block; width:100%; margin:0 0 12px; padding:11px; border:2px solid #d08700; border-radius:8px; background:#fff; font-size:15px; }
      .td-my .td-my-here.on{ background:#fff6dd; }
      .td-my-empty{ margin:0 0 12px; padding:14px; background:#f4f3ef; font-size:14px; }
      .td-my ul{ list-style:none; margin:0; padding:0; }
      .td-my li{ margin:0; padding:0; }
      .td-my-list li{ display:flex; align-items:center; gap:6px; border-bottom:1px solid #e6e4dd; }
      .td-my a.td-my-link{ flex:1; min-width:0; display:block; padding:12px 4px; color:#1d4fbf; font-size:15px; font-weight:700; text-decoration:none; }
      .td-my a.td-my-link:hover{ text-decoration:underline; }
      .td-my a.td-my-link[aria-current]{ color:#1c1d1f; }
      .td-my-link small{ display:block; color:#5c6470; font-size:12px; font-weight:400; }
      .td-my-list button{ flex:none; width:38px; height:38px; padding:0; border:1px solid #c9c6bd; border-radius:8px; background:#fff; font-size:16px; }
      .td-my-list button:disabled{ opacity:.3; cursor:default; }
      .td-my-list button.del{ color:#bf0000; }
      .td-my h3{ margin:22px 0 8px; padding:0; border:0; background:none; color:#1c1d1f; font-size:15px; }
      .td-my input.td-my-q{ display:block; width:100%; margin:0 0 6px; padding:10px 12px; border:1px solid #c9c6bd; border-radius:8px; background:#fff; color:#1c1d1f; font-size:16px; }
      .td-my-all li.td-my-cat{ padding:12px 0 2px; color:#5c6470; font-size:13px; font-weight:700; }
      .td-my-all button{ display:flex; gap:10px; width:100%; padding:9px 4px; border:0; border-bottom:1px solid #e6e4dd; border-radius:0; background:none; font-size:14px; line-height:1.5; text-align:left; }
      .td-my-all button:hover{ background:#f4f3ef; }
      .td-my-all i{ flex:none; color:#d08700; font-style:normal; font-size:18px; line-height:1.2; }
      .td-my-note{ margin:16px 0 0; color:#5c6470; font-size:12.5px; }
      .td-my :focus-visible, .td-my-open:focus-visible, .td-my-star:focus-visible{ outline:3px solid #1d4fbf; outline-offset:1px; }
      @media print{ .td-my-star{ display:none !important; } }
    `;
    document.head.append(s);
  }

  function start() {
    injectStyle();
    mountHeader();
    mountPage();
    draw();
    /* 別のタブで変えたとき・戻るボタンで戻ったとき */
    const reload = () => { items = load(); draw(); };
    window.addEventListener("storage", e => { if (e.key === KEY || e.key === null) reload(); });
    window.addEventListener("pageshow", e => { if (e.persisted) reload(); });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();

})();
