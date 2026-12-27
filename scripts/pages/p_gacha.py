import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make

TITLE = "ガチャ確率計算機｜○連で当たる確率・欲しい枚数まで何回必要か・天井の計算"
DESC = "排出率と回数を入れるだけで、ガチャが当たる確率を計算する無料ツール。1枚だけでなく、完凸など欲しい枚数がそろう確率と、50%・90%・99%でそろう回数もわかります。天井2種類、持っている石で何回引けるかにも対応。10連・100連を引けるシミュレーターつき。"

CSS = '''.g4{ display:grid; grid-template-columns:repeat(4, 1fr); gap:8px 12px; }
.g4 input{ width:100%; text-align:right; font-weight:700; }
.in{ display:flex; align-items:center; gap:5px; } .in input{ min-width:0; }
@media (max-width:600px){ .g4, #simRes .stats{ grid-template-columns:1fr 1fr; } }
.more{ margin:14px 0 0; border:1px solid var(--line); padding:8px 12px; } .more summary{ cursor:pointer; font-weight:700; font-size:.92rem; }
.more .g3{ display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:8px 12px; margin-top:10px; } .more .g3 input{ width:100%; text-align:right; }
.more .rd{ margin:10px 0 0; font-size:.92rem; } .more .rd label{ display:block; padding:4px 0; }
.ans{ margin:0; font-weight:700; } .pct{ font-size:2.5rem; font-weight:800; line-height:1.2; margin:0; color:var(--c); }
.bar{ height:12px; background:#e7e4dc; margin:6px 0 8px; } .bar i{ display:block; height:100%; background:var(--c); }
.sub{ margin:0; font-size:.92rem; }
.need{ width:100%; border-collapse:collapse; margin:4px 0; background:#fff; } .need th, .need td{ border:1px solid var(--line); padding:7px 6px; text-align:center; } .need th{ font-size:.82rem; background:var(--surface-2, #f4f4f2); } .need td{ font-weight:800; font-size:1.05rem; } .need small{ display:block; font-weight:400; font-size:.76rem; color:#5c6470; }
.graph svg{ display:block; width:100%; height:auto; background:#fff; border:1px solid var(--line); margin-top:12px; }
.tabs{ display:flex; margin:0 0 14px; border-bottom:2px solid var(--line); }
.tabs button{ flex:1; padding:11px 4px 9px; margin-bottom:-2px; border:0; border-bottom:3px solid transparent; background:none; color:#666; font:inherit; font-weight:700; cursor:pointer; white-space:nowrap; }
.tabs button.on{ color:var(--c); border-bottom-color:var(--c); }
.pull-btns{ display:flex; flex-wrap:wrap; gap:8px; margin:14px 0 0; }
.pull-btns .btn{ flex:1 1 100px; font-size:1.05rem; padding:12px 10px; }
.orbs{ display:flex; flex-wrap:wrap; gap:4px; margin:10px 0 0; }
.orb{ width:26px; height:26px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; font-size:.7rem; font-weight:800; color:#fff; }
.t0{ background:linear-gradient(135deg, #f43f5e, #f59e0b 45%, #22c55e 75%, #3b82f6); } .t1{ background:#e0a100; } .t2{ background:#8b5cf6; } .t3{ background:#3b82f6; } .t4{ background:#0d9488; } .t5{ background:#a16207; } .tr{ background:#d6d3cb; }
.orb.t0{ box-shadow:0 0 0 2px #fbbf24; }
.sw{ display:inline-block; flex:none; width:16px; height:16px; border-radius:50%; vertical-align:-3px; }
.tiers{ border:1px solid var(--line); padding:10px 12px; margin:14px 0 4px; } .tiers h2{ margin:0 0 6px; padding:0; border:0; font-size:1rem; }
.tier{ display:grid; grid-template-columns:16px minmax(0,1fr) 92px 1em 32px; gap:8px; align-items:center; padding:4px 0; }
.tier input{ width:100%; min-width:0; } .tier input[type="number"]{ text-align:right; font-weight:700; } .tier .x{ width:32px; height:32px; padding:0; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; font:inherit; cursor:pointer; } .tier .rest{ text-align:right; font-weight:700; padding-right:10px; }
.tier-err{ color:#b91c1c; font-weight:700; margin:6px 0 0; }
.tcount{ width:100%; border-collapse:collapse; margin:10px 0; background:#fff; } .tcount th, .tcount td{ border:1px solid var(--line); padding:6px 8px; text-align:right; } .tcount th:first-child, .tcount td:first-child{ text-align:left; overflow-wrap:anywhere; } .tcount th{ font-size:.82rem; background:var(--surface-2, #f4f4f2); } .tcount b{ font-size:1.1rem; }
.luck{ font-weight:800; }
.luck.good{ color:#15803d; } .luck.bad{ color:#b91c1c; }
'''

BODY = '''<div class="td-banner">
    <h1>ガチャ確率計算機</h1>
    <p>排出率と回数を入れると当たる確率がすぐわかります。欲しい枚数がそろう確率、必要な回数、天井にも対応。</p>
</div>

<div class="tabs" role="tablist">
    <button type="button" id="tabCalc" class="on">確率を計算</button>
    <button type="button" id="tabSim">ガチャを引く</button>
</div>

<div class="f g4">
    <div id="pBox"><label for="p">排出率</label><div class="in"><input type="number" id="p" min="0.001" max="100" step="0.001" value="0.7" inputmode="decimal">%</div></div>
    <div id="nBox"><label for="n">引く回数</label><div class="in"><input type="number" id="n" min="1" max="100000" step="1" value="100" inputmode="numeric">回</div></div>
    <div id="kBox"><label for="k">欲しい枚数</label><div class="in"><input type="number" id="k" min="1" max="20" step="1" value="1" inputmode="numeric">枚</div></div>
    <div><label for="ceil">天井（なしは0）</label><div class="in"><input type="number" id="ceil" min="0" max="10000" step="1" value="200" inputmode="numeric">回</div></div>
</div>

<div id="calcBox">
    <div class="f"><div class="quick" id="nq" aria-label="引く回数の候補"></div></div>
    <div class="result" aria-live="polite">
        <p class="ans" id="cAns"></p>
        <p class="pct" id="cPct"></p>
        <div class="bar" aria-hidden="true"><i id="cBar"></i></div>
        <p class="sub" id="cSub"></p>
        <p class="ans" id="cNeed" style="margin-top:14px"></p>
        <table class="need"><thead><tr><th>50%の<br>人が</th><th>90%の<br>人が</th><th>99%の<br>人が</th><th>平均</th></tr></thead>
        <tbody><tr><td id="c50"></td><td id="c90"></td><td id="c99"></td><td id="cMean"></td></tr></tbody></table>
        <p class="note" id="cNote" style="margin:6px 0 0"></p>
        <div class="graph" id="graph"></div>
    </div>
</div>

<div id="simBox" hidden>
    <div class="tiers f">
        <h2>当たりの段階と排出率</h2>
        <div id="tiers"></div>
        <div class="quick"><button type="button" id="addTier">＋ 段階を足す</button><button type="button" id="defTier">最初の設定に戻す</button></div>
        <p style="margin:8px 0 0;font-size:.92rem"><label for="sure" style="display:inline;font-weight:400;font-size:inherit">10連のおまけ：</label><select id="sure" style="max-width:100%"></select></p>
        <p class="tier-err" id="tErr" role="alert"></p>
    </div>
    <div class="pull-btns">
        <button type="button" class="btn" data-k="1">単発</button>
        <button type="button" class="btn" data-k="10">10連</button>
        <button type="button" class="btn" data-k="100">100連</button>
        <button type="button" class="btn sub" id="reset">リセット</button>
    </div>
    <div class="result" id="simRes" aria-live="polite">
        <p class="big" id="sBig">ボタンを押してガチャを引いてください</p>
        <div class="stats">
            <div class="stat"><span class="k">引いた回数</span><span class="v" id="sN">0回</span></div>
            <div class="stat"><span class="k">天井まであと</span><span class="v" id="sCeil">-</span></div>
            <div class="stat" id="sCostBox"><span class="k">使った値段</span><span class="v" id="sCost">0</span></div>
        </div>
        <table class="tcount" id="tCount"></table>
        <p id="sLuck"></p>
        <div class="orbs" id="orbs" aria-label="最近の結果"></div>
        <p class="note" id="sNote"></p>
    </div>
</div>

<details class="more f" id="more"><summary>石の数・天井のしくみを設定する</summary>
    <div class="g3">
        <div><label for="cost">1回の値段（石・円など）</label><input type="number" id="cost" min="0" step="1" value="0" inputmode="numeric"></div>
        <div><label for="have">持っている石</label><input type="number" id="have" min="0" step="1" value="0" inputmode="numeric"></div>
    </div>
    <div class="quick" id="haveBox" hidden><button type="button" id="useHave"></button></div>
    <div class="rd"><b>天井のしくみ</b>
        <label><input type="radio" name="ct" value="reset" checked> 当たりが出ると天井までの回数が最初に戻る</label>
        <label><input type="radio" name="ct" value="swap"> 当たっても戻らず、その回数を引くごとに1枚もらえる（ポイント交換など）</label>
    </div>
</details>
'''

ARTICLE = '''<h2>ガチャで1回以上当たる確率の計算方法</h2>
<p>排出率が p のガチャを n 回引いて、<strong>1回以上当たる確率は「1 − (1 − p)<sup>n</sup>」</strong>です。「n 回とも外れる確率」を1から引いて求めます。</p>
<p>たとえば排出率1%のガチャを100回引いても1回以上当たる確率は約63.4%です。「1%を100回引けば必ず1回は当たる」わけではありません。</p>

<h2>排出率ごとの当たる確率の早見表</h2>
<div class="table-scroll"><table>
<thead><tr><th>排出率</th><th>10連</th><th>50回</th><th>100回</th><th>200回</th><th>300回</th></tr></thead>
<tbody>
ROWS
</tbody>
</table></div>
<p class="note">天井がない場合の確率です。天井があれば天井の回数で100%になります。</p>

<h2>50%・90%で当たるには何回必要？</h2>
<p>当たる確率が50%・90%・99%を超えるのに必要な回数です（天井なし）。「平均」は1枚目が出るまでにかかる回数の平均です。</p>
<div class="table-scroll"><table>
<thead><tr><th>排出率</th><th>50%</th><th>90%</th><th>99%</th><th>平均</th></tr></thead>
<tbody>
NEED
</tbody>
</table></div>

<h2>同じキャラを何枚もそろえる（完凸）には何回必要？</h2>
<p>欲しい枚数が増えると必要な回数は大きく増えます。下は天井がない場合に<strong>90%の人がそろう回数</strong>です。上のツールの「欲しい枚数」に数を入れると、天井つきでも計算できます。</p>
<div class="table-scroll"><table>
<thead><tr><th>排出率</th><th>1枚</th><th>2枚</th><th>3枚</th><th>5枚</th><th>7枚</th></tr></thead>
<tbody>
MULTI
</tbody>
</table></div>
<p>すでに何枚か持っているなら「残りの枚数」を入れてください。</p>

<h2>天井があるときの考え方</h2>
<ul>
<li>天井とは決まった回数を引くと必ず当たり（または交換）がもらえるしくみです。シミュレーターでは天井でいちばん上の段階（ピックアップ）がもらえます。</li>
<li>天井があると、1枚なら最悪でも「天井の回数 × 1回の値段」で手に入ります。上の計算は天井でもらえる分も入れた確率と回数です。</li>
<li>天井には当たりが出ると回数が最初に戻るものと、引いた回数のポイントで交換するものがあります。何枚も欲しいときは結果が変わるので、「天井のしくみ」で選んでください。</li>
<li>排出率が低いガチャほど天井まで行く人が多くなります。排出率0.7%・天井200回なら、天井までに自力で当たるのは約75%で、4人に1人は天井までいきます。</li>
</ul>

<h2>SSR・SR・Rのように段階を分けて引く</h2>
<p>「ガチャを引く」では、<strong>ピックアップ1%・ほかのSSR 2%・SR 15%・残りはR</strong>のように、段階ごとに排出率を決めて引けます。名前も自由に変えられ、6段階（と残り）まで足せます。引いたあとは段階ごとの枚数と、その回数での平均の枚数を並べて見られます。</p>
<p>「10連のおまけ」で段階を選ぶと、10連の中にその段階以上が1枚も無かったとき、最後の1枚がその段階になります（「SR以上1枚確定」のようなしくみ）。</p>

<h2>「上位○%の運」の意味</h2>
<p>シミュレーターでは、いちばん上の段階（ピックアップ）の枚数で、同じ回数を引いたときにあなたより良い結果になる人がどれくらいいるかを出しています。「上位5%」なら、100人中5人しかいない神引き、「下位5%」なら100人中95人はあなたより当たっている、という意味です。</p>

<h2>注意</h2>
<ul>
<li>計算は毎回同じ確率で前の結果に関係なく当たる（独立）として計算しています。引くほど確率が上がるしくみ（ソフト天井）には対応していません。</li>
<li>「すり抜け」があるガチャで特定のキャラを狙うときは、最高レア全体の確率ではなく、そのキャラ（ピックアップ対象）の排出率を入れてください。</li>
<li>シミュレーターの結果は乱数で作った架空のものです。課金は計画的に。</li>
</ul>
'''

import math
def pct(x):
    return f"{x*100:.1f}%" if x < 0.9995 else "99.9%以上"
rows = []
need = []
for p in [0.5, 0.7, 1, 2, 3, 5]:
    q = p / 100
    rows.append(f'<tr><td>{p}%</td>' + "".join(f'<td class="num">{pct(1-(1-q)**n)}</td>' for n in [10, 50, 100, 200, 300]) + '</tr>')
    nn = lambda t: math.ceil(math.log(1 - t) / math.log(1 - q))
    need.append(f'<tr><td>{p}%</td><td class="num">{nn(.5)}回</td><td class="num">{nn(.9)}回</td><td class="num">{nn(.99)}回</td><td class="num">{round(1/q)}回</td></tr>')
def need_k(q, k, t=.9):
    lo, hi = k, 10**5
    while lo < hi:
        m = (lo + hi) // 2
        if sum(math.exp(math.lgamma(m+1) - math.lgamma(i+1) - math.lgamma(m-i+1) + i*math.log(q) + (m-i)*math.log(1-q)) for i in range(k)) <= 1 - t: hi = m
        else: lo = m + 1
    return lo
multi = [f'<tr><td>{p}%</td>' + "".join(f'<td class="num">{need_k(p/100, k):,}回</td>' for k in [1, 2, 3, 5, 7]) + '</tr>' for p in [0.5, 0.7, 1, 2, 3, 5]]
ARTICLE = ARTICLE.replace("MULTI", "\n".join(multi))
ARTICLE = ARTICLE.replace("ROWS", "\n".join(rows)).replace("NEED", "\n".join(need))

SCRIPT = r'''(function () {
    const $ = (id) => document.getElementById(id);
    const KEY = "tooldock-gacha";
    const fmt = (v) => v.toLocaleString("ja-JP");
    const pc = (x) => x >= 0.9995 ? "99.9%以上" : x < 0.0005 && x > 0 ? (x * 100).toPrecision(2) + "%" : (x * 100).toFixed(1) + "%";
    [10, 50, 100, 200, 300].forEach((v) => { const b = document.createElement("button"); b.type = "button"; b.textContent = v + "回"; b.addEventListener("click", () => { $("n").value = v; upd(); }); $("nq").appendChild(b); });
    const SAVE = ["p", "ceil", "cost", "n", "k", "have"];
    const swapEl = document.querySelector('input[name="ct"][value="swap"]');
    try { const s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s) { SAVE.forEach((k) => { if (s[k] !== undefined) $(k).value = s[k]; }); if (s.swap) swapEl.checked = true; } } catch (e) {}

    const P = () => Math.min(1, Math.max(0, Number($("p").value) / 100 || 0));
    const C = () => Math.min(10000, Math.max(0, Math.floor(Number($("ceil").value) || 0)));
    const COST = () => Math.max(0, Number($("cost").value) || 0);
    const K = () => Math.min(20, Math.max(1, Math.floor(Number($("k").value) || 1)));
    const SWAP = () => swapEl.checked;

    /* n 回引いて、自力の当たりが h 枚以上になる確率 */
    function atLeast(n, p, h) {
        if (h <= 0) return 1;
        if (h > n || p <= 0) return 0;
        if (p >= 1) return 1;
        let s = 0, t = Math.pow(1 - p, n);
        for (let i = 0; i < h; i++) { s += t; t = t * (n - i) / (i + 1) * p / (1 - p); }
        return Math.min(1, Math.max(0, 1 - s));
    }
    /* 「n 回までに k 枚そろう確率」を返す関数と、平均回数を作る。
       天井なし：二項分布 ／ 交換式：天井の回数ごとに1枚を足す ／ 戻る式：1枚ごとの回数の分布を k 回重ねる */
    function model(p, c, k, swap) {
        if (!c) return { at: (n) => atLeast(n, p, k), mean: p > 0 ? k / p : Infinity, max: Infinity };
        const max = k * c;
        if (swap) {
            const at = (n) => atLeast(n, p, k - Math.floor(n / c));
            let mean = 0; for (let n = 0; n < max; n++) mean += 1 - at(n);
            return { at, mean, max };
        }
        const q = 1 - p, qc = Math.pow(q, c - 1);
        let f = new Float64Array(max + 1); f[0] = 1;
        for (let i = 0; i < k; i++) {
            const g = new Float64Array(max + 1); let run = 0;                 /* run：1〜c-1 回で当たる分 */
            for (let n = 1; n <= max; n++) {
                run = q * run + (c > 1 ? f[n - 1] : 0) - (c > 1 && n >= c ? qc * f[n - c] : 0);
                g[n] = Math.max(0, p * run) + (n >= c ? qc * f[n - c] : 0);
            }
            f = g;
        }
        for (let n = 1; n <= max; n++) f[n] += f[n - 1];
        return { at: (n) => Math.min(1, n >= max ? 1 : f[n]), mean: p > 0 ? k * (1 - Math.pow(q, c)) / p : max, max };
    }
    /* 確率 t をこえる、いちばん少ない回数 */
    function need(m, t) {
        let hi = 1;
        if (isFinite(m.max)) hi = m.max; else while (m.at(hi) < t) { hi *= 2; if (hi > 1e8) return Infinity; }
        let lo = 1;
        while (lo < hi) { const x = (lo + hi) >> 1; if (m.at(x) >= t - 1e-12) hi = x; else lo = x + 1; }
        return lo;
    }

    function calc() {
        const p = P(), c = C(), n = Math.min(1e6, Math.max(1, Math.floor(Number($("n").value) || 1))), k = K(), cost = COST(), have = Math.max(0, Number($("have").value) || 0);
        const m = model(p, c, k, SWAP()), v = m.at(n), what = k === 1 ? "1枚以上当たる" : k + "枚そろう";
        $("cAns").textContent = `${fmt(n)}回で${what}確率`;
        $("cPct").textContent = v >= 1 - 1e-12 ? "100%" : v <= 0 ? "0%" : pc(v);
        $("cBar").style.width = Math.max(0, Math.min(100, v * 100)) + "%";
        const people = v >= 1 - 1e-12 ? "天井に届くので必ずそろいます。" : v <= 0 ? "この条件ではまだそろいません。" : v >= .995 ? "ほとんどの人がそろいます。" : v < .005 ? "そろうのは200人に1人もいません。" : `100人いたら約${Math.round(v * 100)}人が${k === 1 ? "当たり" : "そろい"}、約${100 - Math.round(v * 100)}人は${k === 1 ? "外れます" : "そろいません"}。`;
        $("cSub").textContent = people + (cost ? `かかるのは${fmt(n * cost)}です。` : "");
        const price = (x) => cost ? `<small>${fmt(Math.round(x * cost))}</small>` : "";
        const ks = [.5, .9, .99].map((t) => need(m, t));
        ["c50", "c90", "c99"].forEach((id, i) => { $(id).innerHTML = isFinite(ks[i]) ? fmt(ks[i]) + "回" + price(ks[i]) : "-"; });
        $("cMean").innerHTML = isFinite(m.mean) ? fmt(Math.round(m.mean)) + "回" + price(m.mean) : "-";
        $("cNeed").textContent = k === 1 ? "何回引けば当たる？" : `何回引けば${k}枚そろう？`;
        const own = 1 - Math.pow(1 - p, c);
        $("cNote").textContent = c ? `天井${fmt(c)}回までに自力で当たるのは${pc(own)}` + (k > 1 ? `。${k}枚なら最悪でも${fmt(m.max)}回でそろいます。` : `、天井まで行くのは${pc(1 - own)}です。`) : "天井なしで計算しています。";
        const can = cost && have ? Math.floor(have / cost) : 0;
        $("haveBox").hidden = !can || $("calcBox").hidden;
        if (can) $("useHave").textContent = `持っている石で${fmt(can)}回引けます → 計算`;
        $("useHave").onclick = () => { $("n").value = can; upd(); };
        draw(m, n, ks, v);
    }

    /* 回数と確率のグラフ */
    function draw(m, n, ks, v) {
        const end = Math.max(n, isFinite(ks[2]) ? ks[2] : n, 10) * 1.05, X = (x) => 40 + x / end * 300, Y = (y) => 14 + (1 - y) * 130;
        const pts = []; for (let i = 0; i <= 150; i++) { const x = Math.round(end * i / 150); pts.push(X(x).toFixed(1) + "," + Y(x ? m.at(x) : 0).toFixed(1)); }
        const unit = Math.pow(10, Math.floor(Math.log10(end))), step = [.2, .5, 1, 2].map((a) => a * unit).find((a) => end / a <= 6) || unit;
        let g = "";
        [0, .5, .9, 1].forEach((y) => { g += `<line x1="40" x2="340" y1="${Y(y)}" y2="${Y(y)}" stroke="#e3e0d8"/><text x="35" y="${Y(y) + (y === .9 ? 7 : 4)}" text-anchor="end" font-size="10" fill="#5c6470">${y * 100}%</text>`; });
        for (let x = step; x < end; x += step) g += `<text x="${X(x)}" y="160" text-anchor="middle" font-size="10" fill="#5c6470">${fmt(Math.round(x))}</text>`;
        const cx = X(n), cy = Y(v), left = cx > 240;
        g += `<polyline fill="none" stroke="var(--c)" stroke-width="2.5" points="${pts.join(" ")}"/><line x1="${cx}" x2="${cx}" y1="${cy}" y2="${Y(0)}" stroke="#1c1d1f" stroke-dasharray="3 3"/><circle cx="${cx}" cy="${cy}" r="5" fill="#1c1d1f"/><text x="${cx + (left ? -9 : 9)}" y="${Math.min(136, Math.max(26, cy + 16))}" text-anchor="${left ? "end" : "start"}" font-size="11" font-weight="700" fill="#1c1d1f" stroke="#fff" stroke-width="3" paint-order="stroke">${fmt(n)}回 ${$("cPct").textContent}</text>`;
        $("graph").innerHTML = `<svg viewBox="0 0 350 180" role="img" aria-label="引く回数と、そろう確率のグラフ">${g}<text x="340" y="175" text-anchor="end" font-size="10" fill="#5c6470">引いた回数</text></svg>`;
    }

    /* シミュレーター。段階0＝ピックアップ（排出率は計算と同じ欄 p を使う）、最後は「残り」 */
    const DEF = { names: ["ピックアップ", "ほかのSSR", "SR"], rates: ["", "2", "15"], rest: "R", sure: "" };
    const TKEY = "tooldock-gacha-tiers", esc = (v) => String(v).replace(/[&<>"]/g, (c) => "&#" + c.charCodeAt(0) + ";");
    const copy = (o) => JSON.parse(JSON.stringify(o));
    let T = copy(DEF);
    try { const o = JSON.parse(localStorage.getItem(TKEY) || "null"); if (o && Array.isArray(o.names) && Array.isArray(o.rates) && o.names.length === o.rates.length && o.names.length && o.names.length <= 6) T = o; } catch (e) {}
    const rate = (i) => i === 0 ? P() : Math.max(0, Number(T.rates[i]) / 100 || 0);
    const cls = (i) => i < 0 ? "tr" : "t" + i, nameOf = (i) => (i < 0 ? T.rest : T.names[i]) || (i < 0 ? "残り" : "段階" + (i + 1));
    const total = () => T.names.reduce((a, _, i) => a + rate(i), 0);
    const show100 = (x) => (Math.round(x * 1e5) / 1e3) + "%";

    let pulls = 0, hits = 0, before = 0, sinceHit = 0, recent = [], num = [], shareBox = null, shareText = "";

    function checkTiers() {
        try { localStorage.setItem(TKEY, JSON.stringify(T)); } catch (e) {}
        const t = total(), over = t > 1 + 1e-9, r = document.querySelector("#tiers .rest");
        if (r) r.textContent = over ? "-" : show100(Math.max(0, 1 - t));
        $("tErr").textContent = over ? `合計が${show100(t)}です。100%以下にしてください。` : "";
        document.querySelectorAll(".pull-btns [data-k]").forEach((b) => { b.disabled = over; });
        const s = $("sure"); s.textContent = "";
        [["", "なし"], ...T.names.map((_, i) => [String(i), nameOf(i) + (i ? "以上が1枚確定" : "が1枚確定")])].forEach(([v, x]) => { const o = document.createElement("option"); o.value = v; o.textContent = x; s.appendChild(o); });
        s.value = T.sure; if (s.selectedIndex < 0) s.value = T.sure = "";
    }
    function drawTiers() {
        const box = $("tiers"); box.textContent = "";
        T.names.forEach((name, i) => {
            const d = document.createElement("div"); d.className = "tier";
            d.innerHTML = `<span class="sw ${cls(i)}"></span><input type="text" maxlength="16" aria-label="${i + 1}段階目の名前"><input type="number" min="0" max="100" step="0.001" inputmode="decimal" aria-label="${i + 1}段階目の排出率（%）">%` + (i ? '<button type="button" class="x" aria-label="この段階を消す">×</button>' : "<span></span>");
            const [a, b] = d.querySelectorAll("input");
            a.value = name; b.value = i ? T.rates[i] : $("p").value;
            a.addEventListener("input", () => { T.names[i] = a.value; checkTiers(); count(); });
            b.addEventListener("input", () => { if (i) T.rates[i] = b.value; else { $("p").value = b.value; upd(); } clear(); checkTiers(); });
            const x = d.querySelector(".x");
            if (x) x.addEventListener("click", () => { T.names.splice(i, 1); T.rates.splice(i, 1); T.sure = ""; clear(); drawTiers(); });
            box.appendChild(d);
        });
        const d = document.createElement("div"); d.className = "tier";
        d.innerHTML = '<span class="sw tr"></span><input type="text" maxlength="16" aria-label="残りの名前"><span class="rest"></span><span></span><span></span>';
        const a = d.querySelector("input"); a.value = T.rest; a.addEventListener("input", () => { T.rest = a.value; checkTiers(); count(); });
        box.appendChild(d);
        $("addTier").disabled = T.names.length >= 6;
        checkTiers();
    }
    $("addTier").addEventListener("click", () => { if (T.names.length < 6) { T.names.push("段階" + (T.names.length + 1)); T.rates.push("1"); clear(); drawTiers(); } });
    $("defTier").addEventListener("click", () => { T = copy(DEF); clear(); drawTiers(); });
    $("sure").addEventListener("change", () => { T.sure = $("sure").value; clear(); checkTiers(); });

    function pull(k) {
        if (total() > 1 + 1e-9) return;
        const c = C(), rates = T.names.map((_, i) => rate(i)), sure = T.sure === "" ? -1 : Number(T.sure);
        const add = (i, mark) => { num[i < 0 ? T.names.length : i] = (num[i < 0 ? T.names.length : i] || 0) + 1; if (i === 0) hits++; if (mark) recent.push(mark); };
        before = hits; let ten = false; const now = {};
        for (let n = 0; n < k; n++) {
            pulls++; sinceHit++;
            let r = Math.random(), t = -1;
            for (let i = 0; i < rates.length; i++) { if (r < rates[i]) { t = i; break; } r -= rates[i]; }
            if (n % 10 === 0) ten = false;
            /* 10連のおまけ：その段階以上が無ければ、最後の1枚を上げる */
            if (sure >= 0) { if (t >= 0 && t <= sure) ten = true; if (k >= 10 && n % 10 === 9 && !ten) t = sure; }
            if (c && SWAP()) {          /* 交換式：当たっても戻らず、回数ごとに1枚もらえる */
                add(t, { t, ceil: sinceHit >= c });
                if (sinceHit >= c) { add(0); sinceHit = 0; }
            } else {
                const ceil = t !== 0 && c > 0 && sinceHit >= c;
                if (ceil) t = 0;
                if (t === 0) sinceHit = 0;
                add(t, { t, ceil });
            }
            now[t] = (now[t] || 0) + 1;
        }
        recent = recent.slice(-50);
        show(k, now);
    }
    /* 段階ごとの枚数の表 */
    function count() {
        $("sCostBox").hidden = !COST();
        const n = T.names.length, rest = Math.max(0, 1 - total());
        $("tCount").innerHTML = "<thead><tr><th>段階</th><th>枚数</th><th>平均</th></tr></thead><tbody>" + [...T.names.keys(), -1].map((i) => {
            const x = num[i < 0 ? n : i] || 0, e = pulls * (i < 0 ? rest : rate(i));
            return `<tr><td><span class="sw ${cls(i)}"></span> ${esc(nameOf(i))}</td><td><b>${fmt(x)}</b>枚</td><td>${e.toLocaleString("ja-JP", { maximumFractionDigits: 1 })}枚</td></tr>`;
        }).join("") + "</tbody>";
    }
    function show(k, now) {
        const p = P(), c = C(), cost = COST(), got = hits - before, unit = k === 1 ? "単発" : k + "連", top = nameOf(0);
        $("sN").textContent = fmt(pulls) + "回";
        $("sCeil").textContent = c ? fmt(Math.max(0, c - sinceHit)) + "回" : "-";
        $("sCost").textContent = cost ? fmt(pulls * cost) : "-";
        const next = T.names.findIndex((_, i) => i && now[i]);
        $("sBig").textContent = got ? `${unit}で${top}が${got}枚！` : k === 1 ? `単発…${nameOf(next)}` : `${unit}…${top}なし` + (next > 0 ? `（${nameOf(next)}は${now[next]}枚）` : "");
        count();
        /* 運の良さ：天井なしで考えたとき同じ回数で自分以上に当たる人の割合 */
        let luck = "";
        if (pulls && p > 0) {
            if (hits === 0) { const q = Math.pow(1 - p, pulls); luck = q < 0.2 ? `<span class="luck bad">${fmt(pulls)}回で0枚…下位${pc(q)}の不運</span>（同じ回数を引いた人の${pc(1 - q)}は1枚以上当たっています）` : `<span class="luck">${fmt(pulls)}回で0枚。まだ当たっていない人は${pc(q)}いるのでよくあることです</span>`; }
            else { const q = atLeast(pulls, p, hits); luck = q <= 0.5 ? `<span class="luck good">${fmt(pulls)}回で${hits}枚：上位${pc(q)}の運</span>` : `<span class="luck">${fmt(pulls)}回で${hits}枚：だいたい平均くらい（平均${(pulls * p).toFixed(1)}枚）</span>`; }
        }
        $("sLuck").innerHTML = luck;
        $("orbs").innerHTML = recent.map((x) => `<span class="orb ${cls(x.t)}" title="${esc(nameOf(x.t))}${x.ceil ? "・天井" : ""}">${x.ceil ? "天" : x.t === 0 ? "★" : ""}</span>`).join("");
        $("sNote").textContent = `最近${recent.length}回の結果（★${top}、天＝天井）。${T.sure === "" ? "" : "平均は、10連のおまけを入れない枚数です。"}`;
        shareText = `ガチャを${fmt(pulls)}回引いた結果\n` + T.names.map((_, i) => `${nameOf(i)}（${show100(rate(i))}）：${num[i] || 0}枚`).join("\n") + "\n#ガチャシミュレーター";
        if (window.TDShare && !shareBox) shareBox = TDShare.attach($("sNote"), () => shareText, { image: () => ({ k: `ガチャを${fmt(pulls)}回引いた結果`, v: `${nameOf(0)} ${num[0] || 0}枚`, s: T.names.map((_, i) => `${nameOf(i)} ${num[i] || 0}枚`).slice(1, 5) }) });
        if (shareBox) shareBox.update();
    }
    /* 排出率などを変えたら、混ざらないように結果を0に戻す */
    function clear() {
        pulls = hits = sinceHit = 0; recent = []; num = [];
        $("sBig").textContent = "ボタンを押してガチャを引いてください"; $("sCostBox").hidden = !COST();
        ["sLuck", "orbs", "sNote", "tCount"].forEach((id) => { $(id).textContent = ""; });
        $("sN").textContent = "0回"; $("sCeil").textContent = C() ? C() + "回" : "-"; $("sCost").textContent = "0";
        const e = document.querySelector("#simRes .td-share-result"); if (e) e.hidden = true;
    }
    document.querySelectorAll(".pull-btns [data-k]").forEach((b) => b.addEventListener("click", () => pull(Number(b.dataset.k))));
    $("reset").addEventListener("click", clear);

    function tab(t) {
        $("tabCalc").classList.toggle("on", t === "calc"); $("tabSim").classList.toggle("on", t === "sim");
        $("calcBox").hidden = $("nBox").hidden = $("kBox").hidden = $("pBox").hidden = t !== "calc"; $("simBox").hidden = t !== "sim"; calc();
        if (t === "sim" && !pulls) { drawTiers(); clear(); }
    }
    $("tabCalc").addEventListener("click", () => tab("calc"));
    $("tabSim").addEventListener("click", () => tab("sim"));
    function upd() {
        try { const o = { swap: SWAP() }; SAVE.forEach((k) => { o[k] = $(k).value; }); localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {}
        calc();
    }
    SAVE.forEach((id) => $(id).addEventListener("input", upd));
    ["p", "ceil"].forEach((id) => $(id).addEventListener("input", clear));
    document.querySelectorAll('input[name="ct"]').forEach((e) => e.addEventListener("change", () => { upd(); clear(); }));
    if (COST() || SWAP()) $("more").open = true;
    calc();
})();'''

make("gacha", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT)
