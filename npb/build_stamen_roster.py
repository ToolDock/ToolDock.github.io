#!/usr/bin/env python3
"""スタメン画像ジェネレーター（/stamen/）で「名簿から選ぶ」ための、12球団の選手一覧を作る。

    python3 npb/build_stamen_roster.py --data npb/data --league war/league.json --out stamen/roster.json

選手ごとに、名前の欄に入れる短い名前・背番号・投打・名前の欄の色（守備位置の色）・昨季の成績の一行を入れる。

名前の欄の色（パワプロの名前の欄と同じ考え方。左がメインの守備位置）：
  1. 一軍の守備成績（直近3シーズン）がある選手は、いちばん多く守った位置の色を左に、
     ほかに守った位置（その選手の守備試合の15%以上か、10試合以上）の色を右に（2色まで）
  2. 一軍の守備成績が無い選手は、NPB公式の登録上のポジション（投手・捕手・内野手・外野手）の1色
  3. どちらも無い選手（新人・新外国人など）は色なし（ページで、ユーザーが選ぶ）
投手は、直近の一軍で1登板あたり3回以上投げていれば先発の赤、それ以外は中継ぎのピンク。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_players as bp  # noqa: E402

TEAMS = [("巨人", "巨"), ("阪神", "神"), ("DeNA", "De"), ("中日", "中"), ("広島", "広"), ("ヤクルト", "ヤ"),
         ("ソフトバンク", "ソ"), ("日本ハム", "日"), ("ロッテ", "ロ"), ("楽天", "楽"), ("西武", "西"), ("オリックス", "オ")]
FLD_COLOR = {"捕手": "water", "一塁手": "yellow", "二塁手": "yellow", "三塁手": "yellow", "遊撃手": "yellow", "外野手": "green"}
FLD_LETTER = {"捕手": "捕", "一塁手": "一", "二塁手": "二", "三塁手": "三", "遊撃手": "遊", "外野手": "中"}
PROF_COLOR = {"投手": "red", "捕手": "water", "内野手": "yellow", "外野手": "green"}
PROF_LETTER = {"投手": "投", "捕手": "捕", "内野手": "三", "外野手": "中"}
RECENT = 3


def short_name(full):
    """名前の欄に入れる名前。日本人は姓、外国人は頭文字（「Ｒ．」）を外した名前"""
    n = re.sub(r"^[Ａ-Ｚ]．", "", full)
    return n.split("\u3000")[0]


def f3(x):
    if x is None:
        return ""
    s = f"{x:.3f}"
    return s[1:] if s.startswith("0") else s


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--league", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    data = Path(args.data)
    league = json.loads(Path(args.league).read_text(encoding="utf-8"))["seasons"]

    rosters = sorted(data.glob("roster_*.json"))
    roster = json.loads(rosters[-1].read_text(encoding="utf-8"))
    people, by_pid, picks, profiles, stores, last_season, fielding = bp.load(data, league)
    latest = max(stores)

    # 昨季（いちばん新しいシーズン）の成績。セイバー指標のランキングと同じ計算
    stat = {}
    sab = Path("saber/data") / f"{latest}.json"
    role = {}
    if sab.exists():
        s = json.loads(sab.read_text(encoding="utf-8"))
        bc = {k: i for i, k in enumerate(s["bcols"])}
        pc = {k: i for i, k in enumerate(s["pcols"])}
        for r in s["bat"]:
            if r[bc["id"]] and r[bc["pa"]] >= 30:
                stat[r[bc["id"]]] = (f'{f3(r[bc["avg"]])} {r[bc["hr"]]}本 {r[bc["rbi"]]}点 {r[bc["sb"]]}盗')
        for r in s["pit"]:
            pid = r[pc["id"]]
            if not pid:
                continue
            role[pid] = r[pc["role"]]
            if r[pc["outs"]] < 30:
                continue
            if r[pc["role"]] == "先発":
                stat[pid] = f'{r[pc["w"]]}勝{r[pc["l"]]}敗 防御率{r[pc["era"]]:.2f}'
            else:
                extra = f' {r[pc["sv"]]}S' if r[pc["sv"]] else (f' {r[pc["hld"]]}H' if r[pc["hld"]] else "")
                stat[pid] = f'{r[pc["g"]]}登板{extra} 防御率{r[pc["era"]]:.2f}'

    pitched = {pid for pid, rows in by_pid.items() for y, b, p in rows if p}
    out = {"year": roster["year"], "as_of": roster.get("as_of"), "teams": []}
    for team, short in TEAMS:
        rows = [p for p in roster["players"] if p["team"] == team and not p.get("left")]
        names = defaultdict(int)
        for p in rows:
            names[short_name(p["name"])] += 1
        players = []
        for p in rows:
            pid = p["id"]
            prof = (profiles.get(pid) or {}).get("profile", {})
            full = p["name"]
            nm = short_name(full)
            if names[nm] > 1 and "\u3000" in full:
                nm = nm + full.split("\u3000")[1][:1]      # 同じ球団に同じ姓がいれば、名の1字目を足す（田中将）
            colors, pos = [], ""
            pos_prof = prof.get("ポジション", "")
            is_p = pos_prof == "投手" or (not pos_prof and pid in pitched and pid not in fielding)
            if is_p:
                colors, pos = (["red"] if role.get(pid, "先発") == "先発" else ["pink"]), "投"
            else:
                g = defaultdict(int)
                for r in fielding.get(pid, []):
                    if r["y"] > latest - RECENT and r["pos"] in FLD_COLOR:
                        g[r["pos"]] += r["g"]
                if g:
                    order = sorted(g, key=lambda k: -g[k])
                    total = sum(g.values())
                    pos = FLD_LETTER[order[0]]
                    for k in order:
                        c = FLD_COLOR[k]
                        if c in colors:
                            continue
                        if k == order[0] or g[k] >= 10 or g[k] >= total * 0.15:
                            colors.append(c)
                        if len(colors) == 2:
                            break
                elif pos_prof in PROF_COLOR:
                    colors, pos = [PROF_COLOR[pos_prof]], PROF_LETTER[pos_prof]
            players.append({"n": nm, "f": full.replace("\u3000", " "), "no": p.get("no", ""), "c": colors, "p": pos,
                            "h": prof.get("投打", ""), "s": stat.get(pid, ""), "ik": bool(p.get("ikusei"))})
        players.sort(key=lambda x: (x["ik"], int(x["no"]) if str(x["no"]).isdigit() else 999))
        out["teams"].append({"name": team, "short": short, "color": bp.team_style(team) and None, "players": players})
    from team_colors import TEAM_COLORS
    for t in out["teams"]:
        c = TEAM_COLORS.get(t["name"])
        t["color"] = [c[0], c[1], c[2]] if c else ["#333333", "#ffffff", "#999999"]
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    n = sum(len(t["players"]) for t in out["teams"])
    auto = sum(1 for t in out["teams"] for p in t["players"] if p["c"])
    print(f"stamen roster: {roster['year']}年度 {n}人（色を自動で決めた選手 {auto}人）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
