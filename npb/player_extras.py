"""選手ページ（npb/build_players.py）に足す、ほかのサイトに無い情報。

- 成績の偏差値：規定到達したシーズンの、リーグ内の偏差値（/hensachi/ と同じ計算）
- 通算記録までの進捗：現役選手の、次の節目（2000安打・200勝など）まであといくつか
- FA権の目安：一軍の出場試合数・登板数から、出場選手登録の日数を推し量った目安

どれも、その選手のデータだけから組み立てる（文章は決まった型で、数字だけ入れ替わる）。
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

LG_NAME = {"central": "セ・リーグ", "pacific": "パ・リーグ"}
BAT_SHOW = [("avg", "打率", 3), ("hr", "本塁打", 0), ("rbi", "打点", 0), ("sb", "盗塁", 0), ("ops", "OPS", 3)]
PIT_SHOW = [("era", "防御率", 2), ("so", "奪三振", 0), ("w", "勝利", 0), ("whip", "WHIP", 2)]

# FA権：出場選手登録 145日で1シーズン。国内FAは高卒8・大卒/社会人7（2007年以降の入団）、海外FAは9
FA_DAYS = 145


def esc(s):
    return html.escape(str(s), quote=True)


def fmt(v, d):
    if v is None:
        return "―"
    if d == 3:
        s = f"{v:.3f}"
        return s[1:] if s.startswith("0") else s
    return f"{v:.{d}f}" if d else str(int(round(v)))


# ---------------------------------------------------------------- 偏差値

def load_devs(data_dir: Path, league):
    """pid → {"b": [規定到達した年の打者の行], "p": [投手の行]}（/hensachi/ と同じ計算）"""
    import build_hensachi as bh
    from people import People
    reg = data_dir / "register.json"
    people = People(reg) if reg.exists() else None
    stores = {}
    for f in sorted(data_dir.glob("season_*.json")):
        st = json.loads(f.read_text(encoding="utf-8"))
        if str(st["year"]) in league:
            stores[st["year"]] = st
    bat, pit = bh.collect(stores, league, people, set())
    out = {}
    for kind, rows in (("b", bat), ("p", pit)):
        for r in rows:
            if r.get("pid"):
                out.setdefault(r["pid"], {"b": [], "p": []})[kind].append(r)
    return out


def devs_section(name, kind, dv):
    """→ (html, まとめの1文)。規定到達のシーズンが無ければ ("", "")"""
    rows = sorted((dv or {}).get("p" if kind == "p" else "b", []), key=lambda r: r["year"])
    if not rows:
        return "", ""
    show = PIT_SHOW if kind == "p" else BAT_SHOW
    best = None
    for r in rows:
        for k, label, d in show:
            v = r.get("d_" + k)
            if v is not None and (best is None or v > best[0]):
                best = (v, r, k, label, d)
    head = "".join(f"<th>{label}</th>" for _, label, _ in show)
    body = []
    for r in reversed(rows):
        cells = []
        for k, label, d in show:
            v = r.get("d_" + k)
            if v is None:
                cells.append("<td>―</td>")
                continue
            cls = ' class="hi"' if v >= 70 else ""
            cells.append(f'<td{cls}><b>{v:.1f}</b><small>{fmt(r[k], d)}・{r["r_" + k]}位</small></td>')
        body.append(f'<tr><td>{r["year"]}</td><td class="tm">{esc("・".join(r["teams"]))}</td>{"".join(cells)}</tr>')
    v, r, k, label, d = best
    lg = LG_NAME[r["lg"]]
    unit = "規定投球回" if kind == "p" else "規定打席"
    text = (f"{unit}に到達したのは{len(rows)}シーズン。成績を同じ年・同じリーグの{unit}到達者の中での偏差値に直すと、"
            f"最も突出していたのは{r['year']}年の{label}（{fmt(r[k], d)}、偏差値{v:.1f}、{lg}{r['n']}人中{r['r_' + k]}位）。")
    q = re.sub(r"[（(].*", "", name).replace(" ", "")
    html_ = (f'<h2>成績の偏差値（{unit}到達のシーズン）</h2>'
             f'<p>{esc(text)}</p>'
             f"<div class='tbl-wrap'><table class='stats dev'><thead><tr><th>年度</th><th class='tm'>球団</th>{head}</tr></thead>"
             f"<tbody>{''.join(body)}</tbody></table></div>"
             f'<p class="note">・偏差値は、同じ年・同じリーグで{unit}に到達した選手の中で計算しています（50が平均、70以上は青字）。'
             + ('小さいほど良い成績（防御率・WHIP）は、高いほど良いにそろえています。' if kind == "p" else "") + '<br>'
             f'・下の小さい数字は、その年の成績とリーグ内の順位です。'
             f'<a href="/hensachi/?{"kind=pit&amp;" if kind == "p" else ""}name={esc(q)}">偏差値ランキングで見る</a></p>')
    return html_, text


# ---------------------------------------------------------------- 通算記録

def milestones_section(kind, bat, pit, t_bat, t_pit, active, latest):
    """現役選手は次の節目までの残り、引退した選手は到達した節目。→ html（無ければ ""）"""
    from build_milestone import RECORDS
    recs = [r for r in RECORDS if (r[3] == "pit") == (kind == "p")]
    tot = t_pit if kind == "p" else t_bat
    rows_src = pit if kind == "p" else bat
    done, todo = [], []
    for key, label, unit, _, marks, _meikyu in recs:
        cur = tot.get(key, 0) or 0
        word = label if unit == "本" else unit      # 「2000安打」「100勝」「500打点」
        reached = [m for m in marks if cur >= m]
        if reached:
            done.append(f"{reached[-1]}{word}")
        nxt = next((m for m in marks if cur < m), None)
        if not active or nxt is None or cur < nxt * 0.5:
            continue
        # 直近3シーズン（出場した年）の平均で、あと何シーズンかの目安
        ys = sorted({r["y"] for r in rows_src if r["y"] <= latest}, reverse=True)[:3]
        per = [sum((r.get(key) or 0) for r in rows_src if r["y"] == y) for y in ys]
        pace = sum(per) / len(per) if per else 0
        left = nxt - cur
        eta = ""
        if pace >= 1:
            n = left / pace
            eta = (f"今のペース（直近{len(per)}シーズンの平均{pace:.0f}）で約{n:.1f}シーズン" if n <= 5
                   else f"今のペース（直近{len(per)}シーズンの平均{pace:.0f}）では5シーズン以上先")
        pct = cur / nxt * 100
        todo.append(
            f'<li><div class="ms-h"><b>{nxt}{word}</b>'
            f'<span>あと{left}{unit}</span></div>'
            f'<div class="ms-bar"><i style="width:{min(100, pct):.0f}%"></i></div>'
            f'<div class="ms-s">通算{cur}{unit}（{pct:.0f}%）{"・" + eta if eta else ""}</div></li>')
    if not todo and not done:
        return ""
    out = ["<h2>通算記録の節目</h2>"]
    if todo:
        out.append('<ul class="ms">' + "".join(todo) + "</ul>")
    if done:
        out.append(f'<p>{"到達した節目" if active else "現役で到達した節目"}：{esc("・".join(done))}</p>')
    if todo:
        out.append('<p class="note">・通算はNPB一軍の公式戦（2004年以前はNPB公式の記録）です。名球会の日米通算とは違います。'
                   '見込みは、直近のペースが続いた場合の目安です。<a href="/milestone/">記録達成カウントダウン</a></p>')
    return "".join(out)


# ---------------------------------------------------------------- FA権

def _season_credit(g_bat, g_pit, outs):
    """1シーズンの出場から、出場選手登録の割合（0〜1）を推し量る。
    野手は110試合、投手は45登板か120投球回で、ほぼ1シーズン登録されていたとみなす"""
    b = min(1.0, g_bat / 110) if g_bat else 0.0
    p = min(1.0, max(g_pit / 45, outs / 3 / 120)) if (g_pit or outs) else 0.0
    return max(b, p)


def fa_section(name, kind, bat, pit, prof, picks, active, foreign, cur_year):
    """現役の日本人選手だけ。→ html（出せないときは ""）"""
    if not active or foreign:
        return ""
    signed = sorted((p for p in picks if not p["unsigned"]), key=lambda p: p["year"])
    join = signed[0]["year"] if signed else None
    if join is None and prof.get("ドラフト"):
        m = re.match(r"(\d{4})年", prof["ドラフト"])
        join = int(m.group(1)) if m else None
    if join is None:
        return ""
    # 入団の直前の所属は、経歴（「〇〇高 - 〇〇大 - 〇〇」）の最後。国内FA権の年数はこれで決まる
    # （2007年以降の入団：高校から直接は8シーズン、大学・社会人・独立リーグ・海外などを経た選手は7シーズン）
    parts = [x.strip() for x in (prof.get("経歴") or "").split(" - ") if x.strip()]
    if not parts:
        return ""
    last = parts[-1]
    if re.search(r"(高|高校|高等学校)$", last) or (len(parts) == 1 and not re.search(r"(大|大学|大学院)$", last)):
        hs = True        # 「八重山商工」「熊本工」のように「高」が付かない高校も、経歴が1つだけなら高校
        route = "高校から直接入団した選手"
    elif re.search(r"(大|大学|大学院)$", last):
        hs, route = False, "大学から入団した選手"
    else:
        hs, route = False, f"{last}を経て入団した選手"
    domestic = 8 if hs or join < 2007 else 7
    years = {}
    for r in bat:
        years.setdefault(r["y"], [0, 0, 0])[0] += r.get("g") or 0
    for r in pit:
        y = years.setdefault(r["y"], [0, 0, 0])
        y[1] += r.get("g") or 0
        y[2] += r.get("outs") or 0
    credit = sum(_season_credit(*v) for y, v in years.items() if y > join)
    days = round(credit * FA_DAYS)
    lines = []
    for label, need in (("国内FA権", domestic), ("海外FA権", 9)):
        left = need * FA_DAYS - days
        if left <= 0:
            lines.append(f"<li><b>{label}</b>（{need}シーズン）：<span>取得の条件を満たしている目安</span></li>")
        else:
            lines.append(f"<li><b>{label}</b>（{need}シーズン）：<span>あと約{left}日（約{left / FA_DAYS:.1f}シーズン）</span></li>")
    head = (f"{join}年のドラフトで{route}で、国内FA権は{domestic}シーズン、海外FA権は9シーズンの"
            f"出場選手登録で取得できます。一軍の出場から推し量った登録は、これまでに約{credit:.1f}シーズン（約{days}日）です。")
    return (f'<h2>FA権の取得の目安</h2><p>{esc(head)}</p><ul class="fa">{"".join(lines)}</ul>'
            '<p class="note">・FA権は、出場選手登録の日数（145日で1シーズン）で決まります。登録日数は公表されていないため、'
            '一軍の出場試合数・登板数から推し量った目安です（野手は110試合、投手は45登板か120投球回で1シーズン分とみなしています）。'
            '実際の日数とはずれることがあります。<br>'
            '・すでにFA権を行使した選手は、再取得までの年数が別に決まっているため、この目安は当てはまりません。</p>')


CSS = """
table.stats.dev td b{ font-size:0.95rem; }
table.stats.dev td small{ display:block; font-size:0.7rem; font-weight:400; }
table.stats.dev td.hi b{ color:var(--accent); }
ul.ms{ list-style:none; margin:0 0 10px; padding:0; display:grid; grid-template-columns:repeat(auto-fill, minmax(min(100%, 260px), 1fr)); gap:8px; }
ul.ms li{ background:var(--surface); border:1px solid var(--line); padding:10px 14px; }
.ms-h{ display:flex; justify-content:space-between; align-items:baseline; gap:8px; }
.ms-h b{ font-size:var(--fs-b); }
.ms-h span{ font-weight:800; color:var(--accent); }
.ms-bar{ height:6px; background:var(--line-soft); margin:6px 0 4px; }
.ms-bar i{ display:block; height:100%; background:var(--c); }
.ms-s{ font-size:var(--fs-xs); }
ul.fa{ margin:0 0 10px; padding-left:1.2em; font-size:var(--fs-m); }
ul.fa span{ font-weight:700; }
"""
