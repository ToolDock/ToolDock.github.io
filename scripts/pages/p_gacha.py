import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make

TITLE = "ガチャ確率計算・シミュレーター｜○連で当たる確率と天井までの平均回数"
DESC = "ガチャの排出率と回数を入れると、1回以上当たる確率、50%・90%・99%で当たるのに必要な回数、天井までに当たる確率と平均回数を計算する無料ツール。10連・100連を引けるガチャシミュレーターで、自分の引きが上位何%の運かもわかります。"

CSS = '''.grid{ display:grid; grid-template-columns:repeat(auto-fit, minmax(160px, 1fr)); gap:10px 14px; }
.grid input{ width:100%; text-align:right; }
.in{ display:flex; align-items:center; gap:6px; }
.tabs{ display:flex; margin:0 0 16px; border-bottom:2px solid var(--line); }
.tabs button{ flex:1; padding:11px 4px 9px; margin-bottom:-2px; border:0; border-bottom:3px solid transparent; background:none; color:#666; font:inherit; font-weight:700; cursor:pointer; white-space:nowrap; }
.tabs button.on{ color:var(--c); border-bottom-color:var(--c); }
.pull-btns{ display:flex; flex-wrap:wrap; gap:8px; margin:14px 0 0; }
.pull-btns .btn{ flex:1 1 100px; font-size:1.05rem; padding:12px 10px; }
.orbs{ display:flex; flex-wrap:wrap; gap:4px; margin:10px 0 0; }
.orb{ width:26px; height:26px; border-radius:50%; background:#d6d3cb; display:inline-flex; align-items:center; justify-content:center; font-size:.7rem; font-weight:800; color:#fff; }
.orb.hit{ background:linear-gradient(135deg, #f59e0b, #ef4444); box-shadow:0 0 0 2px #fde68a; }
.orb.ceil{ background:linear-gradient(135deg, #6366f1, #a855f7); }
.luck{ font-weight:800; }
.luck.good{ color:#15803d; } .luck.bad{ color:#b91c1c; }
'''

BODY = '''<div class="td-banner">
    <h1>ガチャ確率計算・シミュレーター</h1>
    <p>排出率と回数を入れると、1回以上当たる確率や、天井までに当たる確率がわかります。シミュレーターでは10連・100連を引いて、自分の引きが上位何%の運かも確かめられます。</p>
</div>

<div class="f grid">
    <div><label for="p">排出率（当たりの確率）</label><div class="in"><input type="number" id="p" min="0.001" max="100" step="0.001" value="0.7" inputmode="decimal">%</div>
        <div class="quick" id="pq"></div></div>
    <div><label for="ceil">天井（何回で必ずもらえるか）</label><div class="in"><input type="number" id="ceil" min="0" max="10000" step="1" value="200" inputmode="numeric">回</div>
        <p class="note" style="margin:2px 0 0">天井がないときは 0</p></div>
    <div><label for="cost">1回の値段（石・円など）</label><div class="in"><input type="number" id="cost" min="0" step="1" value="300" inputmode="numeric"></div>
        <p class="note" style="margin:2px 0 0">いらなければ 0</p></div>
</div>

<div class="tabs" role="tablist">
    <button type="button" id="tabCalc" class="on">確率を計算</button>
    <button type="button" id="tabSim">ガチャを引く</button>
</div>

<div id="calcBox">
    <div class="f"><label for="n">引く回数</label><div class="in"><input type="number" id="n" min="1" max="100000" step="1" value="100" inputmode="numeric" style="width:120px">回</div>
        <div class="quick" id="nq"></div></div>
    <div class="result" aria-live="polite">
        <p class="big" id="cBig"></p>
        <div class="stats">
            <div class="stat"><span class="k">当たる数の平均</span><span class="v" id="cAvg"></span></div>
            <div class="stat"><span class="k">2枚以上当たる確率</span><span class="v" id="c2"></span></div>
            <div class="stat"><span class="k">1枚も出ない確率</span><span class="v" id="c0"></span></div>
            <div class="stat"><span class="k">かかる値段</span><span class="v" id="cCost"></span></div>
        </div>
        <div class="stats">
            <div class="stat"><span class="k">50%で当たる回数</span><span class="v" id="c50"></span></div>
            <div class="stat"><span class="k">90%で当たる回数</span><span class="v" id="c90"></span></div>
            <div class="stat"><span class="k">99%で当たる回数</span><span class="v" id="c99"></span></div>
            <div class="stat"><span class="k">1枚出るまでの平均</span><span class="v" id="cMean"></span></div>
        </div>
        <p class="note" id="cNote"></p>
    </div>
</div>

<div id="simBox" hidden>
    <div class="pull-btns">
        <button type="button" class="btn" data-k="1">単発</button>
        <button type="button" class="btn" data-k="10">10連</button>
        <button type="button" class="btn" data-k="100">100連</button>
        <button type="button" class="btn sub" id="reset">リセット</button>
    </div>
    <div class="result" id="simRes" aria-live="polite">
        <p class="big" id="sBig">ボタンを押して、ガチャを引いてください</p>
        <div class="stats">
            <div class="stat"><span class="k">引いた回数</span><span class="v" id="sN">0回</span></div>
            <div class="stat"><span class="k">当たり</span><span class="v" id="sHit">0枚</span></div>
            <div class="stat"><span class="k">天井まであと</span><span class="v" id="sCeil">-</span></div>
            <div class="stat"><span class="k">使った値段</span><span class="v" id="sCost">0</span></div>
        </div>
        <p id="sLuck"></p>
        <div class="orbs" id="orbs" aria-label="最近の結果"></div>
        <p class="note" id="sNote"></p>
    </div>
</div>
'''

ARTICLE = '''<h2>ガチャで1回以上当たる確率の計算方法</h2>
<p>排出率が p のガチャを n 回引いて、<strong>1回以上当たる確率は「1 − (1 − p)<sup>n</sup>」</strong>です。「n 回とも外れる確率」を1から引いて求めます。</p>
<p>たとえば排出率1%のガチャを100回引いても、1回以上当たる確率は約63.4%です。「1%を100回引けば必ず1回は当たる」わけではありません。</p>

<h2>排出率ごとの、当たる確率の早見表</h2>
<div class="table-scroll"><table>
<thead><tr><th>排出率</th><th>10連</th><th>50回</th><th>100回</th><th>200回</th><th>300回</th></tr></thead>
<tbody>
ROWS
</tbody>
</table></div>
<p class="note">天井がない場合の確率です。天井があれば、天井の回数で100%になります。</p>

<h2>50%・90%で当たるには何回必要？</h2>
<p>当たる確率が50%・90%・99%を超えるのに必要な回数です（天井なし）。「平均」は、1枚目が出るまでにかかる回数の平均です。</p>
<div class="table-scroll"><table>
<thead><tr><th>排出率</th><th>50%</th><th>90%</th><th>99%</th><th>平均</th></tr></thead>
<tbody>
NEED
</tbody>
</table></div>

<h2>天井があるときの考え方</h2>
<ul>
<li>天井とは、決まった回数を引くと必ず当たり（または交換）がもらえるしくみです。</li>
<li>天井があると、最悪でも「天井の回数 × 1回の値段」で手に入ります。上の計算では、天井までに自力で当たる確率と、天井を含めた平均回数も出します。</li>
<li>排出率が低いガチャほど、天井まで行く人が多くなります。排出率0.7%・天井200回なら、天井までに自力で当たるのは約75%で、4人に1人は天井までいきます。</li>
</ul>

<h2>「上位○%の運」の意味</h2>
<p>シミュレーターでは、同じ回数を引いたときに、あなたより良い結果になる人がどれくらいいるかを出しています。「上位5%」なら、100人中5人しかいない神引き、「下位5%」なら100人中95人はあなたより当たっている、という意味です。</p>

<h2>注意</h2>
<ul>
<li>計算は、毎回同じ確率で、前の結果に関係なく当たる（独立）として計算しています。ゲームによっては確率が変わるしくみ（ピックアップ・すり抜け・救済など）があります。</li>
<li>シミュレーターの結果は、乱数で作った架空のものです。課金は計画的に。</li>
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
ARTICLE = ARTICLE.replace("ROWS", "\n".join(rows)).replace("NEED", "\n".join(need))

SCRIPT = r'''(function () {
    const $ = (id) => document.getElementById(id);
    const KEY = "tooldock-gacha";
    const fmt = (v) => v.toLocaleString("ja-JP");
    const pc = (x) => x >= 0.9995 ? "99.9%以上" : x < 0.0005 && x > 0 ? (x * 100).toPrecision(2) + "%" : (x * 100).toFixed(1) + "%";
    [0.5, 0.7, 1, 3, 5].forEach((v) => { const b = document.createElement("button"); b.type = "button"; b.textContent = v + "%"; b.addEventListener("click", () => { $("p").value = v; upd(); }); $("pq").appendChild(b); });
    [10, 50, 100, 200, 300].forEach((v) => { const b = document.createElement("button"); b.type = "button"; b.textContent = v + "回"; b.addEventListener("click", () => { $("n").value = v; upd(); }); $("nq").appendChild(b); });
    try { const s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s) ["p", "ceil", "cost", "n"].forEach((k) => { if (s[k] !== undefined) $(k).value = s[k]; }); } catch (e) {}

    const P = () => Math.min(1, Math.max(0, Number($("p").value) / 100 || 0));
    const C = () => Math.max(0, Math.floor(Number($("ceil").value) || 0));
    const COST = () => Math.max(0, Number($("cost").value) || 0);

    /* n回で当たりが0枚・1枚以上の確率（天井あり：天井の回数ごとに1枚もらえる） */
    function calc() {
        const p = P(), c = C(), n = Math.max(1, Math.floor(Number($("n").value) || 1)), cost = COST();
        const miss = Math.pow(1 - p, n);
        const any = c && n >= c ? 1 : 1 - miss;
        const two = 1 - miss - n * p * Math.pow(1 - p, n - 1);
        $("cBig").textContent = `${n}回で1回以上当たる確率：${pc(any)}`;
        $("cAvg").textContent = (n * p).toFixed(2) + "枚";
        $("c2").textContent = pc(Math.max(0, two));
        $("c0").textContent = c && n >= c ? "0%（天井）" : pc(miss);
        $("cCost").textContent = cost ? fmt(n * cost) : "-";
        const need = (t) => { if (p <= 0) return Infinity; const k = Math.ceil(Math.log(1 - t) / Math.log(1 - p)); return c ? Math.min(k, c) : k; };
        [["c50", .5], ["c90", .9], ["c99", .99]].forEach(([id, t]) => { const k = need(t); $(id).textContent = isFinite(k) ? fmt(k) + "回" + (cost ? `（${fmt(k * cost)}）` : "") : "-"; });
        let mean = p > 0 ? 1 / p : Infinity;
        if (c && p > 0) { mean = (1 - Math.pow(1 - p, c)) / p; }   /* 天井ありの平均：天井までの回数の期待値 */
        $("cMean").textContent = isFinite(mean) ? mean.toFixed(1) + "回" : "-";
        $("cNote").textContent = c ? `天井${fmt(c)}回までに自力で当たる確率は${pc(1 - Math.pow(1 - p, c))}。天井まで行く人は${pc(Math.pow(1 - p, c))}です。` : "天井なしで計算しています。";
    }

    /* シミュレーター */
    let pulls = 0, hits = 0, sinceHit = 0, recent = [], shareBox = null, shareText = "";
    function binomTail(n, p, h) {   /* P(X >= h) */
        let s = 0, t = Math.pow(1 - p, n);
        for (let k = 0; k < h; k++) { s += t; t = t * (n - k) / (k + 1) * p / (1 - p); }
        return Math.max(0, 1 - s);
    }
    function pull(k) {
        const p = P(), c = C();
        for (let i = 0; i < k; i++) {
            pulls++; sinceHit++;
            let hit = Math.random() < p, byCeil = false;
            if (!hit && c && sinceHit >= c) { hit = true; byCeil = true; }
            if (hit) { hits++; sinceHit = 0; }
            recent.push(hit ? (byCeil ? "c" : "h") : "m");
        }
        recent = recent.slice(-100);
        show(k);
    }
    function show(k) {
        const p = P(), c = C(), cost = COST();
        $("sN").textContent = fmt(pulls) + "回"; $("sHit").textContent = hits + "枚";
        $("sCeil").textContent = c ? fmt(c - sinceHit) + "回" : "-";
        $("sCost").textContent = cost ? fmt(pulls * cost) : "-";
        const last = recent.slice(-k);
        const got = last.filter((x) => x !== "m").length;
        $("sBig").textContent = got ? `${k === 1 ? "単発" : k + "連"}で当たり${got}枚！` : `${k === 1 ? "単発" : k + "連"}…当たりなし`;
        /* 運の良さ：天井なしで考えたとき、同じ回数で自分以上に当たる人の割合 */
        let luck = "";
        if (pulls && p > 0) {
            if (hits === 0) { const q = Math.pow(1 - p, pulls); luck = q < 0.2 ? `<span class="luck bad">${fmt(pulls)}回で0枚…下位${pc(q)}の不運</span>（同じ回数を引いた人の${pc(1 - q)}は1枚以上当たっています）` : `<span class="luck">${fmt(pulls)}回で0枚。まだ当たっていない人は${pc(q)}いるので、よくあることです</span>`; }
            else { const q = binomTail(pulls, p, hits); luck = q <= 0.5 ? `<span class="luck good">${fmt(pulls)}回で${hits}枚：上位${pc(q)}の運</span>` : `<span class="luck">${fmt(pulls)}回で${hits}枚：だいたい平均くらい（平均${(pulls * p).toFixed(1)}枚）</span>`; }
        }
        $("sLuck").innerHTML = luck;
        $("orbs").innerHTML = recent.slice(-50).map((x) => `<span class="orb ${x === "h" ? "hit" : x === "c" ? "ceil" : ""}" title="${x === "h" ? "当たり" : x === "c" ? "天井" : "はずれ"}">${x === "h" ? "★" : x === "c" ? "天" : ""}</span>`).join("");
        $("sNote").textContent = `最近50回の結果（★当たり、天＝天井）。排出率${(p * 100).toFixed(3).replace(/\.?0+$/, "")}%${c ? `・天井${c}回` : ""}で引いています。`;
        shareText = `ガチャシミュレーター：排出率${(p * 100).toFixed(3).replace(/\.?0+$/, "")}%を${fmt(pulls)}回引いて当たり${hits}枚${hits === 0 ? "…" : "！"}\n#ガチャシミュレーター`;
        if (window.TDShare && !shareBox) shareBox = TDShare.attach($("sNote"), () => shareText);
    }
    document.querySelectorAll(".pull-btns [data-k]").forEach((b) => b.addEventListener("click", () => pull(Number(b.dataset.k))));
    $("reset").addEventListener("click", () => { pulls = hits = sinceHit = 0; recent = []; $("sBig").textContent = "ボタンを押して、ガチャを引いてください"; $("sLuck").textContent = ""; $("orbs").textContent = ""; $("sN").textContent = "0回"; $("sHit").textContent = "0枚"; $("sCeil").textContent = C() ? C() + "回" : "-"; $("sCost").textContent = "0"; });

    function tab(t) {
        $("tabCalc").classList.toggle("on", t === "calc"); $("tabSim").classList.toggle("on", t === "sim");
        $("calcBox").hidden = t !== "calc"; $("simBox").hidden = t !== "sim";
    }
    $("tabCalc").addEventListener("click", () => tab("calc"));
    $("tabSim").addEventListener("click", () => tab("sim"));
    function upd() { try { localStorage.setItem(KEY, JSON.stringify({ p: $("p").value, ceil: $("ceil").value, cost: $("cost").value, n: $("n").value })); } catch (e) {} calc(); }
    ["p", "ceil", "cost", "n"].forEach((id) => $(id).addEventListener("input", upd));
    calc();
})();'''

make("gacha", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT)
