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
             f'<p class="note">・偏差値は同じ年・同じリーグで{unit}に到達した選手の中で計算しています（50が平均、70以上は青字）。'
             + ('小さいほど良い成績（防御率・WHIP）は高いほど良いにそろえています。' if kind == "p" else "") + '<br>'
             f'・下の小さい数字はその年の成績とリーグ内の順位です。'
             f'<a href="/hensachi/?{"kind=pit&amp;" if kind == "p" else ""}name={esc(q)}">偏差値ランキングで見る</a></p>')
    return html_, text


# ---------------------------------------------------------------- 守備の記録と順位

def load_fld_ranks(fielding, by_pid, games):
    """pid → [守備の順位の行]。同じ年に12球団でその位置を半分以上の試合で守った選手どうしで比べる。
    fielding：build_players.load_fielding の結果、games：{年: チームの試合数（最大）}"""
    war = {(pid, y): b for pid, rows in by_pid.items() for y, b, _ in rows if b}
    pool = {}
    for pid, rows in fielding.items():
        for r in rows:
            n = r["po"] + r["a"] + r["e"]
            if n and r["g"] * 2 >= games.get(r["y"], 143):
                b = war.get((pid, r["y"])) or {}
                pool.setdefault((r["y"], r["pos"]), []).append(
                    dict(r, pid=pid, pct=(r["po"] + r["a"]) / n, war=b.get("war"), tg=b.get("g"),
                         full=b.get("g") == games.get(r["y"])))
    out = {}
    for (y, pos), rows in pool.items():
        for r in rows:
            r["n"] = len(rows)
            for k in ("po", "a", "dp", "pb", "pct", "war"):
                if r[k] is None:
                    r["r_" + k] = None
                elif k == "pb":
                    r["r_" + k] = 1 + sum(q[k] < r[k] for q in rows)
                else:
                    r["r_" + k] = 1 + sum(q[k] is not None and q[k] > r[k] for q in rows)
            out.setdefault(r["pid"], []).append(r)
    return out


def fielding_section(rows):
    """→ html（半分以上の試合で守ったシーズンが無ければ ""）"""
    if not rows:
        return ""
    rows = sorted(rows, key=lambda r: (-r["y"], -r["g"]))
    r = rows[0]
    catcher = any(x["pos"] == "捕手" for x in rows)
    cols = [("a", "補殺", 0), ("po", "刺殺", 0), ("dp", "併殺", 0)] + ([("pb", "捕逸", 0)] if catcher else []) \
        + [("pct", "守備率", 3), ("war", "簡易WAR", 1)]
    # 文章には上位3位までの項目だけを、順位の高い順に書く
    good = {}
    for k, label, d in cols[:-1]:
        if k == "pb" and r["pos"] != "捕手":
            continue
        if r["r_" + k] <= 3:
            good.setdefault(r["r_" + k], []).append(f"{label}{fmt(r[k], d)}")
    text = f"{r['y']}年は{'全試合に出場し、' if r['full'] else ''}{r['pos']}として{r['g']}試合を守った。"
    if good:
        parts = [f"{'と'.join(v) if len(v) < 3 else '・'.join(v)}が{rk}位" for rk, v in sorted(good.items())]
        text += f"12球団の{r['pos']}{r['n']}人の中で{'、'.join(parts)}。"
    body = []
    for x in rows:
        cells = []
        for k, label, d in cols:
            if x[k] is None or (k == "pb" and x["pos"] != "捕手"):
                cells.append("<td>―</td>")
                continue
            cls = ' class="hi"' if x["r_" + k] <= 3 else ""
            cells.append(f'<td{cls}><b>{fmt(x[k], d)}</b><small>{x["r_" + k]}位</small></td>')
        body.append(f'<tr><td>{x["y"]}<small>{x["n"]}人中</small></td><td class="tm">{esc(x["pos"])}<small>{x["g"]}試合</small></td>{"".join(cells)}</tr>')
    head = "".join(f"<th>{label.replace('簡易', '')}</th>" for _, label, _ in cols)
    return (f'<h2>守備の記録と順位</h2><p>{esc(text)}</p>'
            f"<div class='tbl-wrap'><table class='stats dev'><thead><tr><th>年度</th><th class='tm'>守備位置</th>{head}</tr></thead>"
            f"<tbody>{''.join(body)}</tbody></table></div>"
            '<p class="note">・順位は12球団でその守備位置を半分以上の試合で守った選手の中のものです（3位までは青字）。<br>'
            '・WARは簡易WARで、守備の上手さ（UZR）は入っていません。補殺や刺殺は飛んできた打球の数でも変わるため、多いほど上手いとは限りません。</p>')


# ---------------------------------------------------------------- UZRを入れて守備込みのWAR

UZR_MIN_PA = 100
# その年のUZRの表が載っている 1.02（DELTA社）の記事（守備のベストナイン）の番号。守備位置ごとに1本ある。
# 「発」は受賞者の発表ページ（UZRの表は無い）で、守備位置の記事の番号が分からない年にだけ入れる（いまは全部そろっている）。
# 毎年11月〜12月に次の年の分が出るので足す。2019年以前は記事の一覧へつなぐ
UZR_PAGE = "https://1point02.jp/op/gnav/column/bs/column.aspx?cid="
UZR_LIST = "https://1point02.jp/op/gnav/column/bs/column_archive.aspx?type=tag&word=1.02+FIELDING+AWARDS"
UZR_CID = {
    2026: {"捕": 54118, "一": 54117, "二": 54115, "三": 54114, "遊": 54113, "左": 54112, "中": 54111, "右": 54110},
    2025: {"捕": 54051, "一": 54052, "二": 54053, "三": 54054, "遊": 54055, "左": 54056, "中": 54057, "右": 54058},
    2024: {"捕": 54003, "一": 54002, "二": 54001, "三": 54000, "遊": 53998, "左": 53997, "中": 53996, "右": 53995},
    2023: {"捕": 53940, "一": 53941, "二": 53942, "三": 53943, "遊": 53944, "左": 53945, "中": 53946, "右": 53947},
    2022: {"捕": 53880, "一": 53879, "二": 53882, "三": 53883, "遊": 53884, "左": 53885, "中": 53886, "右": 53887},
    2021: {"捕": 53779, "一": 53781, "二": 53780, "三": 53783, "遊": 53777, "左": 53778, "中": 53784, "右": 53782},
    2020: {"捕": 53669, "一": 53670, "二": 53673, "三": 53664, "遊": 53671, "左": 53668, "中": 53674, "右": 53672},
}
UZR_POS = {"捕": "捕手", "一": "一塁手", "二": "二塁手", "三": "三塁手", "遊": "遊撃手", "左": "左翼手", "中": "中堅手", "右": "右翼手"}


def uzr_links_all(y):
    """y年以前でいちばん新しい年の、全部の守備位置の記事へのリンク → (年, html)"""
    y = max((k for k in UZR_CID if k <= y), default=max(UZR_CID))
    return y, "・".join(uzr_links(y, k) for k in "捕一二三遊左中右")


def uzr_links(y, pos):
    """その年・守備位置のUZRが載っている記事へのリンク（/player/uzr.js の links と同じ形）"""
    a = '<a href="{}" target="_blank" rel="noopener">{}</a>'
    c = UZR_CID.get(y)
    if not c:
        return a.format(esc(UZR_LIST), "守備の記事の一覧")
    out, rest = [], False
    for k in ("左中右" if pos == "外" else pos):
        if k in c:
            out.append(a.format(UZR_PAGE + str(c[k]), UZR_POS[k]))
        else:
            rest = True
    if rest:
        out.append(a.format(UZR_PAGE + str(c["発"]), "受賞者の発表"))
    return "・".join(out)


def uzr_section(rows, league):
    """見る人がUZRを入れると、その場で守備込みのWARを出す欄（動きは /player/uzr.js）。
    rows：by_pid の (年, 打者の行, 投手の行)。UZR は他社のデータなので、こちらでは持たない・載せない"""
    opts, first = [], None
    for y, b, _ in sorted(rows, key=lambda r: -r[0]):
        if not b or b["pa"] < UZR_MIN_PA or b["pos"] in ("指", "代"):
            continue
        rpw = league[str(y)][b["lg"]]["rpw"]
        opts.append(f'<option value="{rpw:.3f},{b["war"]:.1f}" data-y="{y}" data-p="{esc(b["pos"])}">{y}年</option>')
        first = first or (y, b["pos"])
    if not opts:
        return ""
    return ('<h2>守備を入れたWARを計算する</h2>'
            '<p>簡易WARには守備の上手さが入っていません。UZR（守備で防いだ点）を入れると、守備込みのWARが出ます。著作権の関係でUZRの値はこのサイトに載せられないので、下のリンク先を参考にして入れてください。</p>'
            '<div class="uzr" id="uzr"><div class="uzr-in">'
            f'<label>シーズン<select id="uzr-y">{"".join(opts)}</select></label>'
            '<label>UZR<input id="uzr-v" type="text" inputmode="text" autocomplete="off" placeholder="例 5.2 や -3.1"></label></div>'
            f'<p class="uzr-l">UZRを調べる（1.02・DELTA社）：<span id="uzr-l">{uzr_links(*first)}</span></p>'
            '<div class="uzr-b" role="group" aria-label="UZRが分からないとき">'
            '<span>分からないときは印象で</span>'
            '<button type="button" data-v="15">名手</button><button type="button" data-v="8">上手い</button>'
            '<button type="button" data-v="0">平均</button><button type="button" data-v="-8">苦手</button></div>'
            '<div class="uzr-out" aria-live="polite"><div><span>簡易WAR</span><b id="uzr-a"></b></div><i>→</i>'
            '<div class="on"><span>守備込みのWAR</span><b id="uzr-w">―</b></div></div>'
            '<p class="uzr-t" id="uzr-t"></p></div>'
            '<p class="note">・UZRは同じ守備位置の平均的な選手を0として、守備で何点防いだかを表す指標です。リンク先は1.02の守備のベストナインの記事で、その守備位置を500イニング以上守った選手の表があります（捕手はUZRではなく守備評価の合計）。<br>'
            '・守備込みのWAR ＝ 簡易WAR ＋ UZR ÷ 1勝に必要な得点（年とリーグで変わり、8〜10点くらい）。球場の補正と盗塁以外の走塁は入っていません（<a href="/war/">計算方法</a>）。</p>')


# WAR計算ツール（/war/）も同じ一覧を使う
UZR_DATA_JS = ("// 1.02（DELTA社）のUZRの記事の番号。npb/player_extras.py の UZR_CID から書き出す（/war/ で使う）\n"
               "window.UZR_LINKS = " + json.dumps({"page": UZR_PAGE, "list": UZR_LIST, "pos": UZR_POS,
                                                  "cid": {str(k): v for k, v in UZR_CID.items()}}, ensure_ascii=False) + ";\n")

UZR_JS = r"""// 選手ページの「守備を入れたWARを計算する」（npb/build_players.py が書き出す）。
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  if (!$("uzr")) return;
  var btns = Array.prototype.slice.call(document.querySelectorAll(".uzr-b button"));
  function num(s) {   // 全角の数字・いろいろなマイナス記号・「+」も受け付ける
    s = s.normalize("NFKC").replace(/[−‐-―ー]/g, "-").replace(/\s/g, "");
    return /^[+-]?(\d+\.?\d*|\.\d+)$/.test(s) ? parseFloat(s) : null;
  }
  var cid = __CID__, name = __POS__, page = "__PAGE__", list = "__LIST__";
  function links() {   // その年・守備位置のUZRが載っている記事
    var s = $("uzr-y"), o = s.options[s.selectedIndex], c = cid[o.getAttribute("data-y")], p = o.getAttribute("data-p"), box = $("uzr-l"), rest = false;
    box.textContent = "";
    function add(url, text) {
      var a = document.createElement("a");
      a.href = url; a.target = "_blank"; a.rel = "noopener"; a.textContent = text;
      if (box.firstChild) box.appendChild(document.createTextNode("・"));
      box.appendChild(a);
    }
    if (!c) { add(list, "守備の記事の一覧"); return; }
    (p === "外" ? "左中右" : p).split("").forEach(function (k) { if (c[k]) add(page + c[k], name[k]); else rest = true; });
    if (rest) add(page + c["発"], "受賞者の発表");
  }
  function draw() {
    var d = $("uzr-y").value.split(",").map(Number), raw = $("uzr-v").value, v = num(raw);
    $("uzr-a").textContent = d[1].toFixed(1);
    btns.forEach(function (b) { b.setAttribute("aria-pressed", v !== null && Number(b.dataset.v) === v ? "true" : "false"); });
    if (v === null || Math.abs(v) > 60) {
      $("uzr-w").textContent = "―";
      $("uzr-t").textContent = raw.trim() ? "UZRは -60〜60 の数字で入れてください。" : "";
      return;
    }
    var w = d[1] + v / d[0];
    w = Math.round(w * 10) / 10;
    $("uzr-w").textContent = (w === 0 ? 0 : w).toFixed(1);
    $("uzr-t").textContent = d[1].toFixed(1) + (v < 0 ? " − " : " ＋ ") + Math.abs(v) + " ÷ " + d[0].toFixed(2) + " ＝ " + (w === 0 ? 0 : w).toFixed(1);
  }
  $("uzr-v").addEventListener("input", draw);
  $("uzr-y").addEventListener("change", function () { $("uzr-v").value = ""; links(); draw(); });   // UZRは年ごとの値なので消す
  btns.forEach(function (b) { b.addEventListener("click", function () { $("uzr-v").value = b.dataset.v; draw(); }); });
  draw();
})();
""".replace("__CID__", json.dumps({str(k): v for k, v in UZR_CID.items()}, ensure_ascii=False)).replace(
    "__POS__", json.dumps(UZR_POS, ensure_ascii=False)).replace("__PAGE__", UZR_PAGE).replace("__LIST__", UZR_LIST)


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
                   '見込みは直近のペースが続いた場合の目安です。<a href="/milestone/">記録達成カウントダウン</a></p>')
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
            f"出場選手登録で取得できます。一軍の出場から推し量った登録はこれまでに約{credit:.1f}シーズン（約{days}日）です。")
    return (f'<h2>FA権の取得の目安</h2><p>{esc(head)}</p><ul class="fa">{"".join(lines)}</ul>'
            '<p class="note">・FA権は出場選手登録の日数（145日で1シーズン）で決まります。登録日数は公表されていないため'
            '一軍の出場試合数・登板数から推し量った目安です（野手は110試合、投手は45登板か120投球回で1シーズン分とみなしています）。'
            '実際の日数とはずれることがあります。<br>'
            '・すでにFA権を行使した選手は再取得までの年数が別に決まっているため、この目安は当てはまりません。</p>')


CSS = """
table.nichibei tbody th, table.nichibei tfoot th{ text-align:left; }
@media (max-width:600px){ table.stats.nichibei th, table.stats.nichibei td{ padding:7px 4px; } table.stats.nichibei thead th{ font-size:0.7rem; } }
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
.uzr{ background:var(--surface); border:1px solid var(--line); padding:14px 16px; }
.uzr-in{ display:grid; grid-template-columns:1fr 1fr; gap:10px 14px; max-width:460px; }
.uzr-in label{ display:flex; flex-direction:column; gap:3px; font-size:var(--fs-xs); font-weight:700; min-width:0; }
.uzr-in select, .uzr-in input{ width:100%; min-width:0; font:inherit; font-size:16px; height:44px; box-sizing:border-box; margin:0; padding:8px 10px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:var(--surface); color:var(--ink); }
p.uzr-l{ margin:8px 0 0; font-size:var(--fs-s); }
.uzr-b{ display:flex; flex-wrap:wrap; align-items:center; gap:6px; margin:10px 0 0; font-size:var(--fs-s); }
.uzr-b span{ flex-basis:100%; }
.uzr-b button{ font:inherit; font-size:var(--fs-s); padding:6px 14px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:var(--surface-2); color:var(--ink); cursor:pointer; }
.uzr-b button[aria-pressed=true]{ background:var(--ink); color:var(--surface); border-color:var(--ink); }
.uzr-out{ display:flex; align-items:flex-end; gap:16px; margin:14px 0 0; padding-top:12px; border-top:1px solid var(--line-soft); }
.uzr-out span{ display:block; font-size:var(--fs-xs); font-weight:700; }
.uzr-out b{ display:block; font-size:26px; line-height:44px; font-variant-numeric:tabular-nums; }
.uzr-out .on b{ font-size:36px; color:var(--accent); }
.uzr-out i{ font-style:normal; font-size:20px; line-height:44px; }
p.uzr-t{ margin:4px 0 0; min-height:1.6em; font-size:var(--fs-s); font-variant-numeric:tabular-nums; }
"""


# ---------------------------------------------------------------- メジャーリーグでの成績と日米通算
MLB = {}


def load_mlb(data_dir: Path):
    """npb/mlb_wiki.py が作った年度別成績。{名前（異体字をそろえたもの）: {"bat": [...], "pit": [...]}}"""
    f = Path(data_dir) / "mlb_seasons.json"
    if f.exists():
        MLB.update({_mlb_key(k): v for k, v in json.loads(f.read_text(encoding="utf-8"))["players"].items()})


def _mlb_key(name):
    return re.sub(r"[\s　]", "", name).translate(str.maketrans("髙﨑藪", "高崎薮"))


def _sum(rows, keys):
    return {k: sum(r.get(k) or 0 for r in rows) for k in keys}


_B = "g pa ab r h d2 d3 hr rbi sb cs sh sf bb hbp so".split()
_P = "g cg w l sv hld outs ha hr bb hbp so ra er".split()


def _rate(x):
    return "-" if x is None else f"{x:.3f}".lstrip("0") if x < 1 else f"{x:.3f}"


def _bat_rates(t):
    if not t["ab"]:
        return None, None, None, None
    den = t["ab"] + t["bb"] + t["hbp"] + t["sf"]
    obp = (t["h"] + t["bb"] + t["hbp"]) / den
    slg = (t["h"] + t["d2"] + 2 * t["d3"] + 3 * t["hr"]) / t["ab"]
    return t["h"] / t["ab"], obp, slg, obp + slg


def _ip(o):
    return f"{o // 3}" + (f".{o % 3}" if o % 3 else "")


def _pit_rates(t):
    if not t["outs"]:
        return "-", "-", "-"
    return tuple(f"{x:.2f}" for x in (t["er"] * 27 / t["outs"], (t["ha"] + t["bb"]) * 3 / t["outs"], t["so"] * 27 / t["outs"]))


def _bat_cells(t):
    return [t[k] for k in _B] + [_rate(x) for x in _bat_rates(t)]


def _pit_cells(t):
    return [t["g"], t["w"], t["l"], t["sv"], t["hld"], t["cg"], _ip(t["outs"])] + [t[k] for k in ("ha", "hr", "bb", "hbp", "so", "ra", "er")] + list(_pit_rates(t))


_BH = "試合 打席 打数 得点 安打 二塁打 三塁打 本塁打 打点 盗塁 盗塁死 犠打 犠飛 四球 死球 三振 打率 出塁率 長打率 OPS".split()
_PH = "登板 勝利 敗北 セーブ ホールド 完投 投球回 被安打 被本塁打 与四球 与死球 奪三振 失点 自責点 防御率 WHIP 奪三振率".split()


def mlb_section(name, kind, bat, pit):
    """→ (日米通算の表, 年度別の表, まとめに足す文, 説明文に足す文)。メジャー経験が無ければ None"""
    v = MLB.get(_mlb_key(name))
    if not v:
        return None
    sums, years, texts, short = [], [], [], ""
    order = ("pit", "bat") if kind == "p" else ("bat", "pit")
    for t in order:
        m = v.get(t)
        if not m:
            continue
        keys, cells, head, npb = (_B, _bat_cells, _BH, bat) if t == "bat" else (_P, _pit_cells, _PH, pit)
        a, b = _sum(npb, keys), _sum(m, keys)
        c = {k: a[k] + b[k] for k in keys}
        word = "打撃" if t == "bat" else "投手"
        td = lambda x: "".join(f"<td>{y}</td>" for y in cells(x))
        th = "".join(f"<th>{h}</th>" for h in head)
        # 日米通算：よく見る項目だけの小さい表
        if t == "bat":
            sh = ["試合", "安打", "本塁打", "打点", "盗塁", "打率", "OPS"]
            pick = lambda x: [f"{x['g']:,}", f"{x['h']:,}", x["hr"], f"{x['rbi']:,}", x["sb"], _rate(_bat_rates(x)[0]), _rate(_bat_rates(x)[3])]
        else:
            ex = [(h, k) for h, k in (("S", "sv"), ("H", "hld")) if c[k] >= 10]      # セーブ・ホールドは多い投手だけ（スマホで1画面に収める）
            sh = ["登板", "勝敗", "防御率", "奪三振"] + [h for h, _ in ex]
            pick = lambda x: [x["g"], f"{x['w']}勝{x['l']}敗", _pit_rates(x)[0], f"{x['so']:,}"] + [x[k] for _, k in ex]
        row = lambda lab, x, cl="": f'<tr{cl}><th>{lab}</th>' + "".join(f"<td>{y}</td>" for y in pick(x)) + "</tr>"
        sums.append((f"<p><b>{word}</b></p>" if len([k for k in order if v.get(k)]) > 1 else "")
                    + "<div class='tbl-wrap'><table class='stats nichibei'><thead><tr><th></th>" + "".join(f"<th>{h}</th>" for h in sh) + "</tr></thead><tbody>"
                    + row("日本", a) + row("メジャー", b) + "</tbody><tfoot>" + row("日米通算", c, " class='total'") + "</tfoot></table></div>")
        body = "".join(f"<tr><td>{r['y']}</td><td class='tm'>{'・'.join(r['teams'])}</td>{td(r)}</tr>" for r in m)
        years.append(f"<h2>メジャーリーグでの{word}成績（年度別）</h2><div class='tbl-wrap'><table class='stats'><thead><tr><th>年度</th><th class='tm'>球団</th>{th}</tr></thead>"
                     f"<tbody>{body}</tbody><tfoot><tr class='total'><th colspan='2'>メジャー通算（{len(m)}年）</th>{td(b)}</tr></tfoot></table></div>")
        if t == "bat":
            st = lambda x: f"{x['h']}安打{x['hr']}本塁打{x['rbi']}打点"
            texts.append((f"{b['g']}試合で{st(b)}、打率{_rate(_bat_rates(b)[0])}", st(c)))
        else:
            hs = lambda x: "".join(f"{x[k]}{u}" for k, u in (("sv", "セーブ"), ("hld", "ホールド")) if x[k])
            st = lambda x: f"{x['w']}勝{x['l']}敗{hs(x)}{x['so']}奪三振"
            texts.append((f"{b['g']}登板で{st(b)}、防御率{_pit_rates(b)[0]}", st(c)))
    allr = sorted((r for L in v.values() for r in L), key=lambda r: r["y"])
    tm = list(dict.fromkeys(x for r in allr for x in r["teams"]))
    f, l = allr[0]["y"], allr[-1]["y"]
    lab = ("投手としては", "打者としては") if order[0] == "pit" else ("打者としては", "投手としては")
    many = len(texts) > 1
    story = (f"メジャーリーグでは{f}〜{l}年に" if f != l else f"メジャーリーグでは{f}年に") + "・".join(tm[:4]) + ("など" if len(tm) > 4 else "") + "でプレーし、"
    story += "、".join((lab[i] if many else "") + x[0] for i, x in enumerate(texts)) + "を記録した。"
    story += "日米通算は" + "と".join(x[1] for x in texts) + "。"
    note = ('<p class="note">・日米通算は、日本の一軍公式戦とメジャーのレギュラーシーズンの成績を足した参考の数字です。率は合計から計算し直しています。歴代の順位は<a href="/nichibei/">日米通算ランキング</a>で見られます。</p>')
    src = '<p class="note">・メジャーの成績はウィキペディア日本語版の年度別成績によります。複数の球団に在籍した年は合計です。簡易WARには入っていません。</p>'
    return "<h2>日米通算成績</h2>" + "".join(sums) + note, "".join(years) + src, story, "日米通算は" + "と".join(x[1] for x in texts) + "。"
