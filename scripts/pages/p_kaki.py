import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make
import brush

TITLE = "書き初めジェネレーター2027｜好きな言葉を筆文字で半紙に書いた画像にする"
DESC = "好きな言葉と名前を入れるだけで、半紙に筆で書いたような書き初めの画像が作れる無料ツール。2027年の目標や抱負を筆文字の画像にしてSNSや年賀のあいさつに使えます。書き初めにおすすめの言葉の例と、書き初めの意味・いつやるかもまとめています。"

CSS = brush.CSS + '''.grid{ display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:10px 14px; }
.grid input, .grid select{ width:100%; }
.ideas button{ font-size:.85rem; }
'''

BODY = '''<div class="td-banner">
    <h1>書き初めジェネレーター2027</h1>
    <p>好きな言葉を入れるだけで、半紙に筆で書いたような書き初めの画像ができます。2027年の目標や抱負を筆文字にしてみましょう。</p>
</div>

<div class="f grid">
    <div><label for="word">書く言葉（1〜8文字）</label><input type="text" id="word" maxlength="8" value="初志貫徹"></div>
    <div><label for="name">名前（左下に小さく書く）</label><input type="text" id="name" maxlength="10" placeholder="例：山田 花子"></div>
    <div><label for="grade">学年など（名前の上）</label><input type="text" id="grade" maxlength="8" placeholder="例：三年二組"></div>
    <div><label for="font">筆の書き方</label><select id="font"><option value="Yuji Boku">力強い（太筆）</option><option value="Yuji Syuku">ていねい（楷書ふう）</option></select></div>
</div>
<div class="quick ideas" id="ideas" aria-label="言葉の例"></div>

<div class="canvas-wrap"><canvas id="cv" width="900" height="1240" aria-label="書き初めの画像"></canvas></div>
<div class="save-row">
    <button type="button" class="btn" id="save">画像を保存</button>
    <button type="button" class="btn sub" id="random">言葉をおまかせ</button>
</div>
<p class="note" id="share" style="text-align:center">作った画像はブラウザの中で作っていてどこにも送られません。</p>
'''

IDEAS = ["初志貫徹", "日進月歩", "一期一会", "七転八起", "笑門来福", "挑戦", "飛躍", "健康第一", "夢", "希望", "努力", "平常心", "推しは尊い", "今年こそ痩せる", "早寝早起き", "合格", "感謝", "一生懸命"]

ARTICLE = '''<h2>書き初めとは？いつやる？</h2>
<ul>
<li>書き初めは新しい年になって初めて筆で字を書く行事です。その年の目標や願いを書いて、上達や願いがかなうことを祈ります。</li>
<li>ふつうは<strong>1月2日</strong>に行います。学校の冬休みの宿題として1月上旬に書く人も多いです。</li>
<li>書いた書き初めは、1月15日ごろの「どんど焼き（左義長）」で燃やし、炎が高く上がると字が上手になると言われています。</li>
</ul>

<h2>書き初めにおすすめの言葉</h2>
<table>
<thead><tr><th>言葉</th><th>意味</th></tr></thead>
<tbody>
<tr><td>初志貫徹（しょしかんてつ）</td><td>はじめに決めたことを最後までやりとおす</td></tr>
<tr><td>日進月歩（にっしんげっぽ）</td><td>日ごと月ごとにどんどん進歩する</td></tr>
<tr><td>一期一会（いちごいちえ）</td><td>一度の出会いを大切にする</td></tr>
<tr><td>七転八起（しちてんはっき）</td><td>何度失敗してもそのたびに立ち上がる</td></tr>
<tr><td>笑門来福（しょうもんらいふく）</td><td>いつも笑っている家には福がやってくる</td></tr>
<tr><td>挑戦・飛躍・希望・努力</td><td>2文字の言葉は大きく力強く書けて書き初めにぴったり</td></tr>
</tbody>
</table>

<h2>使い方</h2>
<ol>
<li>書きたい言葉を入れます（1〜8文字。4文字までがいちばんきれいに入ります）。</li>
<li>名前や学年を入れると左下に小さく書かれます。赤い落款（はんこ）には名前の1文字目が入ります。</li>
<li>「画像を保存」で保存して、SNSや年賀のあいさつに使ってください。</li>
</ol>
<p class="note">学校の宿題の書き初めは自分の手で書きましょう。このツールはお手本の雰囲気を見たり、SNSで楽しんだりするためのものです。</p>
'''

SCRIPT = brush.JS + r'''
(function () {
    const $ = (id) => document.getElementById(id);
    const IDEAS = ''' + str(IDEAS).replace("'", '"') + r''';
    const cv = $("cv"), ctx = cv.getContext("2d");
    IDEAS.slice(0, 10).forEach((w) => { const b = document.createElement("button"); b.type = "button"; b.textContent = w; b.addEventListener("click", () => { $("word").value = w; draw(); }); $("ideas").appendChild(b); });
    let shareBox = null, shown = false;   /* 最初の見本のときは共有を出さない */
    async function draw() {
        const word = $("word").value.trim() || "書初", name = $("name").value.trim(), grade = $("grade").value.trim(), font = $("font").value;
        await loadFonts(word + name + grade + "印");
        const W = cv.width, H = cv.height;
        paper(ctx, W, H, [...word].reduce((a, c) => a + c.charCodeAt(0), 7));
        const chars = [...word];
        /* 5文字以上は2行（右の行から） */
        if (chars.length <= 4) vtext(ctx, word, W * 0.55, H * 0.07, H * 0.80, W * 0.62, font);
        else {
            const half = Math.ceil(chars.length / 2);
            vtext(ctx, chars.slice(0, half).join(""), W * 0.70, H * 0.06, H * 0.80, W * 0.38, font);
            vtext(ctx, chars.slice(half).join(""), W * 0.36, H * 0.06 + (half > chars.length - half ? H * 0.08 : 0), H * 0.80, W * 0.38, font);
        }
        if (grade) vtext(ctx, grade, W * 0.13, H * 0.52, H * 0.70, W * 0.07, font);
        if (name) { const fs = vtext(ctx, name.replace(/\s+/g, ""), W * 0.13, grade ? H * 0.71 : H * 0.6, H * 0.9, W * 0.075, font); stamp(ctx, [...name][0], W * 0.09, H * 0.915, W * 0.075); }
        if (shown) {
            if (window.TDShare && !shareBox) shareBox = TDShare.attach($("share"), () => `2027年の書き初めは「${$("word").value.trim()}」にしました\n#書き初め #書き初めジェネレーター`, { image: () => cv });
            if (shareBox) shareBox.update();
        }
        shown = true;
    }
    ["word", "name", "grade", "font"].forEach((id) => $(id).addEventListener("input", draw));
    $("random").addEventListener("click", () => { $("word").value = IDEAS[Math.floor(Math.random() * IDEAS.length)]; draw(); });
    $("save").addEventListener("click", () => saveCanvas(cv, "kakizome.png"));
    draw();
})();'''

make("kakizome", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, head_extra=brush.HEAD, pre_script='<script src="/js/save-file.js"></script>')
