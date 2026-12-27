import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make

TITLE = "お年玉の相場計算2027｜年齢・学年別の金額のめやすと合計がすぐわかる"
DESC = "お年玉をあげる子どもの年齢・学年を入れるだけで、相場どおりの金額と合計がすぐわかる計算ツール（2027年のお正月向け）。金額は全国5,000人の調査（インテージ）で最も多かった金額帯がもと。未就学児・小学生・中学生・高校生・大学生の相場の一覧、控えめ／ふつう／多めの切り替え、用意するお札の枚数（新札の準備）もわかります。"

CSS = '''.kids{ list-style:none; margin:0; padding:0; }
.kid{ display:grid; grid-template-columns:1fr 1.4fr auto auto; gap:8px; align-items:center; padding:8px 0; border-bottom:1px solid var(--line); }
.kid input[type="text"]{ width:100%; }
.kid select{ width:100%; }
.kid .amt{ font-weight:800; white-space:nowrap; min-width:5.5em; text-align:right; }
.kid .del{ border:0; background:none; font-size:1.2rem; color:#999; cursor:pointer; }
.add-row{ display:flex; flex-wrap:wrap; gap:8px; margin:10px 0 0; }
.style-seg{ display:flex; gap:6px; margin:6px 0 12px; flex-wrap:wrap; }
.style-seg label{ flex:1 1 90px; padding:8px 10px; border:1px solid var(--line-input); border-radius:var(--r-ctl); cursor:pointer; text-align:center; font-weight:700; }
.style-seg label:has(input:checked){ border-color:var(--c); background:color-mix(in srgb, var(--c) 8%, #fff); color:var(--c); }
.style-seg input{ position:absolute; opacity:0; pointer-events:none; }
.bills{ margin:6px 0 0; }
.source{ font-size:.85rem; color:#5c6470; margin:-4px 0 18px; padding-top:6px; border-top:1px dashed var(--line); }
@media (max-width:600px){ .kid{ grid-template-columns:1fr 1fr auto; } .kid input[type="text"]{ grid-column:1 / -1; } }
'''

BODY = '''<div class="td-banner">
    <h1>お年玉の相場計算2027（年齢・学年別）</h1>
    <p>お年玉をあげる子どもの学年を選ぶだけで、相場どおりの金額と合計がわかります。金額は全国5,000人の調査（インテージ「2026年お年玉調査」）で最も多かった金額がもとです。用意するお札の枚数も出るので新札の準備にも使えます。</p>
</div>

<div class="f">
    <span class="label">金額の考え方</span>
    <div class="style-seg" role="radiogroup" aria-label="金額の考え方">
        <label><input type="radio" name="style" value="0">控えめ</label>
        <label><input type="radio" name="style" value="1" checked>ふつう（相場）</label>
        <label><input type="radio" name="style" value="2">多め</label>
    </div>
    <span class="label">あげる子ども</span>
    <ul class="kids" id="kids"></ul>
    <div class="add-row">
        <button type="button" class="btn sub" id="add">＋ 子どもを足す</button>
        <button type="button" class="btn sub" id="clear">全部消す</button>
    </div>
</div>

<div class="result" id="result" aria-live="polite">
    <p class="big" id="total"></p>
    <div class="stats" id="byAge"></div>
    <p class="bills" id="bills"></p>
    <p class="note" id="resNote"></p>
</div>
'''

ARTICLE = '''<h2>全国5,000人に聞いたお年玉の調査（2026年）</h2>
<p>インテージが2025年11月19日〜25日に、全国の15〜79歳の男女5,000人に行った「2026年お年玉調査」の主な結果です。</p>
<h3>渡す相手1人あたりの金額（最も多かった金額帯）</h3>
<table>
<thead><tr><th>渡す相手</th><th>最も多かった金額</th></tr></thead>
<tbody>
<tr><td>小学生未満</td><td>1〜1,000円（43.7%）</td></tr>
<tr><td>小学校低学年</td><td>2,001〜3,000円</td></tr>
<tr><td>小学校高学年</td><td>4,001〜5,000円</td></tr>
<tr><td>中学生</td><td>4,001〜5,000円</td></tr>
<tr><td>高校生</td><td>9,001〜1万円</td></tr>
<tr><td>大学生</td><td>9,001〜1万円</td></tr>
</tbody>
</table>
<p>中学生から高校生になると、金額が5,000円から1万円へと<strong>倍になる</strong>のが大きな区切りです。</p>
<h3>お年玉の予算の合計（1人あたりの平均）</h3>
<table>
<thead><tr><th>年</th><th>予算の合計（平均）</th></tr></thead>
<tbody>
<tr><td>2024年</td><td class="num">25,099円</td></tr>
<tr><td>2025年</td><td class="num">24,775円</td></tr>
<tr><td>2026年</td><td class="num">24,039円</td></tr>
</tbody>
</table>
<p>予算は2年続けて少しずつ減っています。</p>
<h3>キャッシュレスでもらいたい人が増加</h3>
<p>お年玉を「スマホのキャッシュレス決済」でもらいたいと答えた人は<strong>38.5%</strong>で、前の年（30.5%）より8ポイント増え、2023年に調べ始めてからいちばん多くなりました。</p>
<p class="source">出典：<a href="https://www.intage.co.jp/news/7129/" rel="noopener">株式会社インテージ「2026年お年玉調査 キャッシュレスでもらいたい39%で8ポイント増」</a>（2025年12月発表）</p>

<h2>お年玉の相場（年齢・学年別）</h2>
<p>このツールの金額は、上の調査で<strong>渡す相手1人あたりの金額として最も多かった金額帯</strong>をもとにしています。</p>
<table>
<thead><tr><th>年齢・学年</th><th>調査で最も多かった金額</th><th>控えめ</th><th>ふつう（相場）</th><th>多め</th></tr></thead>
<tbody>
<tr><td>小学生未満</td><td>1〜1,000円（43.7%）</td><td class="num">500円</td><td class="num">1,000円</td><td class="num">2,000円</td></tr>
<tr><td>小学校低学年（1〜3年）</td><td>2,001〜3,000円</td><td class="num">2,000円</td><td class="num">3,000円</td><td class="num">5,000円</td></tr>
<tr><td>小学校高学年（4〜6年）</td><td>4,001〜5,000円</td><td class="num">3,000円</td><td class="num">5,000円</td><td class="num">10,000円</td></tr>
<tr><td>中学生</td><td>4,001〜5,000円</td><td class="num">3,000円</td><td class="num">5,000円</td><td class="num">10,000円</td></tr>
<tr><td>高校生</td><td>9,001〜1万円</td><td class="num">5,000円</td><td class="num">10,000円</td><td class="num">20,000円</td></tr>
<tr><td>大学生・専門学生</td><td>9,001〜1万円</td><td class="num">5,000円</td><td class="num">10,000円</td><td class="num">20,000円</td></tr>
</tbody>
</table>
<ul>
<li><strong>ふつう（相場）</strong>は、調査で最も多かった金額帯のきりのいい上限（たとえば「4,001〜5,000円」なら5,000円）です。</li>
<li><strong>控えめ・多め</strong>はその前後の渡しやすいお札の金額にしたこのサイトのめやすです。</li>
<li>計算結果の「全国の平均」は上の調査のお年玉の予算の合計（平均24,039円）です。</li>
</ul>
<p class="note">地域や家庭、相手との関係（自分の子・甥や姪・孫・知人の子）によって金額は変わるので、親戚どうしで相談して決めるのがいちばんです。</p>
<p>「学年 × 500円」（小1なら500円、小6なら3,000円）や「学年 × 1,000円」と決めている家庭もあります。きょうだいで差がつきすぎないよう、同じ考え方で決めておくと揉めにくくなります。</p>

<h2>お年玉は何歳から何歳まで？</h2>
<ul>
<li><strong>何歳から</strong>：お金の意味がわからない0〜2歳は、あげない・おもちゃやお菓子にする家庭も多いです。あげるなら1,000円くらいまでが多めです。</li>
<li><strong>何歳まで</strong>：高校卒業まで、または大学生・専門学生のうち（20歳くらい）まで、という家庭が多いです。社会人になったら終わり、と決めておくと分かりやすいです。</li>
</ul>

<h2>お札の準備とポチ袋の入れ方</h2>
<ul>
<li><strong>新札を用意する</strong>：お年玉は新札で渡すのが一般的です。銀行の窓口や両替機で両替できますが、年末は混むので早めに準備しましょう。上の計算結果に必要なお札の枚数が出ます。</li>
<li><strong>お札の入れ方</strong>：ポチ袋が小さいときはお札の表（肖像のある面）を内側にして、左・右の順に三つ折りにします。</li>
<li><strong>小さい子には硬貨も</strong>：未就学児には、500円玉などの硬貨のほうが喜ばれることもあります。</li>
</ul>

<h2>よくある質問</h2>
<p><strong>Q. 甥・姪と自分の子で金額を変えてもいいですか？</strong><br>A. 家庭によります。親戚どうしで「学年 × 500円」のように決めておくと、お互いに負担が同じになり、気をつかわずに済みます。</p>
<p><strong>Q. 孫には多めにあげるもの？</strong><br>A. 祖父母から孫へは相場より多めにする人が多いです。上のツールの「多め」を目安にしてください。</p>
<p><strong>Q. 合計がいくらになるか、先に知りたい</strong><br>A. 子どもを全員入れると、合計金額と用意するお札の枚数がわかります。入れた内容はこの端末の中だけに保存されます。</p>
'''

SCRIPT = r'''(function () {
    const $ = (id) => document.getElementById(id);
    const KEY = "tooldock-otoshidama-v2";   /* 2026-12：学年の区切りを調査に合わせて変えたので v2 */
    /* 年齢・学年ごとの金額のめやす [控えめ, ふつう, 多め] */
    const AGES = [
        ["小学生未満", [500, 1000, 2000]],
        ["小学校低学年（1〜3年）", [2000, 3000, 5000]],
        ["小学校高学年（4〜6年）", [3000, 5000, 10000]],
        ["中学生", [3000, 5000, 10000]],
        ["高校生", [5000, 10000, 20000]],
        ["大学生・専門学生", [5000, 10000, 20000]]
    ];
    const yen = (v) => v.toLocaleString("ja-JP") + "円";

    let kids = [];
    try { const s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && Array.isArray(s.kids)) kids = s.kids; if (s && s.style) { const r = document.querySelector(`input[name="style"][value="${s.style}"]`); if (r) r.checked = true; } } catch (e) {}
    if (!kids.length) kids = [{ name: "", age: 1 }, { name: "", age: 3 }];
    const style = () => Number((document.querySelector('input[name="style"]:checked') || {}).value || 1);
    const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ kids, style: style() })); } catch (e) {} };

    function draw() {
        const ul = $("kids"); ul.textContent = "";
        kids.forEach((k, i) => {
            const li = document.createElement("li"); li.className = "kid";
            const nm = document.createElement("input"); nm.type = "text"; nm.placeholder = `${i + 1}人目（名前・メモ）`; nm.value = k.name || "";
            nm.addEventListener("input", () => { k.name = nm.value; save(); calc(); });
            const sel = document.createElement("select");
            AGES.forEach(([n], j) => { const o = document.createElement("option"); o.value = j; o.textContent = n; sel.appendChild(o); });
            sel.value = k.age; sel.addEventListener("change", () => { k.age = Number(sel.value); save(); calc(); });
            const amt = document.createElement("span"); amt.className = "amt";
            const del = document.createElement("button"); del.type = "button"; del.className = "del"; del.textContent = "×"; del.setAttribute("aria-label", "この子を消す");
            del.addEventListener("click", () => { kids.splice(i, 1); save(); draw(); });
            li.append(nm, sel, amt, del); ul.appendChild(li);
        });
        calc();
    }
    let shareBox = null, shareText = "", card = null;
    function calc() {
        const st = style();
        let total = 0; const bills = { 10000: 0, 5000: 0, 1000: 0, 500: 0 }; const byAge = {};
        document.querySelectorAll("#kids .kid").forEach((li, i) => {
            const v = AGES[kids[i].age][1][st]; total += v;
            li.querySelector(".amt").textContent = yen(v);
            let r = v; [10000, 5000, 1000, 500].forEach((b) => { const c = Math.floor(r / b); bills[b] += c; r -= c * b; });
            const nm = AGES[kids[i].age][0]; byAge[nm] = (byAge[nm] || 0) + 1;
        });
        $("total").textContent = `合計 ${yen(total)}（${kids.length}人）`;
        $("byAge").innerHTML = Object.entries(byAge).map(([n, c]) => `<div class="stat"><span class="k">${n}</span><span class="v">${c}人</span></div>`).join("");
        const parts = [["1万円札", bills[10000]], ["5千円札", bills[5000]], ["千円札", bills[1000]], ["500円玉", bills[500]]].filter((x) => x[1]);
        $("bills").innerHTML = parts.length ? "<strong>用意するお札：</strong>" + parts.map(([n, c]) => `${n} ${c}枚`).join("・") + "（新札は早めに銀行で両替しておきましょう）" : "";
        const AVG = 24039;   /* インテージ「2026年お年玉調査」の予算の平均 */
        $("resNote").textContent = ["控えめ", "ふつう（相場）", "多め"][st] + `の金額で計算しています。全国の平均（お年玉の予算の合計 ${yen(AVG)}）より${total >= AVG ? yen(total - AVG) + "多め" : yen(AVG - total) + "少なめ"}です。`;
        card = { k: `お年玉の合計（${kids.length}人分）`, v: yen(total), s: Object.entries(byAge).map(([n, c]) => `${n} ${c}人`).slice(0, 4) };
        shareText = `お年玉の合計は ${yen(total)}（${kids.length}人分）でした\n#お年玉 #お年玉相場`;
        if (window.TDShare && !shareBox) shareBox = TDShare.attach($("resNote"), () => shareText, { image: () => card });
        if (shareBox) shareBox.update();
    }
    $("add").addEventListener("click", () => { kids.push({ name: "", age: kids.length ? kids[kids.length - 1].age : 1 }); save(); draw(); });
    $("clear").addEventListener("click", () => { kids = [{ name: "", age: 1 }]; save(); draw(); });
    document.querySelectorAll('input[name="style"]').forEach((r) => r.addEventListener("change", () => { save(); calc(); }));
    draw();
})();'''

make("otoshidama", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT)
