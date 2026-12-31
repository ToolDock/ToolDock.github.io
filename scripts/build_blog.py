"""管理人のブログ（/blog/）をblog/posts/*.md から作る。

記事の書き方（blog/posts/<URLにする名前>.md）：

    title: 記事のタイトル
    date: 2026-12-14
    description: 検索結果に出る説明（120字くらい）
    image: /blog/img/xxx/title.jpg   ← サムネイル（記事の一番上・SNSの共有画像・一覧）。無くてもよい
    series: 栄冠ナインのカンスト育成   ← 同じテーマの続きものは、同じ名前と番号（no）を付ける。#1・#2 と前後の記事へのリンクが付く
    no: 1
    draft: true            ← 下書きのあいだは付けておく（公開しない）
    ---
    本文。空行で段落を分ける。
    ## 見出し / ### 小見出し
    - 箇条書き
    | 表 | の | 行 |     （1行目が見出し。2行目の |---| は無くてもよい）
    **太字**、[リンク](/eikan-kintoku/)、!!赤字!!（注意点）、**!!太い赤字!!**（特に大事な注意）
    ![画像の説明](/blog/img/xxx.jpg "画像の下に出す文")
    ![a](/x/a.jpg "説明") ![b](/x/b.jpg "説明") …   ← 1行に説明つきの写真を並べると、2列の段組みになる（押すと大きく見られる。奇数なら最後の1枚は中央。説明を "" にすると出ない）
    ![a](/x/a.webp) ![b](/x/b.webp) …   ← 1行に画像を並べると、小さく横に並ぶ（カードの一覧など）
    [[広告]]               ← その場所に必ず広告を1つ置く（例題の答えを、広告をはさんで問題から離すときなど）
    [[楽天:0]]             ← 楽天の商品を本文のその場所に置く。番号は js/affiliate.js でこの記事に並べた順（0から）

    python3 scripts/build_blog.py            公開する記事だけ作る
    python3 scripts/build_blog.py --preview  下書きも作る（noindex。一覧には出さない）

記事が1本もないあいだは、一覧ページを noindex にする（中身の無いページを検索に出さない）。
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "blog" / "posts"
OUT = ROOT / "blog"
SITE = "https://tooldock.github.io"
BLOG_NAME = "管理人のブログ"

CSS = """
/* ツールのページ（灰色の地に白い枠）とは別の、note のような読みもの向けの見た目 */
html, body{ background:#fff !important; }
body{ margin:0; color:#222; font-family:"Noto Sans JP","Hiragino Kaku Gothic ProN","Hiragino Sans",Meiryo,sans-serif; }
.blog-wrap{ max-width:680px; margin:0 auto; padding:8px 20px 0; }
.post-head{ box-sizing:border-box; max-width:680px; margin:28px auto 0; padding:0 20px; }
.post-head h1{ font-size:30px; line-height:1.5; font-weight:800; margin:0 0 18px; letter-spacing:.01em; }
.post-head .lead{ font-size:16px; line-height:1.9; color:#555; margin:0 0 18px; }
.byline{ display:flex; align-items:center; gap:10px; margin:0 0 8px; }
.byline .av{ width:38px; height:38px; border-radius:50%; background:#1f2328; color:#fff; display:grid; place-items:center; font-weight:800; font-size:13px; letter-spacing:.02em; flex:none; }
.byline .nm{ font-weight:700; font-size:14px; line-height:1.3; }
.byline .dt{ font-size:13px; color:#888; line-height:1.3; }
.blog-body.tool-article{ max-width:680px; margin:28px auto 0; padding:0 20px; background:transparent; border:0; font-size:17px; line-height:2; color:#222; }
.blog-body.tool-article p{ margin:0 0 1.7em; }
.blog-body.tool-article h2{ font-size:23px; line-height:1.5; margin:2.6em 0 .9em; padding:0; border:0; font-weight:800; }
.blog-body.tool-article h3{ font-size:19px; line-height:1.5; margin:2em 0 .7em; font-weight:800; }
.blog-body.tool-article h2:first-child, .blog-body.tool-article h3:first-child{ margin-top:0; }
.blog-body.tool-article ul{ margin:0 0 1.7em; padding-left:1.4em; }
.blog-body.tool-article li{ margin:0 0 .5em; }
.blog-body.tool-article a{ color:#1f8a70; text-decoration:underline; text-underline-offset:3px; }
.blog-body.tool-article strong{ font-weight:800; background:linear-gradient(transparent 62%, #fff3a8 62%); }
.blog-body.tool-article .warn{ color:#d32f2f; }
.blog-body.tool-article strong.warn{ background:none; }
.blog-body figure{ margin:2em 0; }
.blog-body figure img{ display:block; width:100%; height:auto; border-radius:8px; }
.blog-body figcaption{ font-size:13px; color:#888; margin-top:8px; text-align:center; line-height:1.6; }
.blog-body.tool-article table{ width:100%; border-collapse:collapse; font-size:15px; line-height:1.7; margin:0 0 1.7em; }
.blog-body.tool-article th, .blog-body.tool-article td{ border:0; border-bottom:1px solid #e6e6e6; padding:10px 8px; text-align:left; vertical-align:top; }
.blog-body.tool-article th{ background:#f6f6f6; font-weight:700; }
.table-scroll{ overflow-x:auto; }
.blog-body .cards{ display:flex; flex-wrap:wrap; gap:8px; margin:0 0 1.7em; }
.blog-body .cards img{ width:84px; height:auto; }
.blog-body .photos{ display:grid; grid-template-columns:1fr 1fr; gap:16px 12px; margin:2em 0; }
.blog-body .photos figure{ margin:0; min-width:0; }
.blog-body .photos img{ aspect-ratio:16/9; object-fit:cover; }
.blog-body .photos figcaption{ font-size:12px; margin-top:6px; line-height:1.5; }
.blog-body .photos figure:last-child:nth-child(odd){ grid-column:1/-1; width:calc(50% - 6px); margin:0 auto; }
.blog-body.tool-article td:first-child, .blog-body.tool-article th:first-child{ white-space:nowrap; }
.blog-body.tool-article td:not(:first-child), .blog-body.tool-article th:not(:first-child){ text-align:center; white-space:nowrap; }
@media (max-width:600px){ .blog-body.tool-article table{ font-size:14px; } .blog-body.tool-article th, .blog-body.tool-article td{ padding:8px 6px; } }
.blog-body .td-ad-mid{ margin:2.4em 0; }
.blog-nav{ margin:3.4em 0 0; padding-top:24px; border-top:1px solid #e6e6e6; font-size:15px; line-height:1.9; }
.blog-nav .h{ font-weight:800; margin:0 0 8px; }
.blog-nav ul{ list-style:none; padding:0 !important; }
.post-list{ list-style:none; margin:0; padding:0; }
.post-head .kicker{ margin:0 0 6px; font-size:13px; font-weight:700; color:#1f8a70; letter-spacing:.04em; }
.series-top{ display:flex; justify-content:space-between; gap:10px; margin:14px 0 0; font-size:14px; font-weight:700; }
.series-top a{ color:#1f8a70; text-decoration:none; }
.series-top a:hover{ text-decoration:underline; }
.series-nav{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:10px; margin:3em 0 0; }
.series-nav a{ display:block; padding:12px 14px; border:1px solid #e6e6e6; border-radius:10px; text-decoration:none !important; color:#222 !important; line-height:1.6; }
.series-nav a:hover{ border-color:#1f8a70; }
.series-nav .next{ text-align:right; }
.series-nav .lb{ display:block; font-size:13px; color:#1f8a70; font-weight:700; }
.series-nav .tt{ display:block; font-size:14px; font-weight:700; }
.post-head .hero{ display:block; width:100%; height:auto; border-radius:10px; margin:6px 0 0; }
.post-list a.th{ margin:0 0 12px; }
.post-list a.th img{ display:block; width:100%; height:auto; border-radius:8px; }
.post-list li{ padding:22px 0; border-bottom:1px solid #e6e6e6; margin:0 !important; }
.post-list li:first-child{ padding-top:4px; }
.post-list a{ display:block; color:#222 !important; text-decoration:none !important; font-weight:800; font-size:20px; line-height:1.55; }
.post-list a:hover{ color:#1f8a70 !important; }
.post-list .d{ display:block; font-size:13px; color:#888; margin:6px 0 6px; }
.post-list p{ margin:0 !important; font-size:15px; line-height:1.8; color:#555; }
nav.breadcrumb{ max-width:680px; margin:0 auto; padding:14px 20px 0; box-sizing:border-box; }
@media (max-width:600px){
  .post-head{ margin-top:18px; padding:0 16px; }
  .post-head h1{ font-size:24px; }
  .blog-body.tool-article{ padding:0 16px; font-size:16px; line-height:1.95; }
  .blog-body.tool-article h2{ font-size:20px; }
  .blog-body.tool-article h3{ font-size:17px; }
  .post-list a{ font-size:18px; }
  nav.breadcrumb{ padding:12px 16px 0; }
}
"""


def esc(s):
    return html.escape(s, quote=True)


def inline(s):
    s = esc(s)
    s = re.sub(r"\*\*!!(.+?)!!\*\*", r'<strong class="warn">\1</strong>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"!!(.+?)!!", r'<span class="warn">\1</span>', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return s


def to_html(md):
    out, para, lines = [], [], md.strip("\n").split("\n")

    def flush():
        if para:
            out.append("<p>" + "<br>\n".join(inline(x) for x in para) + "</p>")
            para.clear()

    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            flush(); i += 1; continue
        m = re.match(r"^(#{2,3})\s+(.*)$", ln)
        if m:
            flush()
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            i += 1; continue
        caps = re.findall(r'!\[([^\]]*)\]\((\S+?)\s+"([^"]*)"\)', ln)
        if len(caps) >= 2:
            flush()
            out.append('<div class="photos">' + "".join(
                f'<figure><a href="{esc(src)}"><img src="{esc(src)}" alt="{esc(alt)}" loading="lazy" decoding="async"></a>' + (f"<figcaption>{inline(cap)}</figcaption>" if cap else "") + "</figure>"
                for alt, src, cap in caps) + "</div>")
            i += 1; continue
        imgs = re.findall(r'!\[([^\]]*)\]\((\S+?)\)', ln)
        if len(imgs) >= 2 and re.fullmatch(r'(\s*!\[[^\]]*\]\(\S+?\)\s*)+', ln):
            flush()
            out.append('<div class="cards">' + "".join(
                f'<img src="{esc(src)}" alt="{esc(alt)}" width="100" height="116" loading="lazy" decoding="async">' for alt, src in imgs) + "</div>")
            i += 1; continue
        if ln.strip() == "[[広告]]":
            flush()
            out.append('<div class="ad-break" data-ad-spot="must"></div>')
            i += 1; continue
        m = re.fullmatch(r"\[\[楽天:(\d+)\]\]", ln.strip())
        if m:
            flush()
            out.append(f'<div data-shop-item="{m.group(1)}"></div>')
            i += 1; continue
        m = re.match(r'^!\[([^\]]*)\]\((\S+?)(?:\s+"([^"]*)")?\)$', ln.strip())
        if m:
            flush()
            alt, src, cap = m.group(1), m.group(2), m.group(3)
            fig = f'<figure><img src="{esc(src)}" alt="{esc(alt)}" loading="lazy" decoding="async">'
            if cap:
                fig += f"<figcaption>{inline(cap)}</figcaption>"
            out.append(fig + "</figure>")
            i += 1; continue
        if re.match(r"^\s*[-・]\s+", ln):
            flush()
            items = []
            while i < len(lines) and re.match(r"^\s*[-・]\s+", lines[i]):
                items.append("<li>" + inline(re.sub(r"^\s*[-・]\s+", "", lines[i])) + "</li>")
                i += 1
            out.append("<ul>\n" + "\n".join(items) + "\n</ul>")
            continue
        if ln.lstrip().startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head, body = rows[0], rows[1:]
            t = "<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead>"
            t += "<tbody>" + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody>"
            out.append(f'<div class="table-scroll"><table>{t}</table></div>')
            continue
        para.append(ln.strip())
        i += 1
    flush()
    return "\n\n".join(out)


def read_post(path):
    text = path.read_text(encoding="utf-8")
    head, _, body = text.partition("\n---\n")
    meta = {}
    for ln in head.splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1)
            meta[k.strip()] = v.strip()
    for k in ("title", "date", "description"):
        if not meta.get(k):
            raise SystemExit(f"{path.name}: {k} がありません")
    meta["slug"] = path.stem
    meta["draft"] = meta.get("draft", "").lower() in ("true", "yes", "1")
    meta["body"] = body
    return meta


def date_ja(d):
    y, m, dd = d.split("-")
    return f"{int(y)}年{int(m)}月{int(dd)}日"


BYLINE = ('<div class="byline"><span class="av" aria-hidden="true">TD</span>'
          '<span><span class="nm">ToolDockの管理人</span><br><span class="dt">{date}</span></span></div>')


def page(title, desc, url, h1, lead, content, noindex=False, crumbs=(), image=None, hero=False, kicker="", top_nav=""):
    robots = '<meta name="robots" content="noindex">\n' if noindex else '<meta name="robots" content="max-image-preview:large">\n'
    nav = ' <span class="bc-sep">›</span> '.join(
        [f'<a href="/">ToolDock</a>'] + [f'<a href="{u}">{esc(n)}</a>' if u else f"<span>{esc(n)}</span>" for n, u in crumbs])
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>{esc(title)} - ToolDock</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{url}">
{robots}
<meta property="og:type" content="article">
<meta property="og:site_name" content="ToolDock">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{SITE}{image or '/ogp.png'}">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary_large_image">
<script> const CURRENT_TOOL = "blog-page"; </script>
<script src="/js/tool-data.js"></script>
<script src="/js/head.js"></script>
<script src="/js/analytics.js"></script>

<!-- Google AdSense -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8349615939902537" crossorigin="anonymous"></script>

<style>{CSS}</style>
</head>

<body class="blog">
<nav class="breadcrumb" aria-label="パンくずリスト">{nav}</nav>

<header class="post-head">
    {kicker}<h1>{esc(h1)}</h1>
    {lead}
    {f'<img class="hero" src="{esc(image)}" alt="" decoding="async">' if (hero and image) else ''}
    {top_nav}
</header>

<article class="tool-article blog-body">
{content}
</article>

</body>
</html>
'''


def series_around(p, public):
    if not p.get("series"):
        return None, None
    same = sorted((q for q in public if q.get("series") == p["series"]), key=lambda q: int(q.get("no") or 0))
    i = next((k for k, q in enumerate(same) if q["slug"] == p["slug"]), None)
    if i is None:
        return None, None
    return (same[i - 1] if i > 0 else None), (same[i + 1] if i + 1 < len(same) else None)


def series_top(p, public):
    """記事の冒頭（タイトルまわり）に置く、短い前後のリンク"""
    prev, nxt = series_around(p, public)
    if not (prev or nxt):
        return ""
    a = lambda q, label: f'<a href="/blog/{q["slug"]}/" title="#{q["no"]} {esc(q["title"])}">{label}</a>' if q else "<span></span>"
    return '<nav class="series-top" aria-label="前後の記事">' + a(prev, "◁ 前の記事へ") + a(nxt, "次の記事へ ▷") + "</nav>"


def series_nav(p, public):
    """同じシリーズの前後の記事へのリンク"""
    if not p.get("series"):
        return ""
    same = sorted((q for q in public if q.get("series") == p["series"]), key=lambda q: int(q.get("no") or 0))
    i = next((k for k, q in enumerate(same) if q["slug"] == p["slug"]), None)
    prev = same[i - 1] if i is not None and i > 0 else None
    nxt = same[i + 1] if i is not None and i + 1 < len(same) else None
    if not (prev or nxt):
        return ""
    cell = lambda q, cls, label: (f'<a class="{cls}" href="/blog/{q["slug"]}/"><span class="lb">{label}</span>'
                                  f'<span class="tt">#{q["no"]} {esc(q["title"])}</span></a>') if q else f'<span class="{cls}"></span>'
    return ('\n\n<nav class="series-nav" aria-label="前後の記事">'
            + cell(prev, "prev", "◁ 前の記事へ") + cell(nxt, "next", "次の記事へ ▷") + "</nav>")


def list_item(p):
    url = f"/blog/{p['slug']}/"
    th = f'<a class="th" href="{url}"><img src="{esc(p["image"])}" alt="" loading="lazy"></a>' if p.get("image") else ""
    no = f'#{p["no"]} ' if p.get("series") else ""
    return (f'<li>{th}<a href="{url}">{no}{esc(p["title"])}</a>'
            f'<span class="d">{date_ja(p["date"])}</span><p>{esc(p["description"])}</p></li>')


def main(argv):
    preview = "--preview" in argv
    posts = sorted((read_post(p) for p in POSTS.glob("*.md")), key=lambda m: m["date"], reverse=True)
    public = [p for p in posts if not p["draft"]]
    built = public + ([p for p in posts if p["draft"]] if preview else [])
    for p in built:
        url = f"/blog/{p['slug']}/"
        content = to_html(p["body"])
        others = [q for q in public if q["slug"] != p["slug"]][:5]
        content += series_nav(p, public)
        content += '\n\n<div class="blog-nav">'
        if others:
            content += '<p class="h">ほかの記事</p><ul>' + "".join(f'<li><a href="/blog/{q["slug"]}/">{esc(q["title"])}</a></li>' for q in others) + "</ul>"
        content += f'<p><a href="/blog/">{BLOG_NAME}の記事一覧へ</a></p></div>'
        d = OUT / p["slug"]; d.mkdir(exist_ok=True)
        (d / "index.html").write_text(page(
            p["title"], p["description"], url, p["title"],
            BYLINE.format(date=date_ja(p["date"]) + ("（下書き）" if p["draft"] else "")), content,
            noindex=p["draft"], crumbs=((BLOG_NAME, "/blog/"), (p["title"], None)), image=p.get("image"), hero=True,
            kicker=(f'<p class="kicker">{esc(p["series"])} #{p["no"]}</p>' if p.get("series") else ""),
            top_nav=series_top(p, public)), encoding="utf-8")
    if public:
        lst = '<ul class="post-list">' + "".join(list_item(p) for p in public) + "</ul>"
    else:
        lst = "<p>記事を準備しています。</p>"
    (OUT / "index.html").write_text(page(
        f"{BLOG_NAME}｜ToolDockの運営記とゲーム・資格の体験記", "ToolDockの管理人のブログです。サイト運営の記録や、パワプロ栄冠ナインのやり込み、資格試験の体験記などを書いています。",
        "/blog/", BLOG_NAME, '<p class="lead">ToolDockの管理人がサイト運営やゲーム、資格のことを書いています。</p>' + BYLINE.format(date="ToolDock"), lst,
        noindex=not public, crumbs=((BLOG_NAME, None),)), encoding="utf-8")
    print(f"公開 {len(public)}本" + (f"・下書き {len(built) - len(public)}本（プレビュー）" if preview else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
