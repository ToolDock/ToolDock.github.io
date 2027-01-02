"""/draft-kuji/（ドラフト抽選シミュレーター）。写真に見える画像は scripts/kuji/scene.py（Blender）で作ったもの"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkpage import make
TITLE = "ドラフト抽選シミュレーター｜競合1位のくじを引いて交渉権確定をねらう"
DESC = "プロ野球ドラフト会議の1位抽選を体験できる無料シミュレーター。ひいき球団と競合する球団を選び、箱から封筒を1通引いて、自分の指で紙を開きます。出るのは「交渉権確定」か白紙。友だちの名前で引く「みんなでくじ引き」もあり、開ける様子は動画で送れます。"
T = [("阪神", "阪神", "#ffe100", "#111"), ("DeNA", "横浜DeNA", "#0068b7", "#fff"), ("巨人", "読売", "#f97709", "#111"), ("中日", "中日", "#0b2f86", "#fff"), ("広島", "広島東洋", "#d7000f", "#fff"), ("ヤクルト", "東京ヤクルト", "#0a7a40", "#fff"),
     ("ソフトバンク", "福岡ソフトバンク", "#f5c700", "#111"), ("日本ハム", "北海道日本ハム", "#1d6ea6", "#fff"), ("オリックス", "オリックス", "#14213d", "#fff"), ("楽天", "東北楽天", "#860010", "#fff"), ("西武", "埼玉西武", "#16408f", "#fff"), ("ロッテ", "千葉ロッテ", "#2b2b2b", "#fff")]
CSS = '''
.lb{ display:block; font-weight:700; margin:16px 0 6px; } .lb:first-of-type{ margin-top:0; }
.teams{ display:grid; grid-template-columns:repeat(4,1fr); gap:6px; }
.teams button{ min-height:46px; padding:4px 0; white-space:nowrap; letter-spacing:-.02em; border:2px solid #c9c6bd; border-radius:6px; background:#fff; color:#1c1d1f; font:inherit; font-size:clamp(.68rem, 3.2vw, .9rem); font-weight:700; line-height:1.2; cursor:pointer; }
.teams button[aria-pressed="true"]{ background:var(--tc); color:var(--tt); border-color:var(--tc); }
.teams button:disabled{ opacity:.28; cursor:default; }
.pl{ display:grid; grid-template-columns:1fr 1fr; gap:8px; } .pl input{ width:100%; }
.start{ display:block; width:100%; margin:18px 0 0; padding:16px; border:0; border-radius:8px; background:#0c1b45; color:#fff; font:inherit; font-size:1.15rem; font-weight:700; cursor:pointer; }
.snd{ display:flex; gap:8px; align-items:center; margin:12px 0 0; font-weight:700; }
#rec{ margin:14px 0 0; }
.tab{ display:grid; grid-template-columns:1fr 1fr; margin:0 0 18px; border:2px solid #0c1b45; border-radius:8px; overflow:hidden; }
.tab button{ min-height:48px; padding:6px; border:0; background:#fff; color:#0c1b45; font:inherit; font-weight:700; cursor:pointer; } .tab button[aria-pressed="true"]{ background:#0c1b45; color:#fff; }
#names{ width:100%; min-height:9.5em; line-height:1.7; } #word{ width:100%; }
.chips{ display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 0; } .chips button{ min-height:40px; padding:4px 14px; border:1px solid #b9b5aa; border-radius:20px; background:#fff; color:#1c1d1f; font:inherit; font-size:.9rem; font-weight:700; cursor:pointer; }
#pA[hidden], #pB[hidden]{ display:none; }
.ph{ width:100%; height:auto; aspect-ratio:1/1; max-height:60vh; object-fit:cover; object-position:50% 48%; display:block; margin:0 0 16px; }
dialog#st{ font-family:"Shippori Mincho B1", "Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP", serif; width:100vw; height:100dvh; max-width:none; max-height:none; margin:0; padding:0; border:0; background:#05070f; color:#fff; overflow:hidden; user-select:none; -webkit-user-select:none; }
dialog#st::backdrop{ background:#05070f; }
.fr{ position:absolute; left:50%; top:0; height:100%; width:min(100vw, 51.3dvh); transform:translateX(-50%); overflow:hidden; touch-action:none; }
.fr > canvas{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
#pile, #fly{ position:absolute; top:0; left:50%; height:100%; aspect-ratio:600/1170; transform:translateX(-50%); } #pile{ clip-path:ellipse(39% 19.4% at 50.2% 38.6%); } #pile::after{ content:""; position:absolute; inset:0; pointer-events:none; background:radial-gradient(ellipse 41% 20.6% at 50.2% 40%, #03060f00 72%, #03060f80 100%); } #fly{ pointer-events:none; } #pile[hidden]{ display:none; }
#pile button, #fly button{ position:absolute; padding:0; border:0; background:none; cursor:default; }
#pile img, #fly img{ width:100%; height:100%; display:block; -webkit-user-drag:none; }
#pile.mine button{ cursor:pointer; } #pile.mine button:hover img, #pile.mine button:focus-visible img{ filter:brightness(1.08) drop-shadow(0 0 8px #fff); } #pile button:focus-visible{ outline:0; }
#fly img{ filter:drop-shadow(0 14px 16px #0006); }
.sb{ position:absolute; left:0; right:0; bottom:0; padding:80px 18px calc(30px + env(safe-area-inset-bottom)); background:linear-gradient(#03060f00, #03060fd9 50%); text-align:center; pointer-events:none; }
#say{ margin:0; min-height:3em; display:flex; align-items:center; justify-content:center; font-size:clamp(1.15rem, 5.1vw, 1.5rem); font-weight:800; line-height:1.7; letter-spacing:.06em; text-shadow:0 1px 8px #000c; word-break:keep-all; overflow-wrap:anywhere; }
#hint{ margin:8px 0 0; min-height:1.5em; font-size:.92rem; letter-spacing:.06em; color:#fff; opacity:.82; }
#big{ position:absolute; left:0; right:0; top:10%; text-align:center; color:#fff; font-size:clamp(2.3rem, 12vw, 3.9rem); font-weight:800; line-height:1.2; letter-spacing:.16em; text-indent:.16em; white-space:nowrap; text-shadow:0 2px 24px #000a; pointer-events:none; }
#big.on{ animation:ukabu 1.4s cubic-bezier(.2,.7,.2,1) both; }
#big::before, #big::after{ content:""; display:block; width:0; height:1px; margin:0 auto; background:linear-gradient(90deg, #fff0, #fffc, #fff0); } #big.on::before, #big.on::after{ width:72%; } #big.on::before{ margin-bottom:.32em; } #big.on::after{ margin-top:.32em; }
@keyframes ukabu{ from{ opacity:0; letter-spacing:.5em; text-indent:.5em; filter:blur(8px); } to{ opacity:1; filter:none; } }
@media (prefers-reduced-motion:reduce){ #big.on{ animation:none; } }
.ac{ display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:12px auto 0; max-width:420px; pointer-events:auto; } .ac[hidden]{ display:none; }
.ac button{ padding:14px 6px; border:0; border-radius:8px; background:#fff; color:#0b1738; font:inherit; font-weight:800; letter-spacing:.08em; cursor:pointer; } .ac button{ border:1px solid #fff; border-radius:2px; } .ac button:first-child{ grid-column:1/-1; } .ac button + button{ background:#0000; color:#fff; } .ac button:disabled{ opacity:.75; }
#vb{ position:absolute; inset:0; z-index:4; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:14px; padding:16px; background:#03060f; } #vb[hidden]{ display:none; }
#vb video, #vb .gif{ max-width:100%; min-height:0; flex:0 1 auto; max-height:calc(100% - 150px); } #vb p{ margin:0; font-size:.9rem; text-align:center; } #vb .ac{ width:100%; margin:0 auto; } #vb .ac button{ grid-column:1/-1; }
#quit{ position:absolute; right:10px; top:calc(8px + env(safe-area-inset-top)); z-index:3; width:44px; height:44px; border:0; border-radius:50%; background:#0008; color:#fff; font-size:1.5rem; line-height:1; cursor:pointer; }
@media (max-width:360px){ .teams{ grid-template-columns:repeat(3,1fr); } }
'''
btn = lambda: "".join(f'<button type="button" data-t="{i}" aria-pressed="false" style="--tc:{c};--tt:{x}">{n}</button>' for i, (n, f, c, x) in enumerate(T))
BODY = f'''<div class="td-banner">
    <h1>ドラフト抽選<span class="nb">シミュレーター</span></h1>
    <p>1位指名が重なったときの、あの抽選を引けます。封筒を選び、自分の指で紙を開いてください。</p>
</div>
<div class="tab" id="tab"><button type="button" data-m="draft" aria-pressed="true">ドラフト</button><button type="button" data-m="all" aria-pressed="false">みんなでくじ引き</button></div>
<img class="ph" src="/draft-kuji/img/box.webp" alt="封筒が入った半透明の抽選箱" width="600" height="1170">
<div id="pA"><span class="lb">あなたの球団</span><div class="teams" id="me">{btn()}</div>
<span class="lb">競合する球団（いくつでも）</span><div class="teams" id="vs">{btn()}</div>
<span class="lb">指名する選手（空欄でも引けます）</span>
<div class="pl f"><input type="text" id="pn" maxlength="12" placeholder="名前（友だちの名前でも）" aria-label="選手の名前"><input type="text" id="ps" maxlength="16" placeholder="学校・チーム" aria-label="学校・チーム"></div></div>
<div id="pB" class="f" hidden><label class="lb" for="names">引く人（1行に1人・12人まで）</label><textarea id="names" rows="5" placeholder="たろう&#10;はなこ&#10;けんた"></textarea>
<label class="lb" for="word">当たりの紙に書く文字（8文字まで）</label><input type="text" id="word" maxlength="8" placeholder="おごり確定">
<div class="chips" id="chips"><button type="button">おごり確定</button><button type="button">幹事確定</button><button type="button">当選</button><button type="button">交渉権確定</button></div></div>
<label class="snd"><input type="checkbox" id="snd" checked> 司会の声を出す</label>
<button type="button" class="start" id="go">抽選を始める</button>
<div class="stats" id="rec"></div>
<dialog id="st" aria-label="抽選"><div class="fr" id="fr"><canvas id="cv" width="600" height="1170"></canvas><div id="pile" hidden></div><div id="fly"></div><div id="big" aria-live="assertive"></div>
<div class="sb"><p id="say" aria-live="polite"></p><p id="hint"></p><div class="ac" id="ac" hidden><button type="button" id="again">もう一度引く</button><button type="button" id="mov">動画で見せる</button><button type="button" id="img">画像で見せる</button></div></div></div><div id="vb" hidden><p id="vn"></p><div class="ac"><button type="button" id="vs2">送る</button><button type="button" id="vc">戻る</button></div></div><button type="button" id="quit" aria-label="やめる">×</button></dialog>'''
P = "".join(f"<tr><td>{n}球団</td><td>{100/n:.1f}%</td><td>{100*(1-1/n)**3:.1f}%</td></tr>" for n in range(2, 9))
ARTICLE = f'''<h2>抽選の流れ</h2>
<ol>
<li>球団の代表が1人ずつ呼ばれ、箱から封筒を1通取ります。</li>
<li>全員がそろうと、司会の「それでは、開けてください」の合図で一斉に封筒を開けます。</li>
<li>中の紙を開き、「交渉権確定」とあれば当たりです。はずれは何も書かれていない白紙です。</li>
<li>当たりを引いた球団が、その選手と入団の交渉をする権利を得ます。</li>
</ol>
<h2>みんなでくじ引き（おごり・係決めなど）</h2>
<p>「みんなでくじ引き」に切り替えると、球団の代わりに友だちや同僚の名前で引けます。名前を呼ばれた人にスマホを回し、1人1通ずつ封筒を選びます。全員が選んだら順番に自分の封筒を開け、当たりが出たところで終わりです。当たりの紙に書く文字は「おごり確定」「幹事確定」など自由に決められます。</p>
<h2>結果を動画で送る</h2>
<p>引き終わったあとに「動画で見せる」を押すと、封筒を選んでから紙が開くまでをまとめた短い動画ができ、LINEなどに送れます。動画に音は入りません。</p>
<h2>競合した数と当たる確率</h2>
<p>当たりは1通だけなので、確率は「1÷競合した球団の数」です。引く順番で有利・不利は変わりません。</p>
<table><thead><tr><th>競合</th><th>当たる確率</th><th>3年続けてはずす確率</th></tr></thead><tbody>{P}</tbody></table>
<h2>はずれくじが白紙になった理由</h2>
<p>以前は、はずれの紙にも「NPB」の印が押してありました。2015年にヤクルトの真中満監督がその印を当たりと見まちがえ、ガッツポーズのあとで訂正されるできごとがあり、今のはずれくじは白紙になっています。</p>
<h2>よくある質問</h2>
<p><strong>Q. 当たりは選んだ封筒で決まるのですか？</strong><br>
A. 始まる前に、どの封筒が当たりかを無作為に決めています。ほかの球団が先に引くこともありますが、あなたの当たる確率は変わりません。</p>
<p><strong>Q. 抽選にはずれた球団はどうなりますか？</strong><br>
A. はずれた球団だけで、もう一度1位の選手を指名します。そこでも重なれば、また抽選になります。</p>
<p><strong>Q. 成績はどこに残りますか？</strong><br>
A. お使いのブラウザの中だけに残ります。入力した名前もサーバーには送信しません。「みんなでくじ引き」の結果は成績に数えません。</p>
<p class="note">ファンが作った遊びのページで、日本野球機構や各球団とは関係ありません。画像はすべて3DCGです。</p>'''
SCRIPT = r'''const T = __T__, $ = (i) => document.getElementById(i), IMG = "/draft-kuji/img/", KEY = "td-draft-kuji";
const TAKE = 7, OPEN = 14, FLY = 12;
let S = { me: 1, vs: [2, 0], rec: {}, mode: "draft", names: "", word: "" };
try { S = { ...S, ...JSON.parse(localStorage.getItem(KEY) || "{}") }; } catch (e) { /* 保存できない設定 */ }
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* 同上 */ } };
const ri = (n) => { const a = new Uint32Array(1); crypto.getRandomValues(a); return Math.floor(a[0] / 4294967296 * n); };
const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = ri(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

const people = () => S.names.split(/\n/).map((x) => [...x.trim()].slice(0, 12).join("")).filter(Boolean).slice(0, 12);
const san = (x) => /(さん|くん|君|ちゃん|様|さま|先生|氏)$/.test(x) ? x : x + "さん";
function form() {
  const all2 = S.mode === "all"; $("pA").hidden = all2; $("pB").hidden = !all2; $("rec").hidden = all2;
  $("tab").querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.m === S.mode)));
  $("me").querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(+b.dataset.t === S.me)));
  $("vs").querySelectorAll("button").forEach((b) => { const t = +b.dataset.t; b.disabled = t === S.me; b.setAttribute("aria-pressed", String(S.vs.includes(t))); });
  if (all2) { const k = people().length; $("go").disabled = k < 2; $("go").textContent = k < 2 ? "2人以上の名前を入れてください" : `${k}人のくじ引きを始める`; return; }
  const n = S.vs.length + 1; $("go").disabled = n < 2; $("go").textContent = n < 2 ? "競合する球団を選んでください" : `${n}球団の抽選を始める`;
  const r = S.rec[S.me] || [0, 0], all = Object.values(S.rec).reduce((a, x) => [a[0] + x[0], a[1] + x[1]], [0, 0]);
  $("rec").innerHTML = all[0] + all[1] ? `<div class="stat"><span class="k">${T[S.me][0]}のくじ</span><span class="v">${r[0]}勝${r[1]}敗</span></div><div class="stat"><span class="k">全部の通算</span><span class="v">${all[0]}勝${all[1]}敗</span></div>` : "";
}
$("me").onclick = (e) => { const b = e.target.closest("button"); if (!b) return; S.me = +b.dataset.t; S.vs = S.vs.filter((x) => x !== S.me); keep(); form(); };
$("vs").onclick = (e) => { const b = e.target.closest("button"); if (!b) return; const t = +b.dataset.t; S.vs = S.vs.includes(t) ? S.vs.filter((x) => x !== t) : [...S.vs, t]; keep(); form(); };
$("tab").onclick = (e) => { const b = e.target.closest("button"); if (b) { S.mode = b.dataset.m; keep(); form(); } };
$("names").value = S.names; $("word").value = S.word;
$("names").oninput = () => { S.names = $("names").value; keep(); form(); };
$("word").oninput = () => { S.word = $("word").value; keep(); };
$("chips").onclick = (e) => { const b = e.target.closest("button"); if (b) { S.word = $("word").value = b.textContent; keep(); } };
form();

/* 画像 */
const cache = {};
const load = (n) => cache[n] || (cache[n] = new Promise((ok, ng) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => { delete cache[n]; ng(new Error(n)); }; i.src = IMG + n + ".webp"; }));
const seq = (p, n) => Promise.all([...Array(n)].map((_, i) => load(p + String(i).padStart(2, "0"))));
const c = $("cv").getContext("2d");
const show = (i, a = 1) => { c.globalAlpha = a; c.drawImage(i, 0, 0, 600, 1170); c.globalAlpha = 1; };

/* 紙に書く文字。画像に入っているのは「交渉権確定」だけなので、ほかの文字は白紙の画像に重ねて描く。
   紙とカメラの位置は scripts/kuji/scene.py（sheet と cam2）と同じ */
const MIN = '"Shippori Mincho B1", "Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP", serif';
const DEG = [176, 170, 160, 147, 132, 116, 100, 84, 68, 52, 38, 26, 16, 9], STD = "交渉権確定";
function project(u, v, deg) {
  const a = deg * Math.PI / 180, q = (u - .5) * .28, x0 = q * Math.cos(a), y0 = (v - .5) * .17, z = q * Math.sin(a) + .002, r = .03;
  const x = x0 * Math.cos(r) - y0 * Math.sin(r) + .07 * deg / 180, y = x0 * Math.sin(r) + y0 * Math.cos(r) + .2, h = z - .64;
  const L = Math.hypot(.204, .64), fy = .204 / L, fz = -.64 / L, d = y * fy + h * fz, up = y * -fz + h * fy, k = 35 / 36 * 1170 / d;
  return [300 + x * k, 585 - up * k];
}
function stampOf(word) {
  const ch = [...word], z = Math.min(140, 760 / ch.length), st = z * 1.14, W = 270, H = 1020, k = document.createElement("canvas"), g = k.getContext("2d"); k.width = W; k.height = H;
  const h = ch.length * st, y0 = (H - h) / 2; g.fillStyle = g.strokeStyle = "#1d1c1e"; g.lineWidth = 5; g.strokeRect(W / 2 - z * .74, y0 - z * .28, z * 1.48, h + z * .5);
  g.font = `800 ${z}px ${MIN}`; g.textAlign = "center"; g.textBaseline = "middle";
  ch.forEach((t, i) => { g.save(); g.translate(W / 2, y0 + st * (i + .5)); if (/[ー〜～…‥（）()「」『』\-=＝]/.test(t)) { g.rotate(Math.PI / 2); if (t === "ー") g.scale(1, -1); } else if (/[ぁぃぅぇぉっゃゅょァィゥェォッャュョ、。]/.test(t)) g.translate(z * .12, -z * .12); g.fillText(t, 0, 0); g.restore(); });
  return k;
}
function stamp(g, k, i) {
  const X = 2, Y = 12, pt = (a, b) => project((1180 + a * 270) / 1680, 1 - b, DEG[i]);
  const A = pt(0, 0), B = pt(1, 0), D = pt(0, 1); if ((B[0] - A[0]) * (D[1] - A[1]) - (B[1] - A[1]) * (D[0] - A[0]) <= 0) return;
  g.save(); g.globalCompositeOperation = "multiply"; g.globalAlpha = .9;
  for (let x = 0; x < X; x++) for (let y = 0; y < Y; y++) {
    const p = pt(x / X, y / Y), q = pt((x + 1) / X, y / Y), r = pt(x / X, (y + 1) / Y), w = k.width / X, h = k.height / Y;
    g.save(); g.transform((q[0] - p[0]) / w, (q[1] - p[1]) / w, (r[0] - p[0]) / h, (r[1] - p[1]) / h, p[0], p[1]); g.drawImage(k, x * w, y * h, w, h, 0, 0, w, h); g.restore();
  }
  g.restore();
}
const font = (t) => document.fonts ? Promise.race([document.fonts.load('800 60px "Shippori Mincho B1"', t).catch(() => {}), wait(4000)]) : Promise.resolve();

async function fade(i, ms = 350) { const t0 = performance.now(); for (;;) { const t = Math.min(1, (performance.now() - t0) / ms); show(i, t < 1 ? .25 : 1); if (t >= 1) return; await new Promise(requestAnimationFrame); } }

/* 司会 */
let run = 0;
function say(t, read) {
  $("say").replaceChildren(...t.split(/(?<=、|.が|.に(?=決定))/).flatMap((x) => [x, document.createElement("wbr")]));
  if (!$("snd").checked || !window.speechSynthesis) return wait(1500);
  return new Promise((ok) => {
    const u = new SpeechSynthesisUtterance(read || t.replace(/[「」]/g, "")); u.lang = "ja-JP"; u.rate = .95; u.pitch = .9;
    let done = 0; const end = () => { if (!done) { done = 1; setTimeout(ok, 250); } };
    u.onend = end; u.onerror = end; speechSynthesis.cancel(); speechSynthesis.speak(u); setTimeout(end, 6000);
  });
}

/* 箱の穴（600×1170 の画像の中の位置）。封筒はこの中だけに見える。hole.webp の撮り方を変えたら直す */
const HOLE = { x: 301, y: 452, rx: 234, ry: 227 };
/* ふたの下にある封筒は、すりガラス越しにぼんやり見える（sprb は、ぼかした封筒の画像。まわりに余白30%） */
function haze(g, blur, list) {
  g.save(); g.beginPath(); g.rect(0, 0, 600, 1170); g.ellipse(HOLE.x, HOLE.y, HOLE.rx + 5, HOLE.ry + 5, 0, 0, 7); g.clip("evenodd"); g.globalAlpha = .62;
  for (const [x, y, r, w] of list) { g.save(); g.translate(x, y); g.rotate(r * Math.PI / 180); g.drawImage(blur, -w * .8, -w * 140 / 234 * 1.6, w * 1.6, w * 280 / 234 * 1.6); g.restore(); }
  g.restore();
}
/* 穴の中に封筒を散らす。[x, y, 傾き, 幅] */
function layout(n) {
  const w = n <= 3 ? 180 : n <= 4 ? 168 : n <= 6 ? 150 : n <= 9 ? 130 : 108, a0 = ri(360) / 57.3;
  return [...Array(n)].map((_, i) => {
    const ring = n <= 6, a = a0 + (ring ? i / n * 2 * Math.PI : i * 2.39996), r = ring ? [0, 0, 96, 116, 132, 146, 158][n] : (n <= 9 ? 205 : 222) * Math.sqrt((i + .5) / n);
    return [HOLE.x + Math.cos(a) * r + ri(13) - 6, HOLE.y + 14 + Math.sin(a) * r * .94 + ri(13) - 6, ri(71) - 35, w];
  });
}
/* 引き抜く動き。q は 0〜1。自分の1通は、いちど手元で止める */
function lift([x, y, r, w], q, mine) {
  const io = (v) => { v = Math.max(0, Math.min(1, v)); return v * v * (3 - 2 * v); }, u = mine ? io(q / .42) : 0, v = mine ? io((q - .66) / .34) : q * q, k = mine ? u : Math.min(1, q * 1.6);
  const cx = mine ? x + (300 - x) * u : x, cy = mine ? y + (440 - y) * u : y;
  return [cx, cy - v * (cy + 260), r * (1 - .85 * k), w * (1 + k * (mine ? .95 : .35))];
}

const place = (b, [x, y, r, w]) => { b.style.cssText = `left:${x / 6}%;top:${y / 11.7}%;width:${w / 6}%;transform:translate(-50%,-50%) rotate(${r}deg)`; };
async function play() {
  const me = ++run, alive = () => me === run && $("st").open, all = S.mode === "all";
  let who;
  if (all) who = people().map((x) => ({ call: san(x), mine: true }));
  else {
    const ts = shuffle([...S.vs]); ts.splice(ri(Math.max(1, ts.length)), 0, S.me);          // 最後に呼ばれると選べないので、残りが2通以上あるうちに順番が来るようにする
    who = ts.map((t) => ({ call: T[t][1], mine: t === S.me }));
  }
  const n = who.length, win = ri(n), pos = layout(n), word = all ? S.word.trim() || "おごり確定" : STD, own = word !== STD;
  telop(""); $("ac").hidden = true; $("vb").hidden = true; $("hint").textContent = ""; $("say").textContent = ""; $("pile").hidden = true; $("pile").className = ""; $("fly").replaceChildren();
  let take;
  const sorry = () => { $("say").textContent = "画像を読み込めませんでした。通信を確かめて、もう一度どうぞ"; last = null; $("ac").hidden = false; };
  const left = [...Array(n).keys()]; let redraw = null;
  const LIFT = (m) => m ? 1500 : 620;
  try {
    const [bx, fly, hole, blur] = await Promise.all([load("box"), seq("f", FLY), load("hole"), load("sprb"), load("spr"), load("t00")]); if (!alive()) return;
    show(bx); take = seq("t", TAKE); take.catch(() => {});
    await wait(800); if (!alive()) return;
    for (const i of fly) { show(i); await wait(75); if (!alive()) return; }
    $("pile").replaceChildren(...pos.map((q, i) => { const b = document.createElement("button"); b.type = "button"; b.setAttribute("aria-label", `${i + 1}通目の封筒`); place(b, q); b.innerHTML = `<img src="${IMG}spr.webp" alt="" draggable="false">`; return b; }));
    redraw = () => { show(hole); haze(c, blur, pos.filter((_, i) => left.includes(i))); };
    for (let i = 0; i < 6; i++) { c.globalAlpha = .4; c.drawImage(hole, 0, 0, 600, 1170); c.globalAlpha = 1; await wait(25); if (!alive()) return; }
    redraw(); $("pile").hidden = false;
  } catch (e) { return sorry(); }
  const bs = [...$("pile").children];
  for (const p of who) {
    const line = say(`「${p.call}、お願い致します」`);
    if (p.mine) {
      $("hint").textContent = all ? `${p.call}が封筒を1通選んでください` : "封筒を1通選んでください"; $("pile").className = "mine";
      p.k = await new Promise((ok) => { $("pile").onclick = (e) => { const b = e.target.closest("button"); if (b && !b.classList.contains("gone")) ok(bs.indexOf(b)); }; });
      $("pile").onclick = null; $("pile").className = ""; $("hint").textContent = "";
    } else { await line; if (!alive()) return; p.k = left[ri(left.length)]; }
    if (!alive()) return;
    left.splice(left.indexOf(p.k), 1); const b = bs[p.k]; b.classList.add("gone"); b.tabIndex = -1; $("fly").append(b); redraw();
    for (const t0 = performance.now(), ms = LIFT(p.mine && !all); ;) { const q = Math.min(1, (performance.now() - t0) / ms); place(b, lift(pos[p.k], q, p.mine && !all)); if (q >= 1) break; await new Promise(requestAnimationFrame); if (!alive()) return; }
    b.remove();
  }
  const winner = who.find((p) => p.k === win), turn = all ? who : who.filter((p) => p.mine);
  let tk, W, L, st = null;
  try { [tk, W, L] = await Promise.all([take, all ? own ? null : seq("w", OPEN) : winner.mine ? seq("w", OPEN) : null, all || !winner.mine ? seq("l", OPEN) : null]); if (own) { await font(word); st = stampOf(word); } } catch (e) { return sorry(); }
  if (!alive()) return;
  $("pile").hidden = true;
  let hit, op;
  for (const p of turn) {
    hit = p === winner; op = (hit && !own ? W : L).map((img, i) => (g) => { g.drawImage(img, 0, 0, 600, 1170); if (hit && st && p === winner) stamp(g, st, i); });
    telop(""); await fade(tk[0]); if (!alive()) return;
    await say(all ? `「${p.call}、開けてください」` : "「それでは、開けてください」"); if (!alive()) return;
    for (let i = 1; i < TAKE; i++) { show(tk[i]); await wait(i < 4 ? 120 : 170); if (!alive()) return; }
    await wait(250); op[0](c); $("hint").textContent = all ? `${p.call}が紙を横になぞって、開いてください` : "紙を横になぞって、開いてください";
    await pull(op, alive); if (!alive()) return;
    $("hint").textContent = ""; $("say").textContent = "";
    telop(hit ? word : "ハズレ");
    if (navigator.vibrate) navigator.vibrate(hit ? [60, 60, 160] : 30);
    if (hit) break;
    if (all) { await wait(1900); if (!alive()) return; }
  }
  let foot = "";
  if (!all) { const r = S.rec[S.me] || [0, 0]; r[hit ? 0 : 1]++; S.rec[S.me] = r; keep(); form(); foot = `${T[S.me][0]}のくじ　通算${r[0]}勝${r[1]}敗`; }
  const nm = all ? "" : $("pn").value.trim(), sc = $("ps").value.trim();
  last = { head: hit ? word : "ハズレ", sub: all ? `${n}人でくじ引き` : `${n}球団競合`, name: nm && nm + (sc ? "　" + sc : ""), res: ["抽選の結果、", all ? `${winner.call}に決定致しました` : `交渉権は${winner.call}が獲得致しました`], foot, op, tk, who, pos };
  await wait(1500); if (!alive()) return;
  await say(`「${last.res.join("")}」`); if (!alive()) return;
  $("hint").textContent = foot; $("ac").hidden = false;
}
let last = null;
function telop(t) { const b = $("big"), k = [...t].length; b.textContent = t; b.style.fontSize = k > 5 ? `calc(clamp(2.3rem, 12vw, 3.9rem) * ${5 / k})` : ""; b.className = ""; if (t) { void b.offsetWidth; b.className = "on"; } }

/* 指の動きに合わせて紙を開く。キーボードと、なぞらずに押したときは自動で開く */
function pull(op, alive) {
  return new Promise((ok) => {
    const f = $("fr"); let p = 0, x0 = null, p0 = 0, moved = 0, auto = 0;
    const draw = () => op[Math.round(p * (OPEN - 1))](c);
    const fin = () => { off(); ok(); };
    const go = () => { if (auto) return; auto = 1; const step = () => { if (!alive()) return fin(); p = Math.min(1, p + .016); draw(); p < 1 ? requestAnimationFrame(step) : fin(); }; step(); };
    const dn = (e) => { if (e.target.closest("button") || auto) return; x0 = e.clientX; p0 = p; moved = 0; f.setPointerCapture(e.pointerId); };
    const mv = (e) => { if (x0 === null || auto) return; const d = Math.abs(e.clientX - x0); moved = Math.max(moved, d); p = Math.max(0, Math.min(1, p0 + d / (f.clientWidth * .8) * (1))); draw(); };
    const up = () => { if (x0 === null) return; x0 = null; if (moved < 6 || p > .6) go(); };
    const key = (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } };
    const off = () => { f.removeEventListener("pointerdown", dn); f.removeEventListener("pointermove", mv); f.removeEventListener("pointerup", up); f.removeEventListener("pointercancel", up); document.removeEventListener("keydown", key); };
    f.addEventListener("pointerdown", dn); f.addEventListener("pointermove", mv); f.addEventListener("pointerup", up); f.addEventListener("pointercancel", up); document.addEventListener("keydown", key);
  });
}

function begin() { if (!$("st").open) $("st").showModal(); if (window.speechSynthesis && $("snd").checked) { const u = new SpeechSynthesisUtterance(" "); u.volume = 0; speechSynthesis.speak(u); } play(); }
$("go").onclick = begin; $("again").onclick = play; $("quit").onclick = () => { run++; $("st").close(); };
$("st").addEventListener("close", () => { if ($("st").open) return; run++; if (window.speechSynthesis) speechSynthesis.cancel(); });

/* 画像と動画の文字。W は幅。字は幅に入るまで小さくする */
const pen = (g, W) => ({
  tx(t, y, z, sp, al = 1) { g.globalAlpha = al; g.textAlign = "center"; g.textBaseline = "alphabetic"; g.fillStyle = "#fff"; g.shadowColor = "#000a"; g.shadowBlur = 24; do { g.font = `800 ${z}px ${MIN}`; if ("letterSpacing" in g) g.letterSpacing = z * sp + "px"; z -= 2; } while (g.measureText(t).width > W * .9 && z > 16); g.fillText(t, W / 2 + z * sp / 2, y); g.globalAlpha = 1; g.shadowBlur = 0; if ("letterSpacing" in g) g.letterSpacing = "0px"; },
  ln(y, al = 1) { const q = g.createLinearGradient(W * .15, 0, W * .85, 0); q.addColorStop(0, "#fff0"); q.addColorStop(.5, "#fffd"); q.addColorStop(1, "#fff0"); g.globalAlpha = al; g.fillStyle = q; g.fillRect(W * .15, y, W * .7, 2); g.globalAlpha = 1; },
  low(y, H) { const q = g.createLinearGradient(0, y, 0, H); q.addColorStop(0, "#03060f00"); q.addColorStop(.45, "#03060fe0"); g.fillStyle = q; g.fillRect(0, y, W, H - y); }
});
const SITE = "tooldock.github.io/draft-kuji/";
const words = (d) => font(d.head + d.sub + d.name + d.res.join("") + d.foot + SITE + "「、お願い致しますそれでは開けてください」" + d.who.map((p) => p.call).join(""));
$("img").onclick = async () => {
  const d = last; if (!d) return; const W = 1080, H = 1350, k = document.createElement("canvas"); k.width = W; k.height = H; const g = k.getContext("2d"), s = W / 600, P = pen(g, W);
  await words(d);
  g.save(); g.translate(0, -(1170 * s - H) * .5); g.scale(s, s); d.op[OPEN - 1](g); g.restore(); P.low(H * .62, H);
  P.tx(d.name ? d.name + "　" + d.sub : d.sub, 92, 40, .08, .92); P.ln(128); P.tx(d.head, 272, 128, .16); P.ln(322);
  P.tx(d.res[0], H - 262, 42, .1); P.tx(d.res[1], H - 196, 46, .06); if (d.foot) P.tx(d.foot, H - 112, 34, .1, .85); P.tx(SITE, H - 48, 26, .06, .6);
  k.toBlob((b) => TDSave.save([{ blob: b, name: "draft-kuji.png" }]), "image/png");
};

/* 動画。引いたときの記録から1こまずつ描き直す（画面の録画ではない） */
async function scene(d) {
  const [bx, fly, hole, blur, spr] = await Promise.all([load("box"), seq("f", FLY), load("hole"), load("sprb"), load("spr"), words(d)]), W = 720, H = 1280, one = Math.max(.5, Math.min(.85, 5 / d.who.length));
  const ease = (x) => 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 3), at = [2.5];
  d.who.forEach((p, i) => at.push(at[i] + (p.mine && d.foot ? 1.9 : one)));
  const a = at[at.length - 1], b = a + 1.4, e = b + 1.3, f = e + 2.2, total = f + 4;
  const draw = (g, t) => {
    const P = pen(g, W), pic = (fn) => { g.save(); g.translate(0, -62); g.scale(1.2, 1.2); fn(g); g.restore(); }, im = (i) => pic((g) => g.drawImage(i, 0, 0, 600, 1170)), cap = (x, al = 1) => { P.low(H * .7, H); P.tx(x, H - 150, 40, .06, al); };
    g.fillStyle = "#03060f"; g.fillRect(0, 0, W, H);
    if (t < 1.6) { im(bx); P.low(H * .6, H); if (d.name) P.tx(d.name, H - 210, 50, .08, ease(t / .6)); P.tx(d.sub, H - 130, d.name ? 38 : 50, .12, ease(t / .6)); return; }
    if (t < at[0]) return im(fly[Math.min(FLY - 1, Math.floor((t - 1.6) / .9 * FLY))]);
    if (t < a) {
      const i = at.findIndex((x) => t < x) - 1, q = (t - at[i]) / (at[i + 1] - at[i]), mine = d.who[i].mine && !!d.foot, env = (g, [x, y, r, w]) => { g.save(); g.translate(x, y); g.rotate(r * Math.PI / 180); g.drawImage(spr, -w / 2, -w * 140 / 234, w, w * 280 / 234); g.restore(); };
      im(hole);
      pic((g) => {
        haze(g, blur, d.pos.filter((_, k) => { const j = d.who.findIndex((p) => p.k === k); return j > i || (j === i && q < .3); }));
        g.save(); g.beginPath(); g.ellipse(HOLE.x, HOLE.y, HOLE.rx, HOLE.ry, 0, 0, 7); g.clip();
        d.pos.forEach((o, k) => { const j = d.who.findIndex((p) => p.k === k); if (j > i || (j === i && q < .3)) env(g, o); });
        const s = g.createRadialGradient(HOLE.x, HOLE.y + 16, 175, HOLE.x, HOLE.y + 16, 243); s.addColorStop(0, "#03060f00"); s.addColorStop(1, "#03060f80"); g.fillStyle = s; g.fillRect(0, 0, 600, 1170); g.restore();
        if (q >= .3) env(g, lift(d.pos[d.who[i].k], (q - .3) / .7, mine));
      });
      return cap(`「${d.who[i].call}、お願い致します」`);
    }
    if (t < b) { im(d.tk[0]); return cap("「それでは、開けてください」", ease((t - a) / .4)); }
    if (t < e) return im(d.tk[Math.min(TAKE - 1, 1 + Math.floor((t - b) / 1.1 * (TAKE - 1)))]);
    /* はじめはゆっくり、少し止まってから一気に開く */
    const q = t - e, o = q < 1 ? q * .36 : q < 1.45 ? .36 : Math.min(1, .36 + (q - 1.45) / .7 * .64);
    pic(d.op[Math.round(o * (OPEN - 1))]);
    if (t < f) return;
    const u = ease((t - f) / .9), v = ease((t - f - .9) / .6);
    P.ln(130, u); P.tx(d.head, 246, 88, .16 + .2 * (1 - u), u); P.ln(288, u);
    if (v > 0) { g.globalAlpha = v; P.low(H * .68, H); P.tx(d.res[0], H - 236, 36, .1, v); P.tx(d.res[1], H - 178, 40, .05, v); if (d.foot) P.tx(d.foot, H - 108, 28, .1, v * .85); P.tx(SITE, H - 50, 24, .06, v * .6); }
  };
  return { size: [W, H], total, draw, file: "draft-kuji" };
}
let vurl = "";
const stopVideo = () => { $("vb").hidden = true; const v = $("vb").querySelector("video, .gif"); if (v) v.remove(); if (vurl) { URL.revokeObjectURL(vurl); vurl = ""; } };
$("mov").onclick = async () => {
  const d = last, b = $("mov"), id = run; if (!d || b.disabled) return; b.disabled = true; b.textContent = "作成中…";
  try {
    const m = await import("/js/roulette-video.js?v=2"), rec = await scene(d);
    const file = d.file || (d.file = await m.make(rec, (p) => { b.textContent = `作成中… ${Math.round(p * 100)}%`; }));
    if (id !== run) return;
    /* 共有の画面はボタンを押した直後にしか開けないので、できあがりを見せてもう一度押してもらう */
    stopVideo(); vurl = URL.createObjectURL(file.blob); const gif = file.kind === "gif", v = document.createElement(gif ? "img" : "video");
    if (gif) { v.className = "gif"; v.alt = "抽選の様子"; } else { v.controls = v.playsInline = v.muted = v.autoplay = true; v.setAttribute("aria-label", "抽選の様子"); }
    v.src = vurl; $("vb").prepend(v); const share = TDSave.canShare([file]);
    $("vs2").textContent = share ? "LINEなどに送る・保存する" : gif ? "GIFを保存する" : "動画を保存する"; $("vs2").onclick = () => TDSave.save([file]);
    $("vn").textContent = gif ? "このブラウザでは動画を作れないためGIFアニメにしました。" : ""; $("vb").hidden = false;
  } catch (e) { if (id === run) $("hint").textContent = "動画を作れませんでした。もう一度押してみてください"; }
  finally { b.disabled = false; b.textContent = "動画で見せる"; }
};
$("vc").onclick = stopVideo; $("st").addEventListener("close", stopVideo);
'''
if __name__ == "__main__":
    import json
    make("draft-kuji", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT.replace("__T__", json.dumps([[a, b] for a, b, *_ in T], ensure_ascii=False)), head_extra='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@800&display=swap">', pre_script='\n<script src="/js/save-file.js"></script>')
