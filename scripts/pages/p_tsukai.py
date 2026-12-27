import sys, json
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
TITLE = "宝くじ7億円使い切りシミュレーター｜年末ジャンボが当たったら何に使う？"
DESC = "年末ジャンボの1等7億円（前後賞あわせて10億円）が当たったら、何に使う？タワマン・スーパーカー・世界一周・推し活など約80の買い物から選んで、7億円を使い切れるか挑戦。最後に「使い道レシート」を画像で保存・共有できます。"

# [分類, 名前, 値段（円）, 絵文字]。値段は2026年の相場をもとにした目安
ITEMS = [
 ("住まい", "都心のタワマン最上階", 300000000, "🏙️"),
 ("住まい", "都内の新築一戸建て", 80000000, "🏠"),
 ("住まい", "地方の広い一軒家", 25000000, "🏡"),
 ("住まい", "軽井沢の別荘", 100000000, "🌲"),
 ("住まい", "無人島を買う", 30000000, "🏝️"),
 ("住まい", "サウナ付きの家にリフォーム", 8000000, "🧖"),
 ("住まい", "家具・家電を総入れ替え", 5000000, "🛋️"),
 ("住まい", "ホームシアターを作る", 3000000, "🎬"),
 ("住まい", "親に家をプレゼント", 40000000, "🎁"),
 ("住まい", "住宅ローンを一括返済", 30000000, "📄"),
 ("乗り物", "プライベートジェット", 5000000000, "🛩️"),
 ("乗り物", "ヘリコプター", 300000000, "🚁"),
 ("乗り物", "クルーザー", 80000000, "🛥️"),
 ("乗り物", "スーパーカー", 35000000, "🏎️"),
 ("乗り物", "高級SUV", 15000000, "🚙"),
 ("乗り物", "キャンピングカー", 12000000, "🚐"),
 ("乗り物", "軽自動車", 1500000, "🚗"),
 ("乗り物", "大型バイク", 2500000, "🏍️"),
 ("乗り物", "電動アシスト自転車", 150000, "🚲"),
 ("食べ物", "回らない寿司（おまかせ）", 50000, "🍣"),
 ("食べ物", "回らない寿司を1年間毎日", 18000000, "🍣"),
 ("食べ物", "A5ランク和牛を1頭", 3000000, "🐄"),
 ("食べ物", "高級フレンチのフルコース", 60000, "🍽️"),
 ("食べ物", "焼肉食べ放題", 5000, "🥩"),
 ("食べ物", "牛丼（並）", 500, "🍚"),
 ("食べ物", "うどん", 390, "🍜"),
 ("食べ物", "高級メロン", 20000, "🍈"),
 ("食べ物", "ロマネ・コンティ1本", 4000000, "🍷"),
 ("食べ物", "ポテトチップスを1年分", 60000, "🥔"),
 ("食べ物", "コンビニで値段を見ずに買い物（1年）", 1000000, "🏪"),
 ("旅行・体験", "宇宙旅行", 70000000, "🚀"),
 ("旅行・体験", "世界一周クルーズ（スイート）", 20000000, "🚢"),
 ("旅行・体験", "ファーストクラスで世界一周", 5000000, "✈️"),
 ("旅行・体験", "家族で海外旅行", 1500000, "🧳"),
 ("旅行・体験", "高級温泉旅館に1か月", 3000000, "♨️"),
 ("旅行・体験", "南極ツアー", 3000000, "🐧"),
 ("旅行・体験", "オーロラを見に行く", 800000, "🌌"),
 ("旅行・体験", "テーマパークの年パスを家族分", 400000, "🎢"),
 ("旅行・体験", "全国の温泉めぐり（1年）", 5000000, "🗾"),
 ("推し活・趣味", "推しのライブ全通（1年）", 2000000, "🎤"),
 ("推し活・趣味", "アリーナを1日貸し切り", 10000000, "🏟️"),
 ("推し活・趣味", "推しのアクスタ", 2000, "🧸"),
 ("推し活・趣味", "最強のゲーミングPC", 800000, "🖥️"),
 ("推し活・趣味", "ゲーム機を全部そろえる", 200000, "🎮"),
 ("推し活・趣味", "ソシャゲのガチャを天井まで", 90000, "🎰"),
 ("推し活・趣味", "漫画を全巻大人買い（1000冊）", 600000, "📚"),
 ("推し活・趣味", "ゴルフ会員権", 20000000, "⛳"),
 ("推し活・趣味", "グランドピアノ", 15000000, "🎹"),
 ("推し活・趣味", "ジムのパーソナルトレーニング（1年）", 1200000, "💪"),
 ("ぜいたく", "高級腕時計", 15000000, "⌚"),
 ("ぜいたく", "ブランドバッグ", 3000000, "👜"),
 ("ぜいたく", "ダイヤの指輪", 1000000, "💍"),
 ("ぜいたく", "金の延べ棒1kg", 20000000, "🪙"),
 ("ぜいたく", "オーダーメイドのスーツ", 500000, "🤵"),
 ("ぜいたく", "有名画家の絵画", 50000000, "🖼️"),
 ("ぜいたく", "競走馬を1頭", 30000000, "🐎"),
 ("ぜいたく", "専属シェフを1年雇う", 10000000, "👨‍🍳"),
 ("ぜいたく", "専属の運転手を1年雇う", 6000000, "🧑‍✈️"),
 ("家族・人のため", "子どもの学費（大学まで私立）", 25000000, "🎓"),
 ("家族・人のため", "奨学金を一括返済", 3000000, "📘"),
 ("家族・人のため", "両親を海外旅行に招待", 2000000, "👪"),
 ("家族・人のため", "友だち全員に焼肉をおごる", 500000, "🍖"),
 ("家族・人のため", "会社の同僚全員にお寿司", 300000, "🍱"),
 ("家族・人のため", "地元にサッカー場をつくる", 200000000, "⚽"),
 ("家族・人のため", "母校に寄付", 10000000, "🏫"),
 ("家族・人のため", "動物保護団体に寄付", 5000000, "🐶"),
 ("家族・人のため", "お年玉を親戚全員に（10人）", 100000, "🧧"),
 ("お金を増やす", "新NISAの枠をすべて埋める", 18000000, "📈"),
 ("お金を増やす", "高配当株を1億円分（配当は年400万円ほど）", 100000000, "💹"),
 ("お金を増やす", "賃貸マンションを1棟買う（家賃収入）", 300000000, "🏢"),
 ("お金を増やす", "カフェを開業する", 15000000, "☕"),
 ("お金を増やす", "定期預金に1,000万円", 10000000, "🏦"),
 ("お金を増やす", "次の宝くじを買う（1000枚）", 300000, "🎫"),
]
CATS = []
for c, *_ in ITEMS:
    if c not in CATS: CATS.append(c)

CSS = BASE_CSS + '''
.bar{ position:sticky; top:0; z-index:5; background:#14161a; color:#fff; padding:10px 14px; border-radius:10px; margin:0 0 12px; }
.bar .k{ font-size:.8rem; color:#c9ced6; }
.bar .left{ font-size:clamp(24px, 6.4vw, 40px); font-weight:900; line-height:1.2; font-variant-numeric:tabular-nums; color:#ffd23f; }
.bar .left.zero{ color:#7CFC9A; }
.meter{ height:8px; background:#2a2e36; border-radius:99px; overflow:hidden; margin-top:6px; }
.meter i{ display:block; height:100%; width:0; background:linear-gradient(90deg,#ffd23f,#ff7a3d); transition:width .3s; }
.bar .row{ display:flex; justify-content:space-between; gap:8px; font-size:.82rem; color:#c9ced6; margin-top:4px; }
.budget{ display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:6px; margin:0 0 12px; }
@media (max-width:700px){ .budget{ grid-template-columns:repeat(2, minmax(0,1fr)); } }
.budget button{ padding:7px 8px; border:1px solid var(--line-input); border-radius:8px; line-height:1.35; background:#fff; font:inherit; font-size:.88rem; cursor:pointer; }
.budget button[aria-pressed="true"]{ background:var(--c); color:#fff; border-color:var(--c); font-weight:700; }
.tabs{ display:flex; gap:6px; overflow-x:auto; padding-bottom:4px; margin:0 0 10px; }
.tabs button{ flex:none; padding:6px 12px; border:1px solid var(--line-input); border-radius:6px; background:#fff; font:inherit; font-size:.88rem; cursor:pointer; }
.tabs button[aria-pressed="true"]{ background:#14161a; color:#fff; border-color:#14161a; }
.items{ display:grid; grid-template-columns:repeat(auto-fill, minmax(min(100%, 290px), 1fr)); gap:8px; }
.it{ display:grid; grid-template-columns:auto minmax(0,1fr) auto; grid-template-areas:"em nm nm" "em pr ctl"; gap:4px 10px; align-items:center; border:1px solid var(--line); background:#fff; padding:10px 12px; border-radius:8px; }
.it .em{ grid-area:em; align-self:center; font-size:2rem; line-height:1; }
.it .nm{ grid-area:nm; font-weight:700; font-size:.98rem; line-height:1.4; }
.it .pr{ grid-area:pr; align-self:center; font-size:.92rem; color:#5c6470; font-variant-numeric:tabular-nums; white-space:nowrap; }
.it .ctl{ grid-area:ctl; display:flex; align-items:center; gap:4px; }
.it .ctl button{ touch-action:manipulation; user-select:none; -webkit-user-select:none; -webkit-touch-callout:none; width:34px; height:36px; border-radius:6px; border:1px solid var(--line-input); background:#fff; font:inherit; font-weight:800; font-size:1.1rem; cursor:pointer; }
.it .ctl button.buy{ width:auto; min-width:58px; padding:0 10px; background:var(--c); color:#fff; border-color:var(--c); font-size:.92rem; }
.it .ctl button.minus{ position:relative; }
.it .ctl button.minus::before{ content:""; position:absolute; left:50%; top:50%; width:12px; height:3px; margin:-1.5px 0 0 -6px; background:currentColor; border-radius:2px; }
.it .ctl button:disabled{ opacity:.35; cursor:not-allowed; }
.it .n{ min-width:1.6em; text-align:center; font-weight:800; font-variant-numeric:tabular-nums; }
.it.has{ border-color:var(--c); background:color-mix(in srgb, var(--c) 5%, #fff); }
.recv{ margin:18px 0 0; }
.receipt{ --rc:#fbfaf6; max-width:400px; margin:0 auto; background:var(--rc); color:#26231f; padding:26px 22px 22px; font-family:"DotGothic16","Noto Sans JP",monospace; font-variant-numeric:tabular-nums; filter:drop-shadow(0 2px 4px rgba(0,0,0,.12));
  position:relative; margin-top:14px; margin-bottom:14px; }
.receipt::before, .receipt::after{ content:""; position:absolute; left:0; right:0; height:14px; background:linear-gradient(-45deg, var(--rc) 7px, transparent 0) 0 0/14px 14px repeat-x, linear-gradient(45deg, var(--rc) 7px, transparent 0) 0 0/14px 14px repeat-x; }
.receipt::before{ top:-14px; transform:scaleY(-1); }
.receipt::after{ bottom:-14px; }
.receipt h3{ text-align:center; margin:0 0 2px; font-size:1.25rem; letter-spacing:.08em; font-weight:400; }
.receipt .sub{ text-align:center; font-size:.82rem; color:#5c5850; margin:0 0 4px; }
.receipt .hr{ border:0; border-top:1px dashed #8a857a; margin:10px 0; }
.receipt table{ width:100%; border-collapse:collapse; font-size:.9rem; }
.receipt td{ padding:3px 0; vertical-align:top; }
.receipt td.r{ text-align:right; white-space:nowrap; padding-left:8px; }
.receipt .q td{ padding-top:0; color:#5c5850; font-size:.8rem; }
.receipt .big td{ font-size:1.15rem; padding-top:6px; }
.receipt .verdict{ margin:12px 0 4px; text-align:center; border:2px solid #26231f; padding:6px; font-size:1.05rem; }
.receipt .bars{ height:44px; margin:12px auto 2px; width:80%; background:repeating-linear-gradient(90deg,#26231f 0 2px,transparent 2px 4px,#26231f 4px 7px,transparent 7px 9px,#26231f 9px 10px,transparent 10px 13px); }
.receipt .empty{ text-align:center; color:#5c5850; font-size:.9rem; padding:10px 0; }
.acts{ display:flex; flex-wrap:wrap; gap:8px; justify-content:center; margin:12px 0 0; }
.toast{ position:fixed; left:50%; bottom:90px; transform:translateX(-50%); background:#14161a; color:#fff; padding:8px 14px; border-radius:99px; font-size:.9rem; opacity:0; transition:opacity .2s; pointer-events:none; z-index:20; }
.toast.on{ opacity:.95; }
@media (max-width:600px){ .it .em{ font-size:1.7rem; } .bar{ padding:8px 12px; } .bar .k{ font-size:.72rem; } }
'''
BODY = '''<div class="td-banner">
    <h1>宝くじ7億円使い切りシミュレーター</h1>
    <p>年末ジャンボの1等7億円が当たったら何に使う？約80の買い物から好きなものを選んで、7億円を使い切れるか挑戦しましょう。最後に「使い道レシート」を画像で保存・共有できます。</p>
</div>

<div class="container">
<div class="budget" id="budget" aria-label="当せん金">
  <button type="button" data-v="700000000" aria-pressed="true">7億円<br><small>年末ジャンボ1等</small></button>
  <button type="button" data-v="1000000000" aria-pressed="false">10億円<br><small>1等＋前後賞</small></button>
  <button type="button" data-v="500000000" aria-pressed="false">5億円<br><small>ドリームジャンボ1等</small></button>
  <button type="button" data-v="100000000" aria-pressed="false">1億円<br><small>夢は小さめに</small></button>
</div>

<div class="bar">
  <div class="k">残りのお金</div>
  <div class="left" id="left">7億円</div>
  <div class="meter"><i id="meter"></i></div>
  <div class="row"><span id="used">使った額 0円</span><span id="pct">0%</span></div>
</div>

<p class="note" style="margin:0 0 8px">「買う」を長押しすると、押し続けるほど加速して一気に買えます。音はページ下のボタンで消せます。</p>
<div class="tabs" id="tabs"></div>
<div class="items" id="items"></div>

<div class="recv">
  <div class="receipt" id="receipt"></div>
  <div class="acts">
    <button type="button" class="btn" id="saveImg">レシートを画像で保存</button>
    <button type="button" class="btn sub" id="reset">はじめからやり直す</button>
    <button type="button" class="btn sub" id="mute"></button>
  </div>
  <div id="shareBox"></div>
</div>
<p class="note">値段は2026年の相場をもとにした目安です。宝くじの当せん金に税金はかからないので、当たった額をまるごと使える前提です。</p>
</div>
<div class="toast" id="toast"></div>
'''
ARTICLE = '''<h2>7億円ってどれくらい？</h2>
<ul>
<li><strong>1万円札で7万枚</strong>。1枚およそ1gなので重さは約70kg。大人1人ぶんの重さです。</li>
<li>積み上げると1枚0.1mmとして<strong>約7m</strong>。2階建ての家の屋根くらいの高さになります。</li>
<li>会社員の生涯年収は2億〜3億円ほどといわれるので、<strong>人生2〜3回ぶん</strong>のお金です。</li>
<li><strong>毎日100万円ずつ使っても使い切るまで約1年11か月</strong>かかります。</li>
</ul>

<h2>使い切るのは意外とむずかしい</h2>
<p>
タワマンやスーパーカーを買っても7億円はなかなか減りません。
逆にプライベートジェット（50億円）や球団を買うような夢は、7億円でもまったく届きません。
「ほしいもの」を全部買ったあとに何億円も残るのが、このシミュレーターでいちばん多いパターンです。
残りをどうするか（貯金・投資・寄付）まで考えてみると、案外現実的な使い道が見えてきます。
</p>

<h2>宝くじの当せん金に税金はかかる？</h2>
<p>
宝くじの当せん金は<strong>非課税</strong>で、所得税も住民税もかかりません。7億円が当たれば7億円をそのまま受け取れます。
ただし当たったお金を家族にあげると<strong>贈与税</strong>がかかることがあります。
「親に家をプレゼント」のような使い道は、実際には税金のことも考えておく必要があります。
</p>

<h2>年末ジャンボの1等が当たる確率</h2>
<p>
年末ジャンボの1等が当たる確率は<strong>2,000万分の1</strong>です。
実際に買った枚数で当たる確率や期待値がどれくらいかは、<a href="/nenmatsu-jumbo/">年末ジャンボのシミュレーター</a>で確かめられます。
当せん番号が出たら同じページで手元の券を照合できます。
</p>

<h2>よくある質問</h2>
<h3>値段は本物ですか？</h3>
<p>2026年の相場をもとにした目安です。たとえばタワマンや別荘、絵画などは場所や物によって値段が大きく変わります。</p>
<h3>同じものをたくさん買いたいときは？</h3>
<p>「買う」を長押ししてください。少しすると連続で買い始め、押し続けるほど速く、1回に買う数も増えていきます。指を離すと止まります。</p>
<h3>選んだものは保存されますか？</h3>
<p>同じブラウザなら次に開いたときも続きから遊べます。はじめからやり直すときは「はじめからやり直す」を押してください。</p>
<h3>レシートの画像はどうやって保存しますか？</h3>
<p>「レシートを画像で保存」を押すとPNG画像で保存できます。スマホでは共有の画面が開くので、「画像を保存」を選んでください。</p>
'''
FAQ = [("値段は本物ですか？","2026年の相場をもとにした目安です。たとえばタワマンや別荘、絵画などは場所や物によって値段が大きく変わります。"),
       ("宝くじの当せん金に税金はかかりますか？","宝くじの当せん金は非課税で、所得税も住民税もかかりません。ただし当たったお金を家族にあげると贈与税がかかることがあります。"),
       ("レシートの画像はどうやって保存しますか？","「レシートを画像で保存」を押すとPNG画像で保存できます。スマホでは共有の画面が開くので、「画像を保存」を選んでください。")]
LD = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}
HEAD = '<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False) + '</script>'

SCRIPT = "const ITEMS = " + json.dumps(ITEMS, ensure_ascii=False) + ";\nconst CATS = " + json.dumps(CATS, ensure_ascii=False) + ";\n" + r'''
(() => {
const $ = id => document.getElementById(id);
const KEY = "td-tsukaikiri2";  /* 品目の名前で保存する（品目を足しても、買ったものがずれない） */
const MINP = Math.min(...ITEMS.map(it => it[2]));
let budget = 700000000, cat = "すべて", cnt = {};
try { const s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s) { budget = s.b || budget; ITEMS.forEach((it, i) => { if (s.c && s.c[it[1]]) cnt[i] = s.c[it[1]]; }); } } catch (e) {}
function save() { try { const c = {}; for (const i in cnt) c[ITEMS[i][1]] = cnt[i]; localStorage.setItem(KEY, JSON.stringify({ b: budget, c })); } catch (e) {} }
function yen(n) {
  if (n === 0) return "0円";
  const oku = Math.floor(n / 1e8), man = Math.floor((n % 1e8) / 1e4), en = n % 1e4;
  return (oku ? oku.toLocaleString() + "億" : "") + (man ? man.toLocaleString() + "万" : "") + (en ? en.toLocaleString() : "") + "円";
}
const spent = () => ITEMS.reduce((a, it, i) => a + (cnt[i] || 0) * it[2], 0);
const left = () => budget - spent();
function toast(t) { const el = $("toast"); el.textContent = t; el.classList.add("on"); clearTimeout(toast.t); toast.t = setTimeout(() => el.classList.remove("on"), 1400); }
function tabs() {
  $("tabs").innerHTML = ["すべて", ...CATS].map(c => `<button type="button" aria-pressed="${c === cat}">${c}</button>`).join("");
  $("tabs").querySelectorAll("button").forEach(b => b.onclick = () => { cat = b.textContent; tabs(); items(); });
}
function items() {
  const L = left();
  $("items").innerHTML = ITEMS.map((it, i) => {
    if (cat !== "すべて" && it[0] !== cat) return "";
    const n = cnt[i] || 0;
    return `<div class="it${n ? " has" : ""}" data-i="${i}"><span class="em">${it[3]}</span><span class="nm">${it[1]}</span><span class="pr">${yen(it[2])}</span>
      <div class="ctl"><button type="button" class="minus" aria-label="${it[1]}を1つ減らす" ${n ? "" : "disabled"}></button><span class="n">${n}</span><button type="button" class="buy" ${it[2] > L ? "disabled" : ""}>${it[2] > L ? "足りない" : "買う"}</button></div></div>`;
  }).join("");
}
function bar() {
  const L = left(), u = spent();
  $("left").textContent = yen(L);
  $("left").classList.toggle("zero", L < MINP);
  $("meter").style.width = Math.min(100, u / budget * 100) + "%";
  $("used").textContent = "使った額 " + yen(u);
  $("pct").textContent = (u / budget * 100).toFixed(1) + "%";
}
function lines() { return ITEMS.map((it, i) => [it, cnt[i] || 0]).filter(x => x[1]).sort((a, b) => b[0][2] * b[1] - a[0][2] * a[1]); }
function verdict() {
  const L = left(), p = spent() / budget;
  if (L < MINP) return "🎉 使い切り達成！";
  if (p >= 0.9) return "あと少しで使い切り！";
  if (p >= 0.5) return "半分以上使いました";
  return "まだまだ残っています";
}
const RNO = String(Math.floor(Math.random() * 9000000) + 1000000);
function ymd() { const d = new Date(); const z = n => String(n).padStart(2, "0"); return `${d.getFullYear()}/${z(d.getMonth() + 1)}/${z(d.getDate())} ${z(d.getHours())}:${z(d.getMinutes())}`; }
const yenc = n => "¥" + n.toLocaleString();
function receipt() {
  const ls = lines();
  const head = `<h3>★使い道レシート★</h3><p class="sub">ToolDock 宝くじ7億円使い切り店</p><p class="sub">${ymd()}　No.${RNO}</p><hr class="hr">`;
  if (!ls.length) { $("receipt").innerHTML = head + `<p class="empty">まだ何も買っていません</p>`; return; }
  $("receipt").innerHTML = head + `<table>${ls.map(([it, n]) => `<tr><td>${it[1]}</td><td class="r">${yenc(it[2] * n)}</td></tr>` + (n > 1 ? `<tr class="q"><td>　${yenc(it[2])} × ${n}</td><td></td></tr>` : "")).join("")}</table>
    <hr class="hr"><table><tr><td>点数</td><td class="r">${ls.reduce((a, x) => a + x[1], 0)}点</td></tr>
    <tr class="big"><td>合計</td><td class="r">${yenc(spent())}</td></tr>
    <tr><td>お預り（当せん金）</td><td class="r">${yenc(budget)}</td></tr>
    <tr class="big"><td>残り</td><td class="r">${yenc(left())}</td></tr></table>
    <div class="verdict">${verdict()}</div><div class="bars"></div><p class="sub">またのご当せんをお待ちしております</p>`;
}
function all() { bar(); items(); receipt(); share(); save(); }
/* お金の音（Web Audio で作る。ファイルは使わない） */
let ac = null, lastSnd = 0, mute = false;
try { mute = localStorage.getItem("td-tsukaikiri-mute") === "1"; } catch (e) {}
function audio() {
  if (!ac) { try { ac = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return null; } }
  if (ac.state === "suspended") ac.resume();
  return ac;
}
function tone(f, t, len, vol, type) {
  const o = ac.createOscillator(), g = ac.createGain();
  o.type = type || "triangle"; o.frequency.setValueAtTime(f, t);
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.005); g.gain.exponentialRampToValueAtTime(0.0001, t + len);
  o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + len + 0.02);
}
function coin(big) {
  if (mute || !audio()) return;
  const now = ac.currentTime;
  if (now - lastSnd < 0.06) return;  /* 連続で買うときは鳴らしすぎない */
  lastSnd = now;
  const k = 1 + (Math.random() - 0.5) * 0.06;
  tone(1975 * k, now, 0.12, 0.18);
  tone(2637 * k, now + 0.06, 0.35, 0.16);
  if (big) { tone(3951 * k, now + 0.12, 0.45, 0.10, "sine"); tone(988, now, 0.25, 0.10, "square"); }
}
function fanfare() {
  if (mute || !audio()) return;
  const now = ac.currentTime + 0.05;
  [1047, 1319, 1568, 2093].forEach((f, i) => tone(f, now + i * 0.11, i === 3 ? 0.7 : 0.18, 0.16));
}
/* n個ぶん買う／減らす（買えるだけ）。できなかったら false */
function act(i, kind, n = 1) {
  const it = ITEMS[i];
  if (kind === "buy") {
    const can = Math.min(n, Math.floor(left() / it[2]));
    if (can < 1) return false;
    const before = left();
    cnt[i] = (cnt[i] || 0) + can;
    toast(`${it[3]} ${it[1]}${cnt[i] > 1 ? " ×" + cnt[i].toLocaleString() : ""}（−${yen(it[2] * can)}）`);
    all();
    if (left() < MINP && before >= MINP) { toast("🎉 使い切り達成！"); fanfare(); }
    else coin(it[2] * can >= 1e8);
  } else {
    if (!cnt[i]) return false;
    cnt[i] = Math.max(0, cnt[i] - n); if (!cnt[i]) delete cnt[i];
    all();
  }
  return true;
}
/* 長押しで連続して買える。押し続けるほど速く、1回に買う数もどんどん増える */
let rep = null;
function stopRep() { if (rep) { clearTimeout(rep.t); rep = null; } }
function target(e) {
  const b = e.target.closest(".it button"); if (!b || b.disabled) return null;
  return { i: +b.closest(".it").dataset.i, kind: b.classList.contains("buy") ? "buy" : "minus" };
}
$("items").addEventListener("pointerdown", e => {
  if (e.button !== 0) return;
  const t = target(e); if (!t) return;
  e.preventDefault();
  stopRep();
  audio();
  if (!act(t.i, t.kind)) return;
  let delay = 380, step = 1;
  const loop = () => {
    if (!act(t.i, t.kind, Math.floor(step))) { stopRep(); return; }
    if (delay > 50) delay *= 0.8; else step *= 1.18;  /* 速さが上がりきったら1回に買う数を増やしていく */
    rep.t = setTimeout(loop, Math.max(50, delay));
  };
  rep = { t: setTimeout(loop, 420) };
});
for (const ev of ["pointerup", "pointercancel", "blur"]) window.addEventListener(ev, stopRep);
document.addEventListener("visibilitychange", stopRep);
/* キーボード（Enter・スペース）で押したとき */
$("items").addEventListener("click", e => { if (e.detail !== 0) return; const t = target(e); if (t) act(t.i, t.kind); });
$("items").addEventListener("contextmenu", e => { if (e.target.closest(".it button")) e.preventDefault(); });
function syncBudget() { $("budget").querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", +x.dataset.v === budget)); }
$("budget").querySelectorAll("button").forEach(b => b.onclick = () => {
  const v = +b.dataset.v;
  if (spent() > v) { toast("使った額より少なくはできません"); return; }
  budget = v; syncBudget(); all();
});
/* confirm() は、Googleアプリなどのアプリ内ブラウザで出ないことがあるので使わない。2回押しで確かめる */
let resetArm = 0;
$("reset").onclick = () => {
  const b = $("reset");
  if (Object.keys(cnt).length && Date.now() - resetArm > 4000) {
    resetArm = Date.now();
    b.textContent = "もう一度押すと全部取り消します";
    setTimeout(() => { if (Date.now() - resetArm >= 4000) b.textContent = "はじめからやり直す"; }, 4100);
    return;
  }
  resetArm = 0; b.textContent = "はじめからやり直す";
  cnt = {}; all(); toast("はじめからやり直します");
  window.scrollTo({ top: $("budget").getBoundingClientRect().top + scrollY - 20, behavior: "smooth" });
};

let shareBox = null;
function shareText() {
  const ls = lines().slice(0, 3).map(([it, n]) => it[1] + (n > 1 ? "×" + n : "")).join("、");
  return ls ? `💰 宝くじ${yen(budget)}が当たったら…${ls}を買って残り${yen(left())}！${verdict()}` : `💰 宝くじ${yen(budget)}が当たったら何に使う？`;
}
function share() {
  if (!window.TDShare) return;
  if (!shareBox) shareBox = TDShare.attach($("shareBox"), shareText, { image: () => lines().length ? drawReceipt() : null });
  shareBox.update();
}
/* 画像に使うフォントは、開いたときに読み込んでおく（保存ボタンを押してから待つと、スマホで共有の画面が開けない） */
if (document.fonts) { try { document.fonts.load(`32px "DotGothic16"`, "使い道レシート★0123456789¥,合計残りお預当せん金点数またのご当せんをお待ちしております宝くじ7億円使い切り店半分以上使いましたまだまだ残っていますあと少しで達成" + ITEMS.map(x => x[1]).join("")).catch(() => {}); } catch (e) {} }
function drawReceipt() {
  const F = "'DotGothic16', 'Noto Sans JP', monospace";
  const ls = lines(), W = 760, pad = 56, lh = 46;
  const rows = ls.reduce((a, x) => a + (x[1] > 1 ? 2 : 1), 0) || 1;
  const H = 330 + rows * lh + 520;
  const c = document.createElement("canvas"); c.width = W; c.height = H;
  const x = c.getContext("2d");
  /* 紙（上下はギザギザ） */
  x.fillStyle = "#e9e6df"; x.fillRect(0, 0, W, H);
  x.save(); x.shadowColor = "rgba(0,0,0,.18)"; x.shadowBlur = 18; x.shadowOffsetY = 4;
  x.beginPath(); const z = 14, m = 24;
  x.moveTo(m, m + z);
  for (let px = m; px < W - m; px += z * 2) { x.lineTo(px + z, m); x.lineTo(Math.min(px + z * 2, W - m), m + z); }
  x.lineTo(W - m, H - m - z);
  for (let px = W - m; px > m; px -= z * 2) { x.lineTo(px - z, H - m); x.lineTo(Math.max(px - z * 2, m), H - m - z); }
  x.closePath(); x.fillStyle = "#fbfaf6"; x.fill(); x.restore();
  const L = m + pad, R = W - m - pad;
  x.fillStyle = "#26231f"; x.textBaseline = "alphabetic";
  const t = (s, y, size, align = "left", xx) => { x.font = `${size}px ${F}`; x.textAlign = align; x.fillText(s, xx !== undefined ? xx : (align === "left" ? L : align === "right" ? R : W / 2), y); };
  const dash = y => { x.save(); x.strokeStyle = "#8a857a"; x.setLineDash([8, 6]); x.beginPath(); x.moveTo(L, y); x.lineTo(R, y); x.stroke(); x.restore(); };
  let y = 120;
  t("★使い道レシート★", y, 44, "center"); y += 48;
  x.fillStyle = "#5c5850"; t("ToolDock 宝くじ7億円使い切り店", y, 24, "center"); y += 34;
  t(ymd() + "  No." + RNO, y, 24, "center"); y += 30; x.fillStyle = "#26231f";
  dash(y); y += 50;
  if (!ls.length) { t("まだ何も買っていません", y, 28, "center"); y += lh; }
  for (const [it, n] of ls) {
    let name = it[1]; x.font = `30px ${F}`;
    while (x.measureText(name).width > R - L - 240 && name.length > 3) name = name.slice(0, -2) + "…";
    t(name, y, 30); t(yenc(it[2] * n), y, 30, "right"); y += lh;
    if (n > 1) { x.fillStyle = "#5c5850"; t("  " + yenc(it[2]) + " × " + n, y - 12, 24); x.fillStyle = "#26231f"; y += lh - 12; }
  }
  dash(y - 18); y += 30;
  t("点数", y, 28); t(ls.reduce((a, q) => a + q[1], 0) + "点", y, 28, "right"); y += 54;
  t("合計", y, 38); t(yenc(spent()), y, 38, "right"); y += 50;
  t("お預り（当せん金）", y, 28); t(yenc(budget), y, 28, "right"); y += 54;
  t("残り", y, 38); t(yenc(left()), y, 38, "right"); y += 40;
  x.lineWidth = 3; x.strokeRect(L, y, R - L, 70); t(verdict(), y + 47, 32, "center"); y += 110;
  /* バーコード */
  let bx = L + 60; while (bx < R - 60) { const w = 1 + Math.floor(Math.random() * 4); x.fillRect(bx, y, w, 70); bx += w + 1 + Math.floor(Math.random() * 4); }
  y += 110; x.fillStyle = "#5c5850"; t("またのご当せんをお待ちしております", y, 24, "center");
  y += 34; t("tooldock.github.io/tsukaikiri/", y, 20, "center");
  return c;
}
$("saveImg").onclick = () => {
  const c = drawReceipt();
  c.toBlob(blob => { if (window.TDSave) TDSave.save([{ blob, name: "tsukaimichi-receipt.png" }]); }, "image/png");
};
function muteLabel() { $("mute").textContent = mute ? "🔇 音を出す" : "🔊 音を消す"; }
$("mute").onclick = () => { mute = !mute; try { localStorage.setItem("td-tsukaikiri-mute", mute ? "1" : "0"); } catch (e) {} muteLabel(); if (!mute) coin(); };
muteLabel();
syncBudget(); tabs(); all();
})();
'''
make("tsukaikiri", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, head_extra=HEAD + '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=DotGothic16&display=swap" rel="stylesheet">', pre_script='<script src="/js/save-file.js"></script>')
