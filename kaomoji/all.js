/* /kaomoji/（入口）だけの動き：気持ちを選んで作る・ほかの顔文字の一覧・絵文字と記号をぜんぶ。共通の動きは kao.js */
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id), { chip, norm, setParts, gacha } = window.TDKao;
  const cache = {}, get = (m) => cache[m] || (cache[m] = fetch(`/kaomoji/data/${m}.json`).then((r) => { if (!r.ok) throw 0; return r.json(); }).catch((e) => { delete cache[m]; throw e; }));
  const press = (box, b) => box.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));

  /* 少しずつ出す一覧 */
  function pager(list, more, step, make) {
    let rest = [];
    const next = () => { list.append(...rest.splice(0, step).map(make)); more.hidden = !rest.length; more.textContent = `もっと見る（あと${rest.length.toLocaleString()}個）`; };
    more.addEventListener("click", next);
    return (L) => { rest = L.slice(); list.replaceChildren(); next(); };
  }

  $("moods").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; press($("moods"), b); setParts(KAO.all[b.dataset.m]); gacha(); });

  /* ほかの顔文字 */
  const showK = pager($("kList"), $("kMore"), 60, (r) => chip(r[0]));
  let km = "", kn = 0;
  async function drawK() {
    const q = norm($("kq").value), me = ++kn; if (!km) return;
    try {
      const d = await get(km); if (me !== kn) return;
      const L = (q ? d.filter((r) => norm(r[0]).includes(q)) : d).slice().sort((a, b) => a[1] - b[1]);
      $("kNote").textContent = L.length ? `${L.length.toLocaleString()}個` : "見つかりませんでした"; showK(L);
    } catch (e) { $("kNote").textContent = "読み込めませんでした。もう一度押してください"; }
  }
  $("kCats").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; press($("kCats"), b); km = b.dataset.m; $("kq").hidden = false; drawK(); });
  $("kq").addEventListener("input", drawK);

  /* 絵文字と記号 */
  const E = [];
  const showE = pager($("eList"), $("eMore"), 120, (r) => { const b = chip(r[0]); b.dataset.t = r[0]; b.title = r[1]; b.setAttribute("aria-label", r[1] || r[0]); return b; });
  let group = "", en = 0;
  async function drawE() {
    const q = norm($("eq").value), me = ++en; if (!group && !q) return;
    try {
      if (!E.length) { const [a, k] = await Promise.all([get("emoji"), get("kigou")]); if (!E.length) { E.push(...a, ...k.map((x) => [x[0], x[1], x[2], "kigou", 0, []])); } }
      if (me !== en) return;
      let L = E.filter((r) => q ? norm(r[0] + " " + r[1] + " " + r[2]).includes(q) : r[3] === group);
      if ($("skin").checked) L = L.flatMap((r) => [r, ...r[5].map((s) => [s, r[1]])]);
      $("eNote").textContent = L.length ? `${L.length.toLocaleString()}個` : "見つかりませんでした。「ねこ」「お茶」のような言葉でも探せます"; showE(L);
    } catch (e) { $("eNote").textContent = "読み込めませんでした。もう一度押してください"; }
  }
  $("eCats").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; $("eq").value = ""; press($("eCats"), b); group = b.dataset.g; drawE(); });
  $("eq").addEventListener("input", () => { press($("eCats"), null); drawE(); if (!$("eq").value) { group = ""; $("eList").replaceChildren(); $("eMore").hidden = true; $("eNote").textContent = ""; } });
  $("skin").addEventListener("change", drawE);
  const first = $("eCats").querySelector("button"); new IntersectionObserver((x, o) => { if (x[0].isIntersecting) { o.disconnect(); if (!group && !$("eq").value) first.click(); } }, { rootMargin: "200px" }).observe($("eCats"));
})();
