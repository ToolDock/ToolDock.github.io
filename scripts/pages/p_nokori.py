import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make

TITLE = "人生の残り回数カウンター｜あと何回、正月・桜・誕生日を迎えられる？"
DESC = "生年月日を入れるだけで、平均寿命まで生きたとして、あと何回お正月・桜・誕生日・満月・週末を迎えられるか、心臓があと何億回動くかなど、30以上の「人生の残り回数」を数えるツール。オリンピックやワールドカップ、2035年の皆既日食、2061年のハレー彗星を見られるかもわかります。"

CSS = '''.grid{ display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:10px 14px; }
.grid input, .grid select{ width:100%; }
.cards{ display:grid; grid-template-columns:repeat(auto-fill, minmax(128px, 1fr)); gap:6px; margin:6px 0 10px; }
@media (max-width:600px){ .card{ padding:8px 6px; } .card .k{ font-size:.75rem; } .card .v{ font-size:1.3rem; } }
.card{ background:#fff; border:1px solid var(--line); padding:10px 12px; text-align:center; }
.grp{ font-size:1rem; margin:14px 0 4px; }
.card .k{ display:block; font-size:.85rem; font-weight:700; color:#5c6470; }
.card .v{ display:block; font-size:1.7rem; font-weight:900; line-height:1.3; }
.card .v small{ font-size:.9rem; font-weight:700; }
.card.hot .v{ color:var(--c); }
.events li{ margin:4px 0; }
.lifebar{ height:14px; background:#eee; border-radius:99px; overflow:hidden; margin:6px 0 2px; }
.lifebar span{ display:block; height:100%; background:var(--c); }
'''

BODY = '''<div class="td-banner">
    <h1>人生の残り回数カウンター</h1>
    <p>生年月日を入れると、あと何回お正月・桜・誕生日を迎えられるかを数えます。数字にすると1回1回が少し大切に思えるかもしれません。</p>
</div>

<div class="f grid">
    <div><label for="bd">生年月日</label><input type="date" id="bd" value="2000-04-01"></div>
    <div><label for="sex">性別（平均寿命に使う）</label><select id="sex"><option value="m">男性（81歳）</option><option value="f">女性（87歳）</option></select></div>
    <div><label for="life">何歳まで生きるとして</label><input type="number" id="life" min="1" max="120" step="1" value="81" inputmode="numeric"></div>
    <div><label for="sleep">1日の睡眠時間</label><input type="number" id="sleep" min="0" max="24" step="0.5" value="7" inputmode="decimal"></div>
    <div><label for="phone">1日にスマホを見る時間</label><input type="number" id="phone" min="0" max="24" step="0.5" value="3" inputmode="decimal"></div>
</div>

<div class="result" aria-live="polite">
    <p class="big" id="head"></p>
    <div class="lifebar"><span id="bar"></span></div>
    <p class="note" id="barNote"></p>
    <div id="cards"></div>
    <h3 style="margin:14px 0 4px">見られるかもしれない、これからの出来事</h3>
    <ul class="events" id="events"></ul>
    <p class="note" id="share">平均寿命は、厚生労働省「令和5年簡易生命表」の値（男性81.09歳・女性87.14歳）を丸めたものです。</p>
</div>
'''

ARTICLE = '''<h2>どうやって数えている？</h2>
<p>今日から「何歳まで生きるとして」に入れた年齢の誕生日までのあいだを数えています。日付で決まるものは、カレンダーでぴったり数えた回数（「あと○回」）、平均の頻度で数えたものは「約○回」と出します。</p>
<table>
<thead><tr><th>項目</th><th>数え方・めやす</th></tr></thead>
<tbody>
<tr><td>お正月・誕生日・クリスマス</td><td>その日付が来る回数</td></tr>
<tr><td>桜・夏</td><td>4月1日・8月1日が来る回数</td></tr>
<tr><td>休みの土日・金曜日の夜・給料日（25日）・13日の金曜日・うるう日・誕生日が土日</td><td>カレンダーで1日ずつ数えた回数</td></tr>
<tr><td>満月</td><td>1年に約12.4回（月の満ち欠けは約29.5日）</td></tr>
<tr><td>ブルームーン</td><td>約2.7年に1回</td></tr>
<tr><td>三大流星群</td><td>しぶんぎ座・ペルセウス座・ふたご座で1年に3回</td></tr>
<tr><td>太陽のまわりを進む距離</td><td>地球の公転：1年に約9.4億km</td></tr>
<tr><td>自転で運ばれる距離</td><td>日本（北緯35°くらい）で1日に約3.3万km</td></tr>
<tr><td>心臓の鼓動・呼吸</td><td>大人の平均で1分に約70回・約16回</td></tr>
<tr><td>まばたき</td><td>起きているあいだ（24時間から睡眠時間を引いた時間）に1分約20回</td></tr>
<tr><td>食事・歯みがき・トイレ</td><td>1日3回・2回・6回</td></tr>
<tr><td>睡眠時間・スマホを見る時間</td><td>入力した1日の時間（はじめは睡眠7時間・スマホ3時間）を残りの日数ぶん足した時間</td></tr>
<tr><td>歩く距離</td><td>1日約6,000歩、歩幅70cmとして（大人の平均歩数はおよそ6,000〜7,000歩）</td></tr>
<tr><td>髪・手の爪が伸びる長さ</td><td>1か月に約1cm・約3mm</td></tr>
<tr><td>参議院選挙・統一地方選挙</td><td>2028年から3年ごと・2027年から4年ごと</td></tr>
<tr><td>衆議院選挙</td><td>解散があるので決まっていない。戦後の平均で約2.8年に1回</td></tr>
<tr><td>総理大臣の交代</td><td>戦後の平均で約2.3年に1回</td></tr>
<tr><td>オリンピック・ワールドカップ</td><td>夏は2028年、冬とW杯は2030年から4年ごと</td></tr>
</tbody>
</table>

<h2>平均寿命について</h2>
<p>最初に入っている年齢は、厚生労働省「令和5年簡易生命表」の平均寿命（男性81.09歳、女性87.14歳）です。平均寿命は「0歳の人があと何年生きるか」の平均なので、いまの年齢が高い人ほど、実際にはもう少し長く生きる見込みになります（平均余命）。好きな年齢に変えて試してください。</p>

<h2>日本で見られる、めずらしい天体ショー</h2>
<table>
<thead><tr><th>日付</th><th>出来事</th></tr></thead>
<tbody>
<tr><td>2035年9月2日</td><td>皆既日食（北陸・北関東などで見られる）</td></tr>
<tr><td>2061年7月ごろ</td><td>ハレー彗星がもどってくる（約76年に1度）</td></tr>
</tbody>
</table>

<h2>このツールについて</h2>
<p>残りの回数はあくまで計算上のめやすです。数字を見て「あと○回しかない」と落ちこむより、「今年のお正月も、桜もちゃんと楽しもう」と思うきっかけにしてもらえたらうれしいです。</p>
'''

SCRIPT = r'''(function () {
    const $ = (id) => document.getElementById(id);
    const KEY = "tooldock-nokori";
    const LIFE = { m: 81, f: 87 };
    try { const s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s) { $("bd").value = s.bd; $("sex").value = s.sex; $("life").value = s.life; if (s.sleep !== undefined) $("sleep").value = s.sleep; if (s.phone !== undefined) $("phone").value = s.phone; } } catch (e) {}
    const fmt = (v) => Math.round(v).toLocaleString("ja-JP");
    /* from（含まない）〜 to（含む）にmonth/day が何回あるか */
    function countMD(from, to, m, d) {
        let n = 0;
        for (let y = from.getFullYear(); y <= to.getFullYear(); y++) { const t = new Date(y, m - 1, d); if (t > from && t <= to) n++; }
        return n;
    }
    const years = (from, to, start, step) => { const out = []; for (let y = start; y <= to.getFullYear(); y += step) if (new Date(y, 6, 1) > from) out.push(y); return out; };
    let shareBox = null, shareText = "", card = [0, 0];
    function calc() {
        const bd = new Date($("bd").value + "T00:00:00");
        if (isNaN(bd)) return;
        const life = Math.max(1, Math.min(120, Number($("life").value) || 80));
        try { localStorage.setItem(KEY, JSON.stringify({ bd: $("bd").value, sex: $("sex").value, life, sleep: $("sleep").value, phone: $("phone").value })); } catch (e) {}
        const now = new Date(); now.setHours(0, 0, 0, 0);
        const end = new Date(bd); end.setFullYear(bd.getFullYear() + life);
        let age = now.getFullYear() - bd.getFullYear(); if (now < new Date(now.getFullYear(), bd.getMonth(), bd.getDate())) age--;
        const days = Math.max(0, (end - now) / 86400000), yrs = days / 365.2425;
        if (end <= now) { $("head").textContent = `${life}歳はもう過ぎています。年齢を大きくしてください`; $("cards").innerHTML = ""; $("events").innerHTML = ""; return; }
        $("head").textContent = `${life}歳まであと${fmt(days)}日（約${yrs.toFixed(1)}年）`;
        const lived = (now - bd) / (end - bd);
        $("bar").style.width = (lived * 100).toFixed(1) + "%";
        $("barNote").textContent = `いま${age}歳。人生の${(lived * 100).toFixed(1)}%が過ぎました。`;
        /* 日付で数えるもの（ぴったり）と平均の頻度で数えるもの（約） */
        const dayCount = (test) => { let n = 0; const d = new Date(now); d.setDate(d.getDate() + 1); for (; d <= end; d.setDate(d.getDate() + 1)) if (test(d)) n++; return n; };
        const leap = dayCount((d) => d.getMonth() === 1 && d.getDate() === 29);
        const fri13 = dayCount((d) => d.getDay() === 5 && d.getDate() === 13);
        const fri = dayCount((d) => d.getDay() === 5);
        const weekend = dayCount((d) => d.getDay() === 0 || d.getDay() === 6);
        const pay = dayCount((d) => d.getDate() === 25);
        const bdWeekend = dayCount((d) => d.getMonth() === bd.getMonth() && d.getDate() === bd.getDate() && (d.getDay() === 0 || d.getDay() === 6));
        const every = (start, step) => years(now, end, start, step).length;
        const sleepH = Math.max(0, Math.min(24, Number($("sleep").value) || 0)), phoneH = Math.max(0, Math.min(24, Number($("phone").value) || 0));
        const awakeMin = days * (24 - sleepH) * 60, allMin = days * 24 * 60;
        const G = [
            ["季節と行事", [
                ["お正月", countMD(now, end, 1, 1), "回", 1], ["桜（お花見）", countMD(now, end, 4, 1), "回", 1], ["夏", countMD(now, end, 8, 1), "回", 1],
                ["誕生日", countMD(now, end, bd.getMonth() + 1, bd.getDate()), "回", 1], ["クリスマス", countMD(now, end, 12, 25), "回", 1]
            ]],
            ["カレンダー", [
                ["休みの土日", weekend, "日"], ["金曜日の夜", fri, "回"], ["給料日（毎月25日）", pay, "回"], ["13日の金曜日", fri13, "回"],
                ["うるう日（2月29日）", leap, "回"], ["誕生日が土日になる", bdWeekend, "回"]
            ]],
            ["空と宇宙", [
                ["満月", yrs * 12.37, "回", 0, 1], ["ブルームーン（ひと月に2回目の満月）", yrs / 2.72, "回", 0, 1], ["三大流星群", yrs * 3, "回", 0, 1],
                ["地球が太陽のまわりを進む距離", yrs * 9.4, "億km", 0, 1], ["地球の自転で運ばれる距離（日本）", days * 3.3 / 1e4, "億km", 0, 1]
            ]],
            ["からだ", [
                ["心臓の鼓動", allMin * 70 / 1e8, "億回", 0, 1], ["呼吸", allMin * 16 / 1e8, "億回", 0, 1], ["まばたき", awakeMin * 20 / 1e8, "億回", 0, 1],
                ["食事", days * 3, "回", 0, 1], ["歯みがき", days * 2, "回", 0, 1], ["トイレ", days * 6, "回", 0, 1],
                ["歩く距離", days * 6000 * 0.7 / 1000, "km", 0, 1], ["睡眠時間", days * sleepH / 24 / 365.2425, "年", 0, 1], ["スマホを見る時間", days * phoneH / 24 / 365.2425, "年", 0, 1],
                ["髪が伸びる長さ", yrs * 12 / 100, "m", 0, 1], ["手の爪が伸びる長さ", yrs * 12 * 0.3, "cm", 0, 1]
            ]],
            ["社会のできごと", [
                ["参議院選挙", every(2028, 3), "回"], ["統一地方選挙", every(2027, 4), "回"], ["衆議院選挙", yrs / 2.8, "回", 0, 1], ["総理大臣の交代", yrs / 2.3, "回", 0, 1]
            ]]
        ];
        /* 1万をこえたら「○万」にして、スマホでも1行に入れる */
        const num = (v) => v >= 1e4 ? (v >= 1e5 ? Math.round(v / 1e4) : (Math.round(v / 1e3) / 10)) + "万" : v >= 100 ? fmt(v) : v >= 10 ? Math.round(v).toString() : (Math.round(v * 10) / 10).toString();
        $("cards").innerHTML = G.map(([g, items]) => `<h3 class="grp">${g}</h3><div class="cards">` + items.map(([k, v, u, hot, approx]) =>
            `<div class="card${hot ? " hot" : ""}"><span class="k">${k}</span><span class="v">${approx ? "約" : "あと"}${num(v)}<small>${u}</small></span></div>`).join("") + "</div>").join("");
        const C = [["お正月", countMD(now, end, 1, 1)], ["桜", countMD(now, end, 4, 1)]];
        const ageAt = (y, m, d) => { let a = y - bd.getFullYear(); if (new Date(y, m - 1, d) < new Date(y, bd.getMonth(), bd.getDate())) a--; return a; };
        const so = years(now, end, 2028, 4), wo = years(now, end, 2030, 4), wc = years(now, end, 2030, 4);
        const ev = [
            `夏のオリンピック：あと<b>${so.length}回</b>（次は2028年ロサンゼルス）`,
            `冬のオリンピック：あと<b>${wo.length}回</b>`,
            `サッカーワールドカップ：あと<b>${wc.length}回</b>`,
            new Date(2035, 8, 2) <= end ? `2035年9月2日の皆既日食：<b>見られる</b>（そのとき${ageAt(2035, 9, 2)}歳）` : "2035年9月2日の皆既日食：この年齢までだと見られない",
            new Date(2061, 6, 28) <= end ? `2061年のハレー彗星：<b>見られる</b>（そのとき${ageAt(2061, 7, 28)}歳）` : "2061年のハレー彗星：この年齢までだと見られない…"
        ];
        $("events").innerHTML = ev.map((t) => `<li>${t}</li>`).join("");
        card = [C[0][1], C[1][1]];
        shareText = `わたしが${life}歳まで生きるとしたら、お正月はあと${C[0][1]}回、桜はあと${C[1][1]}回でした\n#人生の残り回数`;
        if (window.TDShare && !shareBox) shareBox = TDShare.attach($("share"), () => shareText, { image: () => ({ k: `${$("life").value}歳まで生きるとしたら`, v: `桜はあと${card[1]}回`, s: [`お正月はあと${card[0]}回`] }) });
        if (shareBox) shareBox.update();
    }
    $("sex").addEventListener("change", () => { $("life").value = LIFE[$("sex").value]; calc(); });
    ["bd", "life", "sleep", "phone"].forEach((id) => $(id).addEventListener("input", calc));
    calc();
})();'''

make("nokori", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT)
