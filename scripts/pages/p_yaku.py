import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make

Y = 2027
ETO = "子丑寅卯辰巳午未申酉戌亥"
def eto(y): return ETO[(y - 4) % 12]
def wareki(y):
    if y >= 2019: return f"令和{'元' if y == 2019 else y - 2018}年"
    if y >= 1989: return f"平成{'元' if y == 1989 else y - 1988}年"
    return f"昭和{y - 1925}年"
MEN = [25, 42, 61]
WOMEN = [19, 33, 37, 61]

def rows(ages, big):
    out = []
    for a in ages:
        cells = []
        for d, lab in [(-1, "前厄"), (0, "本厄"), (1, "後厄")]:
            k = a + d; y = Y - k + 1
            cells.append(f'<td><b>{y}年</b><br><small>{wareki(y)}・{eto(y)}年／数え{k}歳</small></td>')
        out.append(f'<tr><th>{a}歳{"（大厄）" if a == big else ""}</th>' + "".join(cells) + '</tr>')
    return "\n".join(out)

TITLE = "厄年2027（令和9年）早見表・チェッカー｜本厄・前厄・後厄の生まれ年を家族まとめて確認"
DESC = "2027年（令和9年）の厄年を生まれ年を入れるだけで確認できるチェッカーと早見表。男性・女性の本厄・前厄・後厄の生まれ年、大厄（男性42歳・女性33歳）、数え年の数え方、厄払いの時期までまとめています。家族全員をまとめて調べられます。"

CSS = '''.people{ list-style:none; margin:0; padding:0; }
.person{ display:grid; grid-template-columns:1.2fr 1fr .9fr auto; gap:8px; align-items:center; padding:8px 0; border-bottom:1px solid var(--line); }
.person input, .person select{ width:100%; }
.person .del{ border:0; background:none; font-size:1.2rem; color:#999; cursor:pointer; }
.res-list{ list-style:none; margin:0; padding:0; }
.res-list li{ padding:8px 10px; margin:6px 0; background:#fff; border:1px solid var(--line); border-left:5px solid #cbd5e1; }
.res-list li.hon{ border-left-color:#c0262d; background:#fff5f5; }
.res-list li.mae, .res-list li.ato{ border-left-color:#f59e0b; background:#fffbeb; }
.res-list b{ font-size:1.05rem; }
.next{ font-size:.85rem; color:#5c6470; }
.hayami{ width:100%; border-collapse:collapse; font-size:.92rem; margin:6px 0 14px; }
.hayami th, .hayami td{ border:1px solid var(--line); padding:6px 8px; text-align:center; vertical-align:middle; }
.hayami thead th{ background:var(--surface-2, #f4f4f2); }
.hayami td b{ font-size:1.05rem; }
.hayami td:nth-child(3){ background:#fff5f5; }
.hayami td:nth-child(3) b{ color:#c0262d; }
@media (max-width:600px){ .hayami th, .hayami td{ padding:5px 4px; font-size:.85rem; } .hayami small{ font-size:.72rem; } }
.hayami td small{ color:#5c6470; }
.year-sel{ display:flex; align-items:center; gap:8px; margin:0 0 10px; }
@media (max-width:600px){ .person{ grid-template-columns:1fr 1fr auto; } .person .nm{ grid-column:1 / -1; } }
'''

BODY = f'''<div class="td-banner">
    <h1>厄年2027（令和9年）チェッカー・早見表</h1>
    <p>生まれ年と性別を入れるだけで、2027年が本厄・前厄・後厄かどうかが分かります。家族全員をまとめて入れられ、次の厄年が何年かも出ます。</p>
</div>

<h2><span class="nb">2027年（令和9年）の</span><span class="nb">厄年早見表</span></h2>
<p>2027年に厄年をむかえる人の<strong>生まれ年</strong>です（数え年）。<strong>赤い列が本厄</strong>です。</p>
<h3>男性</h3>
<div class="table-scroll"><table class="hayami">
<thead><tr><th>厄年</th><th>前厄</th><th>本厄</th><th>後厄</th></tr></thead>
<tbody>
{rows(MEN, 42)}
</tbody>
</table></div>
<h3>女性</h3>
<div class="table-scroll"><table class="hayami">
<thead><tr><th>厄年</th><th>前厄</th><th>本厄</th><th>後厄</th></tr></thead>
<tbody>
{rows(WOMEN, 33)}
</tbody>
</table></div>
<p class="note">女性の61歳は厄年に入れない神社・お寺もあります。</p>


<h2>家族まとめてチェック</h2>
<div class="f">
    <div class="year-sel"><label for="year" style="margin:0">調べる年</label><select id="year"></select></div>
    <ul class="people" id="people"></ul>
    <div class="quick"><button type="button" id="add">＋ 人を足す</button></div>
</div>
<div class="result" aria-live="polite">
    <p class="big" id="sum"></p>
    <ul class="res-list" id="res"></ul>
    <p class="note">数え年（生まれた年を1歳とし、元日ごとに1歳足す数え方）で計算しています。神社やお寺によって厄年の年齢が少し違うことがあります。</p>
</div>
'''

ARTICLE = f'''<h2>厄年とは？</h2>
<ul>
<li>厄年は体や暮らしに変化が起きやすく、気をつけたほうがよいとされる年齢です。</li>
<li>その年を<strong>本厄</strong>、前の年を<strong>前厄</strong>、次の年を<strong>後厄</strong>といい、3年続けて気をつける年とされています。</li>
<li>特に男性の42歳と女性の33歳は<strong>大厄</strong>と呼ばれ、いちばん気をつける年とされています。</li>
</ul>

<h2>数え年の数え方</h2>
<p>厄年はふつう<strong>数え年</strong>で数えます。生まれた年を1歳とし、元日（1月1日）が来るたびに1歳足す数え方です。</p>
<p><strong>数え年 ＝ 調べる年 − 生まれた年 ＋ 1</strong>（誕生日は関係ありません）</p>
<p>たとえば2003年生まれの人は2027年に数え年25歳になります。男性なら本厄です。</p>
<p class="note">神社やお寺によっては立春（2月4日ごろ）で年を区切るところもあります。1月1日〜2月3日ごろに生まれた人は前の年の生まれとして数えることがあるので、厄払いを受ける神社・お寺に確かめてください。</p>

<h2>厄払い（厄除け）はいつ行く？</h2>
<ul>
<li>元日から節分（2月3日ごろ）までに受ける人が多いです。初詣のときにいっしょに受ける人もいます。</li>
<li>節分を過ぎても1年中受け付けている神社・お寺がほとんどです。自分の誕生日や、都合のいい日でもかまいません。</li>
<li>神社では「厄払い」、お寺では「厄除け」と呼ぶことが多いです。</li>
</ul>

<h2>よくある質問</h2>
<p><strong>Q. 2027年に本厄なのは何年生まれ？</strong><br>A. 男性は2003年・1986年・1967年生まれ、女性は2009年・1995年・1991年・1967年生まれです（数え年）。</p>
<p><strong>Q. 2027年の大厄は？</strong><br>A. 男性は1986年（昭和61年）生まれ、女性は1995年（平成7年）生まれです。</p>
<p><strong>Q. 満年齢で数える神社もありますか？</strong><br>A. ほとんどは数え年ですが、満年齢で数えるところもあります。厄払いを受ける神社・お寺に確かめてください。</p>
'''

SCRIPT = r'''(function () {
    const $ = (id) => document.getElementById(id);
    const KEY = "tooldock-yakudoshi";
    const ETO = "子丑寅卯辰巳午未申酉戌亥";
    const eto = (y) => ETO[((y - 4) % 12 + 12) % 12];
    const AGES = { m: [25, 42, 61], f: [19, 33, 37, 61] };
    const BIG = { m: 42, f: 33 };
    const wareki = (y) => y >= 2019 ? `令和${y - 2018 === 1 ? "元" : y - 2018}年` : y >= 1989 ? `平成${y - 1988 === 1 ? "元" : y - 1988}年` : y >= 1926 ? `昭和${y - 1925 === 1 ? "元" : y - 1925}年` : `大正${y - 1911}年`;
    const ys = $("year");
    for (let y = 2026; y <= 2030; y++) { const o = document.createElement("option"); o.value = y; o.textContent = `${y}年（${wareki(y)}）`; ys.appendChild(o); }
    ys.value = 2027;

    let people = [];
    try { const s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && Array.isArray(s.people)) people = s.people; } catch (e) {}
    if (!people.length) people = [{ name: "", y: 1990, g: "m" }];
    const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ people })); } catch (e) {} };

    function judge(y, g, Y) {
        const k = Y - y + 1;
        for (const a of AGES[g]) {
            if (k === a) return { cls: "hon", t: a === BIG[g] ? "本厄（大厄）" : "本厄", a, k };
            if (k === a - 1) return { cls: "mae", t: "前厄", a, k };
            if (k === a + 1) return { cls: "ato", t: "後厄", a, k };
        }
        return { cls: "", t: "厄年ではありません", k };
    }
    function nextYaku(y, g, Y) {
        for (let yy = Y + 1; yy <= Y + 80; yy++) { const r = judge(y, g, yy); if (r.cls === "hon") return yy; }
        return null;
    }
    function draw() {
        const ul = $("people"); ul.textContent = "";
        people.forEach((p, i) => {
            const li = document.createElement("li"); li.className = "person";
            const nm = document.createElement("input"); nm.type = "text"; nm.className = "nm"; nm.placeholder = `${i + 1}人目（名前・メモ）`; nm.value = p.name || "";
            nm.addEventListener("input", () => { p.name = nm.value; save(); calc(); });
            const ysel = document.createElement("select");
            for (let y = 2026; y >= 1930; y--) { const o = document.createElement("option"); o.value = y; o.textContent = `${y}年（${wareki(y)}）生`; ysel.appendChild(o); }
            ysel.value = p.y; ysel.addEventListener("change", () => { p.y = Number(ysel.value); save(); calc(); });
            const gs = document.createElement("select");
            [["m", "男性"], ["f", "女性"]].forEach(([v, t]) => { const o = document.createElement("option"); o.value = v; o.textContent = t; gs.appendChild(o); });
            gs.value = p.g; gs.addEventListener("change", () => { p.g = gs.value; save(); calc(); });
            const del = document.createElement("button"); del.type = "button"; del.className = "del"; del.textContent = "×"; del.setAttribute("aria-label", "この人を消す");
            del.addEventListener("click", () => { people.splice(i, 1); if (!people.length) people.push({ name: "", y: 1990, g: "m" }); save(); draw(); });
            li.append(nm, ysel, gs, del); ul.appendChild(li);
        });
        calc();
    }
    let shareBox = null, shareText = "";
    function calc() {
        const Y = Number(ys.value);
        let n = 0;
        $("res").innerHTML = people.map((p, i) => {
            const r = judge(p.y, p.g, Y); if (r.cls) n++;
            const nx = nextYaku(p.y, p.g, Y);
            const who = p.name || `${i + 1}人目`;
            return `<li class="${r.cls}"><b>${who}</b>（${p.y}年・${eto(p.y)}年生まれ・${p.g === "m" ? "男性" : "女性"}）：${Y}年は数え${r.k}歳で<b>${r.t}</b>`
                + (nx ? `<br><span class="next">次の本厄：${nx}年（数え${nx - p.y + 1}歳）</span>` : "") + "</li>";
        }).join("");
        $("sum").textContent = n ? `${Y}年は、${people.length}人中${n}人が厄年です` : `${Y}年は入れた人の中に厄年の人はいません`;
        const me = judge(people[0].y, people[0].g, Y);
        shareText = `${Y}年の厄年チェック：${people[0].y}年生まれ（${people[0].g === "m" ? "男性" : "女性"}）は「${me.t}」でした\n#厄年 #厄年${Y}`;
        if (window.TDShare && !shareBox) shareBox = TDShare.attach($("res"), () => shareText, { image: () => { const p = people[0], m = judge(p.y, p.g, Number(ys.value)); return { art: "ema", year: ys.value, v: m.cls ? m.t : "厄年ではない", bad: !!m.cls, who: `${p.y}年生まれ・${p.g === "m" ? "男性" : "女性"}（数え${m.k}歳）` }; } });
        if (shareBox) shareBox.update();
    }
    $("add").addEventListener("click", () => { people.push({ name: "", y: people[people.length - 1].y, g: "f" }); save(); draw(); });
    ys.addEventListener("change", calc);
    draw();
})();'''

make("yakudoshi", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT)
