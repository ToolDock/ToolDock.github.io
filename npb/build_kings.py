"""プロ野球 裏タイトル・逆タイトル（/kings/ と /kings/<年>/）を作る。

タイトルになる部門（首位打者・本塁打王…）だけでなく、得点・二塁打・三振・併殺打・犠打・死球・失策・
守備機会などふだん順位が出ない部門も含めて、年ごと・リーグごとに上位5人を並べる。

- 成績は npb/data/season_<年>.json（NPB公式の個人成績）。リーグの中で移籍した選手は合計する
- 盗塁阻止率はNPB公式の守備部門のページの上位3人（season_<年>.json の leaders）
- 選手名は選手ページ（/player/）がある選手だけリンクにする

    python npb/build_kings.py --data npb/data --out kings
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_saber import season_rows  # noqa: E402
from people import People  # noqa: E402

JST = timezone(timedelta(hours=9))
SITE = "https://tooldock.github.io"
NAME = "プロ野球 裏タイトル・逆タイトル"
# ツールの名前（トップ・一覧のカードとパンくず）は js/tool-data.js にあり、名前に載せる年の範囲は
# 新しいシーズンが始まったときに sync_tool_title が書き換える。カードは scripts/build_index.py が作り直す
TOOL_DATA = Path(__file__).resolve().parent.parent / "js" / "tool-data.js"
TOP = 5               # 各部門で出す人数（同じ値で並んだ人は含める）
MAX_ROWS = 8          # 同じ値が多くても、ここまでで打ち切って「ほか○人」とする
LEAGUES = [("central", "セ・リーグ"), ("pacific", "パ・リーグ")]
FULL_SEASON = 143

# (キー, 部門名, 単位, 表示の形 "int"/"ip")
BAT = [
    ("試合", "出場試合数", "試合", "int"), ("打席", "打席数", "打席", "int"), ("得点", "得点王", "得点", "int"),
    ("安打", "最多安打", "本", "int"), ("二塁打", "二塁打王", "本", "int"), ("三塁打", "三塁打王", "本", "int"),
    ("本塁打", "本塁打王", "本", "int"), ("塁打", "塁打王", "塁打", "int"), ("打点", "打点王", "打点", "int"),
    ("盗塁", "盗塁王", "盗塁", "int"), ("盗塁刺", "盗塁死王（盗塁失敗）", "回", "int"), ("犠打", "犠打王", "犠打", "int"),
    ("犠飛", "犠飛王", "犠飛", "int"), ("四球", "四球王", "個", "int"), ("故意四", "敬遠王（故意四球）", "個", "int"),
    ("死球", "死球王", "個", "int"), ("三振", "三振王", "三振", "int"), ("併殺打", "併殺打王", "本", "int"),
]
BAT_RATES = [("打率", "首位打者（打率）"), ("出塁率", "最高出塁率"), ("長打率", "長打率"), ("OPS", "OPS")]
PIT = [
    ("登板", "登板王", "登板", "int"), ("勝利", "最多勝利", "勝", "int"), ("敗北", "敗戦王", "敗", "int"),
    ("セーブ", "最多セーブ", "S", "int"), ("ホールド", "ホールド王", "H", "int"), ("完投", "完投王", "完投", "int"),
    ("完封勝", "完封王", "完封", "int"), ("無四球", "無四球王", "試合", "int"), ("outs", "投球回", "回", "ip"),
    ("三振", "最多奪三振", "個", "int"), ("四球", "与四球王", "個", "int"), ("死球", "与死球王", "個", "int"),
    ("本塁打", "被本塁打王", "本", "int"), ("安打", "被安打王", "本", "int"), ("暴投", "暴投王", "個", "int"),
    ("ボーク", "ボーク王", "個", "int"), ("失点", "失点王", "点", "int"), ("自責点", "自責点王", "点", "int"),
]
PIT_RATES = [("防御率", "最優秀防御率", "asc"), ("WHIP", "WHIP", "asc"), ("K9", "奪三振率", "desc"), ("勝率", "最高勝率", "desc")]
FLD = [  # (守備位置, 項目, 部門名)
    ("一塁手", "機会", "守備機会王（一塁手）"), ("二塁手", "機会", "守備機会王（二塁手）"), ("三塁手", "機会", "守備機会王（三塁手）"),
    ("遊撃手", "機会", "守備機会王（遊撃手）"), ("外野手", "機会", "守備機会王（外野手）"), ("捕手", "機会", "守備機会王（捕手）"),
    ("外野手", "刺殺", "刺殺王（外野手）"), ("外野手", "補殺", "補殺王（外野手）"),
    ("二塁手", "併殺", "併殺王（二塁手）"), ("遊撃手", "併殺", "併殺王（遊撃手）"),
    (None, "失策", "失策王（全守備位置）"), ("捕手", "捕逸", "捕逸王"),
]


# なんJで昔から「ネタだが優秀」と言われてきた指標
# (部門名, 打撃/投手, 計算, 表示の形, 単位, 対象の条件（None は全員）, 説明)
NETA = [
    ("小松式ドネーション", "pit", lambda e: e["outs"] + 10 * (e["勝利"] + e["ホールド"] + e["セーブ"]), "int", "", None,
     "投球回×3＋（勝利＋ホールド＋セーブ）×10。先発・中継ぎ・抑えを問わない、投手のチームへの貢献度"),
    ("アダム・ダン率", "bat", lambda e: (e["本塁打"] + e["四球"] + e["三振"]) / e["打席"] if e["打席"] else None, "rate3", "",
     lambda e: e["本塁打"] >= 5, "（本塁打＋四球＋三振）÷打席・本塁打5本以上。高いほど良いのではなく「アダム・ダンらしさ」（本家の通算は約5割）"),
    ("赤星式盗塁", "bat", lambda e: e["盗塁"] - 2 * e["盗塁刺"], "int", "", None,
     "盗塁−盗塁死×2。盗塁死の痛さを成功の2倍とみた、盗塁によるチームへの貢献度"),
    ("片岡式本塁打", "bat", lambda e: e["本塁打"] + e["盗塁"], "int", "", None,
     "本塁打＋盗塁。盗塁も1つの塁打の「本塁打」とみた、長打と足をまとめた指標"),
]


# 1963年以前は規定投球回が今より多かった。NPB公式の年度別成績の防御率上位10人で、いちばん少ない投球回（これ以上投げた人だけで防御率を並べる）
ERA_MIN = {
    "1936f": {"one": 51}, "1937s": {"one": 55}, "1937f": {"one": 53}, "1938s": {"one": 57}, "1938f": {"one": 82}, 1939: {"one": 160}, 1940: {"one": 181},
    1941: {"one": 179}, 1942: {"one": 222}, 1943: {"one": 170}, 1944: {"one": 72}, 1946: {"one": 180}, 1947: {"one": 185}, 1948: {"one": 248}, 1949: {"one": 180},
    1950: {"central": 184, "pacific": 165}, 1951: {"central": 169, "pacific": 144}, 1952: {"central": 194, "pacific": 187}, 1953: {"central": 181, "pacific": 181},
    1954: {"central": 239, "pacific": 216}, 1955: {"central": 195, "pacific": 212}, 1956: {"central": 190, "pacific": 232}, 1957: {"central": 202, "pacific": 201},
    1958: {"central": 191, "pacific": 205}, 1959: {"central": 214, "pacific": 191}, 1960: {"central": 193, "pacific": 188}, 1961: {"central": 187, "pacific": 209},
    1962: {"central": 191, "pacific": 190}, 1963: {"central": 197, "pacific": 216}}

# ---- 2004年以前（npb/old_players.py のデータ）。1949年までは1リーグ、1936〜1938年は春と秋
ONE = [("one", "1リーグ")]
OLD_BAT = {"g": "試合", "pa": "打席", "ab": "打数", "r": "得点", "h": "安打", "d2": "二塁打", "d3": "三塁打", "hr": "本塁打", "rbi": "打点", "sb": "盗塁",
           "cs": "盗塁刺", "sh": "犠打", "sf": "犠飛", "bb": "四球", "hbp": "死球", "so": "三振", "gdp": "併殺打"}
OLD_PIT = {"g": "登板", "w": "勝利", "l": "敗北", "sv": "セーブ", "cg": "完投", "outs": "outs", "so": "三振", "bb": "四球", "hbp": "死球", "hr": "本塁打",
           "ha": "安打", "ra": "失点", "er": "自責点"}


def leagues(y):
    return ONE if int(str(y)[:4]) < 1950 else LEAGUES


def label(y):
    """1985 → 「1985年」、"1937s" → 「1937年春」"""
    t = str(y)
    return f"{t}年" if t.isdigit() else t[:4] + "年" + {"s": "春", "f": "秋"}[t[4]]


def order(y):
    return int(str(y)[:4]) + (0.5 if str(y).endswith("f") else 0)


def old_year_players(data, people, has_page):
    """→ {年（1937s など）: season_players と同じ形}"""
    import old_players as op
    import saber_history as sh
    out = {}
    for w, bs, ps in sh.old_seasons(data, people, has_page):
        y = w if isinstance(w, int) else sh.slug(w)
        P = {lg: {"bat": {}, "pit": {}, "fld": {}} for lg, _ in leagues(y)}
        for x, kind, names in [(x, "bat", OLD_BAT) for x in bs] + [(x, "pit", OLD_PIT) for x in ps]:
            e = {"name": x["name"], "teams": x["teams"], "pid": x["pid"], "qual": x["qual"], **{jp: x.get(k) or 0 for k, jp in names.items()}}
            P[x["lg"]][kind][x["pid"]] = e
        rates(P)
        for lg in P:                           # 防御率は当時の決まりに合わせる（1964〜1982年は投球回の端数を四捨五入）
            for e in P[lg]["pit"].values():
                if e["防御率"] is not None:
                    e["防御率"] = 9 * e["自責点"] / (op.era_ip(y, e["outs"]) or e["outs"] / 3)
        out[y] = P
    return out


def esc(s):
    return html.escape(str(s), quote=True)


def disp(name):
    return name.replace("　", " ")


def fmt(v, kind):
    if kind == "int":
        return f"{v}"
    if kind == "ip":
        return f"{v // 3}" + (f" {v % 3}/3" if v % 3 else "")
    if kind == "rate3":
        s = f"{v:.3f}"
        return s[1:] if s.startswith("0") else s
    return f"{v:.2f}"


def rates(out):
    """打率・防御率などを足す"""
    for lg in out:
        for e in out[lg]["bat"].values():
            ab, h = e["打数"], e["安打"]
            s1 = h - e["二塁打"] - e["三塁打"] - e["本塁打"]
            e["塁打"] = s1 + 2 * e["二塁打"] + 3 * e["三塁打"] + 4 * e["本塁打"]
            den = ab + e["四球"] + e["死球"] + e["犠飛"]
            e["打率"] = h / ab if ab else None
            e["出塁率"] = (h + e["四球"] + e["死球"]) / den if den else None
            e["長打率"] = e["塁打"] / ab if ab else None
            e["OPS"] = e["出塁率"] + e["長打率"] if ab and den else None
        for e in out[lg]["pit"].values():
            ip = e["outs"] / 3
            e["防御率"] = 9 * e["自責点"] / ip if ip else None
            e["WHIP"] = (e["安打"] + e["四球"]) / ip if ip else None
            e["K9"] = 9 * e["三振"] / ip if ip else None
            n = e["勝利"] + e["敗北"]
            e["勝率"] = e["勝利"] / n if n else None


def season_players(st, links):
    """→ {リーグ: {"bat": {選手ID: 合計}, "pit": {...}, "fld": {...}}}。リーグの中の移籍は合計する"""
    teams = st["teams"]
    bc = {c: i for i, c in enumerate(st["bat_cols"])}
    pc = {c: i for i, c in enumerate(st["pit_cols"])}
    fc = {c: i for i, c in enumerate(st.get("fld_cols", ["team", "name", "pos", "試合"]))}
    out = {lg: {"bat": {}, "pit": {}, "fld": {}} for lg, _ in LEAGUES}

    def ent(lg, kind, name, code):
        # 同じリーグの同じ登録名の別人（2014年の阪神と中日のゴメスなど）を合算しないよう、選手IDでまとめる。
        # 照合できなかった選手は名前と球団で分ける
        tname = teams[code]["name"]
        pid = links.get((name, tname))
        e = out[lg][kind].setdefault(pid or (name, tname), {"name": name, "teams": [], "pid": pid, "games": 0})
        if tname not in e["teams"]:
            e["teams"].append(tname)
            e["games"] = max(e["games"], teams[code].get("games") or FULL_SEASON)
        return e

    for r in st["bat"]:
        code = r[bc["team"]]
        e = ent(teams[code]["league"], "bat", r[bc["name"]], code)
        for k in st["bat_cols"][3:]:
            e[k] = e.get(k, 0) + r[bc[k]]
    for r in st["pit"]:
        code = r[pc["team"]]
        e = ent(teams[code]["league"], "pit", r[pc["name"]], code)
        for k in st["pit_cols"][3:]:
            e[k] = e.get(k, 0) + r[pc[k]]
    for r in st["fld"]:
        code = r[fc["team"]]
        e = ent(teams[code]["league"], "fld", r[fc["name"]], code)
        pos = r[fc["pos"]]
        for k in ("試合", "刺殺", "補殺", "失策", "併殺", "捕逸"):
            if k in fc:
                e[(pos, k)] = e.get((pos, k), 0) + r[fc[k]]
                e[(None, k)] = e.get((None, k), 0) + r[fc[k]]
        if "刺殺" in fc:
            e[(pos, "機会")] = e.get((pos, "機会"), 0) + r[fc["刺殺"]] + r[fc["補殺"]] + r[fc["失策"]]
    rates(out)
    return out


def ranked(entries, getv, order="desc", qualify=lambda e: True):
    """上位TOP人（同じ値で並んだ人は含める）→ [(順位, 値, entry)], 打ち切った人数"""
    es = [(getv(e), e) for e in entries if qualify(e)]
    es = [(v, e) for v, e in es if v is not None and (v > 0 or order == "asc")]
    es.sort(key=lambda x: (x[0] if order == "asc" else -x[0], x[1]["name"]))
    out, rank = [], 0
    for i, (v, e) in enumerate(es):
        if i == 0 or v != es[i - 1][0]:
            rank = i + 1
        if rank > TOP:
            break
        out.append((rank, v, e))
    return out[:MAX_ROWS], max(0, len(out) - MAX_ROWS)


def name_cell(e, has_page):
    n = esc(disp(e["name"]))
    if e["pid"] in has_page:
        n = f'<a href="/player/{e["pid"]}/">{n}</a>'
    return f'{n}<span class="tm">{esc("・".join(e["teams"]))}</span>'


# NPBの表彰のタイトル（各分類の先頭に、この順で並べて「タイトル」の印を付ける）。
# 最優秀中継ぎはホールドポイント（救援勝利＋ホールド）で決まり、救援勝利の数が無いので入れない
TITLES = ["首位打者（打率）", "本塁打王", "打点王", "最多安打", "盗塁王", "最高出塁率",
          "最多勝利", "最優秀防御率", "最多奪三振", "最高勝率", "最多セーブ"]


# タイトルの短い名前と、数の書き方（選手ページの「タイトル」用）
TITLE_SHORT = {"首位打者（打率）": "首位打者"}
TITLE_FMT = {"首位打者（打率）": ("rate3", ""), "最高出塁率": ("rate3", ""), "最優秀防御率": ("rate2", ""),
             "最高勝率": ("rate3", "")}
for _k, _t, _u, _kind in BAT + PIT:
    if _t in ("本塁打王", "打点王", "最多安打", "盗塁王", "最多勝利", "最多奪三振", "最多セーブ"):
        TITLE_FMT[_t] = (_kind, _u)
# 冠の数え方。上から見て、そろった最初のものだけを付ける（投手四冠なら投手三冠は付けない）
TRIPLE = [("三冠王", ("首位打者（打率）", "本塁打王", "打点王")),
          ("投手四冠", ("最多勝利", "最優秀防御率", "最多奪三振", "最高勝率")),
          ("投手三冠", ("最多勝利", "最優秀防御率", "最多奪三振"))]


def season_titles(st, links):
    """その年のタイトル（王のページと同じ集計の1位。同じ数で並べば全員）
    → {pid: [{"title", "league", "value"}]}。三冠王・投手四冠・投手三冠も足す。結びつかない選手は入れない"""
    out = defaultdict(list)
    for _, _, cards in year_cards(st, links, set()):
        for t, _, per in cards:
            if t not in TITLES:
                continue
            kind, unit = TITLE_FMT[t]
            for lg, label in LEAGUES:
                rows, _ = per.get(lg, ([], 0))
                for rank, v, e in rows:
                    if rank == 1 and e.get("pid"):
                        out[e["pid"]].append({"title": TITLE_SHORT.get(t, t), "key": t, "league": label,
                                              "value": fmt(v, kind) + unit})
    for pid, ts in out.items():
        have = {x["key"] for x in ts}
        crowns = []
        for name, need in TRIPLE:
            if all(n in have for n in need) and not (name == "投手三冠" and "投手四冠" in crowns):
                crowns.append(name)
        for name in reversed(crowns):
            ts.insert(0, {"title": name, "key": name, "league": ts[0]["league"], "value": ""})
    return dict(out)


def title_first(cards):
    return sorted(cards, key=lambda c: (TITLES.index(c[0]) if c[0] in TITLES else len(TITLES)))


def card(title, per_league, kind, unit, note, has_page, lgs=None, old=False):
    cols = []
    for lg, label in lgs or LEAGUES:
        rows, more = per_league.get(lg, ([], 0))
        if rows:
            body = "".join(f'<li><span class="rk">{r}</span><span class="nm">{name_cell(e, has_page)}</span>'
                           f'<span class="v">{fmt(v, kind)}<small>{esc(unit)}</small></span></li>' for r, v, e in rows)
            if more:
                body += f'<li class="more">ほか{more}人</li>'
        else:
            body = '<li class="none">該当なし</li>'
        cols.append(f'<div class="lg lg-{lg}"><h4>{label}</h4><ol>{body}</ol></div>')
    badge = '<span class="title-badge">タイトル</span>' if title in TITLES and not old else ""       # 昔は表彰の決まりが違うので付けない
    return (f'<section class="card{" title" if badge else ""}"><h3>{esc(title)}{badge}</h3>' + (f'<p class="q">{esc(note)}</p>' if note else "")
            + f'<div class="two">{"".join(cols)}</div></section>')


def year_cards(st, links, has_page, y=None, P=None):
    """P を渡すと2004年以前（守備・敬遠・ホールドなど記録の無い部門は出さない）"""
    old = P is not None
    lgs = leagues(y) if old else LEAGUES
    P = P or season_players(st, links)
    final = old or bool(st.get("final"))
    year = int(str(y)[:4]) if old else 9999
    skip = {"故意四", "ホールド", "完封勝", "無四球", "暴投", "ボーク"} if old else set()
    if year < 1974:
        skip.add("セーブ")
    if year < 1954:
        skip.add("犠飛")
    if year < 1950:
        skip.add("併殺打")
    if year < 1942:
        skip.add("盗塁刺")
    groups = []

    def qual_pa(e):
        if old:
            return e["qual"]
        return e["打席"] >= round(e["games"] * 3.1)

    def qual_ip(e):
        if old:
            return e["qual"]
        return e["outs"] >= e["games"] * 3

    def qual_win(e):
        need = 13 if final else math.ceil(13 * e["games"] / FULL_SEASON)
        return e["勝利"] >= need

    cards = []
    for k, title, unit, kind in BAT:
        if k in skip:
            continue
        per = {lg: ranked(P[lg]["bat"].values(), lambda e, k=k: e.get(k)) for lg, _ in lgs}
        cards.append((title, card(title, per, kind, unit, "", has_page, lgs, old), per))
    for k, title in BAT_RATES:
        per = {lg: ranked(P[lg]["bat"].values(), lambda e, k=k: e.get(k), qualify=qual_pa) for lg, _ in lgs}
        cards.append((title, card(title, per, "rate3", "", "規定打席以上", has_page, lgs, old), per))
    groups.append(("打撃", "bat", title_first(cards)))

    cards = []
    for k, title, unit, kind in PIT:
        if k in skip:
            continue
        per = {lg: ranked(P[lg]["pit"].values(), lambda e, k=k: e.get(k)) for lg, _ in lgs}
        cards.append((title, card(title, per, kind, unit, "", has_page, lgs, old), per))
    for k, title, order in PIT_RATES:
        q = qual_win if k == "勝率" else qual_ip
        lim = ERA_MIN.get(y, {}) if old and k == "防御率" else {}
        note = ("13勝以上" if final else "13勝相当以上（今季の試合数に応じて）") if k == "勝率" else "規定投球回以上"
        per = {lg: ranked(P[lg]["pit"].values(), lambda e, k=k: e.get(k), order=order,
                          qualify=(lambda e, m=lim[lg]: e["outs"] >= m * 3) if lg in lim else q) for lg, _ in lgs}
        cards.append((title, card(title, per, "rate3" if k == "勝率" else "rate2", "", note, has_page, lgs, old), per))
    groups.append(("投手", "pit", title_first(cards)))

    cards = []
    if any((None, "刺殺") in e for lg, _ in lgs for e in P[lg]["fld"].values()):
        for pos, k, title in FLD:
            per = {lg: ranked(P[lg]["fld"].values(), lambda e, pos=pos, k=k: e.get((pos, k))) for lg, _ in lgs}
            note = "刺殺＋補殺＋失策" if k == "機会" else ""
            cards.append((title, card(title, per, "int", "", note, has_page, lgs, old), per))
    csp = None if old else st.get("leaders", {}).get("csp")
    if csp:
        per = {}
        for lg, _ in lgs:
            rows = []
            for x in csp.get(lg, []):
                pid = links.get((x["name"], x["team"]))
                rows.append((x["rank"], x["value"], {"name": x["name"], "teams": [x["team"]], "pid": pid}))
            per[lg] = (rows, 0)
        cards.append(("盗塁阻止率", card("盗塁阻止率（捕手）", per, "rate3", "", "規定試合数以上（NPB公式の上位3人）", has_page, lgs, old), per))
    if cards:
        groups.append(("守備", "fld", cards))

    cards = []
    for title, kind_of, calc, kind, unit, cond, note in NETA:
        if old and (kind_of == "pit" or (title == "赤星式盗塁" and year < 1942)):      # 小松式はホールドが無いので出せない
            continue
        per = {lg: ranked(P[lg][kind_of].values(), calc, qualify=cond or (lambda e: True))
               for lg, _ in lgs}
        cards.append((title, card(title, per, kind, unit, note, has_page, lgs, old), per))
    groups.append(("ネタ指標", "neta", cards))
    return groups


CSS = """*{ box-sizing:border-box; }
:root{ --ink-strong:var(--ink); --ink-sub:var(--ink); --ink-mute:var(--ink);
       --head-bg:var(--surface-2); --tint:var(--surface-2); --ce:#0f766e; --pa:#1d4ed8; --gold:#b45309;}
body{ margin:0; padding:0 0 48px; font-family:"Noto Sans JP","Hiragino Kaku Gothic ProN","Hiragino Sans",Meiryo,sans-serif;
      color:var(--ink); line-height:1.7; background:var(--bg); }
/* ほかのページ（金特ツールなど）と同じく左に寄せ、左右に20pxの余白を取る。
   サイト共通の style.css は body を幅900pxに絞るので外し、表の広さに合わせた幅にする。
   下に付く「人気のページ」なども本文と同じ幅・余白にそろえる */
body{ max-width:none; }
.page-wrapper{ max-width:1100px; margin:0; padding:0 20px; }
body .td-rail-inline{ max-width:1100px; margin:40px 0 0; padding:0 20px; }
h2{ margin:30px 0 12px; padding-bottom:6px; font-size:1.15rem; color:var(--ink-strong); border-bottom:2px solid var(--c); scroll-margin-top:10px; }
p{ margin:0 0 12px; }
a{ color:var(--accent); }
.stamp{ font-size:0.88rem; color:var(--ink-sub); }
.lead{ font-size:0.95rem; }
details.allyears{ margin:8px 0 14px; }
details.allyears summary{ cursor:pointer; padding:8px 0; font-weight:700; }
p.dec{ margin:8px 0 4px; font-size:0.84rem; font-weight:700; }
ul.years{ list-style:none; display:flex; flex-wrap:wrap; gap:6px; margin:0 0 12px; padding:0; }
ul.years a, ul.years span{ display:inline-block; padding:4px 12px; border:1px solid var(--line); background:var(--surface);
    text-decoration:none; font-size:0.9rem; color:var(--ink); }
ul.years span{ background:var(--ink-strong); color:#fff; border-color:var(--ink-strong); }
.jump{ display:flex; flex-wrap:wrap; gap:6px; margin:0 0 6px; }
.jump a{ padding:4px 12px; border:1px solid var(--line); background:var(--surface); text-decoration:none; font-size:0.9rem; }
.cards{ display:grid; grid-template-columns:repeat(auto-fill, minmax(330px, 1fr)); gap:12px; }
.card{ background:var(--surface); border:1px solid var(--line); padding:8px 12px 10px; }
.card h3{ margin:2px 0 4px; font-size:1rem; color:var(--ink-strong); display:flex; align-items:center; gap:8px; }
.card.title{ border-color:#e7c77a; }
.title-badge{ font-size:0.68rem; font-weight:700; color:var(--gold); background:#fef3c7; padding:1px 8px; }
.card .q{ margin:0 0 4px; font-size:0.74rem; color:var(--ink-mute); }
.two{ display:grid; grid-template-columns:1fr 1fr; gap:10px; }
.lg h4{ margin:0 0 2px; font-size:0.76rem; color:var(--lgc); border-bottom:2px solid var(--lgc); }
.lg-central{ --lgc:var(--ce); } .lg-pacific{ --lgc:var(--pa); }
.lg ol{ list-style:none; margin:0; padding:0; }
.lg li{ display:grid; grid-template-columns:1.3em 1fr auto; gap:4px; align-items:baseline; padding:3px 0; border-bottom:1px solid var(--line-soft); font-size:0.84rem; }
.lg li:first-child .nm{ font-weight:800; }
.lg li:first-child .rk{ color:var(--gold); }
.lg .rk{ font-weight:700; color:var(--ink-mute); font-variant-numeric:tabular-nums; }
.lg .nm{ min-width:0; overflow-wrap:anywhere; line-height:1.35; }
.lg .nm a{ color:inherit; text-decoration:none; border-bottom:1px dotted var(--ink-mute); }
.lg .nm a:hover{ color:var(--accent); border-bottom-color:var(--accent); }
.lg .tm{ display:block; font-size:0.7rem; color:var(--ink-mute); font-weight:400; }
.lg .v{ font-weight:700; font-variant-numeric:tabular-nums; white-space:nowrap; }
.lg .v small{ font-size:0.7rem; font-weight:400; color:var(--ink-mute); margin-left:1px; }
.lg li.more, .lg li.none{ display:block; font-size:0.76rem; color:var(--ink-mute); }
table.kings{ border-collapse:collapse; width:100%; font-size:0.88rem; background:var(--surface); }
table.kings th, table.kings td{ border-bottom:1px solid var(--line-soft); padding:6px 8px; text-align:left; }
table.kings tbody th{ white-space:nowrap; }
table.kings thead th{ background:var(--head-bg); font-size:0.78rem; color:var(--ink-sub); }
table.kings .tm{ display:block; font-size:0.72rem; color:var(--ink-mute); }
table.hist th:first-child{ white-space:nowrap; }
table.hist a{ color:inherit; text-decoration:none; border-bottom:1px dotted var(--ink-mute); }
table.hist th a{ color:var(--accent); border:0; }
h3{ margin:22px 0 8px; font-size:1rem; color:var(--ink-strong); }
table.kings td.v{ text-align:right; font-weight:700; font-variant-numeric:tabular-nums; white-space:nowrap; }
.tbl-wrap{ overflow-x:auto; border:1px solid var(--line); }
.note{ font-size:0.84rem; color:var(--ink-mute); }
footer.disclaimer{ margin-top:22px; font-size:0.82rem; color:var(--ink-mute); }
@media (max-width:600px){ .cards{ grid-template-columns:1fr; } }
"""


def page(title, desc, canonical, h1, sub, body, crumb=None):
    extra = (f'<script> const BREADCRUMB_EXTRA = {{ name: "{esc(crumb)}", url: "{canonical}" }}; </script>\n'
             if crumb else "")
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<!-- npb/build_kings.py が生成する。直接書き換えても、次の自動更新で消える -->
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{canonical}">

<script> const CURRENT_TOOL = "kings"; </script>
{extra}<script src="/js/tool-data.js"></script>
<script src="/js/head.js"></script>
<script src="/js/analytics.js"></script>

<!-- Google AdSense -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8349615939902537" crossorigin="anonymous"></script>

<link rel="stylesheet" href="/kings/kings.css">
</head>

<body>
<div class="page-wrapper">
<div class="td-banner"><h1>{esc(h1)}</h1><p>{esc(sub)}</p></div>
<div class="container">
{body}
<footer class="disclaimer">
成績はNPB（日本野球機構）公式サイトの個人成績・守備成績をもとに、当サイトが独自に集計したものです。
</footer>
</div>
</div>
</body>
</html>
"""


def year_menu(years, y):
    """年のページ用：前後の年と、折りたたんだ全部の年"""
    ys = sorted(years, key=order)
    i = ys.index(y)
    side = [(ys[i - 1], "← {}")] if i else []
    side += [(ys[i + 1], "{} →")] if i + 1 < len(ys) else []
    return ('<ul class="years">' + "".join(f'<li><a href="/kings/{o}/">{t.format(label(o))}</a></li>' for o, t in side) + "</ul>"
            f'<details class="allyears"><summary>ほかの年を選ぶ（1936〜{str(ys[-1])[:4]}年）</summary>{years_nav(years, y)}</details>')


def years_nav(years, current=None):
    """年代ごとに並べる"""
    by = defaultdict(list)
    for y in sorted(years, key=order, reverse=True):
        d = int(str(y)[:4]) // 10 * 10
        by["1940年代以前" if d <= 1940 else f"{d}年代"].append(y)
    short = lambda y: str(y) if str(y).isdigit() else label(y).replace("年", "")
    return "".join(f'<p class="dec">{d}</p><ul class="years">' + "".join(
        f'<li><span>{short(y)}</span></li>' if y == current else f'<li><a href="/kings/{y}/">{short(y)}</a></li>' for y in ys) + "</ul>"
        for d, ys in by.items())


# 説明文と /kings/ の「歴代」の表に出す、タイトルにならない部門（カードの部門名, 短い名前）
HISTORY = [("三振王", "三振王"), ("併殺打王", "併殺打王"), ("犠打王", "犠打王"), ("死球王", "死球王"),
           ("失策王（全守備位置）", "失策王"), ("暴投王", "暴投王")]


def top1(per, with_league=False, lgs=None):
    """各リーグの1位の名前（説明文用）。同じ数で並んだときは最初の1人"""
    out = []
    for lg, label in lgs or LEAGUES:
        rows, _ = per.get(lg, ([], 0))
        if rows:
            out.append(disp(rows[0][2]["name"]) + (f"（{label[0]}）" if with_league and lg != "one" else ""))
    return "・".join(out)


def history_tables(all_groups, has_page):
    """歴代の1位（年ごと・リーグごと）の表を部門ごとに"""
    out = []
    for t, short in HISTORY:
        rows = []
        for y in sorted(all_groups, key=order, reverse=True):
            per = {tt: pr for _, _, cards in all_groups[y] for tt, _, pr in cards}.get(t)
            if not per:
                continue
            cells = []
            for lg, _ in leagues(y):
                rs, _ = per.get(lg, ([], 0))
                firsts = [(v, e) for r, v, e in rs if r == 1]
                if firsts:
                    names = "・".join(f'<a href="/player/{e["pid"]}/">{esc(disp(e["name"]))}</a>' if e["pid"] in has_page
                                      else esc(disp(e["name"])) for _, e in firsts[:3]) + ("ほか" if len(firsts) > 3 else "")
                    cells.append(f'<td>{names}<span class="tm">{esc("・".join(firsts[0][1]["teams"]))}</span></td>'
                                 f'<td class="v">{firsts[0][0]}</td>')
                else:
                    cells.append('<td>―</td><td class="v"></td>')
            if len(cells) == 1:                 # 1リーグの年
                cells.append('<td colspan="2">（1リーグ）</td>')
            rows.append(f'<tr><th><a href="/kings/{y}/">{label(y)}</a></th>{"".join(cells)}</tr>')
        if rows:
            out.append(f'<h3>歴代の{short}</h3><div class="tbl-wrap"><table class="kings hist"><thead><tr><th>年</th>'
                       '<th>セ・リーグ</th><th class="v"></th><th>パ・リーグ</th><th class="v"></th></tr></thead>'
                       f'<tbody>{"".join(rows)}</tbody></table></div>')
    return "".join(out)


def year_page(y, st, groups, years, as_of_text, final):
    old, lgs, Y = order(y) < 2005, leagues(y), label(y)
    sepa = "" if lgs is ONE else "セ・パ"
    each = "セ・パそれぞれの" if sepa else ""
    kinds = "打撃・投手" if old else "打撃・投手・守備"
    n = sum(len(c) for _, _, c in groups)
    jump = "".join(f'<a href="#{slug}">{lb}（{len(c)}部門）</a>' for lb, slug, c in groups)
    parts = []
    for lb, slug, cards in groups:
        parts.append(f'<h2 id="{slug}">{Y} {lb}部門</h2><div class="cards">{"".join(c for _, c, _ in cards)}</div>')
    pick = {t: per for _, slug, cards in groups for t, _, per in cards}
    hl = []
    for t, short in HISTORY:  # 説明文には、タイトルにならない部門の1位の名前を
        if t in pick and top1(pick[t], with_league=True, lgs=lgs):
            hl.append(f"{short}は{top1(pick[t], with_league=True, lgs=lgs)}")
    status = "シーズン終了" if final else f"{as_of_text}時点"
    body = (year_menu(years, y)
            + f'<p class="stamp">成績：{esc(status)}</p>'
            + f'<p class="lead">{Y}のプロ野球で{kinds}の{n}部門について、{each}上位5人を並べています。'
            + ('三振・犠打・死球・与四球・被本塁打など、ふだん順位が出ない部門も「王」として載せています。</p>' if old else
               '首位打者・本塁打王・最多勝利のようなタイトルの部門に加えて、三振・併殺打・犠打・死球・失策・守備機会など、'
               'ふだん順位が出ない部門も「王」として載せています。</p>')
            + f'<nav class="jump">{jump}</nav>' + "".join(parts)
            + '<p class="note">・「ネタ指標」は、なんJで昔から「ネタだが意外と優秀」と言われてきた小松式ドネーション・アダム・ダン率・赤星式盗塁・片岡式本塁打です。<br>'
              '・同じ数で並んだ選手は同じ順位です。5位までに同じ数の選手が多いときは8人まで出して残りを「ほか○人」としています。<br>'
              '・シーズン途中で同じリーグの中で移籍した選手は両球団の成績を足しています。<br>'
              '・規定打席は所属球団の試合数×3.1、規定投球回は試合数×1.0です。得点圏打率はNPB公式の個人成績に無いため載せていません。'
            + ('<br>・2004年以前は、規定打席・規定投球回・最高勝率の条件を今の基準でそろえています（1963年以前の防御率だけは、公式の年度別成績の上位10人の投球回に合わせています）。当時の表彰とは条件が違い、1位が実際のタイトルと違うことがあります。守備・敬遠・ホールドなど、個人の記録がそろわない部門は載せていません。' if old else '') + '</p>')
    title = f"{Y} {NAME}｜" + ("三振王・犠打王・死球王・盗塁王・本塁打王" if old else "三振王・併殺打王・犠打王・死球王・失策王") + f"（{sepa}全{n}部門）"
    desc = (f"{Y}のプロ野球の" + ("、".join(hl) + "。" if hl else "") + (f"{sepa}の" if sepa else "") + f"打撃・投手{'' if old else '・守備'}{n}部門の上位5人を並べています。"
            + ("得点・二塁打・三塁打・四球・死球・与四球・被本塁打など、タイトルにならない部門の「王」もまとめています。" if old else "得点・二塁打・三塁打・盗塁死・四球・故意四球・暴投・ボーク・守備機会・外野手の補殺・盗塁阻止率など、"
            "タイトルにならない部門の「王」や、小松式ドネーション・アダム・ダン率・赤星式盗塁・片岡式本塁打もまとめています。"))
    return page(title, desc, f"/kings/{y}/", f"{Y} {NAME}",
                "三振王・併殺打王・犠打王など、タイトルにならない部門も含めた" + ("打撃・投手" if old else "打撃・投手・守備") + "の部門別の上位5人", body, crumb=Y)


def index_page(latest, groups, years, as_of_text, final, all_groups, has_page):
    rows = []
    for lb, slug, cards in groups:
        for t, _, per in cards:
            cells = []
            for lg, _ in LEAGUES:
                rs, _ = per.get(lg, ([], 0))
                firsts = [r for r in rs if r[0] == 1]
                if firsts:
                    names = "・".join(disp(e["name"]) for _, _, e in firsts[:3]) + ("ほか" if len(firsts) > 3 else "")
                    cells.append(f"<td>{esc(names)}</td>")
                else:
                    cells.append("<td>―</td>")
            rows.append(f'<tr><th>{esc(lb)}</th><td><a href="/kings/{latest}/#{slug}">{esc(t)}</a></td>{"".join(cells)}</tr>')
    status = "シーズン終了" if final else f"{as_of_text}時点"
    body = (f'<p class="lead">プロ野球の打撃・投手・守備の部門別ランキングです。首位打者や本塁打王のようなタイトルの部門だけでなく、'
            '三振王・併殺打王・犠打王・死球王・失策王・守備機会王のように、ふだん順位が出ない部門の「王」も年ごとに並べています。</p>'
            + '<h2>年を選ぶ</h2>' + years_nav(years)
            + f'<h2>{latest}年の各部門の1位（{esc(status)}）</h2>'
            + '<div class="tbl-wrap"><table class="kings"><thead><tr><th>分類</th><th>部門</th><th>セ・リーグ</th><th>パ・リーグ</th></tr></thead>'
            + f'<tbody>{"".join(rows)}</tbody></table></div>'
            + f'<p class="note">2位〜5位は<a href="/kings/{latest}/">{latest}年のページ</a>で見られます。</p>'
            + f'<h2>歴代の三振王・併殺打王・犠打王・死球王・失策王・暴投王（1936〜{latest}年）</h2>'
            + '<p>タイトルにならない部門の年ごとの1位です。年を押すとその年の上位5人とほかの部門が見られます。</p>'
            + history_tables(all_groups, has_page))
    n = sum(len(c) for _, _, c in groups)
    return page(f"{site_name(1936, latest)}｜三振王・併殺打王・犠打王・死球王・失策王の歴代ランキング",
                f"プロ野球の歴代の三振王・併殺打王・犠打王・死球王・失策王・暴投王を、1936年から年ごとにセ・パ別で一覧。"
                f"打撃・投手・守備{n}部門の上位5人や、小松式ドネーション・アダム・ダン率・赤星式盗塁・片岡式本塁打のランキングもまとめています。",
                "/kings/", site_name(1936, latest),
                "三振王・併殺打王・犠打王などタイトルにならない部門も含めた部門別の1位と上位5人", body)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    data, out = Path(args.data), Path(args.out)

    stores = {}
    for f in sorted(data.glob("season_*.json")):
        st = json.loads(f.read_text(encoding="utf-8"))
        stores[st["year"]] = st
    people = People(data / "register.json")
    links = people.link_all({y: season_rows(st) for y, st in stores.items()})
    built = out.parent / "player" / "built.json"
    has_page = set(json.loads(built.read_text(encoding="utf-8"))["pids"]) if built.exists() else set()

    out.mkdir(parents=True, exist_ok=True)
    (out / "kings.css").write_text(CSS, encoding="utf-8")
    old = old_year_players(data, people, has_page)
    years = sorted([*old, *stores], key=order)
    latest = years[-1]
    latest_groups = None
    all_groups = {}
    for y in years:
        st = stores.get(y) or {"final": True}
        groups = year_cards(st, links.get(y, {}), has_page, y, old.get(y))
        all_groups[y] = groups
        d = datetime.strptime(st.get("as_of") or f"{str(y)[:4]}-12-31", "%Y-%m-%d")
        as_of_text = f"{d.year}年{d.month}月{d.day}日"
        (out / str(y)).mkdir(exist_ok=True)
        (out / str(y) / "index.html").write_text(
            year_page(y, st, groups, years, as_of_text, bool(st.get("final"))), encoding="utf-8")
        if y == latest:
            latest_groups = (groups, as_of_text, bool(st.get("final")))
    (out / "index.html").write_text(index_page(latest, latest_groups[0], years, latest_groups[1], latest_groups[2], all_groups,
                                               has_page),
                                    encoding="utf-8")
    sync_tool_title(1936, latest)
    print(f"kings: {years[0]}〜{latest}年 {len(years)}ページ")
    return 0


def site_name(first, latest):
    """ページとツールの名前。（「プロ野球 裏タイトル・逆タイトル 1936-2026」）"""
    return f"{NAME} {first}-{latest}"


def sync_tool_title(first, latest):
    """js/tool-data.js のツール名の年をデータの範囲に合わせる"""
    if not TOOL_DATA.exists():
        return
    text = TOOL_DATA.read_text(encoding="utf-8")
    new = re.sub(re.escape(NAME) + r" \d{4}-\d{4}", site_name(first, latest), text)
    if new != text:
        TOOL_DATA.write_text(new, encoding="utf-8")
        print(f"tool-data.js の名前を「{site_name(first, latest)}」に更新")


if __name__ == "__main__":
    sys.exit(main())
