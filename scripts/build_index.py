#!/usr/bin/env python3
"""トップページのツール一覧を生のHTMLとして index.html に書き込む。

これまで一覧は tool-data.js からJSで組み立てていた。JSを動かさないと
リンクが1本も存在しないので、Googlebot がツールのページを見つけるのが
レンダリング待ちのぶんだけ遅れる。新しく足したページほど影響を受ける。

情報源は tool-data.js のままで、そこから生成してHTMLに焼く。
ツールを足したら、これを走らせること（サイトマップ sitemap.xml も作り直す）。

    python3 scripts/build_index.py
    python3 scripts/build_index.py --check   # ずれていたら終了コード1
"""

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
DATA = ROOT / "js" / "tool-data.js"

BEGIN = "  <!-- ここから scripts/build_index.py が生成する。手で書き換えない -->"
END = "  <!-- ここまで -->"


def parse_tools():
    js = DATA.read_text(encoding="utf-8")

    names = re.search(r"window\.CATEGORY_NAMES\s*=\s*\{(.*?)\};", js, re.S)
    categories = re.findall(r"(\w+)\s*:\s*\"([^\"]+)\"", names.group(1))

    tools = []
    body = js[js.index("window.TOOLS"):]
    for block in re.findall(r"\{[^{}]*?id:\s*\"[^\"]+\"[\s\S]*?\n  \}", body):
        if re.search(r"hidden:\s*true", block):
            continue
        got = {k: re.search(r"\b" + k + r':\s*"([^"]*)"', block) for k in
               ("id", "title", "desc", "url", "category")}
        if all(got.values()):
            tool = {k: v.group(1) for k, v in got.items()}
            tools.append(tool)
    return categories, tools


def parse_subgroups():
    """tool-data.js の window.SUBGROUPS（カテゴリの中の小見出し）を読む。{カテゴリ: [(見出し, [id…]), …]}"""
    import json
    js = DATA.read_text(encoding="utf-8")
    m = re.search(r"window\.SUBGROUPS\s*=\s*(\{.*?\n\});", js, re.S)
    return {k: [(g[0], g[1]) for g in v] for k, v in json.loads(m.group(1)).items()} if m else {}


def group_items(key, items, subgroups):
    """カテゴリ key のツールを小見出しごとに分ける。[(見出し or None, [tool…]), …]"""
    groups = subgroups.get(key)
    if not groups:
        return [(None, items)]
    by_id = {t["id"]: t for t in items}
    out, used = [], set()
    for name, ids in groups:
        g = [by_id[i] for i in ids if i in by_id]
        used.update(t["id"] for t in g)
        out.append([name, g])
    rest = [t for t in items if t["id"] not in used]
    if rest:
        out[-1][1].extend(rest)
    return [(n, g) for n, g in out if g]


def parse_id_list(name):
    """tool-data.js の window.<name> = ["id", …]; を読む"""
    js = DATA.read_text(encoding="utf-8")
    m = re.search(r"window\." + name + r"\s*=\s*\[(.*?)\];", js, re.S)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


# トップの「最近の更新」に出す数（tool-data.js の UPDATES の新しい順）
UPDATES_SHOWN = 5
UPDATE_KIND = {"new": "NEW", "update": "更新", "fix": "修正"}
# 同じツールの更新をまとめるのは、いちばん新しい更新からこの日数まで
GROUP_DAYS = 14


def parse_updates():
    js = DATA.read_text(encoding="utf-8")
    body = re.search(r"window\.UPDATES\s*=\s*\[(.*?)\n\];", js, re.S)
    if not body:
        return []
    pat = re.compile(r'\{\s*date:\s*"([^"]+)",\s*id:\s*"([^"]+)",\s*kind:\s*"(\w+)",\s*text:\s*"((?:[^"\\]|\\.)*)"\s*\}')
    return [{"date": m.group(1), "id": m.group(2), "kind": m.group(3), "text": m.group(4).replace('\\"', '"')}
            for m in pat.finditer(body.group(1))]


def group_updates(updates):
    """同じツールの更新は1つにまとめる。いちばん新しい更新を代表にし、ほかの件数を数える。
    どれかが「NEW」（公開）ならまとめた行も NEW にする"""
    from datetime import date
    days = lambda a, b: (date.fromisoformat(a) - date.fromisoformat(b)).days
    groups, order = {}, []
    for u in updates:
        g = groups.get(u["id"])
        if g is None:
            groups[u["id"]] = {**u, "more": 0}
            order.append(u["id"])
        elif days(g["date"], u["date"]) <= GROUP_DAYS:   # 古すぎる更新は数えない
            g["more"] += 1
            if u["kind"] == "new":
                g["kind"] = "new"
    return [groups[i] for i in order]


def render_updates(tools):
    """「最近の更新」。日付・種類・ツール名（リンク）・ひとこと。同じツールの更新は1行にまとめる"""
    by_id = {t["id"]: t for t in tools}
    by_id["blog"] = {"id": "blog", "title": "管理人のブログ", "url": "/blog/"}  # ブログはツールの一覧に出さない（hidden）が、お知らせには出す
    by_id["mytools"] = {"id": "mytools", "title": "マイツール", "url": "/#mytools"}   # サイト全体の機能
    rows = []
    for u in group_updates([u for u in parse_updates() if u["id"] in by_id]):
        t = by_id[u["id"]]
        y, m, d = u["date"].split("-")
        more = f'<span class="up-more">ほか{u["more"]}件の更新</span>' if u["more"] else ""
        rows.append(f'    <li><time datetime="{u["date"]}">{int(m)}/{int(d)}</time>'
                    f'<span class="up-kind up-{html.escape(u["kind"])}">{UPDATE_KIND.get(u["kind"], "更新")}</span>'
                    f'<a href="{html.escape(t["url"])}">{html.escape(t["title"])}</a>'
                    f'<span class="up-text">{html.escape(u["text"])}{more}</span></li>')
        if len(rows) == UPDATES_SHOWN:
            break
    if not rows:
        return []
    return ['  <section class="cat" id="updates">', "  <h2>最近の更新</h2>",
            '  <ul class="update-list">', *rows, "  </ul>", "  </section>"]


def blog_line():
    """「最近の更新」の下に、管理人のブログの新しい記事を1行（blog/posts の draft でない記事）"""
    posts = []
    for f in (ROOT / "blog" / "posts").glob("*.md") if (ROOT / "blog" / "posts").exists() else []:
        head = f.read_text(encoding="utf-8").partition("\n---\n")[0]
        meta = dict(ln.split(":", 1) for ln in head.splitlines() if ":" in ln)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        if meta.get("draft", "").lower() in ("true", "yes", "1") or not meta.get("title"):
            continue
        posts.append((meta.get("date", ""), meta["title"], f.stem))
    if not posts:
        return []
    date, title, slug = max(posts)
    return [f'  <p class="up-blog"><a href="/blog/">管理人のブログ</a>：<a href="/blog/{slug}/">{html.escape(title)}</a></p>']


# トップの人気ランキング（通算・今月）に出す数（tool-data.js の POPULAR_ALL・POPULAR_MONTH の順。4列で2行）
POPULAR = 8


def card(t, rank=None):
    """ツール1件のカード。一覧は <div id="tool-list"> の中に置くので </div> は使わない"""
    badge = f'<span class="tc-rank">{rank}</span>' if rank else ""
    # 管理人のブログは説明が入りきるようにツール2つ分の幅にする
    li = '<li class="wide">' if t["id"] == "blog" else "<li>"
    return (f'    {li}<a class="tool-card c-{html.escape(t["category"])}" '
            f'href="{html.escape(t["url"])}">{badge}'
            f'<span class="tc-title">{html.escape(t["title"])}</span>'
            f'<span class="tc-desc">{html.escape(t["desc"])}</span></a></li>')


def render(categories, tools):
    labels = dict(categories)
    out = [BEGIN]

    # カテゴリへのジャンプ
    out.append('  <nav class="cat-jump" aria-label="カテゴリ">')
    for key, label in categories:
        n = sum(t["category"] == key for t in tools)
        if n:
            out.append(f'    <a class="c-{key}" href="#cat-{key}">'
                       f'{html.escape(label)}<span>{n}</span></a>')
    out.append("  </nav>")

    # マイツール。中身は見る人が登録したもので、js/mytools.js が入れる
    out += ['  <section class="cat" id="mytools">', "  <h2>マイツール</h2>",
            '  <p class="mt-empty">よく使うツールを登録すると、ここに並びます。どのページでも右上の「★ マイツール」から開けます。</p>',
            '  <ul class="tool-grid" hidden></ul>',
            '  <button type="button" class="mt-add">☆ ツールを選ぶ</button>', "  </section>"]

    out.extend(render_updates(tools))

    by_id = {t["id"]: t for t in tools}

    def grid(sec_id, title, items, ranked):
        if not items:
            return
        out.append(f'  <section class="cat" id="{sec_id}">')
        out.append(f"  <h2>{title}</h2>")
        out.append('  <ul class="tool-grid">')
        for rank, t in enumerate(items, 1):
            out.append(card(t, rank if ranked else None))
        out.append("  </ul>")
        out.append("  </section>")

    pick = lambda name, n=None: [by_id[i] for i in parse_id_list(name) if i in by_id][:n]
    ranked_all = pick("POPULAR_ALL", POPULAR)
    grid("popular", "人気ランキング（通算）", ranked_all, True)
    grid("popular-month", "今月の人気ランキング", pick("POPULAR_MONTH", POPULAR), True)

    for key, label in categories:
        items = [t for t in tools if t["category"] == key]
        if not items:
            continue
        out.append(f'  <section class="cat c-{key}" id="cat-{key}">')
        out.append(f'  <h2>{html.escape(labels[key])}'
                   f'<span class="cat-n">{len(items)}</span></h2>')
        for sub, g in group_items(key, items, SUBS):
            if sub:
                out.append(f'  <h3 class="sub-h">{html.escape(sub)}<span class="cat-n">{len(g)}</span></h3>')
            out.append('  <ul class="tool-grid">')
            for t in g:
                out.append(card(t))
            out.append("  </ul>")
        out.append("  </section>")
    out.append(END)
    return "\n".join(out)


CATEGORY = ROOT / "category" / "index.html"
SUBS = parse_subgroups()


def render_category(tools):
    """「すべてのツール」のページ（/category/）のカード。?cat= での絞り込みはページのJSが data-cat を見て行う"""
    out = [BEGIN]
    order = []
    for t in tools:                       # カテゴリが最初に出てくる順を保つ
        if t["category"] not in order:
            order.append(t["category"])
    for key in order:
        items = [t for t in tools if t["category"] == key]
        cat = html.escape(key)
        for sub, g in group_items(key, items, SUBS):
            if sub:
                out.append(f'  <h3 class="sub-h c-{cat}" data-cat="{cat}">{html.escape(sub)}</h3>')
            for t in g:
                out.append(f'  <a class="tool-card c-{cat}" data-cat="{cat}" href="{html.escape(t["url"])}">'
                           f'<h2>{html.escape(t["title"])}</h2><p>{html.escape(t["desc"])}</p></a>')
    out.append(END)
    return "\n".join(out)


def category_page(tools):
    page = CATEGORY.read_text(encoding="utf-8")
    block = re.compile(re.escape(BEGIN) + ".*?" + re.escape(END), re.S)
    return page, block.sub(lambda m: render_category(tools), page, count=1)


def write_category(tools):
    page, updated = category_page(tools)
    CATEGORY.write_text(updated, encoding="utf-8")
    print(f"category/index.html にツール {len(tools)}件を書き込み")


def main(argv):
    categories, tools = parse_tools()
    listing = render(categories, tools)

    page = INDEX.read_text(encoding="utf-8")
    block = re.compile(r'(<div id="tool-list">)(.*?)(</div>)', re.S)
    if not block.search(page):
        print('index.html に <div id="tool-list"> が見つからない', file=sys.stderr)
        return 1

    updated = block.sub(
        lambda m: m.group(1) + "\n" + listing + "\n" + m.group(3), page)
    updated = re.sub(r'(<strong id="tool-count">)[^<]*(</strong>)',
                     rf"\g<1>{len(tools)}\g<2>", updated)

    if "--check" in argv:
        cat_page, cat_updated = category_page(tools)
        if updated != page or cat_updated != cat_page:
            print("index.html・category/index.html の一覧が tool-data.js とずれている。"
                  "python3 scripts/build_index.py を実行すること", file=sys.stderr)
            return 1
        print(f"一覧は最新（{len(tools)}件）")
        return 0

    INDEX.write_text(updated, encoding="utf-8")
    print(f"index.html にツール {len(tools)}件を書き込み")
    write_category(tools)
    # ツールを足したらサイトマップにも載せる
    import build_sitemap
    return build_sitemap.main([])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
