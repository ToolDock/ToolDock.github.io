import sys, re, json, html as H
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
S = __import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/"
src = open(S + "p_klist.py").read()
ns = {"__file__": S + "p_klist.py"}
exec(src[:src.index("def row(")], ns)          # B, P, D, ml, ek, SV, PV, norm
B, P, D, ml, ek = ns["B"], ns["P"], ns["D"], ns["ml"], ns["ek"]
G = json.load(open(S + "tokuno.json"))

def n(x): return x.replace("○", "〇").replace("×", "✕").replace("Ｋ", "K")
def sat(side, kind): return {n(a): v for a, v in D[("batter" if side == "b" else "pitcher") + kind]}
SAT = {s: {k: sat(s, k) for k in ["Kintoku", "Aoto", "Aka", "Midori"]} for s in "bp"}
GOLD = {"b": {t[0]: t for t in B}, "p": {t[0]: t for t in P}}
RED_EXTRA = {"ボール先行", "対ランナー"}
AKAAO = {"ポーカーフェイス", "フライボールピッチャー", "ゴロピッチャー", "荒れ球", "全開", "力配分"}   # 条件しだいで良くも悪くもはたらく（赤青特）
PITCHER_ONLY = {"ガソリンタンク"}
SCALE = {"対ピンチ": "main9", "対左打者": "main8", "打たれ強さ": "main9", "ノビ": "main8", "クイック": "alt8", "回復": "alt8",
         "ケガしにくさ": "alt8", "チャンス": "main8", "対左投手": "main8", "キャッチャー": "main8", "盗塁": "main8", "走塁": "alt8", "送球": "alt8"}
GRADE = {"main8": D["gradeMain8"], "alt8": D["gradeAlt8"], "main9": D["gradeMain9"]}

def clean(t):
    t = re.sub(r"^「[^」]+」の[上下]位版。", "", t)
    t = re.sub(r"(ミート|パワー)(\d)", r"\1+\2", t)
    t = re.sub(r"(?<=[0-9h%）])[、/](?=\s*(ミート|パワー|球速|コントロール|変化量|スタミナ消費量|走力))", "・", t)
    t = re.sub(r"、\s+", "、", t).replace("，", "、").replace(" ", "").strip()
    return t

def rel(t):
    m = re.match(r"^「([^」]+)」の(上|下)位版", t)
    return (m.group(1), m.group(2)) if m else None

def color(side, name):
    k = n(name)
    if name in GOLD[side]: return "kin"
    if name in AKAAO: return "akaao"
    if k in SAT[side]["Aka"] or name in RED_EXTRA: return "aka"
    if k in SAT[side]["Midori"]: return "mid"
    return "ao"

def satei(side, name, col):
    k = n(name)
    if "キラー" in name and name not in GOLD[side]: k = "〇〇キラー"
    for kind in ["Kintoku", "Aoto", "Aka", "Midori"]:
        if k in SAT[side][kind]: return SAT[side][kind][k]
    return None

def get_links(name):
    g = []
    if f'<tr id="{name}">' in ml or f'<tr id="{name}-' in ml: g.append(f'<a href="/kintoku/#{name}">マイライフ</a>')
    if f'id="kt-{name}"' in ek: g.append(f'<a href="/eikan-kintoku/#kt-{name}">栄冠ナイン</a>')
    return "・".join(g)

LBL = {"kin": "金特", "ao": "青特", "aka": "赤特", "akaao": "赤青特", "mid": "緑特"}
rows = []; ranked = {"b": [], "p": []}; count = {"b": {}, "p": {}}

def add_row(side, name, eff, relt, col, val, links="", vtxt=None):
    count[side][col] = count[side].get(col, 0) + 1
    v = vtxt if vtxt is not None else ("" if val is None else (f"+{val}" if val > 0 else str(val)))
    rid = f"{side}-{name}"
    h = (len(name) + 1) // 2
    nm = (f'<b class="ao">{H.escape(name[:h])}</b><b class="aka">{H.escape(name[h:])}</b>' if col == "akaao"
          else f'<b class="{col}">{H.escape(name)}</b>')
    rows.append(f'<tr id="{H.escape(rid)}" data-s="{side}" data-c="{col}" data-k="{H.escape(name + eff + relt)}">'
                f'<td class="kn">{nm}</td>'
                f'<td>{H.escape(eff)}</td><td class="rel">{relt}</td><td class="num">{v}</td><td class="get">{links}</td></tr>')

lower_of = {s: {t[1]: t[0] for t in (B if s == "b" else P)} for s in "bp"}
for g in G:
    if g["title"] == "国際大会(投手)": continue          # 国際大会は野手の特殊能力（投手が持っても査定に入らない）ので載せない
    sides = ["b", "p"] if g["side"] == "c" else [g["side"]]
    items = g["items"]
    if any(re.search(r"[A-G]$", nm) for nm, _ in items):       # ランクのある能力
        base = re.sub(r"[A-G]$", "", next(nm for nm, _ in items if re.search(r"[A-G]$", nm)))
        sc = GRADE[SCALE[base]]
        def rk_rows(side):
          trs = []
          for nm, eff in items:
            if side == "b" and nm in PITCHER_ONLY: continue
            m = re.search(r"([A-G])$", nm)
            if m: rk, col = m.group(1), ("ao" if m.group(1) in "ABC" else "" if m.group(1) == "D" else "aka")
            elif "上位版" in eff: rk, col = "S", "kin"
            else: rk, col = "H", "aka"
            val = sc.get(rk)
            v = "" if val is None else (f"+{val}" if val > 0 else str(val))
            if rk == "S": v += f'<small>Aから+{sc["S"] - sc["A"]}</small>'
            if rk in "SH": lab = f'<b class="{col}">{H.escape(nm)}</b><small>{"金特" if rk == "S" else "赤特"}</small>'
            else: lab = f'<b class="{col}">{rk}</b>' if col else rk
            trs.append(f'<tr><td class="rkl">{lab}</td><td>{H.escape(clean(eff))}</td><td class="num">{v}</td></tr>')
          return trs
        for side in sides:
            ranked[side].append(f'<div class="rk" data-s="{side}"><h3>{H.escape(base)}</h3><div class="table-scroll"><table class="kt rkt"><thead><tr><th>ランク</th><th>効果</th><th>査定</th></tr></thead><tbody>{"".join(rk_rows(side))}</tbody></table></div></div>')
        # 金特（Sの上）は一覧にも出す
        for nm, eff in items:
            if "上位版" in eff and not re.search(r"[A-G]$", nm):
                for side in sides:
                    if side == "b" and nm in PITCHER_ONLY: continue
                    gt = GOLD[side].get(nm)
                    add_row(side, nm, gt[2] if gt else clean(eff), f"もとの能力：{H.escape(base)}A", "kin", None,
                            get_links(nm) or '<span class="note">サクセスなど</span>',
                            vtxt=f'+{sc["S"]}<small>Aから+{sc["S"] - sc["A"]}</small>')
        continue
    if g["title"].startswith("チームキラー"):
        eff = clean(items[0][1]).replace("チームとの対戦時", "そのチームとの対戦時")
        for side in sides:
            add_row(side, "〇〇キラー（12球団）", eff, "ホークスキラー・巨人キラーなど、球団ごとにある", "ao", satei(side, "〇〇キラー", "ao"))
        continue
    for nm, eff in items:
        for side in sides:
            col = color(side, nm)
            r = rel(eff); relt = ""
            if col == "kin":
                gt = GOLD[side][nm]; e2 = gt[2]
                relt = f"もとの青特：{H.escape(gt[1])}" if gt[1] != "—" else ""
                links = get_links(nm) or '<span class="note">サクセスなど</span>'
            else:
                e2 = clean(eff); links = ""
                up = lower_of[side].get(nm) or lower_of[side].get(nm.replace("〇", "○")) or lower_of[side].get(nm.replace("○", "〇"))
                if up: relt = f'上位の金特：<a href="#{side}-{H.escape(up)}">{H.escape(up)}</a>'
                elif r and r[1] == "上": relt = f"「{H.escape(r[0])}」の上位"
                elif r and r[1] == "下": relt = f"「{H.escape(r[0])}」のさらに下"
            add_row(side, nm, e2, relt, col, satei(side, nm, col), links)

EXTRA_GREEN = {
 "b": [("強振多用", "コンピューターが操作するとき、強振で打つことが多い"), ("ミート多用", "コンピューターが操作するとき、ミート打ちが多い"),
       ("積極打法", "コンピューターが操作するとき、早いカウントから積極的に打っていく"), ("慎重打法", "コンピューターが操作するとき、球をよく見てじっくり打つ"),
       ("積極盗塁", "コンピューターが操作するとき、盗塁をよくねらう"), ("慎重盗塁", "コンピューターが操作するとき、盗塁をあまりねらわない"),
       ("積極走塁", "コンピューターが操作するとき、次の塁を積極的にねらう"), ("積極守備", "コンピューターが操作するとき、打球に積極的に飛びつく"),
       ("チームプレイ〇", "コンピューターが操作するとき、バントや進塁打など、チームのためのプレーをよくする"), ("チームプレイ✕", "コンピューターが操作するとき、チームのためのプレーをあまりしない"),
       ("フル出場", "途中で交代させられにくく、試合に出続ける")],
 "p": [("速球中心", "コンピューターが操作するとき、ストレートを中心に投げる"), ("変化球中心", "コンピューターが操作するとき、変化球を中心に投げる"),
       ("テンポ〇", "投げるテンポが速い"), ("投手位置左", "プレートの左寄り（一塁側）に立って投げる"), ("投手位置右", "プレートの右寄り（三塁側）に立って投げる")]}
for side, lst in EXTRA_GREEN.items():
    for nm, eff in lst:
        add_row(side, nm, eff, "", "mid", satei(side, nm, "mid"))

tot = {s: sum(count[s].values()) for s in "bp"}
TITLE = "【パワプロ2026】特殊能力一覧｜青特・金特・赤特・緑特の効果と査定、金特の取り方"
DESC = (f"パワプロ2026-2027の特殊能力一覧。青特・金特・赤特・赤青特・緑特を、野手{tot['b']}種・投手{tot['p']}種と、チャンスやノビなどランクのある能力のS〜Gまで、"
        "効果（発動条件と上がる数値）・査定値・金特の取り方つきでまとめました。名前や効果で検索・色で絞り込みできます。")
CSS = BASE_CSS + '''
.ktabs{ display:flex; border-bottom:2px solid var(--line); margin:0 0 12px; }
.ktabs button{ flex:1; padding:10px 6px; border:0; background:none; font:inherit; font-weight:700; color:#5c6470; cursor:pointer; border-bottom:3px solid transparent; margin-bottom:-2px; }
.ktabs button.on{ color:var(--c); border-bottom-color:var(--c); }
.kf{ display:flex; flex-wrap:wrap; gap:8px 10px; align-items:center; margin:0 0 10px; }
.kf input[type="search"]{ font:inherit; font-size:16px; padding:7px 9px; border:1px solid var(--line-input); border-radius:var(--r-ctl); flex:1 1 220px; min-width:0; }
.chips{ display:flex; flex-wrap:wrap; gap:6px; }
.chips button{ padding:5px 12px; border:1px solid var(--line-input); border-radius:99px; background:#fff; font:inherit; font-size:.86rem; font-weight:700; cursor:pointer; }
.chips button.on{ background:var(--ink); color:#fff; border-color:var(--ink); }
.kcount{ font-size:.85rem; color:#5c6470; margin:0 0 6px; }
table.kt{ width:100%; border-collapse:collapse; font-size:.9rem; }
table.kt th, table.kt td{ border:1px solid var(--line); padding:6px 8px; text-align:left; vertical-align:top; }
table.kt th{ background:var(--surface-2, #f4f4f2); white-space:nowrap; }
table.kt td.num, table.kt td.get{ white-space:nowrap; }
table.kt td.rel, table.kt td.get{ font-size:.84rem; }
table.kt tr:target td{ background:#fff7d6; }
.cb{ display:inline-block; font-size:.68rem; font-weight:800; padding:0 5px; margin-right:5px; border-radius:3px; color:#fff; vertical-align:2px; }
.cb.kin{ background:#b8860b; } .cb.ao{ background:#2563eb; } .cb.aka{ background:#dc2626; } .cb.mid{ background:#15803d; }
b.kin{ color:#a8740a; } b.ao{ color:#1d4ed8; } b.aka{ color:#b91c1c; } b.mid{ color:#15803d; }
.rk h3{ margin:18px 0 6px; font-size:1rem; }
.rks{ display:grid; grid-template-columns:repeat(auto-fit, minmax(380px, 1fr)); gap:0 18px; }
table.rkt th:nth-child(2){ width:auto; } table.rkt td.rkl{ text-align:center; white-space:nowrap; } table.rkt td.rkl small{ display:block; font-size:.7rem; color:#5c6470; }
table.kt.main th:nth-child(2){ width:44%; }
table.kt.main td.kn{ white-space:nowrap; }
@media (max-width:760px){
  .rks{ grid-template-columns:1fr; }
  table.kt.main thead{ display:none; }
  table.kt.main, table.kt.main tbody{ display:block; }
  table.kt.main tr{ display:grid; grid-template-columns:1fr auto; border:1px solid var(--line); border-top:0; padding:8px 10px; }
  table.kt.main tr:first-child{ border-top:1px solid var(--line); }
  table.kt.main tr[hidden]{ display:none; }
  table.kt.main td{ border:0; padding:0; }
  table.kt.main td.kn{ grid-column:1; font-size:1rem; }
  table.kt.main td.num{ grid-column:2; grid-row:1; font-size:.82rem; color:#5c6470; text-align:right; }
  table.kt.main td.num:not(:empty)::before{ content:"査定 "; }
  table.kt.main td:nth-child(2){ grid-column:1 / -1; margin:2px 0; }
  table.kt.main td.rel{ grid-column:1 / -1; color:#5c6470; }
  table.kt.main td.get{ grid-column:1 / -1; }
  table.kt.main td.get:not(:empty)::before{ content:"取り方："; color:#5c6470; }
}
table.kt td.num small{ display:block; font-size:.72rem; color:#5c6470; white-space:nowrap; }
'''
BODY = f'''<div class="td-banner">
    <h1>【パワプロ2026】特殊能力一覧（青特・金特・赤特・緑特）</h1>
    <p>パワプロ2026-2027の特殊能力を、野手{tot['b']}種・投手{tot['p']}種まとめました。効果（発動条件と上がる数値）・査定値・金特の取り方がひと目で分かります。チャンスやノビのようなランクのある能力は、S〜Gの効果を下の表にまとめています。</p>
</div>
<div class="ktabs" role="tablist"><button type="button" data-t="b" class="on">野手の特殊能力</button><button type="button" data-t="p">投手の特殊能力</button></div>
<div class="kf">
<input type="search" id="kq" placeholder="名前・効果で検索（例：チャンス、ストレート）" aria-label="検索">
<div class="chips" id="chips"><button type="button" data-c="" class="on">すべて</button><button type="button" data-c="kin">金特</button><button type="button" data-c="ao">青特</button><button type="button" data-c="aka">赤特</button><button type="button" data-c="akaao">赤青特</button><button type="button" data-c="mid">緑特</button></div>
</div>
<p class="kcount" id="kcount"></p>
<div class="table-scroll"><table class="kt main">
<thead><tr><th>特殊能力</th><th>効果</th><th>関係する特殊能力</th><th>査定</th><th>金特の取り方</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div>
<p class="note">名前の色は、金色が金特、青が青特、赤が赤特、緑が緑特です。前半が青・後半が赤のものは、条件しだいで良くも悪くもはたらく「赤青特」です。効果の数値は、攻略サイトや検証の情報を集めた推定値です。査定は能力査定シミュレーターで使っている値で、プラスほど査定が上がり、マイナスは下がります。</p>

<h2 id="rank">ランクのある能力（S〜G）の効果</h2>
<p>チャンス・ノビ・クイックなどは、ランクで効果が変わります。いちばん上（Aの上）が金特、いちばん下が赤特になるものもあります。Aから金特に上げると、査定は+15上がります。</p>
<div class="rks" id="rks">
{chr(10).join(ranked["b"] + ranked["p"])}
</div>
'''
ART = src[src.index("article = '''") + len("article = '''"):src.index("'''", src.index("article = '''") + 15)]
ART = ART.replace("<h2>金特とは</h2>", '''<h2>特殊能力の色の見方</h2>
<ul>
<li><strong>青特</strong>：プラスにはたらく特殊能力（例：パワーヒッター、キレ〇）</li>
<li><strong>金特</strong>：青特をさらに強くした金色の特殊能力（例：アーチスト、驚異の切れ味）</li>
<li><strong>赤特</strong>：マイナスにはたらく特殊能力（例：三振、一発）</li>
<li><strong>赤青特</strong>：条件しだいで良くも悪くもはたらく特殊能力（例：ポーカーフェイス、荒れ球、全開、力配分）。名前の前半を青、後半を赤で表しています</li>
<li><strong>緑特</strong>：プラスでもマイナスでもない、選手の性格のような特殊能力（例：人気者、選球眼、調子安定）</li>
</ul>
<p>査定ツールで自分の選手の☆を計算したいときは、<a href="/satei/">パワプロ能力査定シミュレーター</a>を使ってください。</p>
<h2>金特とは</h2>''')
SCRIPT = r'''
(function(){
  var cur = "b", col = "";
  try { var h = decodeURIComponent(location.hash.slice(1)); if (h.indexOf("p-") === 0) cur = "p"; } catch(e){}
  var rows = [].slice.call(document.querySelectorAll("table.kt.main tbody tr"));
  var rks = [].slice.call(document.querySelectorAll(".rk"));
  var q = document.getElementById("kq");
  function apply(){
    var s = q.value.trim(), n = 0;
    rows.forEach(function(r){
      var ok = r.dataset.s === cur && (!col || r.dataset.c === col) && (!s || r.dataset.k.indexOf(s) >= 0);
      r.hidden = !ok; if (ok) n++;
    });
    rks.forEach(function(d){ d.hidden = d.dataset.s !== cur || (s && d.textContent.indexOf(s) < 0); });
    document.getElementById("kcount").textContent = n + "件";
    document.querySelectorAll(".ktabs button").forEach(function(b){ b.classList.toggle("on", b.dataset.t === cur); });
    document.querySelectorAll("#chips button").forEach(function(b){ b.classList.toggle("on", b.dataset.c === col); });
  }
  document.querySelectorAll(".ktabs button").forEach(function(b){ b.addEventListener("click", function(){ cur = b.dataset.t; apply(); }); });
  document.querySelectorAll("#chips button").forEach(function(b){ b.addEventListener("click", function(){ col = b.dataset.c; apply(); }); });
  q.addEventListener("input", apply);
  apply();
})();
'''
make("kintoku-list", TITLE, DESC, CSS, BODY, ART, SCRIPT)
print(tot, count)
