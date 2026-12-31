"""セイバーメトリクス ランキング（/saber/）の2004年以前の各年と、歴代（1シーズン・通算）の一覧。

build_saber.py から呼ぶ。計算は npb/old_players.py（リーグ平均は当時の全選手の合計から）。
- saber/data/1985.json など：2005年以降と同じ形。1936〜1938年は2季制なので 1937s（春）・1937f（秋）に分ける
- saber/data/season.json：全年の規定到達者を1つにまとめたもの（歴代の1シーズン）
- saber/data/career.json：通算。どちらも終了したシーズンだけで作る（毎日変わらないように）
"""
import json
from collections import defaultdict
from pathlib import Path

import old_players as op

CAREER_PA, CAREER_OUTS = 4000, 2000 * 3       # 「規定到達のみ」のときの通算の線
CAREER_MIN_PA, CAREER_MIN_OUTS = 1000, 300 * 3    # 通算の一覧に入れる下限
SUF = {"春": "s", "春夏": "s", "秋": "f"}


def r(x, d):
    return None if x is None else round(x, d)


def div(a, b):
    return a / b if b else None


def slug(w):
    """1985 → "1985"、"1937春" → "1937s" """
    return str(w) if isinstance(w, int) else w[:4] + SUF[w[4:]]


def bat_rates(b):
    s1 = b["h"] - b["d2"] - b["d3"] - b["hr"]
    avg = div(b["h"], b["ab"])
    obp = div(b["h"] + b["bb"] + b["hbp"], b["ab"] + b["bb"] + b["hbp"] + b["sf"])
    slg = div(s1 + 2 * b["d2"] + 3 * b["d3"] + 4 * b["hr"], b["ab"])
    return {"avg": r(avg, 3), "obp": r(obp, 3), "slg": r(slg, 3), "ops": r(obp + slg, 3) if obp is not None and slg is not None else None,
            "iso": r(slg - avg, 3) if avg is not None else None, "babip": r(div(b["h"] - b["hr"], b["ab"] - b["so"] - b["hr"] + b["sf"]), 3),
            "kp": r(div(b["so"], b["pa"]), 3), "bbp": r(div(b["bb"], b["pa"]), 3)}


def pit_rates(p):
    ip = p["outs"] / 3
    return {"ip": r(ip, 1), "era": r(div(9 * p["er"], op.era_ip(p.get("y"), p["outs"])), 2), "whip": r(div(p["ha"] + p["bb"], ip), 2), "kp": r(div(p["so"], p["bf"]), 3),
            "bbp": r(div(p["bb"], p["bf"]), 3), "kbb": r(div(p["so"] - p["bb"], p["bf"]), 3), "hr9": r(div(9 * p["hr"], ip), 2)}


def hands(text):
    f = lambda s: "S" if "両" in s else "L" if "左" in s else "R"
    t, _, b = (text or "").partition("投")
    return f(t), f(b)


def rule_games(w, lg, G):
    """規定打席・規定投球回に使う試合数。引き分け再試合があった年のセは、実際の試合数ではなく予定の試合数"""
    if lg == "central" and isinstance(w, int) and 1990 <= w <= 2000:
        return min(G, 130 if w <= 1996 else 135)
    return G


def old_seasons(data, people, has_page):
    """→ [(年か「1937春」, 打者, 投手)]（古い順）"""
    old, pos = op.load(data)
    prof = json.loads((Path(data) / "player_profiles.json").read_text(encoding="utf-8"))
    consts, games = op.constants(old, prof)
    who = []
    for pid, p in old.items():
        who.append((pid, p["n"].split("（")[0].strip(), p["p"].get("投打"), op.rows(p, "bat"), op.rows(p, "pit")))
    for pid, p in prof.items():
        if pid in old or not people or pid not in people.by_pid:
            continue
        who.append((pid, people.by_pid[pid]["name"], p["profile"].get("投打"), [x for x in p["bat"] if x["y"] < 2005], [x for x in p["pit"] if x["y"] < 2005]))
    out = defaultdict(lambda: ([], []))
    for pid, name, hand, bs, ps in who:
        th, bh = hands(hand)
        ps, bs = op.merge(ps, op.PIT), op.merge(bs, op.BAT)
        pg = {op.when(x): x for x in ps}
        base = lambda x: {"name": name, "pid": pid, "id": pid if pid in has_page else None, "teams": x["teams"], "lg": op.league_of(x["y"], x["teams"][-1])}
        for x in bs:
            if not x["pa"]:
                continue
            w, t = op.when(x), x["teams"][-1]
            L, G = consts.get((w, op.league_of(x["y"], t))), games.get((w, t), 0)
            pitcher = op.is_pitcher_year(x, pg.get(w))
            at = op.pos_at(pos.get(pid), x["y"])
            c = op.bat_calc(x, L, G or 130, None if pitcher else at)
            wraa = (c["woba"] - L["woba"]) / op.WOBA_SCALE * x["pa"] if c["woba"] is not None and L else None
            out[w][0].append({**base(x), **{k: x[k] for k in op.BAT}, **bat_rates(x), **c, "pos": "投" if pitcher else op.POS_SHORT.get(at, "―"), "hand": bh,
                              "qual": x["pa"] >= rule_games(w, op.league_of(x["y"], t), G) * 3.1 > 0, "wraa": r(wraa, 1), "wsb": None, "posr": None, "repl": None})
        for x in ps:
            if not x["outs"]:
                continue
            w, t = op.when(x), x["teams"][-1]
            G = games.get((w, t), 0)
            row = {**base(x), **{k: x[k] for k in op.PIT}, **pit_rates(x), **op.pit_calc(x, consts.get((w, op.league_of(x["y"], t)))), "hand": th, "qual": x["outs"] / 3 >= rule_games(w, op.league_of(x["y"], t), G) > 0}
            row["sv"] = x["sv"] if x["y"] >= 1974 else None
            row["hld"] = None
            out[w][1].append(row)
    return [(w, *out[w]) for w in sorted(out, key=lambda w: (int(str(w)[:4]), str(w).endswith("秋")))]


def career(seasons):
    """[(年, 打者, 投手)] → 通算の (打者, 投手)。率は合計から、wOBA・wRC+・FIP は打席・投球回で重みをつけた平均"""
    B, P = defaultdict(list), defaultdict(list)
    for w, bs, ps in seasons:
        y = int(str(w)[:4])
        for x in bs:
            if x["pid"]:
                B[x["pid"]].append((y, x))
        for x in ps:
            if x["pid"]:
                P[x["pid"]].append((y, x))

    def common(L):
        teams = list(dict.fromkeys(t for _, x in L for t in x["teams"]))
        z = L[-1][1]
        return {"name": z["name"], "id": z["id"], "teams": teams, "lg": "", "hand": z["hand"], "y": f"{L[0][0]}〜{L[-1][0]}" if L[0][0] != L[-1][0] else str(L[0][0])}

    def wavg(L, key, by):
        s = sum(x[by] for _, x in L if x.get(key) is not None)
        return sum(x[key] * x[by] for _, x in L if x.get(key) is not None) / s if s else None
    bat, pit = [], []
    for pid, L in B.items():
        fld = [(y, x) for y, x in L if x["pos"] != "投"]              # 投手としての打撃は除く
        pa = sum(x["pa"] for _, x in fld)
        if pa < CAREER_MIN_PA:
            continue
        t = {k: sum(x.get(k) or 0 for _, x in fld) for k in op.BAT}
        cnt = defaultdict(int)
        for _, x in fld:
            cnt[x["pos"]] += x["g"]
        war = None if any(x["war"] is None for _, x in fld) else r(sum(x["war"] for _, x in fld), 1)
        w = wavg(fld, "wrcp", "pa")
        bat.append({**common(fld), **t, **bat_rates(t), "pos": max(cnt, key=cnt.get), "woba": r(wavg(fld, "woba", "pa"), 3), "wrcp": round(w) if w is not None else None,
                    "war": war, "qual": pa >= CAREER_PA})
    for pid, L in P.items():
        t = {k: sum(x.get(k) or 0 for _, x in L) for k in op.PIT}
        if t["outs"] < CAREER_MIN_OUTS:
            continue
        so = sum(x["outs"] for _, x in L if x["role"] == "先発")
        row = {**common(L), **t, **pit_rates(t), "role": "先発" if so * 2 >= t["outs"] else "救援", "fip": r(wavg(L, "fip", "outs"), 2),
               "war": r(sum(x["war"] or 0 for _, x in L), 1), "qual": t["outs"] >= CAREER_OUTS}
        if L[-1][0] < 1974:
            row["sv"] = None
        if L[-1][0] < 2005:
            row["hld"] = None
        pit.append(row)
    return bat, pit
