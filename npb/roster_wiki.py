#!/usr/bin/env python3
"""12球団の今の選手一覧（支配下・育成）を、Wikipedia（日本語版）の球団の選手テンプレートから取る。

    python3 npb/roster_wiki.py --data npb/data      # npb/data/wiki_roster.json に書く

NPB公式の選手一覧（roster_<年度>.json）は、オフの間は前のシーズンのままで、
FA・トレードで移った選手や、入団が決まった新人・新外国人が入るのは年明け以降になる。
Wikipedia の「Template:〇〇の選手・スタッフ」は、球団が入団・移籍を発表すると書き換えられるので、
スタメン画像の名簿（npb/build_stamen_roster.py）は、こちらを優先して使う。
発表前の選手（交渉中・入団会見前のドラフト指名選手）は、テンプレートに入らないので名簿にも入らない。

2026-10-21 から GitHub Actions（米国）から npb.jp に届かないが、ja.wikipedia.org には届く。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_magic import JST  # noqa: E402

API = "https://ja.wikipedia.org/w/api.php"
UA = "ToolDock/1.0 (https://tooldock.github.io/; team rosters)"
# (成績・名簿で使う球団名, Wikipedia の球団の記事名)
TEAMS = [("巨人", "読売ジャイアンツ"), ("阪神", "阪神タイガース"), ("DeNA", "横浜DeNAベイスターズ"),
         ("中日", "中日ドラゴンズ"), ("広島", "広島東洋カープ"), ("ヤクルト", "東京ヤクルトスワローズ"),
         ("ソフトバンク", "福岡ソフトバンクホークス"), ("日本ハム", "北海道日本ハムファイターズ"),
         ("ロッテ", "千葉ロッテマリーンズ"), ("楽天", "東北楽天ゴールデンイーグルス"),
         ("西武", "埼玉西武ライオンズ"), ("オリックス", "オリックス・バファローズ")]
GROUPS = ("投手", "捕手", "内野手", "外野手")


def fetch_all(titles):
    """12球団のテンプレートを1回の問い合わせでまとめて取る（何度も問い合わせると 429 で断られるため）。→ {title: wikitext}"""
    q = urllib.parse.urlencode({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main",
                                "titles": "|".join(titles), "format": "json", "formatversion": "2"})
    for wait in (0, 10, 30):
        time.sleep(wait)
        try:
            req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.loads(r.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or wait == 30:
                raise
    out = {}
    for pg in data["query"]["pages"]:
        if pg.get("revisions"):
            out[pg["title"]] = pg["revisions"][0]["slots"]["main"]["content"]
    return out


def section(text, title):
    """「|title = 支配下選手」の入れ子の Navbox の中身"""
    i = text.find(f"|title = {title}")
    if i < 0:
        i = text.find(f"|title={title}")
    if i < 0:
        return ""
    j = text.find("|title =", i + 10)
    return text[i:j if j > 0 else len(text)]


def parse(text):
    """→ [{no, name, disp, group, ikusei}]。name は記事名（「宗佑磨」）、disp はリンクの表示（「ヘルナンデス」）"""
    out = []
    for title, ikusei in (("支配下選手", False), ("育成選手", True)):
        sec = section(text, title)
        for m in re.finditer(r"\|\s*group(\d+)\s*=\s*(\S+)\s*\n\s*\|\s*list\1\s*=(.*?)(?=\n\s*\|\s*group\d+\s*=|\n\}\})", sec, re.S):
            group = m.group(2)
            if group not in GROUPS:
                continue
            for li in re.finditer(r"\{\{\s*nowrap\s*\|\s*([0-9]+)\s+\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", m.group(3), re.I):
                page = re.sub(r"\s*\(.*?\)$", "", li.group(2)).strip()
                disp = (li.group(3) or page).strip()
                out.append({"no": li.group(1), "name": page, "disp": disp, "group": group, "ikusei": ikusei})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args(argv)
    path = Path(args.data) / "wiki_roster.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"teams": {}}
    teams, failed = dict(old.get("teams", {})), []
    titles = {team: f"Template:{article}の選手・スタッフ" for team, article in TEAMS}
    try:
        texts = fetch_all(list(titles.values()))
    except Exception as e:  # noqa: BLE001
        print(f"roster_wiki: Wikipedia に届かない（{e}）。前の分のまま")
        return 0
    for team, _ in TEAMS:
        text = texts.get(titles[team])
        rows = parse(text) if text else []
        if len(rows) < 40:          # 書きかけ・形が変わったときは、前の分を残す
            failed.append(f"{team}（{len(rows)}人しか読めない）")
            continue
        teams[team] = rows
    out = {"fetched": datetime.now(JST).strftime("%Y-%m-%d"), "teams": teams}
    path.write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"roster_wiki: {sum(len(v) for v in teams.values())}人（{len(teams)}球団）"
          + (f"。読めなかった球団：{'、'.join(failed)}" if failed else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
