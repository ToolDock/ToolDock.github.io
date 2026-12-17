/* =========================
   広告枠

   方針
   - 本文を覆う大きな広告は置かない
   - 下から小さく出るバー（閉じられる）、ページの上の帯、記事の途中（長い記事だけ）、共有の上、ページ末尾

   AdSense 本体のスクリプトは、各HTMLの <head> に静的に記述してある。
   所有権の確認クローラは JavaScript を実行する前のソースを見るため、
   ここから動的に差し込む方式では検出されない。
   このファイルが受け持つのは広告枠の描画だけ。

   AdSense で作成した広告ユニットのスロットIDを SLOT_STICKY / SLOT_END に入れる。
   直したら js/head.js の PARTS_VERSION を1つ上げる。
========================= */

(() => {

  "use strict";

  /* 各HTMLに書いてある番号と揃えること */
  const CLIENT = "ca-pub-8349615939902537";

  /* 広告の枠を出すかどうか（2026-11-05 承認） */
  const UNITS_ENABLED = true;

  /* 番号が空の枠は出さない。
     AdSense のユニットはどれもレスポンシブ型（2026-11-09）。ins に幅と高さを書き、data-ad-format を
     付けないので、実際の大きさはここで決めた大きさになる */
  const SLOT_STICKY = "2304525201";   /* 「下のバー」ユニット。狭い画面で 320×50 */
  const SLOT_STICKY_BIG = "9370755728"; /* 「下のバー（大）」ユニット。広い画面（iPad・PC）で 728×90 にする */
  const SLOT_END = "8286258434";      /* 「ページ末尾」ユニット */
  const SLOT_RAIL = "3354505118";     /* 「右の列」ユニット（レスポンシブ）。右レールの先頭 */
  const SLOT_TOP = "7810262044";      /* 「上の帯」ユニット。パンくずのすぐ下、本文の上の横長の枠 */
  const SLOT_RELATED = "8162823719";  /* 「同じカテゴリのツール」の上の細い枠。いまは「共有の上」と同じユニットを使う */
  const SLOT_SHARE = "8162823719";    /* 「共有の上」ユニット（レスポンシブ）。「このページを共有」の直前の細い枠 */
  /* 「記事の途中」ユニット（レスポンシブ。2026-11-18 作成）。機能・表の中、機能と説明のあいだ、説明の中の枠。
     くわしくは mountMidSlot */
  const SLOT_MID = "3358380718";
  /* 説明（.tool-article）がこの高さ（画面の何枚分か）より短いときは、説明の中には置かない */
  const MID_MIN_SCREENS = 2;
  /* 機能・表の中の枠どうしの間を、画面の何枚分あけるか。機能・表の中に置く数の上限 */
  const MID_GAP_SCREENS = 4;
  const TOOL_MAX = 3;   /* 2026-12：持ち主の了承で2→3 */
  /* 説明の中の枠の数は、説明の長さで決める（画面 MID_MORE_SCREENS 枚ごとに1つ増やし、3つまで）。2026-12：持ち主の了承で3つまで */
  const MID_MORE_SCREENS = 5;   /* 2026-12：8→5（持ち主の了承） */

  /* 右レールが出る幅（js/sidebar.js の WIDE と揃える） */
  const RAIL_WIDE = "(min-width: 1200px)";

  /* 下のバーを出し始めるスクロール量 */
  const STICKY_AFTER = 600;

  const DISMISS_KEY = "tooldock-ad-sticky-closed";

  if (!CLIENT) return;

  /* 本文の無い案内のページ（運営者情報・お問い合わせ・プライバシーポリシー・カテゴリ一覧）には広告を置かない */
  const NO_AD_PATHS = ["/about/", "/contact/", "/privacy/", "/category/"];
  if (NO_AD_PATHS.indexOf(location.pathname) >= 0) return;

  function pushAd() {
    (window.adsbygoogle = window.adsbygoogle || []).push({});
  }

  /* ---- スタイル ---- */

  /* 画面の下端からこの距離まで近づいたら、広告を取りに行く。
     ページ末尾・共有の上は、開いた時点で読み込むと9割以上が見られないまま終わり、
     視認可能率が1割を切っていた（2026-11-08）。見られない表示は単価を下げるので、
     近づいてから読み込む（枠の場所と大きさは先に取っておくので、表示がずれることはない）。
     ただし広告は、取りに行ってから出るまで2〜3秒かかる。400px 手前では、スクロールしてきた人の前に
     空の枠が数秒見えていた（2026-11-17）。画面1枚半ぶん手前から取りに行き、着いたときには出ているようにする */
  const LAZY_PX = Math.max(800, Math.round(window.innerHeight * 1.5));
  /* ページのいちばん下の細い枠（共有の上・同じカテゴリのツールの上）は、そこまで読む人が少なく、
     画面1枚半手前から取りに行くと視認可能率が2割ほどだった（2026-11-17）。この2つだけ画面半分手前にする */
  const LAZY_PX_BOTTOM = Math.round(window.innerHeight * 0.5);
  /* 記事の途中の枠は、画面1枚半手前だと視認可能率が45%ほど（2026-11-17〜23）。
     読まれないまま表示に数えられる分を減らすため、画面1枚手前にする（2026-11-24） */
  const LAZY_PX_MID = Math.max(600, window.innerHeight);

  /* 注意：adsbygoogle.push({}) は「どの枠を埋めるか」を指定できず、ページの中でまだ埋まっていない
     最初の ins から順に埋める。遅らせる枠の ins を先に置いておくと、ほかの枠（下のバーなど）の push が
     その枠を先に埋めてしまい、下のバーがページの最後まで来ないと出なかった（2026-11-09）。
     遅らせる枠は、近づくまで同じ大きさの空の箱（.td-ad-ph）だけを置き、近づいたら ins に差し替えて push する */
  function placeholder(w, h) {
    return `<div class="td-ad-ph" data-w="${w}" data-h="${h}" style="display:inline-block;width:${w}px;height:${h}px"></div>`;
  }

  function fillPlaceholders(box, slot) {
    const phs = box.querySelectorAll(".td-ad-ph");
    phs.forEach(ph => {
      const ins = document.createElement("ins");
      ins.className = "adsbygoogle";
      ins.style.cssText = `display:inline-block;width:${ph.dataset.w}px;height:${ph.dataset.h}px`;
      ins.setAttribute("data-ad-client", CLIENT);
      ins.setAttribute("data-ad-slot", slot);
      ph.replaceWith(ins);
    });
    phs.forEach(() => pushAd());
  }

  function whenNear(el, fn, lead = LAZY_PX) {
    /* 下から近づいたときだけでなく、上から戻ってきたときも同じ距離で読み込む。
       ページの途中（検索の「#見出し」付きのリンクや、戻る操作）から開いたとき、
       通り過ぎた上の方の枠まで読み込むと、見られないまま表示に数えられるため。
       IntersectionObserver は「交わる／交わらない」が切り替わったときしか知らせないので、
       一気に下まで飛ぶと（画面の下→画面の上へ）、一度も知らせが来ない。スクロールのたびに位置を見る */
    let done = false;
    const check = () => {
      if (done || !el.isConnected) return;
      const r = el.getBoundingClientRect();
      if (r.top < window.innerHeight + lead && r.bottom > -lead) {
        done = true;
        window.removeEventListener("scroll", onScroll);
        window.removeEventListener("resize", onScroll);
        fn();
      }
    };
    let queued = false;
    const onScroll = () => {
      if (queued) return;
      queued = true;
      requestAnimationFrame(() => { queued = false; check(); });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll, { passive: true });
    check();
  }


  function injectStyle() {
    const style = document.createElement("style");

    style.textContent = `
      /* 広告が来なかった枠に出す、ToolDock のほかのページの紹介（houseAd） */
      .td-house{ display:inline-flex; flex-direction:column; justify-content:center; box-sizing:border-box; text-align:left;
        vertical-align:top; text-decoration:none; color:#1c1d1f; background:color-mix(in srgb, var(--c) 7%, #fff);
        border:1px solid color-mix(in srgb, var(--c) 35%, #fff); border-left:5px solid var(--c); padding:8px 14px; overflow:hidden; }
      .td-house:hover{ background:color-mix(in srgb, var(--c) 12%, #fff); }
      .td-house b{ font-size:15px; line-height:1.35; color:var(--c); display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
      .td-house span{ font-size:12.5px; line-height:1.5; color:#3a3d42; display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; margin-top:3px; }
      .td-house i{ font-style:normal; font-size:12px; font-weight:700; color:var(--c); margin-top:6px; }
      .td-house.slim{ flex-direction:row; align-items:center; gap:12px; padding:4px 12px; }
      .td-house.slim b{ -webkit-line-clamp:1; font-size:14px; flex:0 1 auto; }
      .td-house.slim span{ -webkit-line-clamp:1; margin:0; flex:1 1 0; }
      .td-house.slim i{ margin:0; white-space:nowrap; }
      .td-house.tiny span{ display:none; }

      /* 右レールの先頭の枠。レールの中身は幅260pxほど */
      /* 300×250 を入れるため、レールの左右の余白（20px）まで広げて幅300pxにする */
      .td-ad-rail {
        margin: 0 -20px 22px;
        text-align: center;
      }

      /* レールの一番下の枠。レールは最後まで見えたら止まるので、そこからページの最後まで映り続ける */
      .td-ad-rail.td-ad-rail-end {
        margin: 22px -20px 0;
      }

      /* 広告が来なかった枠は隠し、1つも来なければ見出しごと隠す */
      .td-ad-end ins[data-ad-status="unfilled"] {
        display: none !important;
      }

      .td-ad-end:not(:has(ins:not([data-ad-status="unfilled"]), .td-ad-ph)),
      .td-ad-rail:has(ins[data-ad-status="unfilled"]),
      .td-ad-share:has(ins[data-ad-status="unfilled"]),
      .td-ad-related:has(ins[data-ad-status="unfilled"]),
      .td-ad-top:has(ins[data-ad-status="unfilled"]),
      .td-ad-mid:has(ins[data-ad-status="unfilled"]) {
        display: none;
      }

      /* ページ上の横長の枠。中央にそろえる */
      .td-ad-top {
        margin: 0 auto 14px;
        text-align: center;
        line-height: 0;
      }

      .td-ad-top .td-ad-label {
        line-height: 1.4;
      }

      .td-ad-end {
        max-width: 1000px;
        margin: 32px auto 0;
        text-align: center;
      }

      /* 300×250 を、広い画面では2つ横に、狭い画面では1つ */
      .td-ad-end .td-ad-pair {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 20px;
      }

      /* 「このページを共有」の上の細い枠。共有のボタンと同じく左にそろえる */
      .td-ad-share {
        clear: both;
        margin: 32px 0 0;
        text-align: left;
      }

      .td-ad-share .td-ad-label {
        text-align: left;
      }

      /* 白い枠の外に出したときは、記事途中の枠と同じく中央にそろえる */
      .td-ad-share.td-ad-share-out {
        margin: 24px 0;
        text-align: center;
      }

      .td-ad-share.td-ad-share-out .td-ad-label {
        text-align: center;
      }

      /* 切った後ろ半分の先頭が共有の欄のときは、共有の欄の上の区切り線と余白をなくす */
      .td-split-rest > .td-share:first-child {
        margin-top: 0;
        padding-top: 0;
        border-top: 0;
      }

      /* 「同じカテゴリのツール」の上の細い枠。共有の上と同じ形 */
      .td-ad-related {
        clear: both;
        margin: 32px 0 0;
        text-align: left;
      }

      /* 記事の途中の枠。前後の見出しとくっつかないよう、上下に余白を取る */
      .td-ad-mid {
        clear: both;
        margin: 24px 0;
        text-align: center;
        line-height: 0;
      }

      .td-ad-mid .td-ad-label {
        line-height: 1.4;
      }

      .td-ad-label {
        font-size: 0.72rem;
        color: #94a3b8;
        letter-spacing: 0.08em;
        margin-bottom: 4px;
      }

      .td-ad-sticky {
        position: fixed;
        left: 0;
        right: 0;
        bottom: 0;
        z-index: 20;

        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;

        padding: 6px 10px;
        box-sizing: border-box;

        background: rgba(255, 255, 255, 0.94);
        border-top: 1px solid #e2e8f0;
        box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.08);

        transform: translateY(110%);
        transition: transform 0.25s ease-out;
      }

      .td-ad-sticky.shown {
        transform: translateY(0);
      }

      .td-ad-sticky .td-ad-close {
        flex-shrink: 0;
        width: 28px;
        height: 28px;
        border: none;
        border-radius: 50%;
        background: #e2e8f0;
        color: #475569;
        font-size: 1rem;
        line-height: 1;
        cursor: pointer;
      }

      .td-ad-sticky .td-ad-close:hover {
        background: #cbd5e1;
      }

      /* 下のバーが出ている間は、右下の「Top」ボタンをバーの上に逃がす（バーの × が隠れないように） */
      .td-pagetop {
        transition: opacity 0.2s, visibility 0.2s, bottom 0.25s ease-out;
      }

      @media (max-width: 1199px) {
        body.td-adbar-on .td-pagetop {
          bottom: 82px;
        }
      }

      /* 大きいバー（728×90）は高さがあるので、どの幅でもその上に逃がす */
      body.td-adbar-on:has(.td-ad-sticky.big) .td-pagetop {
        bottom: 122px;
      }

      /* 右レールが出ている画面では、レールの下に潜り込ませない。
         レールの無いページ（トップなど）では、画面の右端まで伸ばす */
      @media (min-width: 1200px) {
        body:has(.td-rail) .td-ad-sticky {
          right: 300px;
        }
      }
    `;

    document.head.appendChild(style);
  }

  /* ---- ページ末尾の枠 ---- */

  /* ---- 右レールの先頭の枠 ----
     大きさは 300×250 に決める。data-ad-format="auto" に任せると、
     縦に長い広告（幅240×高さ900ほど）が来て、レールが広告で埋まった（2026-11-05）。
     レスポンシブのユニットは、ins に幅と高さを書き data-ad-format を外すと、その大きさに収まる広告になる。
     レールは js/sidebar.js が作る。狭い画面ではレールが隠れ、中身は本文の下に移るが、
     そこにはページ末尾の枠があるので、この枠はレールが出ているときだけ置く。
     隠れた場所で push すると幅0で失敗するので、狭い画面で開いたときは、広げたときに初めて置く */

  function mountRailSlot() {
    const rail = document.querySelector(".td-rail");
    if (!rail) return;

    const mq = window.matchMedia(RAIL_WIDE);

    /* 先頭と一番下の2か所。同じユニットを2回使う（一番下は、レールが止まってから映り続ける） */
    const make = (extra) => {
      const box = document.createElement("div");

      box.className = "td-ad-rail" + (extra ? " " + extra : "");

      box.innerHTML = `
        <div class="td-ad-label">スポンサーリンク</div>
        ${placeholder(300, 250)}
      `;

      return box;
    };

    const mount = () => {
      if (rail.querySelector(".td-ad-rail")) return;

      const top = make("");
      const end = make("td-ad-rail-end");
      rail.insertBefore(top, rail.firstChild);
      rail.appendChild(end);   /* js/sidebar.js は、レールの中身をこの枠の手前に入れる */

      fillPlaceholders(top, SLOT_RAIL);
      /* 一番下の枠は、開いた時点で読み込むと、短く読んで帰る人には見られないまま数えられる
         （右の列の視認可能率が56%、2026-11-17〜23）。画面に入ってから読み込む
         （レールは画面に貼りついていて、一度出た一番下の枠はそのあと映り続けるので、出るのが少し遅れても見られる） */
      whenNear(end, () => fillPlaceholders(end, SLOT_RAIL), 0);
    };

    if (mq.matches) {
      mount();
    } else {
      const onChange = () => {
        if (!mq.matches) return;
        mq.removeEventListener("change", onChange);
        mount();
      };
      mq.addEventListener("change", onChange);
    }
  }

  /* ---- 「このページを共有」の上の細い枠 ----
     よくある質問の下、共有のボタンの上。細い横長のバナーだけにする。
     PC・iPad（幅740px以上）では 728×90（2026-11-09、468×60 から大きくした）、
     その間は 468×60、スマホ（ボタンが2段になる）では 320×50。
     共有の欄は js/share.js が作り、このファイルより後に動くので、ひと呼吸おいてから置く */

  function mountShareSlot() {
    const share = document.querySelector(".td-share");
    if (!share || document.querySelector(".td-ad-share")) return;

    const box = document.createElement("div");
    box.className = "td-ad-share";

    /* 共有の欄が白い枠（ツールの入れ物）の中にあるページでは、枠を共有の欄の手前で切り、
       そのあいだに置く（白い枠の中に広告を置かない） */
    const cont = share.parentElement;
    const bg = cont && cont !== document.body ? getComputedStyle(cont).backgroundColor : "";
    if (bg && bg !== "rgba(0, 0, 0, 0)" && bg !== "transparent") {
      const rest = splitBefore(cont, share);
      rest.parentNode.insertBefore(box, rest);
      box.classList.add("td-ad-share-out");
    } else {
      share.parentNode.insertBefore(box, share);
    }

    fillBanner(box, SLOT_SHARE, LAZY_PX_BOTTOM);
  }

  /* 細い横長の枠の中身。幅に応じて 728×90（PC・iPad）／468×60／320×50（スマホ）。
     近づいてから読み込む */
  function fillBanner(box, slot, lead) {
    const cw = box.clientWidth;
    const [w, h] = cw >= 740 ? [728, 90] : cw >= 480 ? [468, 60] : [320, 50];

    box.innerHTML = `
      <div class="td-ad-label">スポンサーリンク</div>
      ${placeholder(w, h)}
    `;

    whenNear(box, () => fillPlaceholders(box, slot), lead);
  }

  /* ---- 「同じカテゴリのツール」の上の細い枠 ----
     共有の上と同じ形。「同じカテゴリのツール」の欄が無いページには置かない */
  function mountRelatedSlot() {
    const related = document.getElementById("related-tools");
    if (!related || !related.parentNode || document.querySelector(".td-ad-related")) return;

    const box = document.createElement("div");
    box.className = "td-ad-related";
    related.parentNode.insertBefore(box, related);

    fillBanner(box, SLOT_RELATED, LAZY_PX_BOTTOM);
  }

  /* ---- ページ上の帯 ----
     パンくずのすぐ下（ツールの見出しの上）。開いた瞬間に見える場所なので、すぐ読み込む。
     ただしページの途中から開いて、この枠が画面に入っていないときは、上に戻ってきて画面に入るまで読み込まない
     （視認可能率が3割ほどだった。2026-11-17）。
     広い画面では 728×90、狭い画面では 320×50。枠の高さは先に取っておくので、
     広告が入ったときにツールの位置がずれることはない（来なかったときは枠ごと隠す）。
     パンくずの無いページ（トップ・カテゴリ一覧・お問い合わせなど）には置かない */

  function mountTopSlot() {
    const crumb = document.querySelector("nav.breadcrumb");
    if (!crumb || document.querySelector(".td-ad-top")) return;
    /* 上の枠を出さないページ（何切る問題道場の出題中など。html に data-no-top-ad を付ける） */
    if (document.documentElement.hasAttribute("data-no-top-ad")) return;

    const box = document.createElement("div");
    box.className = "td-ad-top";
    crumb.parentNode.insertBefore(box, crumb.nextSibling);

    const wide = box.clientWidth >= 740;
    const w = wide ? 728 : 320, h = wide ? 90 : 50;

    box.innerHTML = `
      <div class="td-ad-label">スポンサーリンク</div>
      ${placeholder(w, h)}
    `;

    /* 「#見出し」付きで開いたときや、戻る・再読み込みでは、ブラウザがこの後でページの途中までスクロールする。
       そのスクロールが済んでから（読み込み完了か1.5秒後）、画面に入っているかを見る */
    const nav = performance.getEntriesByType ? performance.getEntriesByType("navigation")[0] : null;
    const jumps = location.hash.length > 1 || (nav && (nav.type === "back_forward" || nav.type === "reload"));
    const go = () => whenNear(box, () => fillPlaceholders(box, SLOT_TOP), 0);
    if (!jumps || document.readyState === "complete") {
      go();
    } else {
      let started = false;
      const once = () => { if (!started) { started = true; setTimeout(go, 0); } };
      window.addEventListener("load", once, { once: true });
      setTimeout(once, 1500);
    }
  }

  /* ---- 機能・表の中、機能と説明のあいだ、説明の中の枠 ----
     どれも「記事の途中」のユニットを使い、近づいてから読み込む。スマホでは 300×250、広い画面（740px以上）では 728×90。
       1. 機能・表の中：地域ごとに分かれた一覧（金特ミッション一覧の section.region）の2つ目以降の地域の前と、
          data-ad-spot を付けた要素の前。画面 MID_GAP_SCREENS 枚分ずつあけて、TOOL_MAX まで
       2. 機能・表と説明のあいだ：説明（.tool-article）のすぐ上に1つ。
          ページの先頭から画面1枚分より下にあるときだけ（上の帯と近くならないように）
       3. 説明の中：説明が画面 MID_MIN_SCREENS 枚分以上あるとき、説明の高さの30〜70%にある見出しのうち、
          まん中にいちばん近いもの（h2 を優先、無ければ h3）の前に1つだけ
     1と3は白い枠の中には置かず、枠をその手前で2つに切って、あいだ（灰色の地の上）に置く
     （2026-11-17：説明の中は1つ、機能・表の中は2つまで、そのかわり機能と説明のあいだに1つ。
      2026-12：持ち主の了承で、どちらも3つまで。説明の中は長さに応じて MID_MORE_SCREENS 枚ごとに1つ増やす） */
  function mountMidSlot(late = false) {
    if (document.querySelector(".td-ad-mid")) return;

    const vh = window.innerHeight;
    const Y = el => el.getBoundingClientRect().top + window.scrollY;
    const picks = [];   /* 置く場所は、枠を入れる前の位置で全部決めてから入れる（入れるとあとの位置がずれるため） */

    /* 1. 機能・表の中 */
    const tool = [];
    const regions = [...document.querySelectorAll("section.region")];
    if (regions.length > 1) {
      const lastR = regions[regions.length - 1];
      const end = Y(lastR) + lastR.getBoundingClientRect().height;
      regions.slice(1).forEach(r => tool.push({ el: r, y: Y(r), end }));
    }
    /* data-ad-spot="must" は、間隔や数に関係なく必ず置く（2026-12：ブログの例題で、答えを広告の下に離すため） */
    const musts = [...document.querySelectorAll('[data-ad-spot="must"]')];
    musts.forEach(el => picks.push(el));
    document.querySelectorAll('[data-ad-spot]:not([data-ad-spot="must"])').forEach(el => tool.push({ el, y: Y(el), end: Infinity }));
    tool.sort((a, b) => a.y - b.y);
    /* 長い読み物ページは、data-ad-spot-max="6" のように数を増やせる（2026-12：麻雀の役講座、持ち主の希望で6つ） */
    const maxEl = document.querySelector("[data-ad-spot-max]");
    const toolMax = maxEl ? Math.max(1, Math.min(8, parseInt(maxEl.dataset.adSpotMax, 10) || TOOL_MAX)) : TOOL_MAX;
    let last = 0, toolPicks = 0;
    for (const c of tool) {
      if (c.y - last < vh * MID_GAP_SCREENS || c.end - c.y < vh * 0.8) continue;
      if (musts.some(m => Math.abs(Y(m) - c.y) < vh * 2)) continue;
      picks.push(c.el);
      last = c.y;
      if (++toolPicks >= toolMax) break;
    }

    const art = document.querySelector(".tool-article");
    if (art) {
      const top = Y(art);
      const height = art.getBoundingClientRect().height;

      /* 2. 機能・表と説明のあいだ */
      /* ブログ（body.blog）は置かない。タイトルの画像のすぐ下に来て、ページ上の広告と本文の頭を挟んでしまうため */
      if (!document.body.classList.contains("blog") && top > vh && top - last > vh) picks.push(art);

      /* 3. 説明の中：白い枠を2つに切ってそのあいだに置くので、切れた前後がどちらも短くなりすぎないよう、
         説明の高さの30%〜70%にある見出しのうち、まん中にいちばん近いものを選ぶ（h2 を優先し、無ければ h3） */
      if (height >= vh * MID_MIN_SCREENS) {
        /* ふつうは1つ。とても長い説明だけ、<article class="tool-article" data-ad-mid="3"> のように数を増やせる
           （2026-11-20：積立シミュレーションを1ページにまとめたとき、持ち主の了承で2〜3つ）。
           n 個のときは、説明を n+1 等分した位置にいちばん近い見出しを選ぶ。前後の枠とは画面2枚以上あける */
        const auto = 1 + Math.floor(height / (vh * MID_MORE_SCREENS));
        const n = Math.max(1, Math.min(3, parseInt(art.dataset.adMid || "", 10) || auto));
        const span = n === 1 ? 0.2 : 0.5 / (n + 1);
        const used = musts.slice();   /* 必ず置く枠の近く（画面2枚以内）には、説明の中の枠を置かない */
        for (let k = 1; k <= n; k++) {
          const at = top + height * k / (n + 1);
          const pickIn = (sel) => {
            let best = null, bestD = Infinity;
            art.querySelectorAll(sel).forEach(h => {
              if (h === art.firstElementChild || used.includes(h)) return;
              if (h.tagName === "H3" && h.previousElementSibling && h.previousElementSibling.tagName === "H2") return;
              const y = Y(h);
              if (Math.abs(y - at) > height * span) return;
              if (used.some(u => Math.abs(Y(u) - y) < vh * 2)) return;
              const d = Math.abs(y - at);
              if (d < bestD) { bestD = d; best = h; }
            });
            return best;
          };
          const best = pickIn(":scope > h2") || pickIn(":scope > h3");
          if (best) { used.push(best); picks.push(best); }
        }
      }
    }

    /* 白い枠（説明・一覧の入れ物）の中には置かない。途中に置くときは、その見出し・地域の手前で枠を2つに切り、
       そのあいだ（灰色の地の上）に置く。下から順に切ると、上の置き場所の入れ物が変わらない */
    for (const h of picks.slice().reverse()) {
      // あとから入れるとき、見ている位置より上に入る枠の分だけ画面を下げてずれを打ち消す
      const above = late && h.getBoundingClientRect && h.getBoundingClientRect().top < 0;
      const was = above ? h.getBoundingClientRect().top : 0;
      const box = document.createElement("div");
      box.className = "td-ad-mid";

      if (h.classList && h.classList.contains("tool-article")) {
        h.parentNode.insertBefore(box, h);                  /* 2. 説明のすぐ上 */
      } else {
        const rest = splitBefore(h.parentElement, h);       /* 1・3. 枠を切る */
        rest.parentNode.insertBefore(box, rest);
      }

      /* 必ず置く枠（ブログの例題の答えの前など）は、広い画面でも横長にせず 336×280 にして、答えまでの距離を取る */
      const must = h.dataset && h.dataset.adSpot === "must";
      const [w, hh] = must ? (box.clientWidth >= 360 ? [336, 280] : [300, 250])
                           : box.clientWidth >= 740 ? [728, 90] : [300, 250];
      box.innerHTML = `
        <div class="td-ad-label">スポンサーリンク</div>
        ${placeholder(w, hh)}
      `;

      if (above) window.scrollBy(0, h.getBoundingClientRect().top - was);

      whenNear(box, () => fillPlaceholders(box, SLOT_MID), LAZY_PX_MID);
    }
  }

  /* 入れ物 box を、子要素 anchor の手前で2つに切る。後ろ半分（同じタグ・クラスの新しい入れ物）を返す */
  function splitBefore(box, anchor) {
    const rest = box.cloneNode(false);
    rest.removeAttribute("id");
    rest.classList.add("td-split-rest");
    for (let n = anchor; n; ) {
      const next = n.nextSibling;
      rest.appendChild(n);
      n = next;
    }
    box.parentNode.insertBefore(rest, box.nextSibling);
    return rest;
  }

  function mountEndSlot() {
    const box = document.createElement("div");

    box.className = "td-ad-end";

    /* 300×250。横いっぱいのレスポンシブだと、PCで横1400×縦500pxほどの大きな枠になり、
       文字だけの広告で埋まりがちだった（2026-11-06）。並べて入る幅（640px）があれば2つ並べる */
    const unit = () => placeholder(300, 250);

    box.innerHTML = `
      <div class="td-ad-label">スポンサーリンク</div>
      <div class="td-ad-pair">${unit()}</div>
    `;

    const related = document.getElementById("related-tools");

    if (related && related.parentNode) {
      related.parentNode.insertBefore(box, related.nextSibling);
    } else {
      document.body.appendChild(box);
    }

    /* 幅は置いてから測る（ページごとに本文の幅が違うため） */
    const pair = box.querySelector(".td-ad-pair");
    const count = pair.clientWidth >= 640 ? 2 : 1;
    if (count === 2) pair.insertAdjacentHTML("beforeend", unit());

    /* ページ末尾は画面1枚半手前だと視認可能率が33%ほど（2026-11-17〜23）。下の細い枠と同じく画面半分手前にする */
    whenNear(box, () => fillPlaceholders(box, SLOT_END), LAZY_PX_BOTTOM);
  }

  /* ---- 下から出るバー ---- */

  function mountStickySlot() {
    if (sessionStorage.getItem(DISMISS_KEY) === "1") return;

    const bar = document.createElement("div");

    bar.className = "td-ad-sticky";

    /* 横に 728×90 と × ボタンが収まる画面では大きい枠にする。
       右レールが出る幅（1200px以上）では、バーはレールの左までなので、その分を引いて測る */
    const avail = window.innerWidth >= 1200 ? window.innerWidth - 300 : window.innerWidth;
    const big = SLOT_STICKY_BIG && avail >= 790;
    const [w, h, slot] = big ? [728, 90, SLOT_STICKY_BIG] : [320, 50, SLOT_STICKY];
    if (big) bar.classList.add("big");

    bar.innerHTML = `
      <ins class="adsbygoogle"
           style="display:inline-block;width:${w}px;height:${h}px"
           data-ad-client="${CLIENT}"
           data-ad-slot="${slot}"></ins>
      <button type="button" class="td-ad-close" aria-label="広告を閉じる">×</button>
    `;

    document.body.appendChild(bar);

    pushAd();

    bar.querySelector(".td-ad-close").addEventListener("click", () => {
      bar.classList.remove("shown");
      document.body.classList.remove("td-adbar-on");

      try { sessionStorage.setItem(DISMISS_KEY, "1"); } catch (e) { /* 保存できなくても動作に影響はない */ }

      setTimeout(() => bar.remove(), 300);
    });

    /* 広告が入ったときだけ出す。AdSense は枠に data-ad-status="filled" / "unfilled" を書く。
       入る前から出していると、中が空の白い帯が本文を隠していた（2026-11-05） */
    const ins = bar.querySelector("ins");
    let filled = false;
    let scrolled = false;

    const show = () => {
      if (!filled || !scrolled || !bar.isConnected) return;
      bar.classList.add("shown");
      document.body.classList.add("td-adbar-on");
    };

    const onStatus = () => {
      const status = ins.getAttribute("data-ad-status");
      if (status === "filled") {
        filled = true;
        show();
      } else if (status === "unfilled") {
        bar.remove();                 /* 広告が来なかったときは、帯ごと片付ける */
        document.body.classList.remove("td-adbar-on");
      }
    };

    new MutationObserver(onStatus).observe(ins, { attributes: true, attributeFilter: ["data-ad-status"] });
    onStatus();

    /* ある程度読み進めてから出す */
    const onScroll = () => {
      if (window.scrollY > STICKY_AFTER) {
        scrolled = true;
        window.removeEventListener("scroll", onScroll);
        show();
      }
    };

    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* ---- 起動 ---- */

  /* ---- 広告が来なかった枠に、ToolDock のほかのページを出す ----
     AdSense は配信できなかった枠の ins に data-ad-status="unfilled" を書く。そのときは枠を隠すかわりに、
     同じ大きさで自分のサイトのいろいろな分野のページを紹介する（2026-11-21。申請のいらない自社の宣伝）。
     ラベルは「スポンサーリンク」から「ToolDockのほかのツール」に変え、広告と見間違えないようにする。
     下のバー（sticky）は今までどおり、来なければ片付ける */
  const houseUsed = new Set();
  const houseCats = {};
  let houseCount = 0;
  /* いろいろな分野のページを知ってもらうため、1つめだけ今のページと近い分野、2つめからは
     まだ紹介していない分野を順に回す（2026-11-21：パワプロだけのサイトではないと伝えたい）。分野の中ではランダム */
  function housePick() {
    const tools = (window.TOOLS || []).filter(t => !t.hidden && t.url);
    const curId = typeof CURRENT_TOOL !== "undefined" ? CURRENT_TOOL : null;
    const cur = tools.find(t => t.id === curId || t.url === location.pathname);
    /* プロ野球データとパワプロ系も、この紹介では分けない（2026-11-21：記事の本文で露骨につながなければよい） */
    const ok = t => t !== cur && !houseUsed.has(t.id) && t.url !== location.pathname;
    const all = tools.filter(ok);
    if (!all.length) return null;
    const NEAR = { finance: ["tax"], tax: ["finance"], math: ["study"], study: ["math"], life: ["work"], work: ["life"] };
    let pool;
    if (houseCount === 0 && cur) {
      const near = [cur.category].concat(NEAR[cur.category] || []);
      pool = all.filter(t => near.includes(t.category));
    }
    if (!pool || !pool.length) {
      /* 今のページと違う分野のうち、このページでまだ紹介していない（少ない）分野から */
      const cats = [...new Set(all.map(t => t.category))].filter(c => !cur || c !== cur.category);
      const useCats = cats.length ? cats : [...new Set(all.map(t => t.category))];
      const min = Math.min(...useCats.map(c => houseCats[c] || 0));
      const fresh = useCats.filter(c => (houseCats[c] || 0) === min);
      const cat = fresh[Math.floor(Math.random() * fresh.length)];
      pool = all.filter(t => t.category === cat);
    }
    const t = pool[Math.floor(Math.random() * pool.length)];
    houseUsed.add(t.id);
    houseCats[t.category] = (houseCats[t.category] || 0) + 1;
    houseCount++;
    return t;
  }
  function houseFill(ins) {
    const box = ins.closest(".td-ad-top, .td-ad-mid, .td-ad-end, .td-ad-share, .td-ad-related, .td-ad-rail");
    if (!box) return;
    const t = housePick();
    if (!t) return;
    const w = parseInt(ins.style.width, 10) || ins.clientWidth || 300;
    const h = parseInt(ins.style.height, 10) || ins.clientHeight || 250;
    const a = document.createElement("a");
    a.href = t.url;
    a.className = "td-house c-" + (t.category || "") + (h <= 100 ? " slim" : "") + (h <= 60 ? " tiny" : "");
    a.style.width = w + "px";
    a.style.height = h + "px";
    a.style.maxWidth = "100%";
    const esc = x => String(x || "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
    a.innerHTML = `<b>${esc(t.title)}</b><span>${esc(t.desc)}</span><i>使ってみる →</i>`;
    ins.replaceWith(a);
    const label = box.querySelector(".td-ad-label");
    if (label) label.textContent = "ToolDockのほかのツール";
  }
  function watchUnfilled() {
    const check = ins => {
      if (ins.getAttribute("data-ad-status") === "unfilled" && !ins.closest(".td-ad-sticky")) houseFill(ins);
    };
    new MutationObserver(list => {
      for (const m of list) if (m.target.matches && m.target.matches("ins.adsbygoogle")) check(m.target);
    }).observe(document.body, { subtree: true, attributes: true, attributeFilter: ["data-ad-status"] });
    document.querySelectorAll('ins.adsbygoogle[data-ad-status="unfilled"]').forEach(check);

    /* 広告ブロックなどで AdSense の仕組み自体が動かなかった枠は、「来なかった」という知らせも届かない。
       枠を置いてから6秒たっても AdSense が手を付けていない（data-adsbygoogle-status が無い）枠も、紹介に置きかえる */
    setInterval(() => {
      const now = Date.now();
      document.querySelectorAll("ins.adsbygoogle").forEach(ins => {
        if (ins.closest(".td-ad-sticky")) return;
        if (!ins.dataset.tdSeen) { ins.dataset.tdSeen = String(now); return; }
        if (now - Number(ins.dataset.tdSeen) < 6000) return;
        if (!ins.hasAttribute("data-adsbygoogle-status") && !ins.hasAttribute("data-ad-status")) houseFill(ins);
      });
    }, 2000);
  }

  function start() {
    /* 枠を出すのは承認後だけ。それまでは何もしない */
    if (!UNITS_ENABLED) return;

    injectStyle();
    watchUnfilled();
    if (SLOT_TOP) mountTopSlot();
    if (SLOT_END) mountEndSlot();
    if (SLOT_STICKY) mountStickySlot();
    if (SLOT_RAIL) mountRailSlot();
    if (SLOT_SHARE) setTimeout(mountShareSlot, 0);
    /* 「同じカテゴリのツール」の上の細い枠は、すぐ下のページ末尾の枠と並んでいて、
       どちらも視認可能率が33%ほどだった（2026-11-17〜23）。ページの下の広告を減らすため、やめる（2026-11-24） */
    /* 記事の高さは、ほかの欄（共有・同じカテゴリ）が入ってから測る */
    if (SLOT_MID) {
      // 表をあとから描くページ（data-ad-wait）は、描き終わりの合図を待ってから場所を決める
      const wait = document.querySelector("[data-ad-wait]");
      if (wait) {
        let done = false;
        const run = () => { if (!done) { done = true; mountMidSlot(true); } };
        if (wait.dataset.adWait === "ready") setTimeout(run, 0);
        else {
          document.addEventListener("td:content-ready", () => setTimeout(run, 0), { once: true });
          // 合図が来ないときは3秒で今までどおり決める
          setTimeout(run, 3000);
        }
      } else {
        setTimeout(mountMidSlot, 0);
      }
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }

})();
