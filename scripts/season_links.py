"""年末年始・宝くじのページの本文に「あわせて使いたい」のリンクを書き込む。

季節の山（年末ジャンボの抽せん・正月）に来た人を、となりのページへ案内するため。
何度動かしても同じ結果になる（前に書いた箱は消してから書き直す）。
ページを作り直したら、もう一度動かす。

    python3 scripts/season_links.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE = ("margin:0 0 20px;padding:12px 14px;border:1px solid var(--line);border-left:4px solid var(--c);"
         "background:#fafaf7;font-size:.95rem;line-height:1.8")

# id: (ページ名, ひとこと)
LINK = {
    "tsukaikiri": ("宝くじ7億円使い切りシミュレーター", "1等が当たったら何に使う？使い道レシートを画像で保存"),
    "nenga-kuji": ("年賀はがきの当せん番号チェック", "1月の抽せん後、手元の年賀状をまとめて照合"),
    "nenmatsu-jumbo": ("年末ジャンボの当せん番号チェック", "12月31日の抽せん後、買った券をすぐ照合"),
    "takarakuji": ("宝くじシミュレーター", "何枚買えば当たる？ジャンボ・ロトを何枚でも抽せん"),
    "hatsuyume": ("初夢占い", "見た夢を選ぶと、夢の意味と今年の運勢がわかる"),
    "omikuji": ("おみくじ", "大凶から超大吉まで。縦書きのおみくじの紙を画像で保存"),
    "kakizome": ("書き初め", "今年の目標を、書き初め風の画像に"),
    "otoshidama": ("お年玉の相場", "年齢別の金額のめやす"),
    "yakudoshi": ("厄年の早見表", "今年の本厄・前厄・後厄"),
    "ehou": ("今年の恵方", "恵方の向き（恵方巻・節分）"),
    "loto7": ("ロト7シミュレーター", "1等の確率と、何口買えば当たるか"),
    "loto6": ("ロト6シミュレーター", "ミニロトも。1等の確率と期待値"),
    "numbers": ("ナンバーズシミュレーター", "ナンバーズ3・4のストレート・ボックス"),
    "bingo5": ("ビンゴ5シミュレーター", "ライン数ごとの確率と期待値"),
}

# ページ: (案内するページ, 入れる場所)。"article" は本文のいちばん上、"before:…" はその見出しの前
PLAN = {
    "nenmatsu-jumbo": (["tsukaikiri", "nenga-kuji"], "before:<h2>使い方</h2>"),
    "takarakuji": (["tsukaikiri", "nenmatsu-jumbo", "loto7", "loto6", "numbers", "bingo5"], "before:<h2>使い方</h2>"),
    "valentine-jumbo": (["tsukaikiri", "nenmatsu-jumbo"], "before:<h2>使い方</h2>"),
    "omikuji": (["hatsuyume", "kakizome"], "before:<h2>出現確率</h2>"),
    "nenga-kuji": (["nenmatsu-jumbo", "otoshidama"], "article"),
    "kakizome": (["hatsuyume", "omikuji"], "article"),
    "otoshidama": (["hatsuyume", "omikuji"], "article"),
    "yakudoshi": (["omikuji", "hatsuyume"], "article"),
    "kotoshi-kanji": (["hatsuyume", "omikuji"], "article"),
    "ehou": (["yakudoshi", "omikuji"], "article"),
    "tsukaikiri": (["takarakuji", "nenmatsu-jumbo"], "article"),
}


def main():
    for page, (links, where) in PLAN.items():
        p = ROOT / page / "index.html"
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'[ \t]*<div class="td-next".*?</div>\n', "", s, flags=re.S)
        items = "".join(f'<br>・<a href="/{k}/">{LINK[k][0]}</a>：{LINK[k][1]}' for k in links)
        block = f'<div class="td-next" style="{STYLE}"><b>あわせて使いたい</b>{items}</div>\n'
        if where == "article":
            tag = '<article class="tool-article">'
            if s.count(tag) != 1:
                raise SystemExit(f"{page}: 本文（{tag}）が見つかりません")
            s = s.replace(tag, tag + "\n" + block, 1)
        else:
            head = where.split(":", 1)[1]
            if head not in s:
                raise SystemExit(f"{page}: {head} が見つかりません")
            i = s.index(head)
            ls = s.rfind("\n", 0, i) + 1
            s = s[:ls] + s[ls:i] + block + s[ls:]
        p.write_text(s, encoding="utf-8")
    print(f"{len(PLAN)}ページに書き込みました")


if __name__ == "__main__":
    main()
