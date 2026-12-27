import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make

TITLE = "お年玉付年賀はがき2027 抽せん日・当せん番号チェック｜何枚で当たる？シミュレーター"
DESC = "2027年用お年玉付年賀はがきのお年玉くじの抽せん日（2027年1月25日）・賞品・当たる確率のまとめと、届いた年賀状の番号をまとめて照合できる当せん番号チェック。年賀状の枚数を入れると、何等が何枚当たるかを試せるシミュレーターつき。"

CSS = '''.kuji-form{ display:flex; flex-wrap:wrap; gap:10px 14px; align-items:flex-end; }
.kuji-form input[type="number"]{ width:110px; text-align:right; }
.cards{ display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 0; padding:0; list-style:none; }
.cards li{ padding:4px 8px; border:1px solid var(--line); border-radius:6px; background:#fff; font-variant-numeric:tabular-nums; font-size:.9rem; }
.cards li.w1{ border-color:#b45309; background:#fef3c7; font-weight:800; }
.cards li.w2{ border-color:#c0262d; background:#fff1f1; font-weight:800; }
.cards li.w3{ border-color:#15803d; background:#f0fdf4; font-weight:700; }
.win-nums{ display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:8px 12px; }
.win-nums input{ width:100%; font-variant-numeric:tabular-nums; }
textarea#myNums{ width:100%; min-height:110px; font-variant-numeric:tabular-nums; }
.hit-list li{ margin:2px 0; }
.status{ padding:8px 12px; border-left:4px solid var(--c); background:#fff5f5; font-weight:700; margin:0 0 12px; }
'''

BODY = '''<div class="td-banner">
    <h1>お年玉付年賀はがき2027 抽せん日・当せん番号チェック</h1>
    <p>2027年用お年玉付年賀はがきのお年玉くじは<strong>2027年1月25日（月）抽せん</strong>です。届いた年賀状の番号をまとめて照合できるチェッカーと、年賀状の枚数から何等が何枚当たるかを試せるシミュレーターです。</p>
</div>

<h2>年賀状は何枚あれば当たる？（シミュレーター）</h2>
<div class="f kuji-form">
    <div><label for="n">届いた年賀状の枚数</label><input type="number" id="n" min="1" max="10000000" step="1" value="50" inputmode="numeric"> 枚
        <div class="quick" id="quick"></div></div>
    <button type="button" class="btn" id="draw">抽せんする</button>
</div>
<div class="result" id="result" hidden aria-live="polite">
    <p class="big" id="resTitle"></p>
    <div class="stats">
        <div class="stat"><span class="k">1等（現金30万円）</span><span class="v" id="r1"></span></div>
        <div class="stat"><span class="k">2等（カタログギフト）</span><span class="v" id="r2"></span></div>
        <div class="stat"><span class="k">3等（切手シート）</span><span class="v" id="r3"></span></div>
    </div>
    <p class="note" id="resNote"></p>
    <ul class="cards" id="cards" aria-label="年賀状の番号"></ul>
</div>

<h2 id="check"><span class="nb">当せん番号チェック</span><span class="nb">（2027年1月25日の</span><span class="nb">抽せん後）</span></h2>
<p class="status" id="status"></p>
<div class="f">
    <label for="myNums">手元の年賀状の番号（6桁）</label>
    <textarea id="myNums" inputmode="numeric" placeholder="123456&#10;098765&#10;（改行・スペース・カンマ区切りで、まとめて入れられます）"></textarea>
    <p class="note" style="margin-top:2px">入れた番号はこの端末の中だけに保存され、どこにも送られません。</p>
    <div class="win-nums" style="margin-top:8px">
        <div><label for="w1">1等の当せん番号（6桁）</label><input type="text" id="w1" inputmode="numeric" maxlength="6"></div>
        <div><label for="w2">2等（下5桁）</label><input type="text" id="w2" inputmode="numeric" maxlength="5"></div>
        <div><label for="w3a">3等（下2桁）</label><input type="text" id="w3a" inputmode="numeric" maxlength="2"></div>
        <div><label for="w3b">3等（下2桁）</label><input type="text" id="w3b" inputmode="numeric" maxlength="2"></div>
        <div><label for="w3c">3等（下2桁）</label><input type="text" id="w3c" inputmode="numeric" maxlength="2"></div>
    </div>
</div>
<div class="result" id="chk" hidden aria-live="polite">
    <p class="big" id="chkTitle"></p>
    <ul class="hit-list" id="chkList"></ul>
</div>
'''

ARTICLE = '''<h2>2027年用お年玉付年賀はがきの抽せん日と引き換え期間</h2>
<table>
<tbody>
<tr><th>抽せん日</th><td>2027年1月25日（月）</td></tr>
<tr><th>当せん番号の発表</th><td>抽せん日に日本郵便のWebサイトなどで発表</td></tr>
<tr><th>賞品の引き換え期間</th><td>2027年1月26日（火）〜7月26日（月）</td></tr>
<tr><th>引き換え場所</th><td>郵便局の窓口（当せんした年賀はがきを持っていく）</td></tr>
</tbody>
</table>
<p class="note">日本郵便の発表（2026年8月）をもとにしています。くわしい引き換え方法は日本郵便の案内で確かめてください。</p>

<h2>賞品と当たる確率</h2>
<table>
<thead><tr><th>等級</th><th>賞品</th><th>当たる確率</th><th>当せん番号の見方</th></tr></thead>
<tbody>
<tr><td>1等</td><td>現金30万円</td><td class="num">100万本に1本</td><td>6桁がすべて同じ</td></tr>
<tr><td>2等</td><td>賞品カタログギフト</td><td class="num">10万本に1本</td><td>下5桁が同じ</td></tr>
<tr><td>3等</td><td>お年玉切手シート</td><td class="num">100本に3本</td><td>下2桁が3つのどれかと同じ</td></tr>
</tbody>
</table>
<p>2026年用では2等が「1万本に1本」だったので、2027年用は2等が当たりにくくなりました。1等と3等の確率は変わりません。</p>

<h2>年賀状は何枚あれば当たる？</h2>
<p>3等（お年玉切手シート）は100枚に3枚の割合で当たります。届いた年賀状の枚数ごとに1枚以上当たる確率はこうなります。</p>
<table>
<thead><tr><th>年賀状の枚数</th><th>3等が1枚以上</th><th>3等の平均</th><th>2等が1枚以上</th><th>1等が1枚以上</th></tr></thead>
<tbody>
<tr><td>10枚</td><td class="num">26.3%</td><td class="num">0.3枚</td><td class="num">0.01%</td><td class="num">0.001%</td></tr>
<tr><td>20枚</td><td class="num">45.6%</td><td class="num">0.6枚</td><td class="num">0.02%</td><td class="num">0.002%</td></tr>
<tr><td>30枚</td><td class="num">59.9%</td><td class="num">0.9枚</td><td class="num">0.03%</td><td class="num">0.003%</td></tr>
<tr><td>50枚</td><td class="num">78.2%</td><td class="num">1.5枚</td><td class="num">0.05%</td><td class="num">0.005%</td></tr>
<tr><td>100枚</td><td class="num">95.2%</td><td class="num">3枚</td><td class="num">0.1%</td><td class="num">0.01%</td></tr>
</tbody>
</table>
<p>年賀状が30枚あれば、6割くらいの確率で切手シートが1枚は当たります。1等の30万円は年賀状を100枚もらう人でも1万人に1人です。</p>

<h2>当せん番号の見方</h2>
<ul>
<li>年賀はがきの下（または裏）にある<strong>6桁の番号</strong>がくじの番号です。組の番号はありません。</li>
<li><strong>1等</strong>は6桁すべて、<strong>2等</strong>は下5桁、<strong>3等</strong>は下2桁が当せん番号と同じなら当たりです。3等の当せん番号は3つあります。</li>
<li>上のチェッカーに番号をまとめて入れておけば、抽せんのあとに当せん番号を入れるだけで、どれが当たりか分かります。</li>
</ul>

<h2>よくある質問</h2>
<p><strong>Q. 2027年のお年玉くじの抽せん日はいつですか？</strong><br>A. 2027年1月25日（月）です。当せん番号は抽せん日に発表されます。</p>
<p><strong>Q. いつまでに引き換えればいいですか？</strong><br>A. 2027年1月26日（火）から7月26日（月）までです。過ぎると引き換えられないので、早めに郵便局へ持っていきましょう。</p>
<p><strong>Q. 自分で買った年賀はがき（書き損じ・余り）も当たりますか？</strong><br>A. 当せん番号と同じなら、手元に残った年賀はがきも当たりです。出さなかったはがきの番号もチェッカーに入れて確かめてみてください。</p>
<p><strong>Q. 年賀状の発行枚数が減ると当たりにくくなりますか？</strong><br>A. 確率は「100万本に1本」のように番号の割合で決まっているので、発行枚数が減っても、1枚あたりの当たりやすさは変わりません。</p>

<h2>注意</h2>
<ul>
<li>シミュレーターは確率どおりに作った架空の抽せんです。実際の当せん番号とは関係ありません。</li>
<li>当せん番号は抽せんのあと日本郵便の発表で必ず確かめてください。</li>
</ul>
<p>宝くじも試してみたい人は<a href="/takarakuji/">宝くじシミュレーター</a>へ。</p>
'''

SCRIPT = r'''(function () {
    const $ = (id) => document.getElementById(id);
    /* 2027年用の当せん番号。1月25日の抽せん後に入れる（null のあいだは、自分で入れた番号で照合） */
    const RESULTS = null; /* 例：{ w1: "123456", w2: "23456", w3: ["12", "34", "56"] } */
    const P1 = 1 / 1000000, P2 = 1 / 100000, P3 = 3 / 100;
    const KEY = "tooldock-nenga-kuji-2027";

    [10, 30, 50, 100, 200, 1000].forEach((v) => {
        const b = document.createElement("button"); b.type = "button"; b.textContent = v + "枚";
        b.addEventListener("click", () => { $("n").value = v; draw(); });
        $("quick").appendChild(b);
    });

    /* シミュレーター：番号を6桁ランダムに作り、架空の当せん番号で照合する */
    let shareText = "", shareBox = null, card = null;
    function draw() {
        const n = Math.max(1, Math.min(10000000, Math.floor(Number($("n").value) || 0)));
        $("n").value = n;
        const rnd = (k) => String(Math.floor(Math.random() * 10 ** k)).padStart(k, "0");
        const w1 = rnd(6), w2 = rnd(5), w3 = [];
        while (w3.length < 3) { const x = rnd(2); if (!w3.includes(x)) w3.push(x); }
        let cards, res;
        const cnt = [0, 0, 0, 0];
        if (n <= 2000) {
            /* 2,000枚まで：1枚ずつ番号を作って照合する */
            cards = [];
            for (let i = 0; i < n; i++) cards.push(rnd(6));
            res = cards.map((c) => c === w1 ? 1 : c.slice(1) === w2 ? 2 : w3.includes(c.slice(4)) ? 3 : 0);
            res.forEach((r) => cnt[r]++);
        } else {
            /* それより多いとき：当たりの枚数だけを確率どおりに決め、当たりの番号だけを作る */
            const binom = (m, p) => {
                const mean = m * p;
                if (mean < 50) { const L = Math.exp(-mean); let k = 0, q = 1; do { k++; q *= Math.random(); } while (q > L); return k - 1; }
                const z = Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random());
                return Math.max(0, Math.round(mean + z * Math.sqrt(mean * (1 - p))));
            };
            cnt[1] = binom(n, P1); cnt[2] = binom(n, P2 - P1); cnt[3] = binom(n, P3);
            cnt[0] = n - cnt[1] - cnt[2] - cnt[3];
            cards = []; res = [];
            for (let i = 0; i < Math.min(cnt[1], 300); i++) { cards.push(w1); res.push(1); }
            for (let i = 0; i < Math.min(cnt[2], 300); i++) { let c; do { c = rnd(1) + w2; } while (c === w1); cards.push(c); res.push(2); }
            for (let i = 0; i < Math.min(cnt[3], 300); i++) { cards.push(rnd(4) + w3[Math.floor(Math.random() * 3)]); res.push(3); }
        }
        $("r1").textContent = cnt[1].toLocaleString("ja-JP") + "枚"; $("r2").textContent = cnt[2].toLocaleString("ja-JP") + "枚"; $("r3").textContent = cnt[3].toLocaleString("ja-JP") + "枚";
        const best = cnt[1] ? "1等（現金30万円）が当たった！！" : cnt[2] ? "2等が当たった！" : cnt[3] ? `3等（切手シート）が${cnt[3].toLocaleString("ja-JP")}枚当たった` : "ざんねん、はずれ…";
        $("resTitle").textContent = `年賀状${n.toLocaleString("ja-JP")}枚 → ${best}`;
        const any3 = 1 - Math.pow(1 - P3, n);
        $("resNote").textContent = `${n.toLocaleString("ja-JP")}枚で3等が1枚以上当たる確率は${any3 >= 0.9995 ? "99.9%以上" : (any3 * 100).toFixed(1) + "%"}、平均は${(n * P3).toLocaleString("ja-JP", { maximumFractionDigits: 1 })}枚です。${n > 2000 ? "当たった番号だけを、1等・2等から順に300枚まで表示しています" : "当たった番号に色がつきます"}（この抽せんの当せん番号：1等 ${w1}／2等 下5桁 ${w2}／3等 下2桁 ${w3.join("・")}）。`;
        const ul = $("cards"); ul.textContent = "";
        cards.map((c, i) => [c, res[i]]).sort((a, b) => (a[1] || 9) - (b[1] || 9)).slice(0, 300).forEach(([c, r]) => {
            const li = document.createElement("li"); li.textContent = c; if (r) { li.className = "w" + r; li.title = r + "等"; }
            ul.appendChild(li);
        });
        $("result").hidden = false;
        card = { art: "hagaki", n, hit: !!(cnt[1] || cnt[2] || cnt[3]), v: cnt[1] ? "1等 当せん！" : cnt[2] ? "2等 当せん！" : cnt[3] ? `3等 ${cnt[3].toLocaleString("ja-JP")}枚` : "はずれ…", sub: cnt[1] ? "現金30万円" : !cnt[2] && cnt[3] ? "お年玉切手シート" : "" };
        shareText = `お年玉付年賀はがきシミュレーター：年賀状${n.toLocaleString("ja-JP")}枚 → ${best}\n#お年玉付年賀はがき #年賀状`;
        if (window.TDShare && !shareBox) shareBox = TDShare.attach($("resNote"), () => shareText, { image: () => card });
        if (shareBox) shareBox.update();
    }
    $("draw").addEventListener("click", draw);

    /* 当せん番号チェック */
    const status = $("status");
    status.textContent = RESULTS ? "2027年用の当せん番号を入れてあります。手元の番号を入れると当たりが分かります。"
        : "抽せんは2027年1月25日（月）です。いまのうちに手元の年賀状の番号を入れておけば、抽せんのあと当せん番号が入ったときに当たりが分かります（発表された番号を自分で入れて確かめることもできます）。";
    if (RESULTS) {
        $("w1").value = RESULTS.w1; $("w2").value = RESULTS.w2;
        ["w3a", "w3b", "w3c"].forEach((id, i) => { $(id).value = RESULTS.w3[i]; });
    }
    try { const s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && s.nums) $("myNums").value = s.nums; } catch (e) {}
    function check() {
        const nums = ($("myNums").value.match(/\d{6}/g) || []);
        try { localStorage.setItem(KEY, JSON.stringify({ nums: $("myNums").value })); } catch (e) {}
        const w1 = $("w1").value.trim(), w2 = $("w2").value.trim();
        const w3 = ["w3a", "w3b", "w3c"].map((id) => $(id).value.trim()).filter((x) => /^\d{2}$/.test(x));
        const ready = /^\d{6}$/.test(w1) || /^\d{5}$/.test(w2) || w3.length;
        if (!nums.length || !ready) { $("chk").hidden = true; return; }
        const hits = [];
        nums.forEach((c) => {
            if (c === w1) hits.push([c, "1等（現金30万円）"]);
            else if (/^\d{5}$/.test(w2) && c.slice(1) === w2) hits.push([c, "2等（カタログギフト）"]);
            else if (w3.includes(c.slice(4))) hits.push([c, "3等（お年玉切手シート）"]);
        });
        $("chkTitle").textContent = hits.length ? `${nums.length}枚のうち、${hits.length}枚が当たり！` : `${nums.length}枚を確かめました。当たりはありませんでした`;
        $("chkList").innerHTML = hits.map(([c, t]) => `<li><b>${c}</b>：${t}</li>`).join("");
        $("chk").hidden = false;
    }
    ["myNums", "w1", "w2", "w3a", "w3b", "w3c"].forEach((id) => $(id).addEventListener("input", check));
    check();
})();'''

make("nenga-kuji", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT)
