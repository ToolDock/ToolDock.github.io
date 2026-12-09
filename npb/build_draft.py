#!/usr/bin/env python3
"""ドラフトの答え合わせ：指名選手のその後（一軍の通算成績と簡易WAR）を年ごとのページにする。

    python3 npb/build_draft.py --data npb/data --league war/league.json --out draft

- NPB公式のドラフトのページには選手へのリンクが無いので、指名選手はNPB在籍者名簿
  （npb/data/register.json）の「人」に、名前・指名した球団・入団した年で結びつける。
  成績も名簿の「人」ごとにまとめる（npb/people.py）ので、登録名を変えた選手
  （岡田貴弘→T-岡田、中川颯→颯 など）も変更後の成績まで含まれ、同姓同名の別人とも区別できる。
- 名簿が無いときは、名前だけで照合する古いやり方（assign）を使う。
- 簡易WARは /saber/ と同じ計算（守備・走塁・球場補正なし）。
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_magic import JST  # noqa: E402
from build_saber import compute_season, season_rows  # noqa: E402
from people import People, franchise, key  # noqa: E402
from team_colors import team_style  # noqa: E402

TEAM_ORDER = ["阪神", "巨人", "DeNA", "横浜", "ヤクルト", "広島", "中日",
              "ソフトバンク", "西武", "日本ハム", "オリックス", "ロッテ", "楽天"]
STAR_WAR = 10       # 通算WARがこれ以上なら「主力級」と書く
TOO_EARLY = 3        # 直近この年数のドラフトは「評価はまだ早い」と添える
# ドラフト会議の直後は、まだ成績が無いので「答え合わせ」ではなく「指名結果一覧」のページにする。
# 翌年のこの日（オープン戦の終盤）からの最初の更新で、自動で「答え合わせ」に切り替わる
RESULT_UNTIL = (3, 25)


def result_mode(year, today=None):
    """その年のページを「指名結果一覧」として出す期間か"""
    today = today or datetime.now(JST).date()
    return today < date(year + 1, *RESULT_UNTIL)


def disp(name):
    return name.replace("　", " ")


def esc(s):
    return html.escape(str(s))


def fmt3(x):
    if x is None:
        return "―"
    s = f"{x:.3f}"
    return s[1:] if s.startswith("0") else s


# ---------------------------------------------------------------- 集計

def load_seasons(data_dir, league):
    """名前（照合キー）→ [(年, 打者dict or None, 投手dict or None)]"""
    by_name = defaultdict(list)
    last_year = None
    for f in sorted(data_dir.glob("season_*.json")):
        st = json.loads(f.read_text(encoding="utf-8"))
        y = st["year"]
        if str(y) not in league:
            continue
        batters, pitchers = compute_season(st, league[str(y)])
        rows = defaultdict(lambda: [None, None])
        for b in batters:
            rows[key(b["name"])][0] = b
        for p in pitchers:
            rows[key(p["name"])][1] = p
        for k, (b, p) in rows.items():
            by_name[k].append((y, b, p))
        last_year = y
    return by_name, last_year


# 指名選手をNPB公式以外から取った年 → 取り元（"wikipedia"：npb/draft_wiki.py、"manual"：ドラフト中継を見ながら手で入力）
SOURCES = {}


POINTS = {}         # 指名結果一覧の「見どころ」（npb/data/draft-points.json。手で書く）


def load_drafts(data_dir):
    drafts = {}
    for f in sorted(data_dir.glob("draft_*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("source"):
            SOURCES[d["year"]] = d["source"]
        # 「（辞退）」のような、選手名ではない行は除く
        picks = [p for p in d["picks"] if not p["name"].startswith(("（", "("))]
        for p in picks:   # 名前の後ろの「※」などの印を外す
            p["name"] = re.sub(r"[\s\u3000]*[※＊*]+$", "", p["name"])
        # 手入力の年は、指名がまだ無くても（ドラフト会議の開催前でも）ページを作る
        if picks or d.get("source") == "manual":
            drafts[d["year"]] = picks
    pts = data_dir / "draft-points.json"
    if pts.exists():
        POINTS.update({int(y): v for y, v in json.loads(pts.read_text(encoding="utf-8")).items() if y.isdigit()})
    return drafts


REDRAFT_GAP = 5      # 入団せずに再指名されるのは、この年数以内（浪人＋大学4年でも5年）


def assign(drafts, by_name):
    """指名ごとに、そのあとの一軍成績を割り当てる。

    同じ名前の指名が複数あるとき
      - 前の指名から5年以内・守備位置が同じで、前の指名の選手がまだ一軍に出ていない → 同じ人の再指名
        （入団拒否→大学・社会人を経て再指名など）。成績は新しいほうの指名に付ける
      - それ以外 → 同姓同名の別人。その年の成績は、前年か前々年にも出場していた
        （現役を続けている）ほうに付ける。あとから指名された同名の選手は、
        成績が混ざっている可能性があるので集計しない
    """
    picks_by_key = defaultdict(list)
    for y, picks in drafts.items():
        for p in picks:
            p["year"] = y
            p["key"] = key(p["name"])
            p["seasons"] = []
            p["ambiguous"] = False
            p["redrafted"] = None
            picks_by_key[p["key"]].append(p)

    for k, plist in picks_by_key.items():
        plist.sort(key=lambda p: p["year"])
        stats = sorted(by_name.get(k, []), key=lambda s: s[0])
        stat_years = [s[0] for s in stats]

        # 指名を「人」ごとにまとめる
        persons = [[plist[0]]]
        for p in plist[1:]:
            last = persons[-1][-1]
            played_before = any(last["year"] < y <= p["year"] for y in stat_years)
            same_pos = not (p["pos"] and last["pos"] and p["pos"] != last["pos"])
            if p["year"] - last["year"] <= REDRAFT_GAP and same_pos and not played_before:
                last["redrafted"] = (p["year"], p["team"])
                persons[-1].append(p)
            else:
                persons.append([p])

        seasons_of = {id(g): [] for g in persons}
        for (y, b, pt) in stats:
            cands = [g for g in persons if g[0]["year"] < y]
            if not cands:
                # 最初の指名より前に同名の選手がいる → 指名された選手と区別できない
                for p in plist:
                    p["ambiguous"] = True
                continue
            if len(cands) > 1:
                cont = [g for g in cands if any(py in (y - 1, y - 2) for py, _ in seasons_of[id(g)])]
                owner = cont[0] if cont else cands[-1]
                # 成績が混ざっている可能性があるのは、持ち主より新しく指名された同名の選手だけ
                # （引退した古いほうの選手とは取り違えようがない）
                for g in cands:
                    if g is not owner and g[0]["year"] > owner[0]["year"]:
                        for p in g:
                            p["ambiguous"] = True
            else:
                owner = cands[0]
            seasons_of[id(owner)].append((y, (b, pt)))
            target = max((p for p in owner if p["year"] < y), key=lambda p: p["year"])
            target["seasons"].append((y, b, pt))


def load_seasons_people(data_dir, league, people):
    """在籍者名簿の「人」ごとに成績をまとめる。
    → ({pid: [(年, 打者, 投手)]}, {名前キー: [(年, 打者, 投手)]}（名簿と結びつかなかった行）, 最新の年)"""
    stores = {}
    for f in sorted(data_dir.glob("season_*.json")):
        st = json.loads(f.read_text(encoding="utf-8"))
        if str(st["year"]) in league:
            stores[st["year"]] = st
    links = people.link_all({y: season_rows(st) for y, st in stores.items()})

    by_pid = defaultdict(list)
    by_name = defaultdict(list)
    last_year = None
    for y, st in sorted(stores.items()):
        # 打席0（代走・守備固め）・アウト0の出場も数える（一軍に出た年・通算の試合数・盗塁）
        batters, pitchers = compute_season(st, league[str(y)], links[y], include_zero=True)
        rows = defaultdict(lambda: [None, None])
        for b in batters:
            rows[b["pid"] or (b["name"], tuple(b["teams"]))][0] = b
        for p in pitchers:
            rows[p["pid"] or (p["name"], tuple(p["teams"]))][1] = p
        for k, (b, p) in rows.items():
            if isinstance(k, str):
                by_pid[k].append((y, b, p))
            else:
                by_name[key(k[0])].append((y, b, p))
        last_year = y
    return by_pid, by_name, last_year


def assign_people(drafts, people, by_pid, by_name):
    """指名 → 在籍者名簿の「人」。指名の翌年（〜翌々年）に指名した球団に在籍した、同じ名前の人を探す。

    - 見つかれば、その人の一軍成績を（登録名が変わった年の分も含めて）すべて付ける
    - 見つからず、5年以内に同じ名前が再指名されていれば「入団せず」（入団拒否→再指名）
    - 名簿で見つからないときだけ、名簿と結びつかなかった成績を名前で拾う
    """
    picks_by_key = defaultdict(list)
    for y, picks in drafts.items():
        for p in picks:
            p.update(year=y, key=key(p["name"]), seasons=[], ambiguous=False,
                     redrafted=None, pid=None, unsigned=False)
            picks_by_key[p["key"]].append(p)

    def first_after(person, y):
        """指名の年より後で、最初に在籍した年と、その年の球団"""
        after = sorted(s for s in person["spans"] if s[0] > y)
        if not after:
            return None, set()
        first = after[0][0]
        return first, {franchise(s[1]) for s in after if s[0] == first}

    def played_before(person, y):
        return any(s[0] <= y for s in person["spans"])

    def pick_score(p, q):
        """指名の名前と、名簿の新人の名前の近さ。下の名前が同じなら改姓とみなす（大滝愛斗→武田愛斗）"""
        sc = people._score(p["key"], q)
        given_p = re.split(r"[\s\u3000]+", p["name"].strip())
        given_q = re.split(r"[\s\u3000]+", q["name"].strip())
        if len(given_p) == 2 and len(given_q) == 2 and key(given_p[1]) == key(given_q[1]):
            sc = max(sc, 1.2)
        return sc

    # 名簿で最初に在籍した年・球団ごとの「新人」（名前で見つからない指名の受け皿）
    rookies = defaultdict(list)
    for person in people.players:
        if person["spans"]:
            y0 = min(s[0] for s in person["spans"])
            for s in person["spans"]:
                if s[0] == y0:
                    rookies[(y0, franchise(s[1]))].append(person)
    taken = set()

    for y, picks in sorted(drafts.items()):
        for p in picks:
            team = franchise(p["team"])
            found = []
            # ドラフトのあとで改名した選手（李秉諺→李杜軒）は、手で補った対応表で探す
            for person in people.by_key.get(people.manual.get(p["key"], p["key"]), []):
                first, teams = first_after(person, y)
                if first and first <= y + 2 and team in teams:
                    found.append((first, played_before(person, y), person))
            # 同じ年に入った同名の人が複数いれば、指名より前に在籍していなかった人（新人）を選ぶ
            found.sort(key=lambda x: (x[0], x[1]))
            if len(found) > 1 and found[0][:2] == found[1][:2]:
                p["ambiguous"] = True
                continue
            person = found[0][2] if found else None
            if person:
                # 入団する前に、もう一度指名されている → この指名では入団していない
                # （2015年 巨人育成3位の松澤裕介は入団せず、2016年の育成8位で入団）
                again = [q for q in picks_by_key[p["key"]] if y < q["year"] < found[0][0]]
                if again:
                    p["unsigned"] = True
                    p["redrafted"] = (again[0]["year"], again[0]["team"])
                    continue
            if not person:
                # 名前が違う（改姓・異体字・外国出身選手の表記）→ 翌年・翌々年にその球団へ入った新人から探す
                pool = [q for q in rookies.get((y + 1, team), []) if q["pid"] not in taken]
                scored = sorted(((pick_score(p, q), q) for q in pool), key=lambda x: -x[0])
                if scored and scored[0][0] >= 0.6 and (len(scored) == 1 or scored[1][0] < scored[0][0]):
                    person = scored[0][1]
            if person:
                taken.add(person["pid"])
                p["pid"] = person["pid"]
                seasons = list(by_pid.get(p["pid"], []))
                # 名簿にまだ載っていない今シーズンの成績で、名簿と結びつかなかった行は名前で拾う
                have = {yy for yy, _, _ in seasons}
                for k in person["keys"]:
                    seasons += [s for s in by_name.get(k, []) if s[0] > people.max_year and s[0] not in have]
                p["seasons"] = sorted(seasons, key=lambda s: s[0])
                continue
            later = [q for q in picks_by_key[p["key"]] if y < q["year"] <= y + REDRAFT_GAP]
            if later:
                p["unsigned"] = True
                p["redrafted"] = (later[0]["year"], later[0]["team"])
                continue
            p["seasons"] = sorted((s for s in by_name.get(p["key"], []) if s[0] > y), key=lambda s: s[0])


def career(p):
    bt = defaultdict(int)
    pt = defaultdict(int)
    war = 0.0
    best = None
    years = []
    teams = []
    for (y, b, pi) in p["seasons"]:
        w = 0.0
        if b:
            for k in ("g", "pa", "ab", "h", "d2", "d3", "hr", "rbi", "sb", "bb", "hbp", "sf"):
                bt[k] += b.get(k) or 0
            w += b["war"] or 0
            teams += [t for t in b["teams"] if t not in teams]
        if pi:
            for k in ("g", "w", "l", "sv", "hld", "outs", "so", "er"):
                pt[k] += pi.get(k) or 0
            w += pi["war"] or 0
            teams += [t for t in pi["teams"] if t not in teams]
        war += w
        years.append(y)
        if best is None or w > best[1]:
            best = (y, w)
    c = {"years": len(years), "first": min(years) if years else None, "last": max(years) if years else None,
         "war": round(war, 1), "best": best, "teams": teams}
    # 野手か投手か：投手として出た量が多ければ投手成績を主に出す
    is_pitcher = pt["outs"] >= 3 * max(10, bt["pa"] / 4) or (p["pos"] == "投手" and bt["pa"] < 100)
    c["kind"] = "p" if (pt["g"] and is_pitcher) else ("b" if bt["g"] else None)
    if bt["ab"]:
        s1 = bt["h"] - bt["d2"] - bt["d3"] - bt["hr"]
        obp_den = bt["ab"] + bt["bb"] + bt["hbp"] + bt["sf"]
        c["avg"] = bt["h"] / bt["ab"]
        c["ops"] = ((bt["h"] + bt["bb"] + bt["hbp"]) / obp_den if obp_den else 0) + \
                   (s1 + 2 * bt["d2"] + 3 * bt["d3"] + 4 * bt["hr"]) / bt["ab"]
    c["bat"] = dict(bt)
    c["pit"] = dict(pt)
    if pt["outs"]:
        c["era"] = 9 * pt["er"] / (pt["outs"] / 3)
    return c


# ---------------------------------------------------------------- 表示

CSS = """
*{ box-sizing:border-box; }
:root{
    --ink-strong:var(--ink); --ink-sub:var(--ink); --ink-mute:var(--ink);
    --head-bg:var(--surface-2); --tint:var(--surface-2);
    --good:#15803d; --gold:#b45309;
}
body{ margin:0; padding:0 0 48px; font-family:"Noto Sans JP","Hiragino Kaku Gothic ProN","Hiragino Sans",Meiryo,sans-serif;
      color:var(--ink); line-height:1.75; background:var(--bg); }
.page-wrapper{ max-width:1100px; margin:0 auto; padding:0 16px; }
/* ほかのページ（金特ツールなど）と同じく左に寄せ、左右に20pxの余白を取る。
   サイト共通の style.css は body を幅900pxに絞るので外し、表の広さに合わせた幅にする。
   下に付く「人気のページ」なども本文と同じ幅・余白にそろえる */
body{ max-width:none; }
.page-wrapper{ margin:0; padding:0 20px; }
body .td-rail-inline{ max-width:1100px; margin:40px 0 0; padding:0 20px; }
h2{ margin:30px 0 12px; padding-bottom:6px; font-size:1.15rem; color:var(--ink-strong); border-bottom:2px solid var(--c); }
h3{ margin:20px 0 8px; font-size:1rem; color:var(--ink-strong); }
p{ margin:0 0 12px; }
.lead{ font-size:0.95rem; }
ul.points{ margin:0 0 8px; padding-left:1.3em; }
ul.points li{ margin:4px 0; }
.note{ font-size:0.84rem; color:var(--ink-mute); }
.years{ display:flex; flex-wrap:wrap; gap:6px; margin:0 0 16px; padding:0; list-style:none; }
.years a, .years span{ display:inline-block; padding:4px 10px; border:1px solid var(--line); background:var(--surface);
                       font-size:0.86rem; color:var(--ink-sub); text-decoration:none; }
.years span{ background:var(--ink-strong); color:#fff; border-color:var(--ink-strong); }
.cards{ display:grid; gap:10px; grid-template-columns:repeat(auto-fill,minmax(180px,1fr)); margin:0 0 16px; }
.card{ background:var(--surface); border:1px solid var(--line); padding:10px 12px; }
.card .k{ font-size:0.78rem; color:var(--ink-sub); }
.card .v{ font-size:1.35rem; font-weight:800; color:var(--ink-strong); line-height:1.3; }
.card .s{ font-size:0.8rem; color:var(--ink-mute); }
.tbl-wrap{ overflow-x:auto; -webkit-overflow-scrolling:touch; background:var(--surface); border:1px solid var(--line); margin:0 0 14px; }
table{ border-collapse:collapse; width:100%; font-size:0.86rem; font-variant-numeric:tabular-nums; }
th, td{ padding:7px 8px; border-bottom:1px solid var(--line-soft); text-align:left; white-space:nowrap; }
thead th{ background:var(--head-bg); font-size:0.78rem; color:var(--ink-sub); }
td.n, th.n{ text-align:right; }
td.nm{ font-weight:700; color:var(--ink-strong); }
td a.pl{ color:inherit; text-decoration:none; border-bottom:1px dotted var(--ink-mute); }
td a.pl:hover{ color:var(--accent); border-bottom-color:var(--accent); }
td.sub{ font-size:0.78rem; color:var(--ink-mute); }
td.war{ font-weight:800; text-align:right; }
tr.none td{ color:var(--ink-mute); }
tr.none td.nm{ font-weight:400; }
.tag{ display:inline-block; font-size:0.7rem; padding:0 6px; background:#fef3c7; color:var(--gold); margin-left:4px; font-weight:700; }
.tag.ik{ background:#e0e7ff; color:#3730a3; }
table.sortable th[data-k]{ cursor:pointer; }
/* 今年の指名結果への案内（過去の年のページの上） */
a.now-box{ display:block; margin:0 0 16px; padding:10px 14px; background:var(--surface); border:1px solid var(--line);
           border-left:4px solid var(--c); color:var(--ink); text-decoration:none; }
a.now-box b{ display:block; font-size:0.98rem; color:var(--ink-strong); }
a.now-box b::after{ content:" →"; }
a.now-box span{ font-size:0.82rem; color:var(--ink-mute); }
a.now-box:hover b{ color:var(--accent); }
/* 球団ごとに分けた指名選手一覧：球団の色の見出し行。横に送っても球団名は左に残す */
.years.teams{ margin:0 0 10px; }
tbody[id]{ scroll-margin-top:12px; }
tr.tm th{ background:var(--tm-bg, var(--ink-strong)); color:var(--tm-fg, #fff); border-bottom:3px solid var(--tm-line, transparent);
          padding:6px 10px; font-size:0.92rem; }
tbody + tbody tr.tm th{ border-top:14px solid var(--surface); }
tr.tm th span{ display:inline-block; position:sticky; left:10px; }
tr.tm th a{ color:inherit; text-decoration:none; font-weight:800; }
tr.tm th a:hover{ text-decoration:underline; }
tr.tm th small{ margin-left:10px; font-size:0.76rem; font-weight:400; opacity:0.85; }
article{ background:var(--surface); border:1px solid var(--line); padding:4px 20px 18px; margin-top:26px; }
footer.disclaimer{ margin-top:22px; font-size:0.82rem; color:var(--ink-mute); }
@media (max-width:600px){
    th, td{ padding:6px 6px; font-size:0.8rem; }
    article{ padding:2px 14px 14px; }
}
"""

SORT_JS = """
<script>
"use strict";
/* 表の見出しを押すと並べ替え */
(function(){
  var t = document.getElementById("picks");
  if (!t) return;
  t.tHead.addEventListener("click", function(e){
    var th = e.target.closest("th[data-k]");
    if (!th) return;
    var idx = Array.prototype.indexOf.call(th.parentNode.children, th);
    var desc = th.dataset.dir !== "desc";
    th.parentNode.querySelectorAll("th").forEach(function(x){ delete x.dataset.dir; });
    th.dataset.dir = desc ? "desc" : "asc";
    // 球団・年ごとに分けた表（tbody が区切り）は、区切りの中で並べ替える。先頭の見出しの行は動かさない
    Array.prototype.forEach.call(t.tBodies, function(tb){
      var rows = Array.prototype.filter.call(tb.rows, function(r){ return !r.classList.contains("tm"); });
      rows.sort(function(a, b){
        var x = a.cells[idx].dataset.v, y = b.cells[idx].dataset.v;
        var nx = parseFloat(x), ny = parseFloat(y);
        if (!isNaN(nx) && !isNaN(ny)) return desc ? ny - nx : nx - ny;
        return desc ? String(y).localeCompare(String(x), "ja") : String(x).localeCompare(String(y), "ja");
      });
      rows.forEach(function(r){ tb.appendChild(r); });
    });
  });
})();
</script>
"""


FOOTER = """指名選手と成績はNPB（日本野球機構）公式サイトのドラフト会議・個人成績をもとに、当サイトが独自に集計したものです。
成績は一軍の公式戦のみです。指名選手と成績は、NPBの在籍者名簿（在籍した年・球団・改名の履歴）で照合しています。"""


def shell(title, desc, canonical, h1, sub, body, tool_id, crumb=None, banner_attr="", footer=None):
    """crumb: パンくずの最後に足す段の名前（年別ページの「2018年」）
    banner_attr: 見出しの帯の style 属性（球団のページは球団の色。team_colors.team_style）"""
    extra = (f'<script> const BREADCRUMB_EXTRA = {{ name: "{esc(crumb)}", url: "{canonical}" }}; </script>\n'
             if crumb else "")
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<!-- npb/build_draft.py が生成する。直接書き換えても、次の自動更新で消える -->
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="https://tooldock.github.io{canonical}">

<script> const CURRENT_TOOL = "{tool_id}"; </script>
{extra}<script src="/js/tool-data.js"></script>
<script src="/js/head.js"></script>
<script src="/js/analytics.js"></script>

<!-- Google AdSense -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8349615939902537" crossorigin="anonymous"></script>

<style>{CSS}</style>
</head>

<body>
<div class="page-wrapper">
<div class="td-banner"{banner_attr}>
    <h1>{esc(h1)}</h1>
    <p>{esc(sub)}</p>
</div>
<div class="container">
{body}
<footer class="disclaimer">
{footer or FOOTER}
</footer>
</div>
</div>
{SORT_JS}
</body>
</html>
"""


def name_link(p):
    """選手ページ（/player/<id>/）がある選手は、名前をリンクにする"""
    n = esc(disp(p["name"]))
    return f'<a class="pl" href="/player/{p["page"]}/">{n}</a>' if p.get("page") else n


def pick_label(p):
    if p["label"] == "希望枠":
        return "希望枠"
    lab = p["label"]
    if "高校生" in p["section"]:
        lab = "高" + lab
    elif "大学生" in p["section"]:
        lab = "大社" + lab
    return lab


def stat_text(c):
    if c["kind"] == "b":
        b = c["bat"]
        return f'{b["g"]}試合 打率{fmt3(c.get("avg"))} {b["hr"]}本 {b["sb"]}盗塁'
    if c["kind"] == "p":
        pt = c["pit"]
        s = f'{pt["g"]}登板 {pt["w"]}勝{pt["l"]}敗'
        if pt["sv"]:
            s += f' {pt["sv"]}S'
        if pt["hld"]:
            s += f' {pt["hld"]}H'
        s += f' 防御率{c["era"]:.2f}' if c.get("era") is not None else ""
        return s
    return "一軍出場なし"


def pick_rows(picks):
    out = []
    for p in picks:
        c = p["career"]
        tags = ""
        if p["ikusei"]:
            tags += '<span class="tag ik">育成</span>'
        if p["redrafted"]:
            tags += f'<span class="tag">{p["redrafted"][0]}年に{esc(p["redrafted"][1])}が再指名</span>'
        if p["ambiguous"]:
            stat, war_v, war_t = "同姓同名の選手がいるため集計していません", -999, "―"
        elif p.get("unsigned"):
            stat, war_v, war_t = "入団せず", -999, "―"
        else:
            stat = stat_text(c)
            war_v = c["war"] if c["years"] else -999
            war_t = f'{c["war"]:.1f}' if c["years"] else "―"
        yrs = f'{c["years"]}年' if c["years"] else "―"
        cls = "" if c["years"] else ' class="none"'
        order = (0 if p["label"] == "希望枠" else 1) * 100 + (p["round"] or 0) + (50 if p["ikusei"] else 0)
        out.append(
            f'<tr{cls}>'
            f'<td data-v="{order}">{esc(pick_label(p))}</td>'
            f'<td class="nm" data-v="{esc(p["name"])}">{name_link(p)}{tags}</td>'
            f'<td data-v="{esc(p["pos"])}">{esc(p["pos"] or "―")}</td>'
            f'<td class="sub" data-v="{esc(p["from"])}">{esc(p["from"])}</td>'
            f'<td class="n" data-v="{c["years"]}">{yrs}</td>'
            f'<td data-v="{war_v}">{esc(stat)}</td>'
            f'<td class="war" data-v="{war_v}">{war_t}</td></tr>')
    return "\n".join(out)


def team_sort_key(t):
    return TEAM_ORDER.index(t) if t in TEAM_ORDER else 99


def pick_order(p):
    return (p["ikusei"], 0 if p["label"] == "希望枠" else 1, p["round"] or 0)


def team_jump(teams):
    """指名選手一覧の上の、球団の見出しへ飛ぶリンク"""
    return '<ul class="years teams">' + "".join(
        f'<li><a href="#t-{TEAM_SLUG[team_short_franchise(t)]}">{esc(t)}</a></li>' for t in teams) + "</ul>"


def group_tbodies(groups, ncols, rows_fn):
    """指名選手一覧を区切る。区切りごとに <tbody> を作り、先頭の行を球団の色の見出しにする
    （列の幅は区切りの間でそろう。並べ替えは区切りの中で行う）。
    groups: [(id, 球団, 見出しのリンク先, 見出しの文字, 添え書き, 選手)]"""
    out = []
    for gid, team, href, label, small, ps in groups:
        n_ik = sum(p["ikusei"] for p in ps)
        out.append(
            f'<tbody id="{gid}"><tr class="tm"{team_style(team_short_franchise(team))}><th colspan="{ncols}"><span>'
            f'<a href="{href}">{esc(label)}</a>'
            f'<small>支配下{len(ps) - n_ik}人{f"・育成{n_ik}人" if n_ik else ""}{small}</small></span></th></tr>\n'
            f'{rows_fn(ps)}\n</tbody>')
    return "\n".join(out)


def team_groups(picks, ncols, rows_fn):
    """年ごとのページの指名選手一覧を、球団ごとに分ける"""
    groups = []
    for t in sorted({p["team"] for p in picks}, key=team_sort_key):
        slug = TEAM_SLUG[team_short_franchise(t)]
        groups.append((f"t-{slug}", t, f"/draft/team/{slug}/", t, "",
                       sorted((p for p in picks if p["team"] == t), key=pick_order)))
    return group_tbodies(groups, ncols, rows_fn)


def year_points(year, picks, played, team_rank, early):
    """その年の見どころを、データから短い文で書く → (4位以下の当たり, [文...])"""
    def who(p):
        return f'{disp(p["name"])}（{p["team"]}{"育成" if p["ikusei"] else ""}{pick_label(p)}・通算WAR {p["career"]["war"]:.1f}）'

    def ok(p):
        return not p["ambiguous"] and not p["unsigned"]

    pts = []
    # 1位（高校生・大学生社会人の1巡目、希望枠を含む）
    top_picks = [p for p in picks if ok(p) and not p["ikusei"] and (p["round"] == 1 or p["label"] == "希望枠")]
    if top_picks:
        up = [p for p in top_picks if p["career"]["years"]]
        stars = sorted((p for p in top_picks if p["career"]["war"] >= STAR_WAR), key=lambda p: -p["career"]["war"])
        # 2005〜2007年は高校生と大学生・社会人に分かれていて、1巡目と希望枠がある
        t = (f"1巡目・希望枠の{len(top_picks)}人" if year <= 2007 else f"1位指名{len(top_picks)}人") + \
            f"のうち、一軍に出場したのは{len(up)}人。"
        if stars:
            t += f"通算WAR{STAR_WAR}以上の主力級は{len(stars)}人（{'・'.join(disp(p['name']) for p in stars[:4])}{'など' if len(stars) > 4 else ''}）。"
        elif not early:
            t += f"通算WAR{STAR_WAR}以上の主力級はいません。"
        pts.append(t)
    # 4位以下（育成を除く）の当たり
    low = sorted((p for p in played if ok(p) and not p["ikusei"] and (p["round"] or 0) >= 4
                  and p["career"]["war"] > 0), key=lambda p: -p["career"]["war"])[:2]
    if low:
        pts.append(("4巡目以下" if year <= 2007 else "4位以下") + "で最も活躍しているのは"
                   + "、次いで".join(who(p) for p in low) + "。")
    # 育成
    n_ik = sum(1 for p in picks if p["ikusei"] and ok(p))
    ik = sorted((p for p in played if ok(p) and p["ikusei"]), key=lambda p: -p["career"]["war"])
    if n_ik:
        if ik:
            pts.append(f"育成指名{n_ik}人のうち{len(ik)}人が一軍に出場。最も活躍しているのは{who(ik[0])}。")
        elif not early:
            pts.append(f"育成指名{n_ik}人から一軍に出場した選手はいません。")
    # 球団別
    if team_rank and team_rank[0][1][0] > 0:
        team, v = team_rank[0]
        best = sorted((p for p in played if p["team"] == team and ok(p)), key=lambda p: -p["career"]["war"])[:2]
        pts.append(f"球団別では{team}が通算WAR合計{v[0]:.1f}でトップ（{'・'.join(disp(p['name']) for p in best)}）。")
    # 入団しなかった選手
    uns = [p for p in picks if p["unsigned"]]
    if uns:
        pts.append("指名されたが入団しなかった選手：" + "、".join(
            f'{disp(p["name"])}（{p["team"]}{pick_label(p)}→{p["redrafted"][0]}年に{p["redrafted"][1]}が再指名）'
            for p in uns) + "。")
    if early:
        pts.append("指名から日が浅いため、評価はこれからです。")
    return (low[0] if low else None), pts


def latest_result_box(years, year=None):
    """今年のドラフトが「指名結果一覧」の間（翌年3月まで）、ほかのページの上に今年の結果への案内を出す"""
    latest = max(years)
    if latest == year or not result_mode(latest):
        return ""
    return (f'<a class="now-box" href="/draft/{latest}/"><b>{latest}年ドラフトの指名結果はこちら</b>'
            f'<span>12球団の1位指名と、球団ごとの全指名選手（支配下・育成）</span></a>')


def year_page(year, picks, years, last_season):
    n_all = len(picks)
    n_ik = sum(p["ikusei"] for p in picks)
    played = [p for p in picks if p["career"]["years"] and not p["ambiguous"]]
    tops = sorted(played, key=lambda p: -p["career"]["war"])[:5]
    firsts = [p for p in picks if p["round"] == 1 and not p["ikusei"] and "高校生" not in p["section"]] or \
             [p for p in picks if p["round"] == 1 and not p["ikusei"]]
    ik_up = [p for p in played if p["ikusei"]]
    by_team = defaultdict(lambda: [0.0, 0, 0])
    for p in picks:
        t = by_team[p["team"]]
        t[1] += 1
        if not p["ambiguous"]:
            t[0] += p["career"]["war"]
            t[2] += 1 if p["career"]["years"] else 0
    team_rank = sorted(by_team.items(), key=lambda kv: -kv[1][0])

    early = last_season is not None and last_season - year < TOO_EARLY
    nav = '<ul class="years">' + "".join(
        f'<li><span>{y}</span></li>' if y == year else f'<li><a href="/draft/{y}/">{y}</a></li>'
        for y in sorted(years, reverse=True)) + "</ul>"

    top_txt = "・".join(f'{disp(p["name"])}（{p["team"]}{pick_label(p)}）' for p in tops[:3])
    low, points = year_points(year, picks, played, team_rank, early)
    body = f"""
{nav}
{latest_result_box(years, year)}
<p class="lead">{year}年のドラフト会議で指名された{n_all}人（うち育成{n_ik}人）が、その後どうなったかを一軍の通算成績と簡易WARで振り返ります。成績は{last_season}年{"シーズン途中" if last_season == datetime.now(JST).year else ""}までの一軍公式戦の合計です。</p>
{'<p class="note">※指名からまだ日が浅いため、評価はこれからです。</p>' if early else ''}

<div class="cards">
  <div class="card"><div class="k">指名された選手</div><div class="v">{n_all}人</div><div class="s">うち育成 {n_ik}人</div></div>
  <div class="card"><div class="k">一軍に出場した選手</div><div class="v">{len(played)}人</div><div class="s">{len(played) * 100 // max(1, n_all)}%</div></div>
  <div class="card"><div class="k">通算WARトップ</div><div class="v">{esc(disp(tops[0]["name"])) if tops else "―"}</div><div class="s">{(esc(tops[0]["team"]) + " " + esc(pick_label(tops[0])) + f' ・WAR {tops[0]["career"]["war"]:.1f}') if tops else ""}</div></div>
  <div class="card"><div class="k">育成から一軍へ</div><div class="v">{len(ik_up)}人</div><div class="s">{esc("・".join(disp(p["name"]) for p in sorted(ik_up, key=lambda p: -p["career"]["war"])[:2]))}</div></div>
</div>

<h2>{year}年ドラフトの見どころ</h2>
<ul class="points">
{"".join(f"<li>{esc(t)}</li>" for t in points)}
</ul>

<h2>{year}年ドラフトの「当たり」トップ5</h2>
<div class="tbl-wrap"><table>
<thead><tr><th>順位</th><th>選手</th><th>指名</th><th>一軍通算</th><th class="n">通算WAR</th></tr></thead>
<tbody>
{"".join(f'<tr><td>{i}</td><td class="nm">{name_link(p)}</td><td>{esc(p["team"])} {esc(pick_label(p))}</td><td>{esc(stat_text(p["career"]))}</td><td class="war">{p["career"]["war"]:.1f}</td></tr>' for i, p in enumerate(tops, 1))}
</tbody></table></div>

<h2>球団別のドラフト採点（{year}年）</h2>
<p>その年に指名した選手の、一軍での通算WARの合計です。</p>
<div class="tbl-wrap"><table>
<thead><tr><th>順位</th><th>球団</th><th class="n">指名</th><th class="n">一軍出場</th><th class="n">通算WAR合計</th></tr></thead>
<tbody>
{"".join(f'<tr><td>{i}</td><td class="nm">{team_link(t)}</td><td class="n">{v[1]}人</td><td class="n">{v[2]}人</td><td class="war">{v[0]:.1f}</td></tr>' for i, (t, v) in enumerate(team_rank, 1))}
</tbody></table></div>

<h2>{year}年ドラフト 指名選手一覧とその後</h2>
{team_jump(sorted(by_team, key=team_sort_key))}
<p class="note">表の見出しを押すと、球団の中で並べ替えられます。</p>
<div class="tbl-wrap"><table class="sortable" id="picks">
<thead><tr><th data-k>指名</th><th data-k>選手</th><th data-k>守備</th><th data-k>出身</th><th data-k class="n">一軍</th><th data-k>一軍通算成績</th><th data-k class="n">通算WAR</th></tr></thead>
{team_groups(picks, 7, pick_rows)}
</table></div>
<p class="note">・「一軍」は一軍の公式戦に出場したシーズン数です。<br>
・簡易WARは、打撃・盗塁・守備位置・代替水準（投手はFIP）から計算したもので、守備の上手さ（UZR）や球場の補正は入っていません（<a href="/war/">計算方法</a>）。<br>
・登録名を変えた選手は「岡田 貴弘（T-岡田）」のように表示し、変更後の成績も含めて集計しています。<br>
・「入団せず」は、指名後に入団せず、のちに再指名された選手です。</p>
{'<p class="note">・2005〜2007年は高校生と大学生・社会人でドラフトが分かれていたため、「高1巡目」「大社1巡目」のように表記しています。「希望枠」は希望入団枠での獲得です。</p>' if year <= 2007 else ''}
"""
    # タイトルは「ドラフト結果」で探す人に向けて先頭に置き、「答え合わせ」はすぐ後ろに残す（2026-12：持ち主と決めた）
    title = f"{year}年ドラフト結果と答え合わせ｜12球団の1位指名・全指名選手のその後の成績"
    # 説明文の頭に1位指名の顔ぶれ（一軍で活躍した順に3人。まだ成績が無い年は指名の順）
    pool = [p for p in picks if p["round"] == 1 and not p["ikusei"]] if year <= 2007 else firsts   # 2005〜07年は高校生の1巡目も
    first3 = sorted(pool, key=lambda p: -(p["career"]["war"] if p["career"]["years"] and not p["ambiguous"] else -99))[:3]
    def short(p):   # 「翁田 大勢（大勢）」のように登録名があれば、登録名だけにする
        m = re.match(r"^(.+)（(.+)）$", disp(p["name"]))
        return m.group(2) if m else disp(p["name"])
    first_txt = "・".join(f"{short(p)}（{p['team']}）" for p in first3)
    desc = (f"{year}年のプロ野球ドラフト会議の結果と答え合わせ。"
            + (f"{'1巡目' if year <= 2007 else '1位'}指名は{first_txt}など。" if first3 else "")
            + f"全{n_all}人の指名結果と、その後の一軍通算成績・簡易WARをまとめています。"
            + (f"通算WARトップは{disp(tops[0]['name'])}（{tops[0]['team']}{pick_label(tops[0])}）。" if tops else ""))
    return shell(title, desc, f"/draft/{year}/", f"{year}年ドラフト 答え合わせ",
                 "指名選手のその後を、一軍の通算成績と簡易WARで振り返ります", body, "draft",
                 crumb=f"{year}年")


def school_kind(p):
    """出身の区分（高校・大学・社会人など）。指名結果一覧の内訳に使う"""
    f = p["from"] or ""
    if "高校" in f or "高等学校" in f or "高等部" in f or f.endswith("高"):
        return "高校"
    if "大学" in f or "大" == f[-1:]:
        return "大学"
    return "社会人・独立ほか"


def wiki_note(year):
    """NPB公式以外から取った年は、取り元を書く（Wikipedia の記事は CC BY-SA 4.0）"""
    if SOURCES.get(year) == "manual":
        return ("<br>・この年の指名選手は、ドラフト会議の中継をもとに当サイトで入力しています。"
                "NPB公式サイトの一覧が取れるようになれば、そちらに置き換えます。")
    if SOURCES.get(year) != "wikipedia":
        return ""
    title = f"{year}年度新人選手選択会議 (日本プロ野球)"
    url = "https://ja.wikipedia.org/wiki/" + title.replace(" ", "_")
    return (f'<br>・この年の指名選手は、Wikipediaの記事「<a href="{esc(url)}" rel="noopener">{esc(title)}</a>」'
            f'（<a href="https://creativecommons.org/licenses/by-sa/4.0/deed.ja" rel="noopener">CC BY-SA 4.0</a>）をもとにしています。'
            f'NPB公式サイトの一覧が取れるようになれば、そちらに置き換えます。')


def result_page(year, picks, years):
    """ドラフト会議の直後の「指名結果一覧」。成績はまだ無いので、指名の中身だけを並べる"""
    n_all = len(picks)
    n_ik = sum(p["ikusei"] for p in picks)
    teams = sorted({p["team"] for p in picks}, key=team_sort_key)
    firsts = sorted((p for p in picks if not p["ikusei"] and p["round"] == 1), key=lambda p: team_sort_key(p["team"]))
    kinds = ["高校", "大学", "社会人・独立ほか"]
    cnt = defaultdict(lambda: defaultdict(int))
    for p in picks:
        c = cnt[p["team"]]
        c["ik" if p["ikusei"] else "sh"] += 1
        c["pit" if p["pos"] == "投手" else "fld"] += 1
        c[school_kind(p)] += 1
    total = defaultdict(int)
    for c in cnt.values():
        for k, v in c.items():
            total[k] += v

    nav = '<ul class="years">' + "".join(
        f'<li><span>{y}</span></li>' if y == year else f'<li><a href="/draft/{y}/">{y}</a></li>'
        for y in sorted(years, reverse=True)) + "</ul>"
    first_rows = "".join(
        f'<tr><td class="nm">{esc(p["team"])}</td><td class="nm">{name_link(p)}</td>'
        f'<td>{esc(p["pos"] or "―")}</td><td class="sub">{esc(p["from"])}</td></tr>' for p in firsts)
    team_rows = "".join(
        f'<tr><td class="nm">{esc(t)}</td><td class="n">{cnt[t]["sh"]}人</td><td class="n">{cnt[t]["ik"]}人</td>'
        f'<td class="n">{cnt[t]["pit"]}</td><td class="n">{cnt[t]["fld"]}</td>'
        + "".join(f'<td class="n">{cnt[t][k]}</td>' for k in kinds) + "</tr>" for t in teams)

    def result_row(p):
        order = (0 if p["label"] == "希望枠" else 1) * 100 + (p["round"] or 0) + (50 if p["ikusei"] else 0)
        tags = '<span class="tag ik">育成</span>' if p["ikusei"] else ""
        if p["redrafted"]:
            tags += f'<span class="tag">{p["redrafted"][0]}年に{esc(p["redrafted"][1])}が再指名</span>'
        return (f'<tr><td data-v="{order}">{esc(pick_label(p))}</td>'
                f'<td class="nm" data-v="{esc(p["name"])}">{name_link(p)}{tags}</td>'
                f'<td data-v="{esc(p["pos"])}">{esc(p["pos"] or "―")}</td>'
                f'<td class="sub" data-v="{esc(p["from"])}">{esc(p["from"])}</td></tr>')

    if not picks:
        # ドラフト会議の開催前（手入力の年だけ）。指名が入り始めたら、下の一覧のページになる
        body = f"""
{nav}
<p class="lead">{year}年のプロ野球ドラフト会議の指名結果を、このページにまとめます。会議が始まったら、12球団の1位指名と、球団ごとの指名選手（支配下・育成）を、決まった順に追加していきます。</p>
<p class="note">・過去の年の指名選手と、そのその後（一軍の成績と簡易WAR）は、上の年の一覧から見られます。{wiki_note(year)}</p>
"""
        return shell(f"{year}年ドラフト 指名結果一覧｜12球団の1位指名・全指名選手と育成指名",
                     f"{year}年のプロ野球ドラフト会議の指名結果一覧。12球団の1位指名と、球団ごとの指名選手（支配下・育成）を、決まった順にまとめます。",
                     f"/draft/{year}/", f"{year}年ドラフト 指名結果一覧",
                     "12球団の指名選手を、1位指名と球団別の一覧でまとめています", body, "draft",
                     crumb=f"{year}年")

    points = (f'<h2>{year}年ドラフトの見どころ</h2>\n<ul class="points">\n'
              + "".join(f"<li>{esc(t)}</li>" for t in POINTS[year]) + "\n</ul>\n\n") if POINTS.get(year) else ""
    body = f"""
{nav}
<p class="lead">{year}年のプロ野球ドラフト会議で指名された{n_all}人（支配下{n_all - n_ik}人・育成{n_ik}人）の一覧です。12球団の1位指名と、球団ごとの指名選手をまとめています。</p>

<div class="cards">
  <div class="card"><div class="k">指名された選手</div><div class="v">{n_all}人</div><div class="s">支配下 {n_all - n_ik}人・育成 {n_ik}人</div></div>
  <div class="card"><div class="k">投手 / 野手</div><div class="v">{total["pit"]} / {total["fld"]}</div><div class="s">人</div></div>
  <div class="card"><div class="k">高校 / 大学</div><div class="v">{total["高校"]} / {total["大学"]}</div><div class="s">人</div></div>
  <div class="card"><div class="k">社会人・独立ほか</div><div class="v">{total["社会人・独立ほか"]}人</div><div class="s">&nbsp;</div></div>
</div>

{points}<h2>{year}年ドラフト 12球団の1位指名</h2>
<div class="tbl-wrap"><table>
<thead><tr><th>球団</th><th>選手</th><th>守備</th><th>出身</th></tr></thead>
<tbody>{first_rows}</tbody></table></div>

<h2>{year}年ドラフト 球団別の指名選手一覧</h2>
{team_jump(teams)}
<div class="tbl-wrap"><table class="sortable" id="picks">
<thead><tr><th data-k>指名</th><th data-k>選手</th><th data-k>守備</th><th data-k>出身</th></tr></thead>
{team_groups(picks, 4, lambda ps: chr(10).join(result_row(p) for p in ps))}
</table></div>

<h2>球団別の指名人数（{year}年）</h2>
<div class="tbl-wrap"><table>
<thead><tr><th>球団</th><th class="n">支配下</th><th class="n">育成</th><th class="n">投手</th><th class="n">野手</th><th class="n">高校</th><th class="n">大学</th><th class="n">社会人・独立ほか</th></tr></thead>
<tbody>{team_rows}</tbody></table></div>

<p class="note">・{year + 1}年のシーズンが始まる前に、このページは指名選手のその後（一軍の成績と簡易WAR）を振り返る「答え合わせ」に切り替わります。過去の年の答え合わせは、上の年の一覧から見られます。<br>
・出身の区分（高校・大学・社会人など）は、{"NPBの発表" if year not in SOURCES else ("記事" if SOURCES[year] == "wikipedia" else "中継で発表された")}の出身校・所属先の名前から分けています。{wiki_note(year)}</p>
"""
    top = "・".join(f'{disp(p["name"])}（{p["team"]}）' for p in firsts[:4])
    title = f"{year}年ドラフト 指名結果一覧｜12球団の1位指名・全指名選手と育成指名"
    desc = (f"{year}年のプロ野球ドラフト会議で指名された{n_all}人（支配下{n_all - n_ik}人・育成{n_ik}人）の一覧。"
            + (f"1位指名は{top}など。" if top else "")
            + "12球団の指名選手を球団ごとに分けて並べ、投手・野手、高校・大学・社会人の内訳もまとめています。")
    return shell(title, desc, f"/draft/{year}/", f"{year}年ドラフト 指名結果一覧",
                 "12球団の指名選手を、1位指名と球団別の一覧でまとめています", body, "draft",
                 crumb=f"{year}年")


def index_page(drafts, last_season):
    all_picks = [p for y in drafts for p in drafts[y]]
    graded = [p for p in all_picks if not p["ambiguous"] and last_season - p["year"] >= 5]
    tops = sorted([p for p in all_picks if not p["ambiguous"]], key=lambda p: -p["career"]["war"])[:30]

    # 指名順位ごとの平均（5年以上たったドラフトのみ）
    def bucket(p):
        if p["ikusei"]:
            return "育成"
        if p["label"] == "希望枠":
            return "希望枠"
        if p["round"] is None:
            return None
        return f'{p["round"]}位' if p["round"] <= 5 else "6位以下"
    bk = defaultdict(list)
    for p in graded:
        b = bucket(p)
        if b:
            bk[b].append(p)
    order = ["1位", "2位", "3位", "4位", "5位", "6位以下", "育成"]
    rank_rows = ""
    for b in order:
        ps = bk.get(b, [])
        if not ps:
            continue
        played = sum(1 for p in ps if p["career"]["years"])
        good = sum(1 for p in ps if p["career"]["war"] >= 10)
        avg = sum(p["career"]["war"] for p in ps) / len(ps)
        rank_rows += (f'<tr><td class="nm">{b}</td><td class="n">{len(ps)}人</td>'
                      f'<td class="n">{played * 100 // len(ps)}%</td><td class="n">{good * 100 / len(ps):.1f}%</td>'
                      f'<td class="war">{avg:.1f}</td></tr>')

    by_team = defaultdict(float)
    for p in all_picks:
        if not p["ambiguous"]:
            by_team[team_short_franchise(p["team"])] += p["career"]["war"]
    team_rows = "".join(f'<tr><td>{i}</td><td class="nm">{team_link(t)}</td><td class="war">{w:.1f}</td></tr>'
                        for i, (t, w) in enumerate(sorted(by_team.items(), key=lambda kv: -kv[1]), 1))

    years = sorted(drafts, reverse=True)
    year_rows = ""
    for y in years:
        if result_mode(y):
            year_rows += (f'<tr><td class="nm"><a href="/draft/{y}/">{y}年</a></td><td class="n">{len(drafts[y])}人</td>'
                          f'<td><a href="/draft/{y}/">指名結果一覧</a>（答え合わせは{y + 1}年の開幕前から）</td><td class="war">―</td></tr>')
            continue
        ps = [p for p in drafts[y] if not p["ambiguous"]]
        best = max(ps, key=lambda p: p["career"]["war"]) if ps else None
        year_rows += (f'<tr><td class="nm"><a href="/draft/{y}/">{y}年</a></td><td class="n">{len(drafts[y])}人</td>'
                      f'<td>{esc(disp(best["name"])) + "（" + esc(best["team"]) + " " + esc(pick_label(best)) + "）" if best and best["career"]["years"] else "―"}</td>'
                      f'<td class="war">{best["career"]["war"]:.1f}</td></tr>' if best and best["career"]["years"] else
                      f'<tr><td class="nm"><a href="/draft/{y}/">{y}年</a></td><td class="n">{len(drafts[y])}人</td><td>―</td><td class="war">―</td></tr>')

    body = f"""
{latest_result_box(sorted(drafts))}
<p class="lead">{min(drafts)}年以降のプロ野球ドラフト会議で指名された全{len(all_picks)}人について、その後の一軍通算成績と簡易WARを集計しました。年ごとの「答え合わせ」ページで、どの球団のどの指名が当たりだったのかを振り返れます。</p>

<h2>年別のドラフト答え合わせ</h2>
<div class="tbl-wrap"><table>
<thead><tr><th>年</th><th class="n">指名</th><th>その年の通算WARトップ</th><th class="n">WAR</th></tr></thead>
<tbody>{year_rows}</tbody></table></div>

<h2>指名順位ごとの「当たり」の確率</h2>
<p>指名から5年以上たったドラフト（{min(drafts)}〜{last_season - 5}年）について、指名順位ごとに一軍に出場した割合と、通算WARが10以上（主力として数年活躍した目安）になった割合をまとめました。</p>
<div class="tbl-wrap"><table>
<thead><tr><th>指名順位</th><th class="n">人数</th><th class="n">一軍出場</th><th class="n">通算WAR10以上</th><th class="n">平均WAR</th></tr></thead>
<tbody>{rank_rows}</tbody></table></div>
<p class="note">2005〜2007年の分離ドラフトは、高校生・大学生社会人の各巡目をそのまま順位として数えています。希望入団枠は含めていません。</p>

<h2>ドラフト指名選手の通算WAR ランキング（{min(drafts)}年以降）</h2>
<div class="tbl-wrap"><table>
<thead><tr><th>順位</th><th>選手</th><th>指名</th><th>一軍通算</th><th class="n">通算WAR</th></tr></thead>
<tbody>
{"".join(f'<tr><td>{i}</td><td class="nm">{name_link(p)}</td><td><a href="/draft/{p["year"]}/">{p["year"]}年</a> {esc(p["team"])} {esc(pick_label(p))}</td><td>{esc(stat_text(p["career"]))}</td><td class="war">{p["career"]["war"]:.1f}</td></tr>' for i, p in enumerate(tops, 1))}
</tbody></table></div>

<h2>球団別 ドラフト指名選手の通算WAR合計（{min(drafts)}年以降）</h2>
<p>各球団が指名した選手が、その後（他球団に移ってからも含めて）一軍で積み上げたWARの合計です。</p>
<div class="tbl-wrap"><table>
<thead><tr><th>順位</th><th>球団</th><th class="n">通算WAR合計</th></tr></thead>
<tbody>{team_rows}</tbody></table></div>
<p class="note">横浜（〜2011年）はDeNAに含めています。球団名から、その球団の年ごとの指名とその後を見られます。</p>

<article>
<h2>このページについて</h2>
<p>NPB公式サイトのドラフト会議の指名選手一覧と、各年の個人成績（一軍）を、NPBの在籍者名簿（在籍した年・球団・改名の履歴）で1人ずつ照合して集計しています。簡易WARの計算方法は<a href="/war/">WAR計算ツール</a>、毎年の選手ごとの指標は<a href="/saber/">セイバーメトリクス ランキング</a>で見られます。</p>
<p class="note">・登録名を変えた選手（T-岡田、颯など）も、変更後の成績まで含めて1人の選手として集計しています。同姓同名の別人は、在籍した球団と年で区別しています。<br>
・簡易WARには守備の上手さ（UZR）や球場の補正が入っていないため、守備の名手は低めに出ます。<br>
・成績は毎日更新しています。その年のドラフト会議が終わると、翌日以降に新しい年のページが追加されます。</p>
</article>
"""
    title = "ドラフト答え合わせ｜全指名選手のその後・通算成績とWAR【2005年〜】"
    desc = (f"{min(drafts)}年以降のプロ野球ドラフト会議で指名された全{len(all_picks)}人の、その後の一軍通算成績と簡易WARを年別に集計。"
            "指名順位ごとの当たりの確率、球団別のドラフト採点、通算WARランキングもまとめています。")
    return shell(title, desc, "/draft/", "ドラフト答え合わせ",
                 "指名選手のその後を、一軍の通算成績と簡易WARで年ごとに振り返ります", body, "draft")


def team_short_franchise(t):
    return "DeNA" if t == "横浜" else t


# 球団別のページ /draft/team/<slug>/。横浜（〜2011年）は DeNA のページに含める
TEAM_SLUG = {"阪神": "tigers", "巨人": "giants", "DeNA": "baystars", "ヤクルト": "swallows", "広島": "carp",
             "中日": "dragons", "ソフトバンク": "hawks", "西武": "lions", "日本ハム": "fighters",
             "オリックス": "buffaloes", "ロッテ": "marines", "楽天": "eagles"}


def team_link(t):
    """球団名を球団別のページへのリンクにする（年別ページ・一覧の球団別の表で使う）"""
    slug = TEAM_SLUG.get(team_short_franchise(t))
    return f'<a class="pl" href="/draft/team/{slug}/">{esc(t)}</a>' if slug else esc(t)


def team_page(team, drafts, last_season):
    """1球団の、年ごとの指名とその後"""
    years = sorted(drafts)
    graded_years = [y for y in years if not result_mode(y)]
    mine = [p for y in years for p in drafts[y] if team_short_franchise(p["team"]) == team]
    ok = [p for p in mine if not p["ambiguous"] and not p["unsigned"] and not result_mode(p["year"])]
    played = [p for p in ok if p["career"]["years"]]
    war_total = sum(p["career"]["war"] for p in ok)

    # 年ごとの12球団の中の順位（その年の指名選手の通算WAR合計）
    year_rows, ranks = [], {}
    for y in sorted(graded_years, reverse=True):
        tot = defaultdict(float)
        for p in drafts[y]:
            if not p["ambiguous"]:
                tot[team_short_franchise(p["team"])] += p["career"]["war"]
        order = sorted(tot, key=lambda t: -tot[t])
        ranks[y] = order.index(team) + 1 if team in order else None
        ps = [p for p in drafts[y] if team_short_franchise(p["team"]) == team]
        good = [p for p in ps if not p["ambiguous"] and p["career"]["years"]]
        best = max(good, key=lambda p: p["career"]["war"]) if good else None
        best_cell = (f'{name_link(best)}（{esc(pick_label(best))}・{best["career"]["war"]:.1f}）' if best else "―")
        year_rows.append(
            f'<tr><td class="nm"><a href="/draft/{y}/">{y}年</a></td><td class="n">{len(ps)}人</td>'
            f'<td class="n">{len(good)}人</td><td class="war">{tot.get(team, 0):.1f}</td>'
            f'<td class="n">{ranks[y] or "―"}位</td><td>{best_cell}</td></tr>')
    all_tot = defaultdict(float)
    for y in graded_years:
        for p in drafts[y]:
            if not p["ambiguous"]:
                all_tot[team_short_franchise(p["team"])] += p["career"]["war"]
    all_rank = sorted(all_tot, key=lambda t: -all_tot[t]).index(team) + 1 if team in all_tot else None
    # 当たり年は、評価が固まってきた年（指名から5年以上。指名順位ごとの集計と同じ）から選ぶ
    best_years = sorted((y for y in ranks if ranks[y] and last_season - y >= 5), key=lambda y: ranks[y])[:3]
    tops = sorted(played, key=lambda p: -p["career"]["war"])[:10]

    # 指名順位ごと（5年以上たった年だけ）
    def bucket(p):
        if p["ikusei"]:
            return "育成"
        if p["label"] == "希望枠" or p["round"] is None:
            return None
        return f'{p["round"]}位' if p["round"] <= 5 else "6位以下"
    bk = defaultdict(list)
    for p in ok:
        if last_season - p["year"] >= 5 and bucket(p):
            bk[bucket(p)].append(p)
    rank_rows = ""
    for b in ["1位", "2位", "3位", "4位", "5位", "6位以下", "育成"]:
        ps = bk.get(b, [])
        if ps:
            n_up = sum(1 for p in ps if p["career"]["years"])
            n_good = sum(1 for p in ps if p["career"]["war"] >= STAR_WAR)
            rank_rows += (f'<tr><td class="nm">{b}</td><td class="n">{len(ps)}人</td><td class="n">{n_up * 100 // len(ps)}%</td>'
                          f'<td class="n">{n_good}人</td><td class="war">{sum(p["career"]["war"] for p in ps) / len(ps):.1f}</td></tr>')

    # 指名選手一覧は年ごとに分ける（見出しの行に、その年の通算WAR合計を添える）
    groups = []
    for y in sorted({p["year"] for p in mine}, reverse=True):
        ps = sorted((p for p in mine if p["year"] == y), key=pick_order)
        war = sum(p["career"]["war"] for p in ps if not p["ambiguous"])
        small = "" if result_mode(y) else f"・通算WAR合計 {war:.1f}"
        groups.append((f"y-{y}", team, f"/draft/{y}/", f"{y}年", small, ps))

    others = "".join(f'<li><span>{esc(t)}</span></li>' if t == team else
                     f'<li><a href="/draft/team/{slug}/">{esc(t)}</a></li>' for t, slug in TEAM_SLUG.items())
    first, last = min(graded_years), max(graded_years)
    yokohama = "（2011年までの横浜を含む）" if team == "DeNA" else ""
    best_txt = "・".join(f"{y}年" for y in best_years)
    body = f"""
<ul class="years">{others}</ul>
<p class="lead">{first}年以降のドラフト会議で{esc(team)}{yokohama}が指名した{len(mine)}人（入団しなかった選手を含む）について、その後の一軍通算成績と簡易WARを年ごとにまとめました。他球団に移ってからの成績も含めています。</p>

<div class="cards">
  <div class="card"><div class="k">指名した選手（{first}〜{last}年）</div><div class="v">{len(mine)}人</div><div class="s">うち育成 {sum(p["ikusei"] for p in mine)}人</div></div>
  <div class="card"><div class="k">一軍に出場した選手</div><div class="v">{len(played)}人</div><div class="s">{len(played) * 100 // max(1, len(ok))}%</div></div>
  <div class="card"><div class="k">通算WAR合計</div><div class="v">{war_total:.1f}</div><div class="s">12球団中 {all_rank or "―"}位</div></div>
  <div class="card"><div class="k">通算WARトップ</div><div class="v">{esc(disp(tops[0]["name"])) if tops else "―"}</div><div class="s">{(f'{tops[0]["year"]}年 ' + esc(pick_label(tops[0])) + f' ・WAR {tops[0]["career"]["war"]:.1f}') if tops else ""}</div></div>
</div>
{f'<p>{esc(team)}のドラフトの「当たり年」は、その年の指名選手の通算WAR合計が12球団で上位だった{best_txt}です。</p>' if best_years else ""}

<h2>{esc(team)}のドラフト 年別の採点</h2>
<p>その年に指名した選手の、一軍での通算WARの合計と、12球団の中での順位です。</p>
<div class="tbl-wrap"><table>
<thead><tr><th>年</th><th class="n">指名</th><th class="n">一軍出場</th><th class="n">通算WAR合計</th><th class="n">12球団中</th><th>その年のトップ</th></tr></thead>
<tbody>{"".join(year_rows)}</tbody></table></div>

<h2>{esc(team)}のドラフト指名選手 通算WARトップ10</h2>
<div class="tbl-wrap"><table>
<thead><tr><th>順位</th><th>選手</th><th>指名</th><th>一軍通算</th><th class="n">通算WAR</th></tr></thead>
<tbody>
{"".join(f'<tr><td>{i}</td><td class="nm">{name_link(p)}</td><td><a href="/draft/{p["year"]}/">{p["year"]}年</a> {esc(pick_label(p))}</td><td>{esc(stat_text(p["career"]))}</td><td class="war">{p["career"]["war"]:.1f}</td></tr>' for i, p in enumerate(tops, 1))}
</tbody></table></div>

<h2>指名順位ごとの「当たり」（{esc(team)}）</h2>
<p>指名から5年以上たったドラフト（{first}〜{last_season - 5}年）について、指名順位ごとに一軍に出場した割合と、通算WAR{STAR_WAR}以上の主力級の人数です。</p>
<div class="tbl-wrap"><table>
<thead><tr><th>指名順位</th><th class="n">人数</th><th class="n">一軍出場</th><th class="n">WAR{STAR_WAR}以上</th><th class="n">平均WAR</th></tr></thead>
<tbody>{rank_rows}</tbody></table></div>

<h2>{esc(team)}のドラフト指名選手一覧とその後</h2>
<ul class="years teams">{"".join(f'<li><a href="#{g[0]}">{g[0][2:]}</a></li>' for g in groups)}</ul>
<p class="note">表の見出しを押すと、年の中で並べ替えられます。</p>
<div class="tbl-wrap"><table class="sortable" id="picks">
<thead><tr><th data-k>指名</th><th data-k>選手</th><th data-k>守備</th><th data-k>出身</th><th data-k class="n">一軍</th><th data-k>一軍通算成績</th><th data-k class="n">通算WAR</th></tr></thead>
{group_tbodies(groups, 7, pick_rows)}
</table></div>
<p class="note">・簡易WARは、打撃・盗塁・守備位置・代替水準（投手はFIP）から計算したもので、守備の上手さ（UZR）や球場の補正は入っていません（<a href="/war/">計算方法</a>）。<br>
・年別の採点と指名順位ごとの集計には、指名直後でまだ答え合わせをしていない年は入れていません。<br>
・ほかの年・ほかの球団は<a href="/draft/">ドラフト答え合わせ</a>から見られます。</p>
"""
    top_txt = "・".join(disp(p["name"]) for p in tops[:3])
    title = f"{team}のドラフト答え合わせ｜{first}年以降の指名選手のその後と当たり年"
    desc = (f"{first}年以降に{team}{yokohama}がドラフトで指名した{len(mine)}人の、その後の一軍通算成績と簡易WAR。"
            + (f"通算WARトップは{top_txt}。" if top_txt else "")
            + f"年別の採点（12球団中の順位）と指名順位ごとの当たりの割合もまとめています。")
    return shell(title, desc, f"/draft/team/{TEAM_SLUG[team]}/", f"{team}のドラフト答え合わせ",
                 "指名選手のその後を、一軍の通算成績と簡易WARで振り返ります", body, "draft", crumb=team,
                 banner_attr=team_style(team))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--league", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    league = json.loads(Path(args.league).read_text(encoding="utf-8"))["seasons"]
    data = Path(args.data)
    drafts = load_drafts(data)
    reg = data / "register.json"
    if reg.exists():
        people = People(reg)
        by_pid, by_name, last_season = load_seasons_people(data, league, people)
        assign_people(drafts, people, by_pid, by_name)
        # 登録名を変えた選手は「岡田 貴弘（T-岡田）」のように表示する
        for y in drafts:
            for p in drafts[y]:
                if p["pid"]:
                    p["name"] = people.display(p["pid"], p["name"])
    else:
        by_name, last_season = load_seasons(data, league)
        assign(drafts, by_name)
    built = Path(args.out).parent / "player" / "built.json"
    has_page = set(json.loads(built.read_text(encoding="utf-8"))["pids"]) if built.exists() else set()
    for y in drafts:
        for p in drafts[y]:
            p.setdefault("unsigned", False)
            p["page"] = p.get("pid") if p.get("pid") in has_page else None
            p["career"] = career(p)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    years = sorted(drafts)
    for y in years:
        d = out / str(y)
        d.mkdir(exist_ok=True)
        page = result_page(y, drafts[y], years) if result_mode(y) else year_page(y, drafts[y], years, last_season)
        (d / "index.html").write_text(page, encoding="utf-8")
    (out / "index.html").write_text(index_page(drafts, last_season), encoding="utf-8")
    for team, slug in TEAM_SLUG.items():
        d = out / "team" / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(team_page(team, drafts, last_season), encoding="utf-8")
    print(f"draft: {years[0]}〜{years[-1]}年 {sum(len(v) for v in drafts.values())}人")
    return 0


if __name__ == "__main__":
    sys.exit(main())
