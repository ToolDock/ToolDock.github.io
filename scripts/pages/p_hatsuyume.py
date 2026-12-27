import sys, json
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
Y = 2027
TITLE = f"初夢占い{Y}｜見た夢の意味と今年の運勢、一富士二鷹三茄子"
DESC = f"初夢で見た夢を選ぶと、夢の意味と{Y}年の運勢（金運・恋愛運・仕事運・健康運）を占います。一富士二鷹三茄子や宝船、歯が抜ける・追いかけられるなど約45の夢に対応。結果は画像で保存・共有できます。"

# [分類, 夢, 絵文字, 意味, (金,恋,仕,健)]  意味は昔からの夢占いの言い伝えをもとに、言い直したもの
D = [
 ("縁起のいい夢", "富士山", "🗻", "初夢でいちばん縁起がいいとされる夢。「無事」「不死」に通じ、高い目標に手が届く年になるといわれます。", (2,1,3,2)),
 ("縁起のいい夢", "鷹", "🦅", "「高い」に通じる縁起物。運気が高く舞い上がり、仕事や勉強で一段上に行ける兆しです。", (1,1,3,1)),
 ("縁起のいい夢", "なすび", "🍆", "「成す」に通じ、思い描いたことが形になる夢。コツコツ続けてきたことが実を結びます。", (2,1,2,1)),
 ("縁起のいい夢", "扇", "🪭", "末広がりの形から運がだんだん開けていく夢。人とのつながりも広がります。", (2,2,1,1)),
 ("縁起のいい夢", "煙・たばこ", "🌫️", "煙は上へ上へとのぼることから運気の上昇を表すといわれます。", (1,1,2,1)),
 ("縁起のいい夢", "宝船", "⛵", "七福神を乗せた宝船は福がまとめてやってくるしるし。金運に特に強い夢です。", (3,1,1,1)),
 ("縁起のいい夢", "七福神", "🎎", "あらゆる福の神さまがそろう夢。何をやってもうまく回りやすい一年です。", (2,2,2,2)),
 ("縁起のいい夢", "初日の出・太陽", "🌅", "新しい始まりとまっすぐな成長の夢。新しく始めることに追い風が吹きます。", (1,1,2,2)),
 ("縁起のいい夢", "虹", "🌈", "願いがかなう前ぶれといわれる夢。とくに人間関係や恋愛でうれしい出来事がありそうです。", (1,3,1,1)),
 ("縁起のいい夢", "龍", "🐉", "龍は出世と大きな幸運の象徴。思い切った挑戦がうまくいきやすい年です。", (2,1,3,1)),
 ("縁起のいい夢", "白い蛇", "🐍", "白い蛇は神さまの使いとされ、金運がぐんと上がる夢といわれます。", (3,1,1,1)),
 ("縁起のいい夢", "神社・お参り", "⛩️", "守られている安心の夢。迷っていたことに答えが見つかりそうです。", (1,1,1,2)),
 ("お金の夢", "お金を拾う", "💴", "夢占いでは、お金を拾う夢は「何かを手に入れるチャンス」。ただし使いすぎには注意。", (1,1,2,0)),
 ("お金の夢", "宝くじが当たる", "🎫", "大きな幸運を願う気持ちの表れ。小さなラッキーを大事にすると運が育ちます。", (2,1,1,0)),
 ("お金の夢", "お金を落とす・なくす", "👛", "なくす夢はじつは「いらないものを手放して身軽になる」逆夢といわれます。", (1,1,1,1)),
 ("お金の夢", "金・宝石", "💎", "自分の価値や才能に気づく夢。得意なことでお金を生みやすい年です。", (2,1,2,0)),
 ("お金の夢", "トイレ・うんち", "🚽", "意外にも金運アップの代表的な夢。「運がつく」ともいわれます。", (3,0,1,1)),
 ("よく見る夢", "空を飛ぶ", "🕊️", "自由になりたい気持ちと運気の上昇を表す夢。高く飛べたほど好調のしるしです。", (1,2,2,1)),
 ("よく見る夢", "追いかけられる", "🏃", "プレッシャーを感じているサイン。逃げずに向き合えば一気に運が開けます。", (0,0,1,0)),
 ("よく見る夢", "高いところから落ちる", "🫨", "不安や緊張の表れ。足もとを固めればむしろ安定した一年になります。", (0,0,0,1)),
 ("よく見る夢", "歯が抜ける", "🦷", "環境が変わる前ぶれといわれる夢。体調管理と家族との時間を大切に。", (0,1,0,-1)),
 ("よく見る夢", "遅刻する・乗り遅れる", "⏰", "チャンスを逃したくない気持ちの表れ。準備を早めにすると運を逃しません。", (0,0,1,0)),
 ("よく見る夢", "試験・テスト", "📝", "自分を試される場面がくる夢。努力がしっかり評価される年です。", (0,0,2,0)),
 ("よく見る夢", "学校・昔の友だち", "🏫", "初心に返るタイミングの夢。昔の縁から、うれしい話が舞い込みそうです。", (0,2,1,1)),
 ("よく見る夢", "迷子になる", "🧭", "進む道を探しているサイン。周りの人に頼ると道がすっと見えてきます。", (0,1,0,0)),
 ("よく見る夢", "泣く", "😢", "泣く夢は気持ちがすっきりする「浄化」の夢。悩みが晴れていく前ぶれです。", (1,1,1,2)),
 ("よく見る夢", "笑う・楽しい", "😄", "楽しい夢はそのまま楽しい一年の予告。人が集まってくる運気です。", (1,2,1,1)),
 ("逆夢といわれる夢", "死ぬ・お葬式", "🕯️", "こわい夢ですが夢占いでは「生まれ変わり」を表す大吉の逆夢。新しい自分になれる年です。", (2,1,2,1)),
 ("逆夢といわれる夢", "火事", "🔥", "燃え上がる火は勢いと情熱のしるし。大きく燃えるほど運気も盛り上がるといわれます。", (2,1,2,0)),
 ("逆夢といわれる夢", "けがをする・血", "🩹", "血は生命力やお金の流れを表すといわれ、意外にも金運アップの夢とされます。", (2,0,1,0)),
 ("逆夢といわれる夢", "泥棒に入られる", "🧳", "何かを取られる夢は思いがけない贈り物やチャンスの逆夢といわれます。", (1,1,1,0)),
 ("人の夢", "好きな人・恋人", "💕", "恋愛運が高まっているサイン。素直な気持ちを伝えると、いい方向に進みそうです。", (0,3,0,1)),
 ("人の夢", "元恋人", "💔", "過去と区切りをつけるタイミングの夢。新しい出会いの準備が整いつつあります。", (0,2,0,0)),
 ("人の夢", "結婚式", "💒", "新しい始まりや、大事な約束の夢。人との結びつきが深まる年です。", (1,3,1,1)),
 ("人の夢", "赤ちゃん", "👶", "新しい可能性が生まれる夢。始めたことがすくすく育ちます。", (1,2,2,1)),
 ("人の夢", "有名人・芸能人", "🌟", "あこがれや目標の表れ。自分も注目される場面がありそうです。", (1,2,2,0)),
 ("人の夢", "家族", "👪", "家族の夢は安心と支えのしるし。家のことがうまく回る一年です。", (1,1,1,2)),
 ("動物の夢", "猫", "🐈", "気まぐれな自由の夢。自分のペースを守ると運が味方します。", (1,1,0,1)),
 ("動物の夢", "犬", "🐕", "信頼できる仲間の夢。人に恵まれ、助け合える一年になります。", (0,2,1,1)),
 ("動物の夢", "魚・釣り", "🐟", "魚は豊かさの象徴。大きな魚ほど大きな収穫が期待できます。", (2,1,1,1)),
 ("動物の夢", "鳥", "🐦", "いい知らせが舞い込む夢。待っていた連絡がきそうです。", (1,2,1,0)),
 ("自然の夢", "海・水", "🌊", "きれいな水は運気が澄んでいるしるし。心も体も整いやすい年です。", (1,1,1,2)),
 ("自然の夢", "雪", "❄️", "白い雪はまっさらな再出発の夢。焦らず準備を進めると春に花が咲きます。", (1,1,1,1)),
 ("自然の夢", "桜・花", "🌸", "花が咲く夢は努力が報われる合図。うれしい結果が待っています。", (1,2,2,1)),
 ("そのほか", "食べ物を食べる", "🍙", "おいしく食べる夢は心と体が満たされるしるし。健康運が高まります。", (1,0,0,3)),
 ("そのほか", "覚えていない・見なかった", "💤", "夢を見なかったのはぐっすり眠れた証拠。まっさらな気持ちで一年を始められます。", (1,1,1,2)),
]
GROUPS = []
for g, *_ in D:
    if g not in GROUPS: GROUPS.append(g)

CSS = BASE_CSS + '''
.grp{ margin:12px 0 4px; font-weight:800; font-size:.9rem; }
.chips{ display:flex; flex-wrap:wrap; gap:6px; }
.chips button{ padding:6px 11px; border:1px solid var(--line-input); border-radius:99px; background:#fff; font:inherit; font-size:.9rem; cursor:pointer; }
.chips button[aria-pressed="true"]{ background:var(--c); color:#fff; border-color:var(--c); font-weight:700; }
.go{ display:flex; gap:8px; justify-content:center; flex-wrap:wrap; margin:18px 0 6px; }
.go .btn{ min-width:200px; font-size:1.05rem; }
.picked{ text-align:center; font-size:.88rem; color:#5c6470; min-height:1.4em; }
.res{ position:relative; overflow:hidden; margin:16px auto 0; max-width:560px; color:#fdf6e3; padding:26px 20px 150px; border-radius:14px; text-align:center;
  background:radial-gradient(1.5px 1.5px at 12% 18%, #fff 50%, transparent 51%), radial-gradient(1px 1px at 72% 12%, #fff 50%, transparent 51%), radial-gradient(1.5px 1.5px at 86% 30%, #fff 50%, transparent 51%), radial-gradient(1px 1px at 30% 8%, #fff 50%, transparent 51%), radial-gradient(1px 1px at 52% 24%, #fff 50%, transparent 51%),
  linear-gradient(#0e1838 0%, #1d2b5c 55%, #7a3b52 82%, #f39a4a 100%); box-shadow:inset 0 0 0 3px #c9a227, inset 0 0 0 7px #0e1838, inset 0 0 0 8px #c9a227; font-family:"Shippori Mincho","Yu Mincho","Hiragino Mincho ProN",serif; }
.res::before{ content:""; position:absolute; right:12%; bottom:46px; width:84px; height:84px; border-radius:50%; background:radial-gradient(circle, #ffe08a 0 42%, rgba(255,190,90,.75) 46%, rgba(255,160,80,0) 70%); }
.res::after{ content:""; position:absolute; left:0; right:0; bottom:0; height:120px; background:no-repeat center bottom/auto 100% url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 120'%3E%3Cpath d='M0 120 L110 120 L180 30 Q200 14 220 30 L290 120 L400 120 Z' fill='%23243a6b'/%3E%3Cpath d='M180 30 Q200 14 220 30 L234 48 L214 42 L206 54 L200 44 L194 54 L186 42 L166 48 Z' fill='%23f4f6fb'/%3E%3C/svg%3E"); }
.res > *{ position:relative; z-index:1; }
.res .yr{ font-size:.95rem; color:#e8c35a; font-weight:700; letter-spacing:.2em; }
.res .fortune{ font-size:clamp(52px, 15vw, 84px); font-weight:800; line-height:1.1; margin:6px 0; letter-spacing:.08em; background:linear-gradient(#fff3c4, #e8c35a 55%, #b8862a); -webkit-background-clip:text; background-clip:text; color:transparent; text-shadow:0 0 18px rgba(232,195,90,.25); }
.res .lead{ font-weight:700; margin:0 0 12px; }
.res .stars{ display:grid; grid-template-columns:repeat(2, minmax(0,1fr)); gap:6px; margin:10px 0; text-align:left; }
.res .stars div{ background:rgba(255,255,255,.08); border:1px solid rgba(232,195,90,.45); padding:6px 10px; border-radius:8px; font-size:.92rem; }
.res .stars b{ color:#ffd76a; letter-spacing:1px; }
.res .mean{ text-align:left; margin:10px 0 0; padding:0; list-style:none; }
.res .mean li{ padding:8px 0; border-top:1px dashed rgba(232,195,90,.45); font-size:.93rem; }
.res .lucky{ margin:12px 0 0; font-size:.92rem; }
.res .lucky strong{ color:#ffd76a; }
.acts{ display:flex; flex-wrap:wrap; gap:8px; justify-content:center; margin:12px 0 0; }
'''
BODY = f'''<div class="td-banner">
    <h1>初夢占い{Y}</h1>
    <p>初夢で見た夢を選ぶと夢の意味と{Y}年の運勢を占います。一富士二鷹三茄子のような縁起のいい夢から、歯が抜ける・追いかけられるといったよく見る夢まで約45の夢に対応しています。いくつでも選べます。</p>
</div>

<div class="container">
<div id="dreams"></div>
<div class="go">
  <button type="button" class="btn" id="run">{Y}年の運勢を占う</button>
</div>
<p class="picked" id="picked">見た夢を選んでください（いくつでも）</p>
<div id="out" hidden>
  <div class="res" id="res"></div>
  <div class="acts">
    <button type="button" class="btn" id="saveImg">結果を画像で保存</button>
    <button type="button" class="btn sub" id="again">別の夢で占う</button>
  </div>
  <div id="shareBox"></div>
</div>
<p class="note">夢の意味は昔からの夢占いの言い伝えをもとにしたものです。楽しみとしてお使いください。</p>
</div>
'''
ARTICLE = f'''<h2>初夢はいつ見る夢？</h2>
<p>
いまは<strong>元日（1月1日）の夜から、1月2日の朝にかけて見る夢</strong>を初夢とするのが一般的です。
大みそかの夜から元日の朝に見る夢とする考え方や、2日の夜から3日の朝とする考え方もあります。
年が明けて最初に見た夢、と考えておけば大丈夫です。
</p>

<h2>一富士二鷹三茄子の意味</h2>
<p>初夢に見ると縁起がいいとされる3つで、昔から順番まで決まっています。</p>
<ul>
<li><strong>一 富士（富士山）</strong>：日本一の山。「無事」「不死」に通じます。</li>
<li><strong>二 鷹</strong>：「高い」に通じ、強くかしこい鳥として好まれました。</li>
<li><strong>三 茄子（なすび）</strong>：「成す」に通じ、物事を成しとげる意味があります。</li>
</ul>
<p>
由来には徳川家康にゆかりのある駿河（いまの静岡県）の名物を並べたという説や、
駿河の国の高いものを順に並べたという説などがあり、はっきりとは分かっていません。
</p>
<p>
続きとして「<strong>四 扇、五 煙草（たばこ）、六 座頭</strong>」もあります。扇は末広がり、煙は上にのぼることから運気の上昇、
座頭は髪をそっていることから「けが（毛が）ない」に通じるとされます。
</p>

<h2>いい初夢を見るおまじない</h2>
<p>
昔から<strong>宝船の絵を枕の下に入れて寝る</strong>と、いい初夢が見られるといわれます。
宝船の絵には、上から読んでも下から読んでも同じになる回文の歌が書かれていることがよくあります。
</p>
<p style="text-align:center"><strong>なかきよの とおのねふりの みなめさめ なみのりふねの おとのよきかな</strong><br>
<span class="note">（長き夜の 遠の眠りの 皆目覚め 波乗り船の 音の良きかな）</span></p>

<h2>悪い初夢を見てしまったら</h2>
<p>
夢占いでは、こわい夢やいやな夢がじつは<strong>いいことの前ぶれ（逆夢）</strong>とされるものがたくさんあります。
死ぬ夢や火事の夢がその代表です。
また昔は悪い夢を見たら、宝船の絵を川に流して「夢を流す」ことで、悪いことが起きないようにしたともいわれます。
気にしすぎず、「逆夢だった」と思って新しい年を楽しく始めましょう。
</p>

<h2>年末年始のほかのツール</h2>
<ul>
<li><a href="/omikuji/">おみくじ</a>：今年の運勢をもう1回</li>
<li><a href="/kakizome/">書き初め</a>：今年の目標を書き初めの画像に</li>
<li><a href="/yakudoshi/">厄年</a>：{Y}年の厄年の早見表</li>
<li><a href="/otoshidama/">お年玉の相場</a>：年齢別の金額のめやす</li>
</ul>

<h2>よくある質問</h2>
<h3>初夢を覚えていません。</h3>
<p>「覚えていない・見なかった」を選んで占えます。ぐっすり眠れたのはそれだけで縁起のいいことです。</p>
<h3>同じ夢を選ぶと同じ結果になりますか？</h3>
<p>はい。選んだ夢の組み合わせが同じなら同じ運勢が出ます。夢を変えると結果も変わります。</p>
'''
FAQ = [("初夢はいつ見る夢のことですか？","いまは元日（1月1日）の夜から1月2日の朝にかけて見る夢を初夢とするのが一般的です。大みそかの夜から元日の朝、2日の夜から3日の朝とする考え方もあります。"),
       ("一富士二鷹三茄子にはどんな意味がありますか？","富士は「無事」「不死」、鷹は「高い」、なすびは「成す」に通じる縁起物です。続きに「四扇五煙草六座頭」もあります。"),
       ("悪い初夢を見たらどうすればいいですか？","夢占いでは死ぬ夢や火事の夢のように、こわい夢がいいことの前ぶれ（逆夢）とされるものが多くあります。気にしすぎずに新しい年を始めましょう。")]
LD = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}
HEAD = '<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False) + '</script>'

SCRIPT = f"const Y = {Y};\nconst D = " + json.dumps(D, ensure_ascii=False) + ";\nconst GROUPS = " + json.dumps(GROUPS, ensure_ascii=False) + ";\n" + r'''
(() => {
const $ = id => document.getElementById(id);
const sel = new Set();
const LUCKY_ITEM = ["赤いお財布","白いハンカチ","金色のペン","おしゃれな手帳","新しいスニーカー","お気に入りのマグカップ","観葉植物","お守り","香りのいいハンドクリーム","青いマフラー","腕時計","ノート","黄色い小物","パワーストーン","お茶碗"];
const LUCKY_COLOR = ["赤","金","白","黄色","緑","青","むらさき","ピンク","オレンジ","水色"];
const LUCKY_ACT = ["早起き","神社にお参り","部屋の片づけ","新しいお店に入る","手紙を書く","散歩","料理","本を読む","日記をつける","友だちに連絡する"];
$("dreams").innerHTML = GROUPS.map(g => `<div class="grp">${g}</div><div class="chips">` +
  D.map((d, i) => d[0] === g ? `<button type="button" data-i="${i}" aria-pressed="false">${d[2]} ${d[1]}</button>` : "").join("") + "</div>").join("");
function upd() {
  const names = [...sel].map(i => D[i][1]);
  $("picked").textContent = names.length ? "選んだ夢：" + names.join("・") : "見た夢を選んでください（いくつでも）";
}
$("dreams").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  const i = +b.dataset.i;
  if (sel.has(i)) sel.delete(i); else sel.add(i);
  b.setAttribute("aria-pressed", sel.has(i)); upd();
});
function hash(s) { let h = 2166136261; for (const c of s) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) { let x = seed || 1; return () => { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }
let last = null;
function fortune() {
  const ids = [...sel].sort((a, b) => a - b);
  const r = rng(hash(Y + ":" + ids.join(",")));
  const sum = [0, 0, 0, 0];
  for (const i of ids) D[i][4].forEach((v, k) => sum[k] += v);
  const base = ids.length ? sum.map(v => v / Math.sqrt(ids.length)) : [1, 1, 1, 1];
  const st = base.map(v => Math.max(1, Math.min(5, Math.round(2.4 + v * 0.8 + (r() - 0.5) * 1.4))));
  const tot = st.reduce((a, b) => a + b, 0);
  const hasFuji = ids.some(i => ["富士山", "鷹", "なすび"].includes(D[i][1]));
  let f = tot >= 17 ? "大吉" : tot >= 14 ? "中吉" : tot >= 11 ? "吉" : tot >= 9 ? "小吉" : "末吉";
  if (hasFuji && f !== "大吉" && r() < 0.6) f = "大吉";
  const top = ["金運", "恋愛運", "仕事運", "健康運"][st.indexOf(Math.max(...st))];
  const lead = { "大吉": "最高の一年の幕開け！", "中吉": "いい流れに乗れる一年", "吉": "着実に運が育つ一年", "小吉": "小さな幸せが積み重なる一年", "末吉": "後半にかけて運が開ける一年" }[f] + `　とくに${top}が好調です。`;
  return { ids, st, f, lead, item: LUCKY_ITEM[Math.floor(r() * LUCKY_ITEM.length)], color: LUCKY_COLOR[Math.floor(r() * LUCKY_COLOR.length)], act: LUCKY_ACT[Math.floor(r() * LUCKY_ACT.length)] };
}
const star = n => "★".repeat(n) + "☆".repeat(5 - n);
$("run").onclick = () => {
  if (!sel.size) { $("picked").textContent = "見た夢を1つ以上選んでください（覚えていなければ「覚えていない・見なかった」）"; return; }
  const o = last = fortune();
  $("res").innerHTML = `<div class="yr">${Y}年 初夢占い</div><div class="fortune">${o.f}</div><p class="lead">${o.lead.replace("　", "<br>")}</p>
   <div class="stars">${["金運","恋愛運","仕事運","健康運"].map((k, j) => `<div>${k} <b>${star(o.st[j])}</b></div>`).join("")}</div>
   <ul class="mean">${o.ids.map(i => `<li><strong>${D[i][2]} ${D[i][1]}</strong>：${D[i][3]}</li>`).join("")}</ul>
   <p class="lucky">ラッキーアイテム：<strong>${o.item}</strong><br>ラッキーカラー：<strong>${o.color}</strong><br>開運アクション：<strong>${o.act}</strong></p>`;
  $("out").hidden = false;
  $("out").scrollIntoView({ behavior: "smooth", block: "start" });
  share();
};
$("again").onclick = () => { sel.clear(); $("dreams").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", "false")); upd(); $("out").hidden = true; $("dreams").scrollIntoView({ behavior: "smooth" }); };
let shareBox = null;
function share() {
  if (!window.TDShare || !last) return;
  if (!shareBox) shareBox = TDShare.attach($("shareBox"), () => `🌅 ${Y}年の初夢は「${last.ids.map(i => D[i][1]).join("・")}」。初夢占いの結果は【${last.f}】でした！`, { image: drawCard });
  shareBox.update();
}
const MIN = "'Shippori Mincho', 'Yu Mincho', 'Hiragino Mincho ProN', serif";
if (document.fonts) { try { document.fonts.load(`800 40px "Shippori Mincho"`, "初夢占い年大中小末吉金運恋愛仕事健康見た夢ラッキーアイテムカラー開運アクション★☆" + D.map(d => d[1]).join("") + LUCKY_ITEM.join("") + LUCKY_COLOR.join("") + LUCKY_ACT.join("") + "最高の一年の幕開けいい流れに乗れる着実に運が育つ小さな幸せが積み重なる後半にかけて運が開けるとくにが好調です").catch(() => {}); } catch (e) {} }
function drawCard() {
  const o = last; if (!o) return null;
  const W = 720, H = 1000, c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d");
  /* 夜空から夜明けへ */
  const g = x.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, "#0e1838"); g.addColorStop(0.55, "#1d2b5c"); g.addColorStop(0.82, "#7a3b52"); g.addColorStop(1, "#f39a4a");
  x.fillStyle = g; x.fillRect(0, 0, W, H);
  for (let i = 0; i < 90; i++) { x.globalAlpha = 0.3 + Math.random() * 0.7; x.fillStyle = "#fff"; x.beginPath(); x.arc(Math.random() * W, Math.random() * H * 0.55, Math.random() * 1.6 + 0.3, 0, 7); x.fill(); }
  x.globalAlpha = 1;
  /* 初日の出と富士山 */
  const sx = W * 0.8, sy = H - 120, sg = x.createRadialGradient(sx, sy, 10, sx, sy, 140);
  sg.addColorStop(0, "rgba(255,214,120,1)"); sg.addColorStop(0.4, "rgba(255,190,90,.8)"); sg.addColorStop(1, "rgba(255,160,80,0)");
  x.fillStyle = sg; x.beginPath(); x.arc(sx, sy, 140, 0, 7); x.fill();
  x.fillStyle = "#ffe08a"; x.beginPath(); x.arc(sx, sy, 46, 0, 7); x.fill();
  x.fillStyle = "#243a6b"; x.beginPath(); x.moveTo(0, H); x.lineTo(200, H); x.lineTo(320, H - 150); x.quadraticCurveTo(360, H - 176, 400, H - 150); x.lineTo(520, H); x.lineTo(W, H); x.closePath(); x.fill();
  x.fillStyle = "#f4f6fb"; x.beginPath(); x.moveTo(320, H - 150); x.quadraticCurveTo(360, H - 176, 400, H - 150); x.lineTo(422, H - 122); x.lineTo(394, H - 130); x.lineTo(378, H - 114); x.lineTo(360, H - 132); x.lineTo(342, H - 114); x.lineTo(326, H - 130); x.lineTo(298, H - 122); x.closePath(); x.fill();
  /* 金の枠 */
  x.strokeStyle = "#c9a227"; x.lineWidth = 4; x.strokeRect(18, 18, W - 36, H - 36); x.lineWidth = 1.5; x.strokeRect(28, 28, W - 56, H - 56);
  x.textAlign = "center"; x.textBaseline = "alphabetic";
  x.fillStyle = "#e8c35a"; x.font = `700 30px ${MIN}`; x.fillText(Y + "年　初夢占い", W / 2, 100);
  const fg = x.createLinearGradient(0, 120, 0, 270); fg.addColorStop(0, "#fff3c4"); fg.addColorStop(0.55, "#e8c35a"); fg.addColorStop(1, "#b8862a");
  x.fillStyle = fg; x.font = `800 150px ${MIN}`; x.fillText(o.f, W / 2, 262);
  x.fillStyle = "#fdf6e3"; x.font = `700 30px ${MIN}`;
  const [l1, l2] = o.lead.split("　"); x.fillText(l1, W / 2, 322); x.font = `500 26px ${MIN}`; x.fillText(l2 || "", W / 2, 362);
  let dreams = "見た夢：" + o.ids.map(i => D[i][1]).join("・");
  x.font = `500 24px ${MIN}`; x.fillStyle = "#e8c35a";
  while (x.measureText(dreams).width > W - 120 && dreams.length > 6) dreams = dreams.slice(0, -2) + "…";
  x.fillText(dreams, W / 2, 412);
  ["金運", "恋愛運", "仕事運", "健康運"].forEach((k, j) => {
    const yy = 482 + j * 56;
    x.textAlign = "left"; x.fillStyle = "#fdf6e3"; x.font = `700 30px ${MIN}`; x.fillText(k, 170, yy);
    x.fillStyle = "#ffd76a"; x.font = `34px ${MIN}`; x.fillText(star(o.st[j]), 330, yy);
  });
  x.textAlign = "center"; x.fillStyle = "#fdf6e3"; x.font = `500 25px ${MIN}`;
  x.fillText("ラッキーアイテム　" + o.item, W / 2, 728);
  x.fillText("ラッキーカラー　" + o.color, W / 2, 766);
  x.fillText("開運アクション　" + o.act, W / 2, 804);
  x.textAlign = "left"; x.fillStyle = "rgba(253,246,227,.8)"; x.font = `18px ${MIN}`; x.fillText("tooldock.github.io/hatsuyume/", 44, H - 44);
  return c;
}
$("saveImg").onclick = () => { const c = drawCard(); if (c) c.toBlob(blob => { if (window.TDSave) TDSave.save([{ blob, name: "hatsuyume-" + Y + ".png" }]); }, "image/png"); };
})();
'''
make("hatsuyume", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, head_extra=HEAD + '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@500;700;800&display=swap" rel="stylesheet">', pre_script='<script src="/js/save-file.js"></script>')
