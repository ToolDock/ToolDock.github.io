"""日米通算 歴代記録ランキング（/nichibei/）を作る。年に1回、シーズンが終わったら動かす。

    python3 npb/build_nichibei.py --fetch   # NPB公式の歴代記録を取り直して作る
    python3 npb/build_nichibei.py           # 取ってある数字で作る

- 日本の数字：NPB公式の歴代通算記録（npb.jp/bis/history/）→ npb/data/npb_history.json
- メジャーを経験した選手の日米それぞれの通算：npb/data/mlb_career.json（毎年、年と数字を直す）
  NPB公式の一覧に載っている選手は、日本の数字は公式のほうを使う
- 来日した外国人選手のメジャー成績は足さない（ページにも書いてある）
- 公式の一覧の最下位より下の合計は、一覧に出ていない選手と比べられないので順位を付けない
  （「メジャー経験者だけ」の表示では出す）
"""
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts/pages"))
import mkpage  # noqa: E402

HIST = ROOT / "npb/data/npb_history.json"
CAREER = json.loads((ROOT / "npb/data/mlb_career.json").read_text(encoding="utf-8"))
Y = CAREER["year"]
TITLE = f"日米通算安打・本塁打・勝利数ランキング【{Y}年シーズン終了時点】歴代の打率・奪三振・セーブも"

# 部門, 表示, 単位, 投打, 項目, NPB公式のページ
CATS = [
    ("h", "安打", "本", "bat", "h", "ltb_h"),
    ("hr", "本塁打", "本", "bat", "hr", "ltb_hr"),
    ("rbi", "打点", "点", "bat", "rbi", "ltb_rbi"),
    ("sb", "盗塁", "個", "bat", "sb", "ltb_sb"),
    ("avg", "打率", "", "bat", None, "ltb_avg"),
    ("gb", "出場試合", "試合", "bat", "g", "ltb_g"),
    ("w", "勝利", "勝", "pit", "w", "ltp_w"),
    ("so", "奪三振", "個", "pit", "so", "ltp_so"),
    ("sv", "セーブ", "個", "pit", "sv", "ltp_sv"),
    ("hld", "ホールド", "個", "pit", "hld", "ltp_hld"),
    ("era", "防御率", "", "pit", None, "ltp_era"),
    ("gp", "登板", "試合", "pit", "g", "ltp_g"),
]


def norm(s):
    return re.sub(r"[\s　]", "", s).translate(str.maketrans("髙﨑藪濵", "高崎薮浜"))


def outs(ip):
    a, _, b = str(ip).partition(".")
    return int(a) * 3 + int(b or 0)


def ip_str(o):
    return f"{o // 3}" + (f" {o % 3}/3" if o % 3 else "")


def fetch():
    out = {}
    for key, _, _, _, _, page in CATS:
        req = urllib.request.Request(f"https://npb.jp/bis/history/{page}.html", headers={"User-Agent": "Mozilla/5.0"})
        s = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
        rows = []
        for r in re.findall(r"<tr[^>]*>(.*?)</tr>", s, re.S):
            c = [html.unescape(re.sub(r"<[^>]+>", "", x)).replace("\u3000", " ").strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
            c = [x for x in c if x]
            if not c or not c[0].isdigit():
                continue
            act = any(x.startswith("*") for x in c)
            c = [x for x in c if x != "*"]
            rows.append([re.sub(r"\s+", " ", c[1].lstrip("* ")), act] + c[2:])
        assert len(rows) >= 40, (page, len(rows))
        out[key] = rows
        time.sleep(1)
    HIST.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def ranking():
    hist = json.loads(HIST.read_text(encoding="utf-8"))
    people = {norm(k): (k, v) for k, v in CAREER["players"].items()}
    roster = {norm(p["f"]) for t in json.loads((ROOT / "stamen/roster.json").read_text(encoding="utf-8"))["teams"] for p in t["players"]}
    active = roster | {norm(x) for x in CAREER["mlb_active"]}
    res = {}
    for key, _, _, t, item, _ in CATS:
        L = {}
        for r in hist[key]:
            if key == "avg":
                n = (int(r[5]), int(r[4]))  # 安打, 打数
            elif key == "era":
                n = (int(r[5]), outs(r[4]))  # 自責点, アウト
            else:
                n = int(r[2])
            L[norm(r[0])] = dict(name=r[0].replace(" ", ""), full=r[0], n=n, m=None, act=r[1], off=True)
        for k, (name, v) in people.items():
            a, b = v["npb"].get(t), v["mlb"].get(t)
            if not b:
                continue
            if item:
                n, m = (a or {}).get(item, 0), b[item]
                if n + m == 0:
                    continue
            elif key == "avg":
                n, m = ((a or {}).get("h", 0), (a or {}).get("ab", 0)), (b["h"], b["ab"])
            else:
                n, m = ((a or {}).get("er", 0), outs((a or {}).get("ip", 0))), (b["er"], outs(b["ip"]))
            if k in L:
                if item and n != L[k]["n"]:
                    print(f"公式と違う {key} {name}: 公式{L[k]['n']} 手元{n} → 公式を使う")
                L[k]["m"] = m
            else:
                L[k] = dict(name=name, full=name, n=n, m=m, act=False, off=False)
        rows = []
        for k, p in L.items():
            p["act"] = p["act"] or k in active and p["m"] is not None
            if item:
                p["v"] = p["n"] + (p["m"] or 0)
            else:
                x, y = (p["n"][i] + (p["m"][i] if p["m"] else 0) for i in (0, 1))
                if y < (4000 if key == "avg" else 6000):
                    continue
                p["v"] = x / y if key == "avg" else -x * 27 / y
                p["sum"] = (x, y)
            rows.append(p)
        rows.sort(key=lambda p: (-p["v"], p["name"]))
        floor = min(p["n"] if item else (p["n"][0] / p["n"][1] if key == "avg" else -p["n"][0] * 27 / p["n"][1]) for p in rows if p["off"])
        for flag, f in (("r", lambda p: p["v"] >= floor), ("r2", lambda p: p["m"] is not None)):
            i = 0; last = None; rk = 0
            for p in rows:
                p.setdefault(flag, None)
                if f(p):
                    i += 1
                    if p["v"] != last:
                        rk, last = i, p["v"]
                    p[flag] = rk
        res[key] = [p for p in rows if p["r"] or p["r2"]]
    return res


def rate(key, x):
    if key == "avg":
        return f"{x[0] / x[1]:.3f}".lstrip("0") if x[1] else "-"
    return f"{x[0] * 27 / x[1]:.2f}" if x[1] else "-"


def links():
    out = {}
    for f in ROOT.glob("player/*/index.html"):
        m = re.search(r"<title>(.+?)の成績", f.read_text(encoding="utf-8")[:3000])
        if m:
            out.setdefault(norm(m[1]), []).append(f.parent.name)
    return {k: v[0] for k, v in out.items() if len(v) == 1}


def table(key, label, rows, link):
    is_rate = key in ("avg", "era")
    sub = {"avg": lambda x: f"{x[1]:,}打数<br>{x[0]:,}安打", "era": lambda x: f"{ip_str(x[1])}回"}.get(key)
    th = f'<th>順位</th><th>選手</th><th>日米通算</th><th>日本</th><th>メジャー</th>'
    out = []
    for p in rows:
        cls = ("m" if p["m"] is not None else "") + (" lo" if not p["r"] else " more" if p["r"] > 30 else "")
        nm = html.escape(p["name"])
        pid = link.get(norm(p["name"]))
        nm = f'<a href="/player/{pid}/">{nm}</a>' if pid else nm
        if p["act"]:
            nm += ' <span class="act">現役</span>'
        if is_rate:
            cell = lambda x: f'{rate(key, x)}<small>{sub(x)}</small>' if x and x[1] else "-"
            c = cell(p["sum"]), cell(p["n"]), cell(p["m"])
        else:
            c = f'{p["v"]:,}', f'{p["n"]:,}', f'{p["m"]:,}' if p["m"] is not None else "-"
        out.append(f'<tr class="{cls.strip()}"><td class="rk" data-a="{p["r"] or ""}" data-m="{p["r2"] or ""}">{p["r"] or p["r2"]}</td><td class="nm">{nm}</td><td class="t">{c[0]}</td><td>{c[1]}</td><td>{c[2]}</td></tr>')
    note = {"avg": '<p class="note">日米合計で4000打数以上の選手が対象です。</p>', "era": '<p class="note">日米合計で2000投球回以上の投手が対象です。</p>',
            "hld": '<p class="note">日本のホールドは2005年に今の決まりになりました。それより前の中継ぎ投手の数字は少なめに出ます。</p>'}.get(key, "")
    return f'''<section class="cat" id="{key}"><h2>日米通算{label}ランキング</h2>{note}<div class="tw"><table class="nt"><thead><tr>{th}</tr></thead><tbody>
{chr(10).join(out)}
</tbody></table></div><button type="button" class="btn sub morebtn" hidden>31位から下も見る</button></section>'''


CSS = '''
.tabs{ display:grid; grid-template-columns:repeat(6,1fr); gap:6px; margin:4px 0 12px; }
.tabs button{ padding:9px 2px; border:1px solid var(--line-input); background:#fff; border-radius:var(--r-ctl); font:inherit; font-weight:700; font-size:.92rem; cursor:pointer; }
.tabs button[aria-pressed="true"]{ background:var(--c); border-color:var(--c); color:#fff; }
.tl{ font-size:.82rem; font-weight:700; color:#5c6470; margin:8px 0 4px; }
.only{ display:inline-flex; gap:8px; align-items:center; font-weight:700; cursor:pointer; }
.only input{ width:20px; height:20px; }
.cat h2{ margin:18px 0 6px; font-size:1.25rem; }
table.nt{ width:100%; border-collapse:collapse; font-variant-numeric:tabular-nums; }
.nt th{ font-size:.78rem; color:#5c6470; text-align:right; padding:6px 8px; border-bottom:2px solid var(--line); white-space:nowrap; }
.nt td{ text-align:right; padding:8px; border-bottom:1px solid var(--line); white-space:nowrap; }
.nt th:nth-child(1), .nt td.rk{ text-align:center; width:3em; }
.nt th:nth-child(2), .nt td.nm{ text-align:left; white-space:normal; }
.nt td.t{ font-weight:800; font-size:1.12rem; }
.nt tr.m td{ background:#fff4cf; }
.nt small{ display:block; font-weight:400; font-size:.72rem; color:#5c6470; }
.act{ display:inline-block; font-size:.7rem; font-weight:700; border:1px solid #1a7f4b; color:#1a7f4b; border-radius:3px; padding:0 4px; line-height:1.5; }
.nt tr.lo{ display:none; }
.js .nt tr.more{ display:none; }
.js .open .nt tr.more{ display:table-row; }
.onlym .nt tr{ display:none; }
.onlym .nt thead tr, .onlym .nt tr.m, .js .onlym .nt tr.m{ display:table-row; }
.morebtn{ display:block; margin:12px auto 0; }
.leg{ display:inline-block; width:1em; height:1em; vertical-align:-2px; border:1px solid var(--line); background:#fff4cf; }
@media (max-width:600px){ .tabs{ grid-template-columns:repeat(3,1fr); } .nt td, .nt th{ padding:7px 4px; } .nt td{ font-size:.92rem; } .nt small{ font-size:.66rem; } .nt td.t{ font-size:1.02rem; } }
'''

JS = '''
document.documentElement.classList.add("js");
const box = document.getElementById("cats"), only = document.getElementById("only");
const cats = [...box.querySelectorAll(".cat")], tabs = [...document.querySelectorAll(".tabs button")];
function show(k){
  if (!cats.some(c => c.id === k)) k = "h";
  cats.forEach(c => { c.hidden = c.id !== k; });
  tabs.forEach(b => b.setAttribute("aria-pressed", b.dataset.k === k));
  more();
}
function more(){
  box.classList.toggle("onlym", only.checked);
  cats.forEach(c => { c.querySelector(".morebtn").hidden = only.checked || c.classList.contains("open") || !c.querySelector("tr.more"); });
  box.querySelectorAll("td.rk").forEach(t => { t.textContent = only.checked ? t.dataset.m : t.dataset.a; });
}
tabs.forEach(b => b.onclick = () => { show(b.dataset.k); history.replaceState(null, "", "#" + b.dataset.k); });
box.querySelectorAll(".morebtn").forEach(b => b.onclick = () => { b.parentNode.classList.add("open"); more(); });
only.onchange = more;
window.addEventListener("hashchange", () => show(location.hash.slice(1)));
show(location.hash.slice(1));
'''


def main():
    if "--fetch" in sys.argv:
        fetch()
    R = ranking()
    link = links()
    P = lambda key, name: next(p for p in R[key] if norm(p["name"]) == norm(name))
    tab = lambda t: "".join(f'<button type="button" data-k="{k}" aria-pressed="false">{l}</button>' for k, l, _, tt, _, _ in CATS if tt == t)
    body = f'''<div class="td-banner"><h1>日米通算 <span class="nb">安打・本塁打・</span><span class="nb">勝利数ランキング</span></h1><p>日本（NPB）とメジャー（MLB）の成績を足した全12部門。{Y}年シーズン終了時点</p></div>
<div class="tl">打者</div><div class="tabs">{tab("bat")}</div>
<div class="tl">投手</div><div class="tabs">{tab("pit")}</div>
<label class="only"><input type="checkbox" id="only"> メジャー経験者だけで並べる</label>
<p class="note"><span class="leg"></span> 色つきはメジャーでの成績を足した選手です。</p>
<div id="cats">
{chr(10).join(table(k, l, R[k], link) for k, l, *_ in CATS)}
</div>'''
    i, a, d = P("h", "イチロー"), P("h", "張本勲"), P("hr", "大谷翔平")
    win = [p for p in R["w"] if p["m"] is not None and p["v"] >= 200]
    ow = P("w", "大谷翔平"); os_ = P("so", "大谷翔平"); g = P("gb", "イチロー"); mt = P("hr", "松井秀喜"); dv = P("so", "ダルビッシュ有"); sv = P("sv", "佐々木主浩")
    hld = P("hld", "平野佳寿")
    article = f'''<h2>日米通算の記録で分かること</h2>
<ul>
<li><b>安打</b>：1位はイチローの{i["v"]:,}本です。日本だけなら1位の張本勲（{a["v"]:,}本）を{i["v"] - a["v"]:,}本上回ります。</li>
<li><b>本塁打</b>：メジャー経験者の最多は松井秀喜の{mt["v"]}本で、全体では{mt["r"]}位です。大谷翔平は{d["v"]}本（日本{d["n"]}・メジャー{d["m"]}）で{d["r"]}位にいます。</li>
<li><b>勝利</b>：メジャーを経験した投手で日米通算200勝に届いたのは{len(win)}人です。{"・".join(f"{p['name']}（{p['v']}勝）" for p in win)}の順に並びます。</li>
<li><b>奪三振</b>：ダルビッシュ有が{dv["v"]:,}個で{dv["r"]}位に入ります。{dv["m"]:,}個はメジャーで奪ったものです。</li>
<li><b>セーブ</b>：佐々木主浩は日本で{sv["n"]}個、メジャーで{sv["m"]}個の計{sv["v"]}個で{sv["r"]}位です。</li>
<li><b>出場試合</b>：イチローの{g["v"]:,}試合が最多です。</li>
</ul>
<h2>集計のしかた</h2>
<ul>
<li>日本とメジャーの、レギュラーシーズンの成績だけを足しています。オープン戦・ポストシーズン・WBC・マイナーリーグは含みません。</li>
<li>打率は日米の安打の合計を打数の合計で割り、防御率は自責点と投球回の合計から計算し直しています。対象は、NPB公式の歴代記録と同じ4000打数以上・2000投球回以上を日米の合計に当てはめました。</li>
<li>日本のプロ野球に来た外国人選手は、日本での成績だけで並べています。来日する前後のメジャーでの成績は足していません。</li>
<li>順位は、NPB公式の歴代記録（上位40〜100位ほど）と比べて付けています。そこに届かない選手は「メジャー経験者だけで並べる」を選ぶと出てきます。</li>
</ul>
<h2>よくある質問</h2>
<p><strong>Q. 日米通算は公式の記録ですか？</strong><br>A. NPBもMLBも、相手のリーグの成績を自分の記録には数えません。日米通算は2つを足した参考の数字です。ただし名球会の入会条件（2000安打・200勝・250セーブ）では、日米通算が使われています。</p>
<p><strong>Q. 大谷翔平の日米通算の成績は？</strong><br>A. {Y}年シーズン終了時点で、打者として{P("h", "大谷翔平")["v"]:,}安打・{d["v"]}本塁打・{P("rbi", "大谷翔平")["v"]}打点・{P("sb", "大谷翔平")["v"]}盗塁、投手として{ow["v"]}勝・{os_["v"]:,}奪三振です。</p>
<p><strong>Q. 現役選手が次の節目に届くのはいつですか？</strong><br>A. <a href="/milestone/">記録達成カウントダウン</a>で、2000安打や200勝まであといくつかを確認できます。</p>
<p class="note">出典：日本の記録は<a href="https://npb.jp/bis/history/" rel="noopener" target="_blank">NPB公式の歴代最高記録</a>、メジャーの記録と、公式の一覧に載っていない選手の日本での記録はウィキペディア日本語版の各選手のページ（{Y}年シーズン終了時点の数字）です。</p>'''
    desc = (f"日米通算の歴代ランキング。安打は1位イチロー{i['v']:,}本、本塁打は大谷翔平{d['v']}本で{d['r']}位、奪三振はダルビッシュ有{dv['v']:,}個で{dv['r']}位。"
            "打点・盗塁・打率・セーブ・ホールド・防御率なども含む全12部門を日本とメジャーの内訳つきで並べました。")
    mkpage.make("nichibei", TITLE, desc, CSS, body, article, JS)
    return R


if __name__ == "__main__":
    import os
    os.chdir(ROOT)
    main()
