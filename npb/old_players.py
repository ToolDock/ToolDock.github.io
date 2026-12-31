"""2004年以前の選手（2005年以降に一軍の出場が無い選手）の成績と、その時代のWAR。

- npb/data/old_players.json：NPB公式の個人ページ（/bis/players/<ID>.html）の年度別成績。もう変わらないので一度取れば終わり
  {選手ID: {"n": 名前, "k": 読み, "p": プロフィール, "b": [[年, 球団, *BAT], …], "t": [[年, 球団, *PIT], …]}}
- npb/data/old_positions.json：野手の主な守備位置（ウィキペディアから。{選手ID: "一塁手"}）。公式の個人ページには無い
- リーグ平均：その年・そのリーグに出た全選手の成績を足して計算する（2005年以降の選手の2004年以前の分は player_profiles.json）。
  公式の個人成績に敬遠の数が無いので、四球にまとめる（リーグ平均も同じ扱い）。
  1953年以前は犠飛、1941年以前は盗塁刺の記録が無い（0として計算）。1949年までは1リーグ
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from build_league import WOBA_SCALE, league_constants
from build_saber import PA_PER_GAME, POS_ADJ, POS_SHORT, SP_IP_PER_GAME

BAT = ("g", "pa", "ab", "r", "h", "d2", "d3", "hr", "rbi", "sb", "cs", "sh", "sf", "bb", "hbp", "so", "gdp")
PIT = ("g", "w", "l", "sv", "hld", "cg", "bf", "outs", "ha", "hr", "bb", "hbp", "so", "ra", "er")
CENTRAL = {"巨人", "阪神", "中日", "名古屋", "広島", "大洋", "洋松", "横浜", "松竹", "西日本", "国鉄", "サンケイ", "アトムズ", "ヤクルト"}


def league_of(year, team):
    return "one" if year < 1950 else "central" if team in CENTRAL else "pacific"


def rows(p, kind):
    """1人分の行を {y, teams, 数…} に。同じ年の2球団は2行のまま"""
    keys, src = (BAT, p["b"]) if kind == "bat" else (PIT, p["t"])
    out = []
    for r in src:
        d = dict(zip(keys, r[2:]), y=int(str(r[0])[:4]), teams=[r[1]])
        if isinstance(r[0], str):          # 1936〜1938年は春と秋の2季制（「1937春」）
            d["yl"] = r[0]
        out.append(d)
    return out


def when(r):
    """リーグ平均や試合数を引く鍵。2季制の年は季ごと"""
    return r.get("yl") or r["y"]


def is_pitcher_year(b, p):
    """その年は投手だったか（リーグの野手の打撃の平均から外す）"""
    return bool(p) and p["g"] * 2 >= b["g"]


def era_ip(y, outs):
    """防御率に使う投球回。1964〜1982年は、3分の1・3分の2回の端数を四捨五入していた（公式の年度別成績の上位10人と一致するのを確認済み）"""
    return (outs + 1) // 3 if isinstance(y, int) and 1964 <= y <= 1982 else outs / 3


def constants(old, profiles):
    """→ {(年, リーグ): 平均値}, {(年, 球団): 試合数}"""
    bat = defaultdict(lambda: defaultdict(int))
    pit = defaultdict(lambda: defaultdict(int))
    runs, games, wl = defaultdict(int), defaultdict(int), defaultdict(int)
    people = [(rows(p, "bat"), rows(p, "pit")) for p in old.values()]
    people += [([r for r in p.get("bat", []) if r["y"] < 2005], [r for r in p.get("pit", []) if r["y"] < 2005]) for p in profiles.values()]
    for bs, ps in people:
        pg = defaultdict(int)
        for r in ps:
            k = (when(r), league_of(r["y"], r["teams"][0]))
            for c in PIT:
                pit[k][c] += r[c]
            pg[when(r)] += r["g"]
            if len(r["teams"]) == 1:
                wl[(when(r), r["teams"][0])] += r["w"] + r["l"]
        for r in bs:
            k = (when(r), league_of(r["y"], r["teams"][0]))
            runs[k] += r["r"]
            if len(r["teams"]) == 1:
                games[(when(r), r["teams"][0])] = max(games[(when(r), r["teams"][0])], r["g"])
            if not is_pitcher_year(r, {"g": pg[when(r)]} if pg[when(r)] else None):
                for c in BAT:
                    bat[k][c] += r[c]
    jp = {"pa": "打席", "ab": "打数", "r": "得点", "h": "安打", "d2": "二塁打", "d3": "三塁打", "hr": "本塁打", "bb": "四球", "hbp": "死球",
          "sf": "犠飛", "so": "三振", "sb": "盗塁", "cs": "盗塁刺"}
    out = {}
    for k, b in bat.items():
        t = pit[k]
        if not t["outs"] or b["pa"] < 500:
            continue
        B = {jp[c]: b[c] for c in jp}
        B["故意四"] = 0
        out[k] = league_constants(B, runs[k], {"ip": t["outs"] / 3, "ra": t["ra"], "er": t["er"], "hr": t["hr"], "bb": t["bb"],
                                               "ibb": 0, "hbp": t["hbp"], "so": t["so"]})
    # 球団の試合数：いちばん多く出た選手の試合数と、勝敗の合計の大きいほう。
    # 1963年からは同じリーグの球団は同じ試合数なので、その最大にそろえる
    tg = {k: max(games.get(k, 0), wl.get(k, 0)) for k in set(games) | set(wl)}
    top = defaultdict(int)
    for (w, t), g in tg.items():
        if isinstance(w, int) and w >= 1963:
            top[(w, league_of(w, t))] = max(top[(w, league_of(w, t))], g)
    return out, {(w, t): top.get((w, league_of(int(str(w)[:4]), t)), g) for (w, t), g in tg.items()}


INFIELD = "内野手"          # 内野のどこか分からない選手は、内野4つの守備位置の補正の平均にする
POS_ADJ = dict(POS_ADJ, **{INFIELD: sum(POS_ADJ[p] for p in ("一塁手", "二塁手", "三塁手", "遊撃手")) / 4})
POS_SHORT = dict(POS_SHORT, **{INFIELD: "内"})


def pos_at(pos, year):
    """守備位置：文字（ずっと同じ）か、{"1979": "二塁手", …}（年ごと）と "*"（それ以外の年）"""
    return pos.get(str(year), pos.get("*")) if isinstance(pos, dict) else pos


def bat_calc(r, L, games, pos):
    """1年分の打撃 → {woba, wrcp, war}。守備位置が分からなければ war は None"""
    pa = r["pa"]
    den = r["ab"] + r["bb"] + r["hbp"] + r["sf"]
    if not pa or not den or not L:
        return {"woba": None, "wrcp": None, "war": None}
    s1 = r["h"] - r["d2"] - r["d3"] - r["hr"]
    woba = (0.7 * (r["bb"] + r["hbp"]) + 0.9 * s1 + 1.3 * r["d2"] + 1.6 * r["d3"] + 2.0 * r["hr"]) / den
    wraa = (woba - L["woba"]) / WOBA_SCALE * pa
    out = {"woba": round(woba, 3), "wrcp": round((wraa / pa + L["r_pa"]) / L["r_pa"] * 100), "war": None}
    if pos in POS_ADJ:
        wsb = r["sb"] * 0.2 + r["cs"] * L["run_cs"] - L["wsb_rate"] * (s1 + r["bb"] + r["hbp"])
        posr = POS_ADJ[pos] * min(r["g"], pa / PA_PER_GAME) / max(games, 1)
        repl = 0.12 * L["woba"] / WOBA_SCALE * pa
        out["war"] = round((wraa + wsb + posr + repl) / L["rpw"], 1)
    return out


def pit_calc(r, L):
    ip = r["outs"] / 3
    if not ip or not L:
        return {"fip": None, "war": None, "role": ""}
    fip = (13 * r["hr"] + 3 * (r["bb"] + r["hbp"]) - 2 * r["so"]) / ip + L["fip_const"]
    role = "先発" if r["g"] and ip / r["g"] >= SP_IP_PER_GAME else "救援"
    base = 0.30 if role == "先発" else -0.55
    rar = (1.19 * L["ra9"] + base - fip * L["ra9"] / L["era"]) / 9 * ip
    return {"fip": round(fip, 2), "war": round(rar / L["rpw"], 1), "role": role}


def merge(rs, keys):
    """同じ年の2球団を1行に（表は今の選手ページと同じく年ごと）"""
    out = {}
    for r in rs:
        m = out.get(when(r))
        if not m:
            out[when(r)] = dict(r, teams=list(r["teams"]))
            continue
        for k in keys:
            m[k] += r[k]
        for t in r["teams"]:
            if t not in m["teams"]:
                m["teams"].append(t)
    return sorted(out.values(), key=lambda r: (r["y"], str(r.get("yl", "")).endswith("秋")))


def seasons(p, consts, games, pos):
    """1人分 → (打撃の年度別, 投球の年度別)。選手ページの行と同じ形"""
    ps = merge(rows(p, "pit"), PIT)
    pg = {when(r): r for r in ps}
    bat, pit = [], []
    for r in merge(rows(p, "bat"), BAT):
        L = consts.get((when(r), league_of(r["y"], r["teams"][-1])))
        pitcher = is_pitcher_year(r, pg.get(when(r)))
        c = bat_calc(r, L, games.get((when(r), r["teams"][-1]), 130), None if pitcher else pos_at(pos, r["y"]))
        short = "投" if pitcher else POS_SHORT.get(pos_at(pos, r["y"]), "")
        bat.append(dict(r, src="calc", pos=short, **c))
    for r in ps:
        pit.append(dict(r, src="calc", **pit_calc(r, consts.get((when(r), league_of(r["y"], r["teams"][-1]))))))
    return bat, pit


def load(data):
    f = Path(data) / "old_players.json"
    if not f.exists():
        return {}, {}
    pos = Path(data) / "old_positions.json"
    return json.loads(f.read_text(encoding="utf-8")), json.loads(pos.read_text(encoding="utf-8")) if pos.exists() else {}
