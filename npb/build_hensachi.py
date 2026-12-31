#!/usr/bin/env python3
"""保存済みの個人成績から成績の「偏差値」を計算して /hensachi/ を作る。

    python3 npb/build_hensachi.py --data npb/data --league war/league.json --out hensachi

偏差値 ＝ 50 ＋ 10 ×（その選手の成績 − 平均）÷ 標準偏差
- 比べる相手（母集団）は同じ年・同じリーグの規定打席（規定投球回）に到達した選手
- 防御率・WHIP のように小さいほうが良い成績は、向きを逆にして「高いほど良い」にそろえる
- 球団の中だけで偏差値を出すと、規定到達が数人しかいないので数字が意味を持たない。
  球団で絞ったときはリーグ内の偏差値のままその球団の選手だけを並べる
"""

from __future__ import annotations

import argparse
import html
import json
import statistics as stats
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_magic import JST  # noqa: E402
from build_saber import apply_names, compute_season, season_rows  # noqa: E402
from people import People  # noqa: E402

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "template_hensachi.html"
LG_NAME = {"central": "セ", "pacific": "パ", "one": "1リーグ"}

# (キー, 表示名, 小数の桁, 1=大きいほど良い / -1=小さいほど良い)
BAT = [("hr", "本塁打", 0, 1), ("avg", "打率", 3, 1), ("rbi", "打点", 0, 1), ("h", "安打", 0, 1),
       ("sb", "盗塁", 0, 1), ("obp", "出塁率", 3, 1), ("slg", "長打率", 3, 1), ("ops", "OPS", 3, 1)]
PIT = [("era", "防御率", 2, -1), ("so", "奪三振", 0, 1), ("w", "勝利", 0, 1), ("whip", "WHIP", 2, -1),
       ("k9", "奪三振率", 2, 1)]


def dev_table(rows, metrics):
    """rows（同じ年・同じリーグの規定到達者）に各成績の偏差値と順位を付ける"""
    for key, _, _, sign in metrics:
        vals = [r[key] for r in rows]
        if len(vals) < 3:
            for r in rows:
                r["d_" + key] = None
                r["r_" + key] = None
            continue
        m, sd = stats.mean(vals), stats.pstdev(vals)
        order = sorted(vals, reverse=sign > 0)
        for r in rows:
            r["d_" + key] = round(50 + 10 * sign * (r[key] - m) / sd, 1) if sd else 50.0
            r["r_" + key] = order.index(r[key]) + 1
            r["m_" + key] = m
        rows_n = len(rows)
        for r in rows:
            r["n"] = rows_n


def fmt(v, d):
    if v is None:
        return "―"
    if d == 3:
        s = f"{v:.3f}"
        return s[1:] if s.startswith("0") else s
    return f"{v:.{d}f}" if d else str(int(round(v)))


def short_name(name):
    """「岡田 貴弘（T-岡田）」の括弧の中は外さない。全角空白は半角に"""
    return name.replace("\u3000", " ")


def collect(stores, league, people, has_page, data=None):
    """data（npb/data）を渡すと、2004年以前の全年も入れる（npb/saber_history.py）"""
    links = people.link_all({y: season_rows(st) for y, st in stores.items()}) if people else {}
    bat_rows, pit_rows = [], []
    if data:
        import saber_history as sh
        for w, batters, pitchers in sh.old_seasons(data, people, has_page):
            y = int(str(w)[:4])
            more = {"year": y, **({} if isinstance(w, int) else {"yl": w})}      # 1936〜1938年は春と秋で別々に比べる
            for p in pitchers:
                p["k9"] = round(9 * p["so"] / (p["outs"] / 3), 2)
            for lg in ("one", "central", "pacific"):
                b = [dict(x, **more) for x in batters if x["lg"] == lg and x["qual"]]
                p = [dict(x, **more) for x in pitchers if x["lg"] == lg and x["qual"]]
                dev_table(b, BAT)
                dev_table(p, PIT)
                bat_rows += b
                pit_rows += p
    for y, st in sorted(stores.items()):
        batters, pitchers = compute_season(st, league[str(y)], links.get(y))
        if people:
            apply_names(people, batters, pitchers)
        for p in pitchers:
            p["k9"] = round(9 * p["so"] / (p["outs"] / 3), 2) if p["outs"] else None
        for lg in ("central", "pacific"):
            b = [dict(x, year=y) for x in batters if x["lg"] == lg and x["qual"]]
            p = [dict(x, year=y) for x in pitchers if x["lg"] == lg and x["qual"]]
            dev_table(b, BAT)
            dev_table(p, PIT)
            bat_rows += b
            pit_rows += p
    for x in bat_rows + pit_rows:
        x["id"] = x["pid"] if x["pid"] in has_page else None
    return bat_rows, pit_rows


def pack(rows, metrics, extra):
    cols = ["year", "yl", "lg", "name", "teams", "id"] + extra
    for key, *_ in metrics:
        cols += [key, "d_" + key, "r_" + key, "m_" + key]
    cols.append("n")
    out = []
    for r in rows:
        row = []
        for c in cols:
            v = r.get(c)
            if c == "name":
                v = short_name(v)
            elif c.startswith("m_") and v is not None:
                v = round(v, 4)
            row.append(v)
        out.append(row)
    return {"cols": cols, "rows": out,
            "metrics": [[k, label, d, s] for k, label, d, s in metrics]}


# ---------------------------------------------------------------- 静的な表（Googleが最初に読むHTML用）

def name_html(r):
    nm = html.escape(short_name(r["name"]))
    if r.get("id"):
        nm = f'<a href="/player/{r["id"]}/">{nm}</a>'
    return (f'<span class="nm">{nm}</span><span class="tm">{html.escape("・".join(r["teams"]))}'
            f'<span class="yr">・{r.get("yl") or str(r["year"]) + "年"}</span></span>')


def all_time_table(rows, key, label, d, n=10):
    top = sorted([r for r in rows if r.get("d_" + key) is not None], key=lambda r: -r["d_" + key])[:n]
    body = []
    for i, r in enumerate(top, 1):
        body.append(
            f'<tr><td class="rk">{i}</td><td class="pl">{name_html(r)}</td>'
            f'<td class="hide-sp">{r.get("yl") or str(r["year"]) + "年"}（{LG_NAME[r["lg"]]}）</td><td>{fmt(r[key], d)}</td>'
            f'<td class="hide-sp">{fmt(r["m_" + key], d if d else 1)}</td><td class="key">{r["d_" + key]:.1f}</td>'
            f'<td>{r["r_" + key]}位<span class="hide-sp">／{r["n"]}人</span></td></tr>')
    return (f'<h3>{label}の偏差値 歴代トップ10</h3>\n<div class="tbl-wrap"><table class="lead"><thead><tr>'
            f'<th scope="col">順位</th><th scope="col" class="pl">選手</th><th scope="col" class="hide-sp">年度</th>'
            f'<th scope="col">{label}</th><th scope="col" class="hide-sp">リーグ平均</th><th scope="col">偏差値</th>'
            f'<th scope="col">リーグ<br class="sp-br">順位</th></tr></thead><tbody>{"".join(body)}</tbody></table></div>')


def find(rows, year, name):
    for r in rows:
        if r["year"] == year and name in r["name"].replace("\u3000", "").replace(" ", ""):
            return r
    return None


def example(bat_rows):
    """記事の例：2012年の中村剛也と2026年の牧秀悟の本塁打"""
    a, b = find(bat_rows, 2012, "中村剛也"), find(bat_rows, 2026, "牧秀悟")
    if not a or not b:
        return ""
    def row(r):
        return (f'<tr><td>{r["year"]}年 {html.escape(short_name(r["name"]))}（{html.escape("・".join(r["teams"]))}）</td>'
                f'<td>{r["hr"]}本</td><td>{r["m_hr"]:.1f}本</td><td class="key">{r["d_hr"]:.1f}</td>'
                f'<td>{r["n"]}人中{r["r_hr"]}位</td></tr>')
    return ('<table><thead><tr><th>選手</th><th>本塁打</th><th>リーグの規定打席到達者の平均</th>'
            f'<th>偏差値</th><th>リーグ順位</th></tr></thead><tbody>{row(a)}{row(b)}</tbody></table>')


def render(bat_rows, pit_rows, years, as_of, final):
    latest = max(years)
    if as_of and not final:
        y, m, d = as_of.split("-")
        stamp = f"{years[0]}〜{latest}年（{latest}年は{int(m)}月{int(d)}日終了時点）"
    else:
        stamp = f"{years[0]}〜{latest}年"
    hr1 = max(bat_rows, key=lambda r: r["d_hr"] or 0)
    era1 = max(pit_rows, key=lambda r: r["d_era"] or 0)
    desc = (f"プロ野球{years[0]}〜{latest}年の打撃・投手成績を、同じ年・同じリーグの規定到達者の中での偏差値で比べるランキング。"
            f"歴代の本塁打の偏差値1位は{hr1['year']}年の{short_name(hr1['name']).split('（')[0]}（{hr1['d_hr']:.1f}）、"
            f"防御率は{era1['year']}年の{short_name(era1['name']).split('（')[0]}（{era1['d_era']:.1f}）。"
            "打高・投低の年の違いをならして成績の突出度が分かります。")
    tables = "\n".join([all_time_table(bat_rows, k, l, d) for k, l, d, _ in BAT if k in ("hr", "avg", "ops", "sb")]
                       + [all_time_table(pit_rows, k, l, d) for k, l, d, _ in PIT if k in ("era", "so")])
    opts = "".join(f'<option value="{y}">{y}年{"（シーズン中）" if y == latest and not final else ""}</option>'
                   for y in sorted(years, reverse=True))
    tpl = TEMPLATE.read_text(encoding="utf-8")
    return (tpl.replace("{{DESCRIPTION}}", html.escape(desc, quote=True))
               .replace("{{STAMP}}", html.escape(stamp))
               .replace("{{FIRST}}", str(years[0])).replace("{{LATEST}}", str(latest))
               .replace("{{YEAR_OPTIONS}}", opts)
               .replace("{{UPDATED}}", datetime.now(JST).strftime("%Y年%-m月%-d日 %H:%M"))
               .replace("{{EXAMPLE}}", example(bat_rows))
               .replace("{{ALL_TIME}}", tables))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--league", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    league = json.loads(Path(args.league).read_text(encoding="utf-8"))["seasons"]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    reg = Path(args.data) / "register.json"
    people = People(reg) if reg.exists() else None
    stores = {}
    for f in sorted(Path(args.data).glob("season_*.json")):
        st = json.loads(f.read_text(encoding="utf-8"))
        if str(st["year"]) in league:
            stores[st["year"]] = st
    built = out.parent / "player" / "built.json"
    has_page = set(json.loads(built.read_text(encoding="utf-8"))["pids"]) if built.exists() else set()

    bat_rows, pit_rows = collect(stores, league, people, has_page, args.data)
    years = sorted({r["year"] for r in bat_rows} | set(stores))
    st = stores[years[-1]]
    data = {"years": years, "as_of": st.get("as_of"), "final": bool(st.get("final")),
            "bat": pack(bat_rows, BAT, ["pos", "pa"]), "pit": pack(pit_rows, PIT, ["role", "ip"])}
    (out / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n",
                                   encoding="utf-8")
    (out / "index.html").write_text(render(bat_rows, pit_rows, years, st.get("as_of"), st.get("final")),
                                    encoding="utf-8")
    print(f"hensachi: {years[0]}〜{years[-1]}年 打者{len(bat_rows)} 投手{len(pit_rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
