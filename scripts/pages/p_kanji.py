import sys, json
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make
import brush

TITLE = "今年の漢字メーカー2026｜6つの質問であなたの今年の漢字を診断して筆文字の画像に"
DESC = "6つの質問に答えるだけで、あなたの2026年を表す「今年の漢字」を診断し、筆で書いたような画像にする無料ツール。自分で選んだ漢字を書くこともできます。今年の漢字の発表日や、これまでの今年の漢字の一覧もまとめています。"

KANJI = {
    "楽": "楽しいことがたくさんあった1年。好きなことを思いきり楽しめました。",
    "忙": "とにかく忙しかった1年。走りぬいた自分をほめてあげましょう。",
    "挑": "新しいことに挑んだ1年。挑戦した分だけ確実に成長しています。",
    "変": "大きな変化があった1年。変わることをこわがらずに進みました。",
    "新": "新しい始まりの1年。新しい場所や人、ことに出会えました。",
    "耐": "がまんして乗りこえた1年。耐えた経験はこれからの力になります。",
    "推": "推しに支えられた1年。推しがいるから毎日がんばれました。",
    "学": "学びの多かった1年。知ったこと・身についたことがたくさん。",
    "旅": "いろいろな場所へ出かけた1年。旅の思い出が宝物です。",
    "縁": "人とのつながりに恵まれた1年。出会いと縁を大切にしました。",
    "休": "しっかり休んだ1年。休むのも大事な仕事です。",
    "笑": "よく笑った1年。笑顔のまわりに人と福が集まりました。",
    "迷": "迷いながら進んだ1年。迷った分だけ自分の道が見えてきました。",
    "輝": "かがやいた1年。がんばりが実を結び、自信がつきました。",
    "食": "おいしいものに恵まれた1年。食べることが毎日の楽しみでした。",
    "金": "お金と向き合った1年。節約・貯金・投資、お金のことをよく考えました。",
    "進": "一歩ずつ前に進んだ1年。小さな前進が積み重なりました。",
    "癒": "癒やしを大切にした1年。自分をいたわる時間が持てました。",
}
Q = [
    ("今年いちばん時間を使ったのは？", [("仕事・勉強", "学忙"), ("趣味・推し活", "推楽"), ("家族・友だち", "縁笑"), ("ゆっくり休む", "休癒")]),
    ("今年の気分を天気にすると？", [("快晴", "輝楽"), ("くもりのち晴れ", "変進"), ("雨のち晴れ", "耐進"), ("嵐", "忙迷")]),
    ("今年、新しく始めたことは？", [("たくさんある", "挑新"), ("1つか2つ", "進学"), ("特にない", "休耐"), ("始めたけど続かなかった", "迷変")]),
    ("今年いちばんお金を使ったのは？", [("推し・趣味", "推楽"), ("旅行・おでかけ", "旅縁"), ("食べ物", "食笑"), ("使わずに貯めた", "金耐")]),
    ("今年の自分をひとことで言うと？", [("がんばった", "耐挑"), ("楽しんだ", "楽笑"), ("変わった", "変新"), ("ゆるく生きた", "休癒")]),
    ("来年はどうしたい？", [("もっと挑戦したい", "挑輝"), ("のんびりしたい", "癒休"), ("人に会いたい", "縁旅"), ("もっと学びたい", "学進")]),
]

CSS = brush.CSS + '''.q{ margin:0 0 14px; }
.q p{ font-weight:700; margin:0 0 6px; }
.q .opts{ display:grid; grid-template-columns:repeat(auto-fit, minmax(140px, 1fr)); gap:6px; }
.q label{ display:block; padding:8px 10px; border:1px solid var(--line-input); border-radius:var(--r-ctl); cursor:pointer; font-size:.92rem; }
.q label:has(input:checked){ border-color:var(--c); background:color-mix(in srgb, var(--c) 8%, #fff); font-weight:700; }
.q input{ position:absolute; opacity:0; pointer-events:none; }
.own{ display:flex; flex-wrap:wrap; gap:8px; align-items:flex-end; margin:6px 0 0; }
.own input{ width:5em; text-align:center; font-size:1.2rem; }
.reason{ font-size:1.05rem; font-weight:700; text-align:center; margin:8px 0 0; }
'''

qhtml = ""
for i, (q, opts) in enumerate(Q):
    qhtml += f'<div class="q"><p>Q{i+1}. {q}</p><div class="opts">' + "".join(
        f'<label><input type="radio" name="q{i}" value="{k}">{t}</label>' for t, k in opts) + '</div></div>\n'

BODY = f'''<div class="td-banner">
    <h1>今年の漢字メーカー2026</h1>
    <p>6つの質問に答えるとあなたの2026年を表す「今年の漢字」を診断して、筆で書いたような画像にします。自分で選んだ漢字を書くこともできます。</p>
</div>

<div class="f" id="qs">
{qhtml}
</div>
<p style="text-align:center"><button type="button" class="btn" id="go">今年の漢字を診断する</button></p>
<div class="own f"><div><label for="own">自分で漢字を決める</label><input type="text" id="own" maxlength="1" placeholder="漢"></div><button type="button" class="btn sub" id="ownGo">この漢字で書く</button></div>

<div id="out" hidden>
    <p class="reason" id="reason"></p>
    <div class="canvas-wrap"><canvas id="cv" width="1080" height="1080" aria-label="今年の漢字の画像"></canvas></div>
    <div class="save-row"><button type="button" class="btn" id="save">画像を保存</button></div>
    <p class="note" id="share" style="text-align:center">画像はブラウザの中で作っていてどこにも送られません。</p>
</div>
'''

ARTICLE = '''<h2>「今年の漢字」とは？発表はいつ？</h2>
<ul>
<li>「今年の漢字」は、その年をあらわす漢字1文字を全国から募集し、いちばん多かった字を発表する行事です（日本漢字能力検定協会）。</li>
<li>発表は毎年12月12日（「いい字いち字」の語呂合わせ）ごろで、京都の清水寺で、お坊さんが大きな和紙に筆で書きます。</li>
<li><strong>2026年の「今年の漢字」は「嵐」</strong>でした（12月14日発表）。国民的アイドルグループの活動終了や、各地の災害が理由に挙がっています。2025年は「熊」でした。あなた個人の1年はどんな漢字になるでしょうか。</li>
<li>このページでは6つの質問から「あなた個人の今年の漢字」を診断します。友だちや家族と結果を見せ合ってみてください。</li>
</ul>

<h2>このツールで出る漢字</h2>
<table>
<thead><tr><th>漢字</th><th>こんな1年</th></tr></thead>
<tbody>
ROWS
</tbody>
</table>

<h2>使い方</h2>
<ol>
<li>6つの質問に答えて「今年の漢字を診断する」を押します。</li>
<li>あなたの今年の漢字が筆文字の画像で出ます。「画像を保存」で保存してSNSに投稿できます。</li>
<li>診断ではなく、自分で決めた漢字を書きたいときは、「自分で漢字を決める」に1文字入れてください。</li>
</ol>
<p>来年の目標を書くなら、<a href="/kakizome/">書き初めジェネレーター</a>も使ってみてください。</p>
'''
ARTICLE = ARTICLE.replace("ROWS", "\n".join(f'<tr><td style="font-size:1.4rem;font-weight:800">{k}</td><td>{v}</td></tr>' for k, v in KANJI.items()))

SCRIPT = brush.JS + r'''
(function () {
    const $ = (id) => document.getElementById(id);
    const KANJI = ''' + json.dumps(KANJI, ensure_ascii=False) + r''';
    const N = ''' + str(len(Q)) + r''';
    const cv = $("cv"), ctx = cv.getContext("2d");
    let shareBox = null, cur = "";
    async function render(k, reason) {
        cur = k;
        $("out").hidden = false;
        $("reason").textContent = reason;
        await loadFonts(k + "二〇二六年わたしの今年の漢字");
        const W = cv.width, H = cv.height;
        paper(ctx, W, H, k.charCodeAt(0));
        ctx.save(); ctx.font = `${W * 0.62}px "Yuji Boku"`; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = "#111";
        ctx.shadowColor = "rgba(0,0,0,.4)"; ctx.shadowBlur = 10; ctx.fillText(k, W * 0.47, H * 0.53); ctx.restore();
        vtext(ctx, "二〇二六年", W * 0.88, H * 0.06, H * 0.42, W * 0.07, "Yuji Syuku");
        vtext(ctx, "わたしの今年の漢字", W * 0.08, H * 0.38, H * 0.93, W * 0.065, "Yuji Syuku");
        stamp(ctx, k, W * 0.835, H * 0.86, W * 0.09);
        $("out").scrollIntoView({ behavior: "smooth", block: "start" });
        if (window.TDShare && !shareBox) shareBox = TDShare.attach($("share"), () => `わたしの2026年の漢字は「${cur}」でした\n#今年の漢字 #今年の漢字メーカー`, { image: () => cv });
        if (shareBox) shareBox.update();
    }
    $("go").addEventListener("click", () => {
        const score = {};
        let answered = 0;
        for (let i = 0; i < N; i++) {
            const c = document.querySelector(`input[name="q${i}"]:checked`);
            if (!c) continue;
            answered++;
            [...c.value].forEach((k, j) => { score[k] = (score[k] || 0) + (j === 0 ? 2 : 1); });
        }
        if (answered < N) { alert(`あと${N - answered}問、答えてください`); return; }
        const max = Math.max(...Object.values(score));
        const top = Object.keys(score).filter((k) => score[k] === max);
        const k = top[Math.floor(Math.random() * top.length)];
        render(k, `あなたの2026年の漢字は「${k}」。${KANJI[k]}`);
    });
    $("ownGo").addEventListener("click", () => {
        const k = [...$("own").value.trim()][0];
        if (!k) return;
        render(k, `あなたが選んだ2026年の漢字は「${k}」。`);
    });
    $("save").addEventListener("click", () => saveCanvas(cv, "kotoshi-no-kanji.png"));
})();'''

make("kotoshi-kanji", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, head_extra=brush.HEAD, pre_script='<script src="/js/save-file.js"></script>')
