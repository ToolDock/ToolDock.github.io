"""管理人のブログ（/blog/）を、blog/posts/*.md から作る。

記事の書き方（blog/posts/<URLにする名前>.md）：

    title: 記事のタイトル
    date: 2026-12-14
    description: 検索結果に出る説明（120字くらい）
    draft: true            ← 下書きのあいだは付けておく（公開しない）
    ---
    本文。空行で段落を分ける。
    ## 見出し / ### 小見出し
    - 箇条書き
    | 表 | の | 行 |     （1行目が見出し。2行目の |---| は無くてもよい）
    **太字**、[リンク](/eikan-kintoku/)
    ![画像の説明](/blog/img/xxx.jpg "画像の下に出す文")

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
body{ margin:0; padding:20px; font-family:"Noto Sans JP","Hiragino Kaku Gothic ProN","Hiragino Sans",Meiryo,sans-serif; background:var(--bg); color:var(--ink); line-height:1.8; }
.container{ max-width:820px; margin:0 auto; background:var(--surface); padding:28px; border:1px solid var(--line); }
.tool-article{ max-width:820px; }
.post-meta{ font-size:.9rem; margin:6px 0 0; opacity:.9; }
.post-list{ list-style:none; margin:0; padding:0; }
.post-list li{ border:1px solid var(--line); background:#fff; padding:14px 16px; margin:0 0 10px; }
.post-list a{ font-weight:800; font-size:1.08rem; text-decoration:none; }
.post-list a:hover{ text-decoration:underline; }
.post-list .d{ display:block; font-size:.85rem; color:#5c6470; margin:2px 0 4px; }
.post-list p{ margin:0; font-size:.93rem; }
.blog-body figure{ margin:14px 0; }
.blog-body figure img{ display:block; width:100%; height:auto; border:1px solid var(--line); }
.blog-body figcaption{ font-size:.85rem; color:#5c6470; margin-top:4px; }
.blog-body table{ width:100%; border-collapse:collapse; font-size:.93rem; margin:8px 0 14px; }
.blog-body th, .blog-body td{ border:1px solid var(--line); padding:6px 9px; text-align:left; vertical-align:top; }
.blog-body th{ background:var(--surface-2, #f4f4f2); }
.table-scroll{ overflow-x:auto; }
.blog-nav{ margin:24px 0 0; padding-top:14px; border-top:1px solid var(--line); font-size:.95rem; }
@media (max-width:600px){ body{ padding:12px; } .container{ padding:16px; } }
"""


def esc(s):
    return html.escape(s, quote=True)


def inline(s):
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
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


def page(title, desc, url, h1, lead, content, noindex=False, crumbs=()):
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
<meta property="og:image" content="{SITE}/ogp.png">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary_large_image">
<script> const CURRENT_TOOL = "blog"; </script>
<script src="/js/tool-data.js"></script>
<script src="/js/head.js"></script>
<script src="/js/analytics.js"></script>

<!-- Google AdSense -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8349615939902537" crossorigin="anonymous"></script>

<style>{CSS}</style>
</head>

<body>
<nav class="breadcrumb" aria-label="パンくずリスト">{nav}</nav>

<div class="container">
<div class="td-banner">
    <h1>{esc(h1)}</h1>
    <p class="post-meta">{lead}</p>
</div>
</div>

<article class="tool-article blog-body">
{content}
</article>

</body>
</html>
'''


def main(argv):
    preview = "--preview" in argv
    posts = sorted((read_post(p) for p in POSTS.glob("*.md")), key=lambda m: m["date"], reverse=True)
    public = [p for p in posts if not p["draft"]]
    built = public + ([p for p in posts if p["draft"]] if preview else [])
    for p in built:
        url = f"/blog/{p['slug']}/"
        content = to_html(p["body"])
        others = [q for q in public if q["slug"] != p["slug"]][:5]
        content += '\n\n<div class="blog-nav">'
        if others:
            content += "<strong>ほかの記事</strong><ul>" + "".join(f'<li><a href="/blog/{q["slug"]}/">{esc(q["title"])}</a></li>' for q in others) + "</ul>"
        content += f'<p><a href="/blog/">{BLOG_NAME}の記事一覧へ</a></p></div>'
        d = OUT / p["slug"]; d.mkdir(exist_ok=True)
        (d / "index.html").write_text(page(
            p["title"], p["description"], url, p["title"],
            f'{date_ja(p["date"])}　{BLOG_NAME}' + ("（下書き）" if p["draft"] else ""), content,
            noindex=p["draft"], crumbs=((BLOG_NAME, "/blog/"), (p["title"], None))), encoding="utf-8")
    if public:
        lst = '<ul class="post-list">' + "".join(
            f'<li><a href="/blog/{p["slug"]}/">{esc(p["title"])}</a><span class="d">{date_ja(p["date"])}</span><p>{esc(p["description"])}</p></li>'
            for p in public) + "</ul>"
    else:
        lst = "<p>記事を準備しています。</p>"
    (OUT / "index.html").write_text(page(
        f"{BLOG_NAME}｜ToolDockの運営記と、ゲーム・資格の体験記", "ToolDockの管理人のブログです。サイト運営の記録や、パワプロ栄冠ナインのやり込み、資格試験の体験記などを書いています。",
        "/blog/", BLOG_NAME, "ToolDockの管理人が、サイト運営やゲーム、資格のことを書いています。", lst,
        noindex=not public, crumbs=((BLOG_NAME, None),)), encoding="utf-8")
    print(f"公開 {len(public)}本" + (f"・下書き {len(built) - len(public)}本（プレビュー）" if preview else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
