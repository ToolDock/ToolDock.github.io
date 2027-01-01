/* =========================
   共通<head>生成
   charset / viewport は各HTMLに静的記述、
   gtag は analytics.js が担当。ここは
   ページ固有のメタ情報だけを出力する。
========================= */

/* iPhone・iPad で、文字の小さい入力欄をタップしたときに画面が勝手に拡大されるのを止める。
   iOS は maximum-scale=1 でも指でつまんだ拡大はできるので、見えにくい人の拡大は妨げない。
   Android では maximum-scale=1 だと指での拡大までできなくなるため、iOS だけにする */
{
  const ios = /iPhone|iPad|iPod/.test(navigator.userAgent) ||
              (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const vp = document.querySelector('meta[name="viewport"]');
  if (ios && vp && !/maximum-scale/.test(vp.content)) vp.content += ", maximum-scale=1";
}

const SITE_NAME = "ToolDock";
const SITE_ORIGIN = "https://tooldock.github.io";

const tool = TOOLS.find(t => t.id === CURRENT_TOOL);

if (!tool) {
  console.error("Tool not found:", CURRENT_TOOL);
}

/* 分野の色（style.css の --c）を切り替える。
   <head> の中で付けるので、色が後から変わって見えることはない */
if (tool && tool.category && !tool.hidden) {
  document.documentElement.dataset.cat = tool.category;
}

function escapeAttr(str){
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/"/g, "&quot;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

/* =========================
   HEAD
========================= */

if (tool) {

  /* seoTitle / seoDesc があれば検索結果用にそちらを優先し、
     title / desc はパンくず・カード表示用の短い名前として使う */

  const metaTitle =
    `${tool.seoTitle || tool.title} | ${SITE_NAME}`;

  const metaDesc = tool.seoDesc || tool.desc;

  const pageUrl = SITE_ORIGIN + tool.url;

  /* title / description / canonical は各HTMLに静的記述してある。
     Googlebot が最初のクロール（JS実行前）で読めるようにするためで、
     ここでは既に無い場合だけ補う。この判定が成立するよう、
     静的タグは必ずこのスクリプトより前に置くこと。 */

  const hasTitle = !!document.querySelector("title");
  const hasDesc = !!document.querySelector('meta[name="description"]');
  const hasCanonical = !!document.querySelector('link[rel="canonical"]');

  /* SNSはJavaScriptを動かさずに読むので、OGPをHTMLに直接書いたページもある。
     そのページでは二重に出さない */
  const hasOgp = !!document.querySelector('meta[property="og:image"]');

  /* 1つのツールが複数のページを持つとき（ドラフト答え合わせの /draft/2018/ など）は、
     canonical がツールのURLと違う。そのページはSNS共有（OGP）でも
     ページ自身のタイトル・説明・URLを使う。ツールの本体ページはこれまでどおり */

  const canonicalHref = hasCanonical
    ? document.querySelector('link[rel="canonical"]').href
    : pageUrl;

  const isSubPage = canonicalHref !== pageUrl;

  const ogTitle = isSubPage && hasTitle
    ? document.querySelector("title").textContent
    : metaTitle;

  const ogDesc = isSubPage && hasDesc
    ? document.querySelector('meta[name="description"]').content
    : metaDesc;

  const ogUrl = isSubPage ? canonicalHref : pageUrl;

  /* OGP画像はツールごとに用意している（/ogp/<id>.png）。
     一覧などの内部ページはサイト共通の既定画像を使う */

  const ogImage = tool.hidden
    ? `${SITE_ORIGIN}/ogp.png`
    : `${SITE_ORIGIN}/ogp/${tool.id}.png`;

  document.write(`

    <link rel="icon"
          href="/favicon.ico">

    <!-- 広告の配信元へ先につないでおく（広告が出るまでの時間を縮める） -->
    <link rel="preconnect" href="https://googleads.g.doubleclick.net" crossorigin>
    <link rel="preconnect" href="https://tpc.googlesyndication.com" crossorigin>
    <link rel="preconnect" href="https://pagead2.googlesyndication.com" crossorigin>
    <link rel="dns-prefetch" href="https://securepubads.g.doubleclick.net">

    <!-- サイト共通のフォント（Noto Sans JP）。フォント名は style.css と各ページのCSSで指定 -->
    <link rel="preconnect"
          href="https://fonts.googleapis.com">

    <link rel="preconnect"
          href="https://fonts.gstatic.com"
          crossorigin>

    <link rel="stylesheet"
          href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@100..900&display=swap">

    <link rel="stylesheet"
          href="/style.css">

    ${hasTitle ? "" : `<title>${escapeAttr(metaTitle)}</title>`}

    ${hasDesc ? "" : `<meta name="description"
          content="${escapeAttr(metaDesc)}">`}

    <!-- これが無いと、Googleは画像プレビューを小さく出すか、出さない。
         検索結果・Discover・コレクションのサムネイルはこの指定が前提になる -->
    <meta name="robots"
          content="max-image-preview:large">

    ${hasOgp ? "" : `<meta property="og:type"
          content="website">

    <meta property="og:site_name"
          content="${SITE_NAME}">

    <meta property="og:title"
          content="${escapeAttr(ogTitle)}">

    <meta property="og:description"
          content="${escapeAttr(ogDesc)}">

    <meta property="og:url"
          content="${ogUrl}">

    <meta property="og:image"
          content="${ogImage}">

    <meta property="og:image:width"
          content="1200">

    <meta property="og:image:height"
          content="630">

    <meta property="og:locale"
          content="ja_JP">

    <meta name="twitter:card"
          content="summary_large_image">`}

    <meta name="theme-color"
          content="${tool.themeColor || "#ffffff"}">

    ${hasCanonical ? "" : `<link rel="canonical"
          href="${pageUrl}">`}

  `);
}

/* =========================
   共通CSS
========================= */

const style = document.createElement("style");

style.textContent = `

  .breadcrumb{
    font-size:13.5px;
    color:#1c1d1f;
    padding:12px 20px;
    margin-bottom:10px;
    line-height:1.6;
    word-break:break-word;
  }

  .breadcrumb a{
    color:#1d4fbf;
    text-decoration:none;
  }

  .breadcrumb a:hover{
    text-decoration:underline;
  }

  .bc-sep{
    margin:0 6px;
    color:#1c1d1f;
  }

  /* スマホでは、ツールの本体が早く見えるようにパンくずを詰める（PC・iPadは変えない） */
  @media (max-width: 600px){
    .breadcrumb{ font-size:12.5px; padding:8px 14px; margin-bottom:4px; line-height:1.5; }
    .bc-sep{ margin:0 4px; }
  }

`;

document.head.appendChild(style);

/* =========================
   iPhone・iPad の自動拡大を止める

   Safari などは、文字が16px未満の入力欄を押すと画面を勝手に拡大し、
   入力を終えても戻さない。入力欄に触れている間だけ拡大の上限を1倍にし、
   離れたら元に戻す（指で広げる拡大は、ふだんどおり使える）
========================= */

(() => {
  const ua = navigator.userAgent;
  const isIOS = /iP(hone|ad|od)/.test(ua)
    || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);

  if (!isIOS) return;

  const LOCK = ", maximum-scale=1";
  const meta = () => document.querySelector('meta[name="viewport"]');
  const isField = el => el instanceof Element
    && el.matches("select, textarea, input:not([type=checkbox]):not([type=radio]):not([type=range]):not([type=button]):not([type=file]):not([type=color])")
    && parseFloat(getComputedStyle(el).fontSize) < 16;

  function lock(e) {
    const m = meta();
    /* 「PC表示」に切り替えているとき（width=1100）は触らない */
    if (!isField(e.target) || !m || !/device-width/.test(m.content) || m.content.includes(LOCK)) return;
    m.content += LOCK;
  }

  function unlock() {
    const m = meta();
    if (m && m.content.includes(LOCK)) m.content = m.content.replace(LOCK, "");
  }

  document.addEventListener("touchstart", lock, { capture: true, passive: true });
  document.addEventListener("focusin", lock, true);
  document.addEventListener("focusout", () => setTimeout(() => {
    if (!isField(document.activeElement)) unlock();
  }, 300), true);
})();

/* =========================
   DOM Ready
========================= */

document.addEventListener("DOMContentLoaded", () => {

  if (!tool) return;

  /* =========================
     カテゴリ名
     ※ category/index.html と同じ対応表
  ========================= */

  const categoryLabel =
    CATEGORY_NAMES[tool.category]
    || tool.category;

  /* =========================
     パンくず
     カテゴリを持たないページ（カテゴリ一覧など）では出さない
  ========================= */

  /* scripts/static_html.py がHTMLに書き込んだページでは、それを使う
     （Googleが最初に読むHTMLに、パンくずのリンクと構造化データがあるように） */
  if (!tool.hidden && !document.querySelector("nav.breadcrumb")) {

    /* ツールの下層ページ（/draft/2018/ など）は、ページ側で
       const BREADCRUMB_EXTRA = { name: "2018年", url: "/draft/2018/" };
       を head.js より前に書くと、パンくずの最後に1段足す */

    const extra = typeof BREADCRUMB_EXTRA === "object" ? BREADCRUMB_EXTRA : null;

    const nav = document.createElement("nav");

    nav.className = "breadcrumb";

    nav.setAttribute(
      "aria-label",
      "パンくずリスト"
    );

    nav.innerHTML = `
      <a href="/">${SITE_NAME}</a>

      <span class="bc-sep">›</span>

      <a href="/category/?cat=${encodeURIComponent(tool.category)}">
        ${categoryLabel}
      </a>

      <span class="bc-sep">›</span>

      ${extra
        ? `<a href="${tool.url}">${tool.title}</a>
           <span class="bc-sep">›</span>
           <span>${escapeAttr(extra.name)}</span>`
        : `<span>${tool.title}</span>`}
    `;

    document.body.prepend(nav);

    /* =========================
       Breadcrumb JSON-LD
    ========================= */

    addJsonLd({
      "@context": "https://schema.org",

      "@type": "BreadcrumbList",

      "itemListElement": [
        {
          "@type": "ListItem",
          "position": 1,
          "name": SITE_NAME,
          "item": `${SITE_ORIGIN}/`
        },

        {
          "@type": "ListItem",
          "position": 2,
          "name": categoryLabel,
          "item":
            `${SITE_ORIGIN}/category/?cat=${encodeURIComponent(tool.category)}`
        },

        {
          "@type": "ListItem",
          "position": 3,
          "name": tool.title,
          "item": SITE_ORIGIN + tool.url
        }
      ].concat(extra ? [{
        "@type": "ListItem",
        "position": 4,
        "name": extra.name,
        "item": SITE_ORIGIN + extra.url
      }] : [])
    });
  }

  /* =========================
     WebSite JSON-LD
  ========================= */

  addJsonLd({
    "@context": "https://schema.org",

    "@type": "WebSite",

    "name": SITE_NAME,

    "url": `${SITE_ORIGIN}/`
  });

});

function addJsonLd(data){
  const script =
    document.createElement("script");

  script.type = "application/ld+json";

  script.textContent = JSON.stringify(data);

  document.head.appendChild(script);
}

/* =========================
   スマホの表

   日本語はどこでも折り返せるので、列の多い表をスマホで見ると、
   長い文のある列に幅を取られ、ほかの列が1〜3文字ずつの縦書きのようになる。
   横にスクロールできる箱（.table-scroll）に入っている表だけ、
   つぶれた列に最低の幅を付ける（足りない分は横スクロールになる）
========================= */

function widenColumns(table) {
  const box = table.closest(".table-scroll");
  if (!box || !/auto|scroll/.test(getComputedStyle(box).overflowX)) return;

  /* 1つの列を広げると、ほかの列が縮むことがあるので、くり返す */
  for (let pass = 0; pass < 4; pass++) {
    const need = new Map();

    for (const row of table.rows) {
      if ([...row.cells].some(cell => cell.colSpan > 1 || cell.rowSpan > 1)) continue;

      for (const cell of row.cells) {
        const text = cell.textContent.trim();
        if (text.length < 4) continue;

        const css = getComputedStyle(cell);
        const size = parseFloat(css.fontSize);
        const pad = parseFloat(css.paddingLeft) + parseFloat(css.paddingRight);
        const width = cell.clientWidth - pad;

        /* 行の数は、文字の幅からおおまかに見積もる（高さは隣のセルに引っぱられるため使わない） */
        const length = [...text].reduce((n, ch) => n + (ch.charCodeAt(0) < 256 ? 0.55 : 1), 0);
        const lines = length * size / Math.max(1, width);
        const want = length > 14 ? 8.5 : length > 7 ? 6.2 : length + 0.3;

        if (width < want * size - 1 && lines > (length > 14 ? 4 : 2)) {
          const box = css.boxSizing === "border-box" ? pad + 2 : 0;
          need.set(cell.cellIndex, Math.max(need.get(cell.cellIndex) || 0, Math.ceil(want * size + box)));
        }
      }
    }

    if (!need.size) return;

    for (const row of table.rows) {
      if ([...row.cells].some(cell => cell.colSpan > 1 || cell.rowSpan > 1)) continue;
      need.forEach((width, i) => { if (row.cells[i]) row.cells[i].style.minWidth = `${width}px`; });
      break;
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  if (window.innerWidth > 700) return;
  document.querySelectorAll(".table-scroll table").forEach(widenColumns);
});


/* =========================
   共通パーツの読み込み
   右レールと広告枠。各HTMLに書かず、ここから1回だけ読み込む

   ■ 直したときは PARTS_VERSION を1つ上げること

   GitHub Pages は配信するファイルに10分のキャッシュを付ける。
   URLが同じままだと、直してもその間は古い版が使われ、
   直っていないように見える。
   番号を変えるとブラウザは別のURLとして扱うので、
   期限を待たずに新しい版を取りに行く。

   番号が効くのは、下の一覧のファイルだけ。
   HTMLから直に読んでいる analytics.js / tool-data.js / related.js と、
   head.js 自身には効かない。そちらは従来どおり最大10分かかる
   （全HTMLを書き換えることになるので、割に合わない）
========================= */

{
  const PARTS_VERSION = 61;

  const parts = [
    "/js/sidebar.js",
    "/js/ads.js",
    "/js/affiliate.js",
    "/js/header.js",
    "/js/footer.js",
    "/js/share.js",
    "/js/suggest.js",
    "/js/mytools.js"
  ];

  for (const src of parts) {
    const partScript = document.createElement("script");

    partScript.src = `${src}?v=${PARTS_VERSION}`;

    /* 動的に足したスクリプトは既定で非同期になるため、
       順序を保つために明示的に切っておく */
    partScript.async = false;

    document.head.appendChild(partScript);
  }
}
