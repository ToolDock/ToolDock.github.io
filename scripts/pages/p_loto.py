"""ロト7・ロト6・ナンバーズ・ビンゴ5 の専用ページを、バレンタインジャンボのページを型にして作る"""
import re, json, html
from pathlib import Path
R = Path(".")
SRC = (R / "valentine-jumbo/index.html").read_text()

# sim.js と同じ数字（当せん金は理論値）
G = {
 "loto7": dict(name="ロト7", price=300, total=10295472, tiers=[("1等",700000000,1),("2等",6077700,14),("3等",500000,196),("4等",6500,9135),("5等",1400,142100),("6等",1000,242550)]),
 "loto6": dict(name="ロト6", price=200, total=6096454, tiers=[("1等",200000000,1),("2等",10000000,6),("3等",300000,216),("4等",6800,9990),("5等",1000,155400)]),
 "miniloto": dict(name="ミニロト", price=200, total=169911, tiers=[("1等",10000000,1),("2等",150000,5),("3等",10000,125),("4等",1000,3250)]),
 "bingo5": dict(name="ビンゴ5", price=200, total=390625, tiers=[("1等（8ライン）",5556200,1),("2等（6ライン）",300000,16),("3等（5ライン）",45000,48),("4等（4ライン）",18200,192),("5等（3ライン）",2500,1248),("6等（2ライン）",700,6656),("7等（1ライン）",200,56832)]),
 "numbers4-st": dict(name="ナンバーズ4（ストレート）", price=200, total=10000, tiers=[("ストレート",900000,1)]),
 "numbers4-box": dict(name="ナンバーズ4（ボックス）", price=200, total=10000, tiers=[("ボックス",37500,24)]),
 "numbers3-st": dict(name="ナンバーズ3（ストレート）", price=200, total=1000, tiers=[("ストレート",90000,1)]),
 "numbers3-box": dict(name="ナンバーズ3（ボックス）", price=200, total=1000, tiers=[("ボックス",15000,6)]),
}
def c(n): return f"{n:,}"
def man(n):
    if n >= 100000000 and n % 100000000 == 0: return f"{n//100000000}億円"
    if n >= 10000 and n % 10000 == 0: return f"{c(n//10000)}万円"
    return f"{c(n)}円"
def odds(per, total):
    x = total / per
    return f"{c(round(x))}分の1" if x >= 10 else f"{x:.1f}分の1"
def ev(g):
    return sum(p*n for _, p, n in g["tiers"]) / g["total"]
def tier_table(ids):
    rows = []
    for gid in ids:
        g = G[gid]
        for nm, p, n in g["tiers"]:
            rows.append(f'<tr><td>{g["name"] if len(ids)>1 else ""}{" " if len(ids)>1 else ""}{nm}</td><td class="num">{man(p)}</td><td class="num">{odds(n, g["total"])}</td></tr>')
    return '<div class="table-scroll"><table>\n<thead><tr><th>等級</th><th>当せん金（理論値）</th><th>確率</th></tr></thead>\n<tbody>\n' + "\n".join(rows) + "\n</tbody></table></div>"
def anyhit(g, k, upto):
    """k口買って、upto等までのどれかが1つ以上当たる確率"""
    q = sum(n for _, _, n in g["tiers"][:upto]) / g["total"]
    return 1 - (1 - q) ** k
def pct(x):
    if x >= 0.9995: return "99.9%以上"
    if x >= 0.01: return f"{x*100:.1f}%"
    if x >= 0.0001: return f"{x*100:.2f}%"
    return f"{x*100:.4f}%"
def buy_table(g, ks, cols):
    head = "".join(f"<th>{lbl}</th>" for lbl, _ in cols)
    rows = []
    for k in ks:
        rows.append(f'<tr><td>{c(k)}口</td><td class="num">{man(k*g["price"]) if k*g["price"]>=10000 else c(k*g["price"])+"円"}</td>' + "".join(f'<td class="num">{pct(anyhit(g,k,u))}</td>' for _, u in cols) + "</tr>")
    return f'<div class="table-scroll"><table>\n<thead><tr><th>買う口数</th><th>金額</th>{head}</tr></thead>\n<tbody>\n' + "\n".join(rows) + "\n</tbody></table></div>"
def faq_html(faq):
    return "".join(f"    <p><strong>Q. {q}</strong><br>\n    A. {a}</p>\n\n" for q, a in faq)
def faq_ld(faq):
    return json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub(r"<[^>]+>","",a)}} for q,a in faq]}, ensure_ascii=False)

def top_block(nm, price, rows, anyrow, top1, k0=10):
    """ページのいちばん上に置く、確率の表と「○口買うと当たる確率」の計算。
    rows は (等級, 条件, 当せん金, 当たる組み合わせ, 全部の組み合わせ)、top1 は「何年に1回」の文に出す当たりの名前（1行目）"""
    tr = []
    for t, h, p, n, tot in rows:
        tr.append(f'<tr data-n="{n}" data-total="{tot}"><th scope="row">{t}<small>{h}</small></th><td>{man(p)}</td><td>{odds(n, tot)}</td><td class="pb">{pct(1 - (1 - n / tot) ** k0)}</td></tr>')
    if anyrow:
        n, tot = sum(r[3] for r in rows), rows[0][4]
        tr.append(f'<tr class="any" data-n="{n}" data-total="{tot}"><th scope="row">どれか</th><td>-</td><td>{odds(n, tot)}</td><td class="pb">{pct(1 - (1 - n / tot) ** k0)}</td></tr>')
    chips = "".join(f'<button type="button" data-k="{k}">{c(k)}口</button>' for k in [1, 10, 50, 100, 1000])
    return f"""<div class="odds" id="odds">
    <h2>{nm}の当せん確率（1口{price}円）</h2>
    <div class="ok-row"><label for="oddsK">買う口数</label><input type="number" id="oddsK" min="1" max="10000000" step="1" value="{k0}" inputmode="numeric">口 <span id="oddsYen">＝ {c(k0*price)}円</span></div>
    <div class="ok-chips">{chips}</div>
    <table class="odds-t" data-price="{price}" data-top="{top1}">
    <thead><tr><th>等級</th><th>当せん金</th><th>1口の確率</th><th><span id="oddsH">{c(k0)}口</span>なら</th></tr></thead>
    <tbody>
    """ + "\n    ".join(tr) + f"""
    </tbody></table>
    <p class="ok-note"><span id="oddsWeek"></span><br>当せん金は理論値で、実際は回ごとに変わります。</p>
    <p class="nen-link"><a href="#sim"><strong>{nm}を買ってみる（シミュレーター）↓</strong></a></p>
</div>"""
def tiers_block(gid, how):
    g = G[gid]
    return top_block(g["name"], g["price"], [(t.split("（")[0], h, p, n, g["total"]) for (t, p, n), h in zip(g["tiers"], how)], True, "1等")

TOP_CSS = """
    /* 上の確率の表（p_loto.py の top_block） */
    .odds h2{ margin:0 0 10px; padding:0; border:0; font-size:1.15rem; }
    .ok-row{ display:flex; flex-wrap:wrap; align-items:center; gap:4px 8px; font-weight:700; } .ok-row input{ width:110px; padding:7px 9px; font:inherit; font-size:16px; text-align:right; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; }
    .ok-chips{ display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 10px; } .ok-chips button{ padding:5px 11px; border:1px solid var(--line-input); border-radius:99px; background:#fff; color:var(--ink); font:inherit; font-size:.88rem; cursor:pointer; }
    .odds-t{ width:100%; border-collapse:collapse; font-size:.95rem; } .odds-t th, .odds-t td{ border:1px solid var(--line); padding:7px 6px; text-align:right; white-space:nowrap; } .odds-t thead th{ text-align:center; font-size:.82rem; line-height:1.4; white-space:normal; background:#f4f4f2; } .odds-t tbody th{ text-align:left; white-space:nowrap; } .odds-t small{ display:block; font-weight:400; font-size:.74rem; color:#5c6470; }
    .odds-t .pb{ font-weight:800; color:var(--c); } .odds-t .any th, .odds-t .any td{ background:#fbf6ef; }
    .ok-note{ margin:8px 0 14px; font-size:.88rem; color:#5c6470; }
    #sim{ scroll-margin-top:12px; margin:26px 0 12px; padding:18px 0 0; border:0; border-top:2px solid var(--line); font-size:1.15rem; }
    @media (max-width:420px){ .odds-t{ font-size:.82rem; } .odds-t th, .odds-t td{ padding:7px 4px; } .odds-t small{ font-size:.68rem; } }
    @media (max-width:374px){ .odds-t th, .odds-t td, .odds-t tbody th{ white-space:normal; } }
"""
TOP_JS = """<script>
/* 上の表：買う口数を変えると、等級ごとの当たる確率を計算し直す */
(function () {
    "use strict";
    var $ = function (id) { return document.getElementById(id); }, tb = document.querySelector(".odds-t"), price = Number(tb.dataset.price);
    var f = function (n) { return n.toLocaleString("ja-JP"); };
    function pct(x) { return x >= 0.9995 ? "99.9%以上" : x >= 0.01 ? (x * 100).toFixed(1) + "%" : x >= 0.0001 ? (x * 100).toFixed(2) + "%" : x >= 0.0000005 ? (x * 100).toFixed(4) + "%" : (x * 100).toFixed(5) + "%"; }
    function yen(n) { var o = Math.floor(n / 1e8), m = Math.floor(n % 1e8 / 1e4), r = n % 1e4; return (o ? f(o) + "億" : "") + (m ? f(m) + "万" : "") + (r || !n ? f(r) : "") + "円"; }
    function hit(r, k) { return -Math.expm1(k * Math.log1p(-Number(r.dataset.n) / Number(r.dataset.total))); }
    function go() {
        var k = Math.min(1e7, Math.max(1, Math.floor(Number($("oddsK").value)) || 1));
        $("oddsH").textContent = f(k) + "口"; $("oddsYen").textContent = "＝ " + yen(k * price);
        tb.querySelectorAll("tr[data-n]").forEach(function (r) { r.querySelector(".pb").textContent = pct(hit(r, k)); });
        var r1 = tb.querySelector("tr[data-n]"), w = WEEKLY, y = Number(r1.dataset.total) / Number(r1.dataset.n) / (k * w * 52);
        $("oddsWeek").textContent = "毎回の抽せん（週" + w + "回）で" + f(k) + "口ずつ買うと、" + tb.dataset.top + "が当たるのは平均で" + (y >= 1 ? "約" + (y >= 10 ? f(Math.round(y)) : y.toFixed(1)) + "年に1回です。" : "1年に約" + f(Math.round(1 / y)) + "回です。");
    }
    $("oddsK").addEventListener("input", go);
    document.querySelectorAll(".ok-chips button").forEach(function (b) { b.addEventListener("click", function () { $("oddsK").value = b.dataset.k; go(); }); });
    go();
})();
</script>
"""

PAGES = []

g = G["loto7"]
PAGES.append(dict(id="loto7", only=["loto7"],
 title="ロト7の確率・買ってみたシミュレーター｜1等〜6等の当せん確率・期待値、何口買えば当たる？",
 top=tiers_block("loto7", ["7個一致", "6個＋ボーナス", "6個一致", "5個一致", "4個一致", "3個＋ボーナス"]), weekly=1,
 desc=f"ロト7の当せん確率は、1等が1,029万5,472分の1、6等が42分の1、何か当たるのは26分の1。買う口数を入れると、等級ごとの当たる確率を計算します。期待値（1口300円で約{round(ev(g))}円）、確率の計算方法、好きな口数で買ってみたつもりになれるシミュレーターも。",
 h1="ロト7の確率・買ってみたシミュレーター", lead="ロト7の1等から6等までの当せん確率と、買う口数ごとの当たる確率が分かります。下のシミュレーターでは、実際の確率どおりに抽せんを試せます。",
 body=f'''
    <h2>確率の計算方法</h2>
    <p>37個の数字から7個を選ぶ組み合わせは、<strong>1,029万5,472通り</strong>あります。1等はそのうちの1通りだけです。ほかの等級は、「当たる組み合わせの数」を1,029万5,472通りで割って求めます。</p>
    <div class="table-scroll"><table>
    <thead><tr><th>等級</th><th>当たる条件</th><th>当たる組み合わせの数</th></tr></thead>
    <tbody>
    <tr><td>1等</td><td>本数字7個が一致</td><td class="num">1通り</td></tr>
    <tr><td>2等</td><td>本数字6個とボーナス数字1個が一致</td><td class="num">7 × 2 ＝ 14通り</td></tr>
    <tr><td>3等</td><td>本数字6個が一致</td><td class="num">7 × 28 ＝ 196通り</td></tr>
    <tr><td>4等</td><td>本数字5個が一致</td><td class="num">21 × 435 ＝ 9,135通り</td></tr>
    <tr><td>5等</td><td>本数字4個が一致</td><td class="num">35 × 4,060 ＝ 14万2,100通り</td></tr>
    <tr><td>6等</td><td>本数字3個とボーナス数字1個か2個が一致</td><td class="num">35 × 6,930 ＝ 24万2,550通り</td></tr>
    </tbody></table></div>
    <p>1等から6等までを合わせると39万3,996通りで、<strong>約26分の1（3.8%）</strong>で何かが当たります。</p>

    <h2 id="rule">ロト7のルールと抽せん日</h2>
    <ul>
        <li>1〜37の数字から、異なる<strong>7個</strong>を選びます。1口<strong>300円</strong>です。</li>
        <li>抽せんは<strong>毎週金曜日</strong>。本数字7個とボーナス数字2個が選ばれます。</li>
        <li>1等は本数字7個がすべて一致。2等は6個とボーナス数字1個、3等は6個が一致、と続きます（6等まで）。</li>
    </ul>

    <h2>シミュレーターの使い方</h2>
    <p>買う口数を入れて「抽せんする」を押します。数字は自動で選んだ扱いです。1口300円で、最大1,000万口まで試せます。</p>

    <h2>当せん金と確率</h2>
    {tier_table(["loto7"])}
    <p class="note">当せん金は理論値です。実際の金額は、その回の売り上げと当せん口数で決まります。</p>

    <h2>何口買えば当たる？</h2>
    {buy_table(g, [1,10,50,100,1000], [("6等以上",6),("4等以上",4),("3等以上",3)])}
    <p>
        6等（1,000円）以上なら、10口（3,000円）で約3割、100口（3万円）ならほぼ確実に当たります。
        ただし1等は1,029万5,472分の1なので、1,000口（30万円）買っても当たる確率は約0.01%です。
    </p>

    <h2>期待値と回収率</h2>
    <p>
        理論値の当せん金で計算すると、1口300円に対して戻ってくる平均は<strong>約{round(ev(g))}円</strong>（回収率 約{round(ev(g)/g["price"]*100)}%）です。
        買う口数を増やしても回収率は上がりません。楽しみの代金として、無理のない口数にしておきましょう。
    </p>

    <h2>キャリーオーバーとは</h2>
    <p>
        1等が出なかった回や、1等の当せん金が上限に届かなかった回は、その分が次の回の1等に繰り越されます（キャリーオーバー）。
        キャリーオーバーがあると、1等の当せん金は<strong>最高10億円</strong>まで増えます。当たる確率は変わりません。
    </p>
''',
 faq=[("ロト7で何か当たる確率は？","1等から6等までのどれかが当たる確率は、1口で約26分の1（3.8%）です。いちばん多いのは6等（1,000円）です。"),
      ("ロト7の1等が当たる確率は？","1,029万5,472分の1です。1〜37から選んだ7個が、本数字7個とすべて一致したときに当たります。"),
      ("ロト7の抽せん日はいつですか？","毎週金曜日です。"),
      ("ロト7の1等の最高額はいくらですか？","キャリーオーバーがあるとき、最高10億円です。"),
      ("ロト6とロト7はどちらが当たりやすいですか？","1等の確率はロト6が609万6,454分の1、ロト7が1,029万5,472分の1で、ロト6のほうが当たりやすいです。1口の値段はロト6が200円、ロト7が300円です。")],
 links=[("loto6","ロト6シミュレーター"),("numbers","ナンバーズシミュレーター"),("bingo5","ビンゴ5シミュレーター")]))

g = G["loto6"]
PAGES.append(dict(id="loto6", only=["loto6","miniloto"],
 title="ロト6の確率・買ってみたシミュレーター｜1等〜5等の当せん確率・期待値、何口買えば当たる？",
 top=tiers_block("loto6", ["6個一致", "5個＋ボーナス", "5個一致", "4個一致", "3個一致"]), weekly=2,
 desc=f"ロト6の当せん確率は、1等が609万6,454分の1、5等が39分の1、何か当たるのは37分の1。買う口数を入れると、等級ごとの当たる確率を計算します。期待値（1口200円で約{round(ev(g))}円）、確率の計算方法、好きな口数で抽せんできるシミュレーターも。",
 h1="ロト6の確率・買ってみたシミュレーター", lead="ロト6の1等から5等までの当せん確率と、買う口数ごとの当たる確率が分かります。下のシミュレーターでは、実際の確率どおりに抽せんを試せます（ミニロトも）。",
 body=f"""
    <h2>ロト6の確率の計算方法</h2>
    <p>43個の数字から6個を選ぶ組み合わせは、<strong>609万6,454通り</strong>あります。1等はそのうちの1通りだけなので、確率は609万6,454分の1です。</p>
    <p>ほかの等級は、「当たる組み合わせの数」を609万6,454通りで割って求めます。</p>
    <div class="table-scroll"><table>
    <thead><tr><th>等級</th><th>当たる条件</th><th>当たる組み合わせの数</th><th>確率</th></tr></thead>
    <tbody>
    """ + "\n    ".join(f'<tr><td>{t}</td><td>{h}</td><td class="num">{w}</td><td class="num">{odds(n, g["total"])}</td></tr>' for (t, _, n), h, w in zip(g["tiers"], ["本数字6個が一致", "本数字5個とボーナス数字が一致", "本数字5個が一致", "本数字4個が一致", "本数字3個が一致"], ["1通り", "6通り", "6 × 36 ＝ 216通り", "15 × 666 ＝ 9,990通り", "20 × 7,770 ＝ 15万5,400通り"])) + f"""
    </tbody></table></div>
    <p>たとえば5等は、当たり数字6個から3個を選ぶ20通りと、はずれの37個から3個を選ぶ7,770通りをかけた、15万5,400通りです。1等から5等までを合わせると16万5,613通りで、<strong>約37分の1（2.7%）</strong>で何かが当たります。</p>

    <h2 id="rule">ロト6のルールと抽せん日</h2>
    <ul>
        <li>1〜43の数字から、異なる<strong>6個</strong>を選びます。1口<strong>200円</strong>です。</li>
        <li>抽せんは<strong>毎週月曜日と木曜日</strong>。本数字6個とボーナス数字1個が選ばれます。</li>
        <li>1等は本数字6個がすべて一致。2等は5個とボーナス数字、3等は5個が一致、と続きます（5等まで）。</li>
        <li>ミニロトは1〜31から5個を選び、1口200円、抽せんは毎週火曜日です。</li>
    </ul>

    <h2>シミュレーターの使い方</h2>
    <p>宝くじの欄で「ロト6」か「ミニロト」を選び、買う口数を入れて「抽せんする」を押します。数字は自動で選んだ扱いです。最大1,000万口まで試せます。</p>

    <h2>当せん金と確率</h2>
    {tier_table(["loto6","miniloto"])}
    <p class="note">当せん金は理論値です。実際の金額は、その回の売り上げと当せん口数で決まります。</p>

    <h2>何口買えば当たる？（ロト6）</h2>
    {buy_table(g, [1,10,50,100,1000], [("5等以上",5),("4等以上",4),("3等以上",3)])}
    <p>
        5等（1,000円）は3個一致で当たり、10口（2,000円）買えば2割を少し超える確率で当たります。
        1等は609万6,454分の1なので、1,000口（20万円）買っても当たる確率は約0.02%です。
    </p>

    <h2>期待値と回収率</h2>
    <p>
        理論値の当せん金で計算すると、ロト6は1口200円に対して戻ってくる平均は<strong>約{round(ev(g))}円</strong>（回収率 約{round(ev(g)/g["price"]*100)}%）、
        ミニロトは約{round(ev(G["miniloto"]))}円（約{round(ev(G["miniloto"])/200*100)}%）です。買う口数を増やしても回収率は上がりません。
    </p>

    <h2>キャリーオーバーとは</h2>
    <p>
        1等が出なかった回などは、その分が次の回の1等に繰り越されます（キャリーオーバー）。
        キャリーオーバーがあると、ロト6の1等は<strong>最高6億円</strong>まで増えます。当たる確率は変わりません。
    </p>
""",
 faq=[("ロト6で何か当たる確率は？","1等から5等までのどれかが当たる確率は、1口で約37分の1（2.7%）です。そのほとんどは5等（1,000円）です。"),
      ("ロト6を100口買うと、当たる確率は？",f"100口（2万円）買うと、どれかが当たる確率は約{pct(anyhit(g,100,5))}です。4等（6,800円）以上なら約{pct(anyhit(g,100,4))}、1等なら約0.0016%です。"),
      ("ロト6の1等が当たる確率は？","609万6,454分の1です。1〜43から選んだ6個が、本数字6個とすべて一致したときに当たります。"),
      ("ロト6の抽せん日はいつですか？","毎週月曜日と木曜日です。"),
      ("ロト6の1等の最高額はいくらですか？","キャリーオーバーがあるとき、最高6億円です。理論値は2億円です。"),
      ("ミニロトの1等の確率は？","16万9,911分の1です。1〜31から5個を選び、1口200円、抽せんは毎週火曜日です。")],
 links=[("loto7","ロト7シミュレーター"),("numbers","ナンバーズシミュレーター"),("bingo5","ビンゴ5シミュレーター")]))

g4 = G["numbers4-st"]; g3 = G["numbers3-st"]
PAGES.append(dict(id="numbers", only=["numbers4-st","numbers4-box","numbers3-st","numbers3-box"],
 title="ナンバーズの確率・買ってみたシミュレーター｜ナンバーズ3・4のストレート・ボックスの当せん確率・期待値",
 top=top_block("ナンバーズ", 200, [("N4 ストレート", "並び順も一致", 900000, 1, 10000), ("N4 ボックス", "並び順は自由", 37500, 24, 10000), ("N3 ストレート", "並び順も一致", 90000, 1, 1000), ("N3 ボックス", "並び順は自由", 15000, 6, 1000)], False, "ナンバーズ4のストレート"), weekly=5,
 desc="ナンバーズの当せん確率は、ナンバーズ4のストレートが1万分の1・ボックスが417分の1、ナンバーズ3のストレートが1,000分の1・ボックスが167分の1。買う口数を入れると当たる確率を計算します。期待値と、好きな口数で買ってみたつもりになれるシミュレーターも。",
 h1="ナンバーズの確率・買ってみたシミュレーター", lead="ナンバーズ4・ナンバーズ3のストレートとボックスの当せん確率と、買う口数ごとの当たる確率が分かります。下のシミュレーターでは、実際の確率どおりに抽せんを試せます。",
 body=f'''
    <h2>確率の計算方法</h2>
    <p>表の「N4」はナンバーズ4、「N3」はナンバーズ3です。</p>
    <ul>
        <li><strong>ナンバーズ4のストレート</strong>：0000〜9999の1万通りのうち1通りなので、1万分の1です。</li>
        <li><strong>ナンバーズ4のボックス</strong>：4つとも違う数字なら、並べ方は 4 × 3 × 2 × 1 ＝ 24通り。1万通りのうち24通りなので、約417分の1です。</li>
        <li><strong>ナンバーズ3のストレート</strong>：000〜999の1,000通りのうち1通りなので、1,000分の1です。</li>
        <li><strong>ナンバーズ3のボックス</strong>：3つとも違う数字なら、並べ方は 3 × 2 × 1 ＝ 6通り。約167分の1です。</li>
    </ul>

    <h2 id="rule">ナンバーズのルールと抽せん日</h2>
    <ul>
        <li>ナンバーズ4は0000〜9999の4桁、ナンバーズ3は000〜999の3桁の数字を選びます。1口<strong>200円</strong>です。</li>
        <li>抽せんは<strong>平日の毎日（月〜金曜日）</strong>です。</li>
        <li><strong>ストレート</strong>は、数字と並び順がどちらも一致で当たり。<strong>ボックス</strong>は、並び順は問わず数字の組み合わせが一致で当たりです。</li>
        <li>ストレートとボックスを半分ずつ買う「セット」、ナンバーズ3の下2桁を当てる「ミニ」もあります。</li>
    </ul>

    <h2>シミュレーターの使い方</h2>
    <p>宝くじの欄で、ナンバーズ4かナンバーズ3と、ストレートかボックスを選びます。買う口数を入れて「抽せんする」を押してください。</p>

    <h2>当せん金と確率</h2>
    {tier_table(["numbers4-st","numbers4-box","numbers3-st","numbers3-box"])}
    <p class="note">当せん金は理論値です。ボックスは、選んだ数字がすべて違う場合（ナンバーズ4は24通り、ナンバーズ3は6通り）の値です。同じ数字が入ると、当たる並びが減るぶん当せん金が上がります。</p>

    <h2>何口買えば当たる？</h2>
    <p>
        毎回1口ずつ買い続けたとき、1回は当たる確率です（違う数字を毎回選んだ場合も、同じ数字で買い続けた場合も同じです）。
    </p>
    <div class="table-scroll"><table>
    <thead><tr><th>買う回数</th><th>金額</th><th>ナンバーズ3 ストレート</th><th>ナンバーズ3 ボックス</th><th>ナンバーズ4 ストレート</th><th>ナンバーズ4 ボックス</th></tr></thead>
    <tbody>
    ''' + "\n".join(f'<tr><td>{c(k)}回</td><td class="num">{man(k*200) if k*200>=10000 else c(k*200)+"円"}</td>' + "".join(f'<td class="num">{pct(1-(1-n/t)**k)}</td>' for n,t in [(1,1000),(6,1000),(1,10000),(24,10000)]) + "</tr>" for k in [10,100,500,1000]) + f'''
    </tbody></table></div>

    <h2>期待値と回収率</h2>
    <p>
        理論値で計算すると、どの買い方でも1口200円に対して戻ってくる平均は<strong>約{round(ev(g4))}円</strong>（回収率 約{round(ev(g4)/200*100)}%）です。
        ストレートは当たりにくいぶん当せん金が高く、ボックスは当たりやすいぶん当せん金が低くなっていて、期待値はほぼ同じです。
    </p>
''',
 faq=[("ナンバーズ4のストレートが当たる確率は？","1万分の1です。ナンバーズ3のストレートは1,000分の1です。"),
      ("ストレートとボックスの違いは？","ストレートは数字と並び順がどちらも一致で当たり、ボックスは並び順を問わず数字の組み合わせが一致で当たりです。ボックスは当たりやすいぶん、当せん金が低くなります。"),
      ("ナンバーズの抽せん日はいつですか？","平日の毎日（月曜日〜金曜日）です。"),
      ("ナンバーズのボックスで当たる確率は？","4つとも違う数字を選んだ場合、ナンバーズ4のボックスは約417分の1（24通り）、ナンバーズ3のボックスは約167分の1（6通り）です。")],
 links=[("loto6","ロト6シミュレーター"),("loto7","ロト7シミュレーター"),("bingo5","ビンゴ5シミュレーター")]))

g = G["bingo5"]
PAGES.append(dict(id="bingo5", only=["bingo5"],
 title="ビンゴ5の確率・買ってみたシミュレーター｜1等〜7等の当せん確率一覧・期待値、何口買えば当たる？",
 top=tiers_block("bingo5", ["8ライン", "6ライン", "5ライン", "4ライン", "3ライン", "2ライン", "1ライン"]), weekly=1,
 desc=f"ビンゴ5の当せん確率は、1等（8ライン）が39万625分の1、7等（1ライン）が6.9分の1、何か当たるのは6分の1。買う口数を入れると、等級ごとの当たる確率を計算します。期待値（1口200円で約{round(ev(g))}円）と、好きな口数で買ってみたつもりになれるシミュレーターも。",
 h1="ビンゴ5の確率・買ってみたシミュレーター", lead="ビンゴ5の1等から7等までの当せん確率と、買う口数ごとの当たる確率が分かります。下のシミュレーターでは、実際の確率どおりに抽せんを試せます。",
 body=f'''
    <h2>確率の計算方法</h2>
    <p>8つのマスそれぞれに5つの数字があるので、数字の選び方は 5を8回かけた<strong>39万625通り</strong>です。8マス全部が当たるのは1通りだけなので、1等の確率は39万625分の1です。</p>
    <p>ほかの等級は、「その本数のラインがそろう当たり方」が何通りあるかを数えて、39万625通りで割ります。7等（1ライン）は5万6,832通りで約6.9分の1、1等から7等までを合わせると6万4,993通りで、<strong>約6分の1（16.6%）</strong>で何かが当たります。</p>

    <h2 id="rule">ビンゴ5のルールと抽せん日</h2>
    <ul>
        <li>3×3のマスのうち、真ん中（FREE）を除く<strong>8マス</strong>に、それぞれ決まった5つの数字から1つずつ選びます。1口<strong>200円</strong>です。</li>
        <li>抽せんは<strong>毎週水曜日</strong>。8マスそれぞれの当せん数字が選ばれます。</li>
        <li>当たったマスでそろった縦・横・ななめの<strong>ライン数</strong>で等級が決まります。8ラインそろえば1等です。</li>
    </ul>

    <h2>シミュレーターの使い方</h2>
    <p>買う口数を入れて「抽せんする」を押します。数字は自動で選んだ扱いです。1口200円で、最大1,000万口まで試せます。</p>

    <h2>当せん金と確率</h2>
    {tier_table(["bingo5"])}
    <p class="note">当せん金は理論値です。実際の金額は、その回の売り上げと当せん口数で決まります。</p>

    <h2>何口買えば当たる？</h2>
    {buy_table(g, [1,10,50,100,1000], [("7等以上",7),("5等以上",5),("3等以上",3)])}
    <p>
        7等（1ライン・200円）以上は、1口でも約{pct(anyhit(g,1,7))}の確率で当たります。
        1等は39万625分の1なので、ロト6やロト7よりはずっと当たりやすいくじです。
    </p>

    <h2>期待値と回収率</h2>
    <p>
        理論値の当せん金で計算すると、1口200円に対して戻ってくる平均は<strong>約{round(ev(g))}円</strong>（回収率 約{round(ev(g)/g["price"]*100)}%）です。
        買う口数を増やしても回収率は上がりません。
    </p>
''',
 faq=[("ビンゴ5の1等が当たる確率は？","39万625分の1です。8マスの数字がすべて当たり、8ラインそろったときに1等になります。"),
      ("ビンゴ5の抽せん日はいつですか？","毎週水曜日です。"),
      ("ビンゴ5で何か当たる確率は？","1ライン以上そろって7等以上が当たる確率は、1口で約" + pct(anyhit(g,1,7)) + "です。")],
 links=[("loto6","ロト6シミュレーター"),("loto7","ロト7シミュレーター"),("numbers","ナンバーズシミュレーター")]))

NOTE = '''
    <h2>注意</h2>
    <ul>
        <li>結果は確率どおりに作った架空の抽せんです。実際の当せん番号とは関係ありません。</li>
        <li>当せん金は理論値です。実際の当せん金は回ごとに変わります。</li>
        <li>数字選択式の宝くじの当せん金も、宝くじと同じく非課税です。</li>
    </ul>
'''

for P in PAGES:
    s = SRC
    pid = P["id"]
    def sub(pat, rep, flags=0):
        global s
        n = re.subn(pat, lambda m: rep, s, count=1, flags=flags)
        assert n[1] == 1, (pid, pat); s = n[0]
    sub(r"<title>.*?</title>", f"<title>{P['title']} - ToolDock</title>")
    sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(P["desc"])}">')
    sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://tooldock.github.io/{pid}/">')
    sub(r'const CURRENT_TOOL = "valentine-jumbo";', f'const CURRENT_TOOL = "{pid}";')
    sub(r"<h1>.*?</h1>", f"<h1>{P['h1']}</h1>")
    s = re.sub(r'<meta name="keywords" content="[^"]*">', '<meta name="keywords" content="' + G[P["only"][0]]["name"].split("（")[0] + ',確率,シミュレーター,シュミレーター,当選確率,1等,何口買えば当たる,期待値,当せん金,抽せん日">', s, count=1)
    sub(r'(<div class="td-banner">\s*<h1>.*?</h1>\s*)<p class="description">.*?</p>', None, re.S) if False else None
    s = re.sub(r'(<div class="td-banner">\s*<h1>.*?</h1>\s*)<p class="description">.*?</p>', lambda m: m.group(1) + f'<p class="description">\n          {P["lead"]}\n      </p>', s, count=1, flags=re.S)
    sub(r'<p class="nen-link"><a href="#schedule">.*?</p>', f'<p class="nen-link"><a href="#rule"><strong>{P["h1"].replace("シミュレーター","")}のルール・抽せん日と、等級ごとの確率はこちら</strong></a></p>', re.S)
    if P.get("top"):
        """確率の表を上に置き、シミュレーターはその下に"""
        nm = G[P["only"][0]]["name"].split("4（")[0]
        s = re.sub(r'<p class="nen-link"><a href="#rule">.*?</p>', lambda m: P["top"] + f'\n    <h2 id="sim">{nm}シミュレーター</h2>', s, count=1, flags=re.S)
        s = s.replace("</style>", TOP_CSS + "</style>", 1)
        s = s.replace("</body>", TOP_JS.replace("WEEKLY", str(P["weekly"])) + "</body>", 1)
    sub(r'<p class="nen-link"><a href="/takarakuji/">.*?</p>', '<p class="nen-link"><a href="/takarakuji/"><strong>ジャンボ宝くじやほかのくじは、宝くじシミュレーターへ</strong></a></p>', re.S)
    # 本文の入れ替え
    a = s.index('<div class="container">', s.index('<div class="result" id="result"'))
    b = s.index('<footer class="container">')
    others = "".join(f'<br>・<a href="/{k}/">{n}</a>' for k, n in P["links"])
    art = ('<div class="container">\n\n    <div class="td-next" style="margin:0 0 20px;padding:12px 14px;border:1px solid var(--line);border-left:4px solid var(--c);background:#fafaf7;font-size:.95rem;line-height:1.8"><b>ほかの数字選択式くじ</b>' + others + '<br>・<a href="/tsukaikiri/">宝くじ7億円使い切りシミュレーター</a>：当たったら何に使う？</div>\n'
           + P["body"] + '\n    <h2>よくある質問</h2>\n\n' + faq_html(P["faq"]) + NOTE + '\n</div>\n\n')
    s = s[:a] + art + s[b:]
    sub(r'<script>window.TK_ONLY = \[[^\]]*\];</script>', '<script>window.TK_ONLY = ' + json.dumps(P["only"]) + ';</script>')
    # FAQの構造化データ（もとのページに無ければ head の終わりに足す）
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>\n?', "", s, flags=re.S)
    s = s.replace("</head>", '<script type="application/ld+json">' + faq_ld(P["faq"]) + "</script>\n</head>", 1)
    d = R / pid; d.mkdir(exist_ok=True)
    (d / "index.html").write_text(s)
    print("wrote", pid)

# tool-data の登録内容を出しておく
json.dump([{k: P[k] for k in ("id","title","desc","h1")} for P in PAGES], open("scripts/pages/loto_meta.json","w"), ensure_ascii=False)
