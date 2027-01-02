"""/draft-kuji/（ドラフト抽選シミュレーター）。写真に見える画像は scripts/kuji/scene.py（Blender）で作ったもの"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkpage import make
TITLE = "ドラフト抽選シミュレーター｜競合1位のくじを引いて交渉権確定をねらう"
DESC = "プロ野球ドラフト会議の1位抽選を体験できる無料シミュレーター。ひいき球団と競合する球団を選び、箱から封筒を1通引いて、自分の指で紙を開きます。出るのは「交渉権確定」か白紙。好きな名前の選手を指名でき、くじの通算成績も残ります。"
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
.ph{ width:100%; height:auto; aspect-ratio:1/1; max-height:60vh; object-fit:cover; object-position:50% 48%; display:block; margin:0 0 16px; }
dialog#st{ font-family:"Shippori Mincho B1", "Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP", serif; width:100vw; height:100dvh; max-width:none; max-height:none; margin:0; padding:0; border:0; background:#05070f; color:#fff; overflow:hidden; user-select:none; -webkit-user-select:none; }
dialog#st::backdrop{ background:#05070f; }
.fr{ position:absolute; left:50%; top:0; height:100%; width:min(100vw, 51.3dvh); transform:translateX(-50%); overflow:hidden; touch-action:none; }
.fr > canvas{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
#pile{ position:absolute; inset:0; } #pile[hidden]{ display:none; }
#pile button{ position:absolute; width:34%; padding:0; border:0; background:none; cursor:default; transition:transform .5s ease-in, opacity .5s ease-in; }
#pile img{ width:100%; height:100%; display:block; -webkit-user-drag:none; }
#pile.mine button{ cursor:pointer; } #pile.mine button:hover img, #pile.mine button:focus-visible img{ filter:brightness(1.08) drop-shadow(0 0 10px #ffe9a8); } #pile button:focus-visible{ outline:0; }
#pile button.gone{ opacity:0; pointer-events:none; }
.sb{ position:absolute; left:0; right:0; bottom:0; padding:80px 18px calc(30px + env(safe-area-inset-bottom)); background:linear-gradient(#03060f00, #03060fd9 50%); text-align:center; pointer-events:none; }
#say{ margin:0; min-height:3em; display:flex; align-items:center; justify-content:center; font-size:clamp(1.15rem, 5.1vw, 1.5rem); font-weight:800; line-height:1.7; letter-spacing:.06em; text-shadow:0 1px 8px #000c; word-break:keep-all; overflow-wrap:anywhere; }
#hint{ margin:8px 0 0; min-height:1.5em; font-size:.92rem; letter-spacing:.06em; color:#fff; opacity:.82; }
#big{ position:absolute; left:0; right:0; top:10%; text-align:center; color:#fff; font-size:clamp(2.3rem, 12vw, 3.9rem); font-weight:800; line-height:1.2; letter-spacing:.16em; text-indent:.16em; white-space:nowrap; text-shadow:0 2px 24px #000a; pointer-events:none; }
#big.on{ animation:ukabu 1.4s cubic-bezier(.2,.7,.2,1) both; }
#big::before, #big::after{ content:""; display:block; width:0; height:1px; margin:0 auto; background:linear-gradient(90deg, #fff0, #fffc, #fff0); } #big.on::before, #big.on::after{ width:72%; } #big.on::before{ margin-bottom:.32em; } #big.on::after{ margin-top:.32em; }
@keyframes ukabu{ from{ opacity:0; letter-spacing:.5em; text-indent:.5em; filter:blur(8px); } to{ opacity:1; filter:none; } }
@media (prefers-reduced-motion:reduce){ #big.on{ animation:none; } }
.ac{ display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:12px auto 0; max-width:420px; pointer-events:auto; } .ac[hidden]{ display:none; }
.ac button{ padding:14px 6px; border:0; border-radius:8px; background:#fff; color:#0b1738; font:inherit; font-weight:800; letter-spacing:.08em; cursor:pointer; } .ac button{ border:1px solid #fff; border-radius:2px; } .ac button + button{ background:#0000; color:#fff; }
#quit{ position:absolute; right:10px; top:calc(8px + env(safe-area-inset-top)); z-index:3; width:44px; height:44px; border:0; border-radius:50%; background:#0008; color:#fff; font-size:1.5rem; line-height:1; cursor:pointer; }
@media (max-width:360px){ .teams{ grid-template-columns:repeat(3,1fr); } }
'''
btn = lambda: "".join(f'<button type="button" data-t="{i}" aria-pressed="false" style="--tc:{c};--tt:{x}">{n}</button>' for i, (n, f, c, x) in enumerate(T))
BODY = f'''<div class="td-banner">
    <h1>ドラフト抽選<span class="nb">シミュレーター</span></h1>
    <p>1位指名が重なったときの、あの抽選を引けます。封筒を選び、自分の指で紙を開いてください。</p>
</div>
<img class="ph" src="/draft-kuji/img/box.webp" alt="封筒が入った半透明の抽選箱" width="600" height="1170">
<span class="lb">あなたの球団</span><div class="teams" id="me">{btn()}</div>
<span class="lb">競合する球団（いくつでも）</span><div class="teams" id="vs">{btn()}</div>
<span class="lb">指名する選手（空欄でも引けます）</span>
<div class="pl f"><input type="text" id="pn" maxlength="12" placeholder="名前（友だちの名前でも）" aria-label="選手の名前"><input type="text" id="ps" maxlength="16" placeholder="学校・チーム" aria-label="学校・チーム"></div>
<label class="snd"><input type="checkbox" id="snd" checked> 司会の声を出す</label>
<button type="button" class="start" id="go">抽選を始める</button>
<div class="stats" id="rec"></div>
<dialog id="st" aria-label="抽選"><div class="fr" id="fr"><canvas id="cv" width="600" height="1170"></canvas><div id="pile" hidden></div><div id="big" aria-live="assertive"></div>
<div class="sb"><p id="say" aria-live="polite"></p><p id="hint"></p><div class="ac" id="ac" hidden><button type="button" id="again">もう一度引く</button><button type="button" id="img">画像で見せる</button></div></div></div><button type="button" id="quit" aria-label="やめる">×</button></dialog>'''
P = "".join(f"<tr><td>{n}球団</td><td>{100/n:.1f}%</td><td>{100*(1-1/n)**3:.1f}%</td></tr>" for n in range(2, 9))
ARTICLE = f'''<h2>抽選の流れ</h2>
<ol>
<li>球団の代表が1人ずつ呼ばれ、箱から封筒を1通取ります。</li>
<li>全員がそろうと、司会の「それでは、開けてください」の合図で一斉に封筒を開けます。</li>
<li>中の紙を開き、「交渉権確定」とあれば当たりです。はずれは何も書かれていない白紙です。</li>
<li>当たりを引いた球団が、その選手と入団の交渉をする権利を得ます。</li>
</ol>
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
A. お使いのブラウザの中だけに残ります。サーバーには送信しません。</p>
<p class="note">ファンが作った遊びのページで、日本野球機構や各球団とは関係ありません。画像はすべて3DCGです。</p>'''
SCRIPT = r'''const T = __T__, $ = (i) => document.getElementById(i), IMG = "/draft-kuji/img/", KEY = "td-draft-kuji";
const TAKE = 7, OPEN = 14;
let S = { me: 1, vs: [2, 0], rec: {} };
try { S = { ...S, ...JSON.parse(localStorage.getItem(KEY) || "{}") }; } catch (e) { /* 保存できない設定 */ }
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* 同上 */ } };
const ri = (n) => { const a = new Uint32Array(1); crypto.getRandomValues(a); return Math.floor(a[0] / 4294967296 * n); };
const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = ri(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

function form() {
  $("me").querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(+b.dataset.t === S.me)));
  $("vs").querySelectorAll("button").forEach((b) => { const t = +b.dataset.t; b.disabled = t === S.me; b.setAttribute("aria-pressed", String(S.vs.includes(t))); });
  const n = S.vs.length + 1; $("go").disabled = n < 2; $("go").textContent = n < 2 ? "競合する球団を選んでください" : `${n}球団の抽選を始める`;
  const r = S.rec[S.me] || [0, 0], all = Object.values(S.rec).reduce((a, x) => [a[0] + x[0], a[1] + x[1]], [0, 0]);
  $("rec").innerHTML = all[0] + all[1] ? `<div class="stat"><span class="k">${T[S.me][0]}のくじ</span><span class="v">${r[0]}勝${r[1]}敗</span></div><div class="stat"><span class="k">全部の通算</span><span class="v">${all[0]}勝${all[1]}敗</span></div>` : "";
}
$("me").onclick = (e) => { const b = e.target.closest("button"); if (!b) return; S.me = +b.dataset.t; S.vs = S.vs.filter((x) => x !== S.me); keep(); form(); };
$("vs").onclick = (e) => { const b = e.target.closest("button"); if (!b) return; const t = +b.dataset.t; S.vs = S.vs.includes(t) ? S.vs.filter((x) => x !== t) : [...S.vs, t]; keep(); form(); };
form();

/* 画像 */
const cache = {};
const load = (n) => cache[n] || (cache[n] = new Promise((ok, ng) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => { delete cache[n]; ng(new Error(n)); }; i.src = IMG + n + ".webp"; }));
const seq = (p, n) => Promise.all([...Array(n)].map((_, i) => load(p + String(i).padStart(2, "0"))));
const c = $("cv").getContext("2d");
const show = (i, a = 1) => { c.globalAlpha = a; c.drawImage(i, 0, 0, 600, 1170); c.globalAlpha = 1; };
async function fade(i, ms = 350) { const t0 = performance.now(); for (;;) { const t = Math.min(1, (performance.now() - t0) / ms); show(i, t < 1 ? .25 : 1); if (t >= 1) return; await new Promise(requestAnimationFrame); } }

/* 司会 */
let run = 0;
function say(t, read) {
  $("say").replaceChildren(...t.split(/(?<=、|.が)/).flatMap((x) => [x, document.createElement("wbr")]));
  if (!$("snd").checked || !window.speechSynthesis) return wait(1500);
  return new Promise((ok) => {
    const u = new SpeechSynthesisUtterance(read || t.replace(/[「」]/g, "")); u.lang = "ja-JP"; u.rate = .95; u.pitch = .9;
    let done = 0; const end = () => { if (!done) { done = 1; setTimeout(ok, 250); } };
    u.onend = end; u.onerror = end; speechSynthesis.cancel(); speechSynthesis.speak(u); setTimeout(end, 6000);
  });
}

function layout(n) {
  const per = n <= 4 ? 2 : 3, rows = Math.ceil(n / per), out = [];
  for (let i = 0; i < n; i++) {
    const r = Math.floor(i / per), k = r === rows - 1 ? n - r * per : per, x = 50 + (i % per - (k - 1) / 2) * (per === 2 ? 38 : 29), y = 42 + (r - (rows - 1) / 2) * (rows > 3 ? 15 : rows > 2 ? 20 : 25);
    out.push([x + ri(7) - 3, y + ri(5) - 2, ri(31) - 15]);
  }
  return out;
}

async function play() {
  const me = ++run, alive = () => me === run && $("st").open;
  const teams = shuffle([...S.vs]), n = teams.length + 1;
  teams.splice(ri(Math.max(1, n - 1)), 0, S.me);          // 最後に呼ばれると選べないので、残りが2通以上あるうちに順番が来るようにする
  const win = ri(n), pos = layout(n);
  $("big").textContent = ""; $("big").className = ""; $("ac").hidden = true; $("hint").textContent = ""; $("say").textContent = ""; $("pile").hidden = true; $("pile").className = "";
  let take;
  try {
    const [bx, ins] = await Promise.all([load("box"), load("inside"), load("spr"), load("t00")]); if (!alive()) return;
    show(bx); take = seq("t", TAKE); take.catch(() => {});
    await wait(1100); if (!alive()) return;
    show(ins);
  } catch (e) { $("say").textContent = "画像を読み込めませんでした。通信を確かめて、もう一度どうぞ"; $("ac").hidden = false; return; }
  const w = n > 9 ? 20 : n > 4 ? 25 : 32;
  $("pile").replaceChildren(...pos.map(([x, y, r], i) => { const b = document.createElement("button"); b.type = "button"; b.setAttribute("aria-label", `${i + 1}通目の封筒`); b.style.cssText = `left:${x - w / 2}%;top:${y}%;width:${w}%;transform:translateY(-50%) rotate(${r}deg)`; b.innerHTML = `<img src="${IMG}spr.webp" alt="" draggable="false">`; return b; }));
  $("pile").hidden = false;
  const left = [...Array(n).keys()], got = {}, bs = [...$("pile").children];
  for (const t of teams) {
    const mine = t === S.me; let k;
    const line = say(`「${T[t][1]}、お願い致します」`);
    if (mine) {
      $("hint").textContent = "封筒を1通選んでください"; $("pile").className = "mine";
      k = await new Promise((ok) => { $("pile").onclick = (e) => { const b = e.target.closest("button"); if (b && !b.classList.contains("gone")) ok(bs.indexOf(b)); }; });
      $("pile").onclick = null; $("pile").className = ""; $("hint").textContent = "";
    } else { await line; if (!alive()) return; k = left[ri(left.length)]; }
    if (!alive()) return;
    left.splice(left.indexOf(k), 1); got[t] = k; bs[k].style.transform += " translateY(-130%)"; bs[k].classList.add("gone");
    await wait(600); if (!alive()) return;
  }
  const hit = got[S.me] === win, winner = teams.find((t) => got[t] === win);
  let tk, op;
  try { [tk, op] = await Promise.all([take, seq(hit ? "w" : "l", OPEN)]); } catch (e) { $("say").textContent = "画像を読み込めませんでした。もう一度どうぞ"; $("ac").hidden = false; return; }
  if (!alive()) return;
  $("pile").hidden = true; await fade(tk[0]);
  await say("「それでは、開けてください」"); if (!alive()) return;
  for (let i = 1; i < TAKE; i++) { show(tk[i]); await wait(i < 4 ? 120 : 170); if (!alive()) return; }
  await wait(250); await fade(op[0]); if (!alive()) return;
  $("hint").textContent = "紙を横になぞって、開いてください";
  await pull(op, alive); if (!alive()) return;
  $("hint").textContent = ""; $("say").textContent = "";
  $("big").textContent = hit ? "交渉権確定" : "ハズレ"; $("big").className = "on";
  if (navigator.vibrate) navigator.vibrate(hit ? [60, 60, 160] : 30);
  const r = S.rec[S.me] || [0, 0]; r[hit ? 0 : 1]++; S.rec[S.me] = r; keep(); form();
  last = { hit, winner, n, img: op[OPEN - 1] };
  await wait(1500); if (!alive()) return;
  await say(`「抽選の結果、交渉権は${T[winner][1]}が獲得致しました」`); if (!alive()) return;
  $("hint").textContent = `${T[S.me][0]}のくじ　通算${r[0]}勝${r[1]}敗`; $("ac").hidden = false;
}
let last = null;

/* 指の動きに合わせて紙を開く。キーボードと、なぞらずに押したときは自動で開く */
function pull(op, alive) {
  return new Promise((ok) => {
    const f = $("fr"); let p = 0, x0 = null, p0 = 0, moved = 0, auto = 0;
    const draw = () => show(op[Math.round(p * (OPEN - 1))]);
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

$("img").onclick = async () => {
  if (!last) return; const { hit, winner, n, img } = last, W = 1080, H = 1350, k = document.createElement("canvas"); k.width = W; k.height = H; const g = k.getContext("2d");
  const s = W / 600; g.drawImage(img, 0, -(1170 * s - H) * .5, W, 1170 * s);
  let gr = g.createLinearGradient(0, H * .62, 0, H); gr.addColorStop(0, "#03060f00"); gr.addColorStop(.45, "#03060fe0"); g.fillStyle = gr; g.fillRect(0, H * .6, W, H * .4);
  const F = '"Shippori Mincho B1", "Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP", serif', nm = $("pn").value.trim(), sc = $("ps").value.trim(), r = S.rec[S.me];
  const head = hit ? "交渉権確定" : "ハズレ", L1 = nm ? `${nm}${sc ? "　" + sc : ""}` : "", L2 = `${n}球団競合`, L3 = "抽選の結果、", L4 = `交渉権は${T[winner][1]}が獲得致しました`, L5 = `${T[S.me][0]}のくじ　通算${r[0]}勝${r[1]}敗`;
  try { await Promise.race([document.fonts.load(`800 60px "Shippori Mincho B1"`, head + L1 + L2 + L3 + L4 + L5), wait(4000)]); } catch (e) { /* 端末の明朝体で描く */ }
  g.textAlign = "center"; g.fillStyle = "#fff"; g.shadowColor = "#000a"; g.shadowBlur = 24;
  const tx = (t, y, z, sp, al = 1) => { g.globalAlpha = al; do { g.font = `800 ${z}px ${F}`; if ("letterSpacing" in g) g.letterSpacing = z * sp + "px"; z -= 2; } while (g.measureText(t).width > W - 110 && z > 20); g.fillText(t, W / 2 + z * sp / 2, y); g.globalAlpha = 1; };
  const ln = (y) => { const q = g.createLinearGradient(160, 0, W - 160, 0); q.addColorStop(0, "#fff0"); q.addColorStop(.5, "#fffd"); q.addColorStop(1, "#fff0"); g.fillStyle = q; g.fillRect(160, y, W - 320, 2); g.fillStyle = "#fff"; };
  tx(L1 ? L1 + "　" + L2 : L2, 92, 40, .08, .92); ln(128); tx(head, 272, 128, .16); ln(322);
  tx(L3, H - 262, 42, .1); tx(L4, H - 196, 46, .06); tx(L5, H - 112, 34, .1, .85); tx("tooldock.github.io/draft-kuji/", H - 48, 26, .06, .6);
  k.toBlob((b) => TDSave.save([{ blob: b, name: "draft-kuji.png" }]), "image/png");
};
'''
if __name__ == "__main__":
    import json
    make("draft-kuji", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT.replace("__T__", json.dumps([[a, b] for a, b, *_ in T], ensure_ascii=False)), head_extra='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@800&display=swap">', pre_script='\n<script src="/js/save-file.js"></script>')
