"""/10byo/（ぴったり10秒チャレンジ）"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkpage import make
TITLE = "10秒チャレンジ｜ぴったり10秒で止めるストップウォッチゲーム【数字が消える】"
DESC = "ぴったり10秒で止められるかを試す無料のストップウォッチゲーム。3秒たつと数字が消えるので体内時計だけが頼りです。5秒・30秒や数字が見えるモード、友だちと順番に挑戦して順位を決める対戦モードつき。結果は画像で送れます。"
CSS = '''
.stg{ position:relative; background:radial-gradient(circle at 50% 44%, #2a1414, #0b0b0d 66%); color:#fff; margin:0 calc(var(--pad) * -1); padding:20px var(--pad) 24px; text-align:center; }
.sg{ display:flex; justify-content:center; gap:6px; flex-wrap:wrap; margin:0 0 8px; } .sg button{ min-height:40px; padding:4px 14px; border:1px solid #6d5a5a; border-radius:20px; background:#0000; color:#e9e2e2; font:inherit; font-size:.9rem; font-weight:700; cursor:pointer; } .sg button[aria-pressed="true"]{ background:#fff; border-color:#fff; color:#17100f; }
.sg button:disabled{ opacity:.35; }
#dial{ position:relative; width:min(100%, 360px); aspect-ratio:1; margin:12px auto 0; padding:0; border:0; border-radius:50%; background:none; color:#fff; display:block; font:inherit; cursor:pointer; touch-action:manipulation; user-select:none; -webkit-user-select:none; -webkit-tap-highlight-color:transparent; }
#dial svg{ position:absolute; inset:0; width:100%; height:100%; } #dial line{ stroke:#5a3a36; stroke-width:2; } #dial line.b{ stroke-width:4; } #dial line.on{ stroke:#ff5a3c; } #dial:focus-visible{ outline:3px solid #fff; }
#num{ position:absolute; left:0; right:0; top:50%; transform:translateY(-54%); font:400 clamp(5.4rem, 29vw, 7.6rem)/1 "Bebas Neue", "Arial Narrow", sans-serif; letter-spacing:.01em; font-variant-numeric:tabular-nums; } #num small{ font-size:.56em; color:#ff5a3c; } #num.q{ color:#8d7a78; }
#sub{ position:absolute; left:12%; right:12%; top:71%; font-weight:700; font-size:1.02rem; color:#ffb3a1; }
#rk{ margin:14px 0 0; min-height:2.9rem; font-family:"Shippori Mincho B1","Hiragino Mincho ProN","Yu Mincho",serif; font-weight:800; font-size:2rem; line-height:1.4; letter-spacing:.14em; text-indent:.14em; }
#st{ margin:2px 0 0; min-height:1.6em; font-size:.92rem; color:#d8cccc; }
#go{ display:block; width:min(100%, 360px); margin:16px auto 0; min-height:72px; border:0; border-radius:40px; background:#ff5a3c; color:#1b0b07; font:inherit; font-size:1.45rem; font-weight:800; letter-spacing:.08em; cursor:pointer; touch-action:manipulation; user-select:none; -webkit-user-select:none; } #go.stop{ background:#fff; color:#17100f; } #go:focus-visible{ outline:3px solid #ffd0c5; outline-offset:3px; }
.sh{ display:flex; justify-content:center; gap:10px; margin:16px 0 0; } .sh button{ min-height:44px; padding:6px 16px; border:1px solid #fff; border-radius:4px; background:#0000; color:#fff; font:inherit; font-weight:700; cursor:pointer; }
#vs{ max-width:360px; margin:12px auto 0; text-align:left; } #vs label{ display:block; font-weight:700; margin:0 0 4px; } #nm{ width:100%; box-sizing:border-box; min-height:6.5em; font:inherit; font-size:16px; padding:8px 10px; border:1px solid #6d5a5a; border-radius:4px; background:#fff; color:#1c1d1f; }
#rank{ list-style:none; margin:14px auto 0; padding:0; max-width:360px; } #rank li{ display:grid; grid-template-columns:2.2em 1fr auto; gap:8px; align-items:baseline; padding:8px 4px; border-top:1px solid #4a3634; text-align:left; } #rank b{ font-size:1.15rem; } #rank li:first-child{ font-size:1.15rem; } #rank em{ font-style:normal; font-variant-numeric:tabular-nums; } #rank span{ overflow-wrap:anywhere; font-weight:700; }
'''
import math
L = "".join(f'<line{" class=b" if i % 10 == 0 else ""} x1="{160+154*math.sin(i*math.pi/50):.1f}" y1="{160-154*math.cos(i*math.pi/50):.1f}" x2="{160+(138 if i%10==0 else 146)*math.sin(i*math.pi/50):.1f}" y2="{160-(138 if i%10==0 else 146)*math.cos(i*math.pi/50):.1f}"/>' for i in range(100))
BODY = f'''<div class="td-banner">
    <h1>ぴったり<span class="nb">10秒チャレンジ</span></h1>
    <p>ボタンを押してから10秒だと思ったところで止めてください。途中で数字が消えます。</p>
</div>
<div class="stg">
<div class="sg" id="sec"><button type="button" data-v="5">5秒</button><button type="button" data-v="10">10秒</button><button type="button" data-v="30">30秒</button></div>
<div class="sg" id="hide"><button type="button" data-v="1">途中で消える</button><button type="button" data-v="0">ずっと見える</button></div>
<div class="sg" id="mode"><button type="button" data-v="solo">ひとりで</button><button type="button" data-v="vs">みんなで対戦</button></div>
<div id="vs" hidden><label for="nm">挑戦する人（1行に1人・10人まで）</label><textarea id="nm" rows="4" placeholder="たろう&#10;はなこ"></textarea></div>
<button type="button" id="dial" aria-label="スタートとストップ" tabindex="-1"><svg viewBox="0 0 320 320" aria-hidden="true">{L}</svg><span id="num">0<small>.00</small></span><span id="sub"></span></button>
<p id="rk" aria-live="polite"></p><p id="st"></p>
<button type="button" id="go">スタート</button>
<div class="sh" id="sh" hidden><button type="button" id="img">結果を画像で送る</button></div>
<ol id="rank" hidden></ol>
</div>'''
ARTICLE = '''<h2>遊び方</h2>
<ol>
<li>「スタート」を押すと時計が動き出します。</li>
<li>3秒たつと数字が消えます（5秒に挑戦するときは2秒）。</li>
<li>ちょうど10秒だと思ったところで「ストップ」を押します。丸い時計の部分を押しても、パソコンならスペースキーでも止められます。</li>
</ol>
<h2>称号の一覧</h2>
<p>目標の時間とのずれで決まります。30秒に挑戦したときは、ずれの幅を2倍まで認めます。</p>
<table><thead><tr><th>ずれ</th><th>称号</th></tr></thead><tbody><tr><td>0.00秒</td><td>神</td></tr><tr><td>0.05秒まで</td><td>達人</td></tr><tr><td>0.15秒まで</td><td>職人</td></tr><tr><td>0.30秒まで</td><td>名人候補</td></tr><tr><td>0.60秒まで</td><td>いい勘</td></tr><tr><td>1.00秒まで</td><td>あと一歩</td></tr><tr><td>それより大きい</td><td>修行中</td></tr></tbody></table>
<h2>みんなで対戦する</h2>
<p>「みんなで対戦」に切り替えて名前を入れると、1人ずつ順番に挑戦できます。全員が終わると、ずれの小さい順に順位が出ます。罰ゲームや係を決めるときにも使えます。</p>
<h2>10秒に近づけるコツ</h2>
<ul>
<li>数字が見えている最初の3秒で数える速さをつかみ、そのまま同じ速さで数え続けます。</li>
<li>「1、2、3」より「いち、に、さん」と同じ長さの音で数えるほうがぶれにくくなります。</li>
<li>続けて挑戦すると、自分が早く押すくせか遅く押すくせかがわかります。下に出る平均のずれを目安にしてください。</li>
</ul>
<h2>よくある質問</h2>
<p><strong>Q. どのくらい正確に測れますか？</strong><br>
A. ブラウザの時計を使い、押した瞬間の時刻で計算しています。画面やマウスの反応の遅れがあるので、端末によって0.01〜0.05秒ほどのずれが出ることがあります。同じ端末で比べるのがおすすめです。</p>
<p><strong>Q. 表示が10.00秒なのに、ずれがあることはありますか？</strong><br>
A. ありません。0.01秒より細かい部分は四捨五入し、表示どおりの数字でずれを計算しています。</p>
<p><strong>Q. 記録はどこに残りますか？</strong><br>
A. お使いのブラウザの中だけに残ります。入力した名前もサーバーには送信しません。</p>'''
SCRIPT = r'''const $ = (i) => document.getElementById(i), KEY = "td-10byo";
let S = { sec: 10, hide: 1, mode: "solo", names: "", rec: {} };
try { S = { ...S, ...JSON.parse(localStorage.getItem(KEY) || "{}") }; } catch (e) { /* 保存できない設定 */ }
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* 同上 */ } };
const lines = [...$("dial").querySelectorAll("line")], f2 = (x) => (x / 100).toFixed(2);
const people = () => S.names.split(/\n/).map((x) => [...x.trim()].slice(0, 12).join("")).filter(Boolean).slice(0, 10);
let t0 = 0, raf = 0, last = null, game = null, lock = 0;

/* cs は 0.01秒単位の整数 */
function title(d) { const k = S.sec === 30 ? 2 : 1; return d === 0 ? "神" : d <= 5 * k ? "達人" : d <= 15 * k ? "職人" : d <= 30 * k ? "名人候補" : d <= 60 * k ? "いい勘" : d <= 100 * k ? "あと一歩" : "修行中"; }
function num(cs) { const [a, b] = f2(cs).split("."); $("num").className = ""; $("num").innerHTML = `${a}<small>.${b}</small>`; }
function ticks(r) { const n = Math.floor(r * 100); lines.forEach((l, i) => l.classList.toggle("on", i < n)); }
const recKey = () => `${S.sec}-${S.hide}`;
function stat() {
  if (S.mode === "vs") { const p = people(); $("st").textContent = game ? "" : p.length > 1 ? `${p.length}人で対戦します` : "2人以上の名前を入れてください"; return; }
  const r = S.rec[recKey()]; if (!r) { $("st").textContent = ""; return; }
  const a = r.l.reduce((x, y) => x + y, 0) / r.l.length;
  $("st").textContent = `自己ベスト ${f2(r.b)}秒差　平均 ${Math.abs(a) < .5 ? "ぴったり" : f2(Math.abs(a)) + "秒" + (a > 0 ? "遅め" : "早め")}`;
}
function form() {
  for (const [id, v] of [["sec", S.sec], ["hide", S.hide], ["mode", S.mode]]) $(id).querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.v === String(v))));
  $("vs").hidden = S.mode !== "vs" || !!game; $("go").disabled = false; stat();
  if (S.mode === "vs" && !game) $("go").disabled = people().length < 2;
  $("go").textContent = game ? `${game.names[game.i]}：スタート` : S.mode === "vs" ? "対戦を始める" : last ? "もう一回" : "スタート";
}
function reset() { lock = 0; last = null; game = null; num(0); ticks(0); $("sub").textContent = `目標 ${S.sec}秒`; $("rk").textContent = ""; $("sh").hidden = true; $("rank").hidden = true; form(); }
for (const id of ["sec", "hide", "mode"]) $(id).onclick = (e) => { const b = e.target.closest("button"); if (!b || t0) return; S[id] = id === "mode" ? b.dataset.v : +b.dataset.v; keep(); reset(); };
$("nm").value = S.names; $("nm").oninput = () => { S.names = $("nm").value; keep(); form(); };

function frame() {
  if (!t0) return; const ms = performance.now() - t0, lim = S.sec === 5 ? 2000 : 3000;
  if (S.hide && ms > lim) { if ($("num").className !== "q") { $("num").textContent = "？"; $("num").className = "q"; ticks(0); } }
  else { num(Math.floor(ms / 10)); ticks(Math.min(1, ms / 1000 / S.sec)); }
  if (ms > S.sec * 2000 + 5000) return stop(performance.now());
  raf = requestAnimationFrame(frame);
}
function start(t) {
  if (S.mode === "vs" && !game) { if (people().length < 2) return; game = { names: people(), i: 0, res: [] }; $("rank").hidden = true; $("sh").hidden = true; num(0); ticks(0); $("rk").textContent = game.names[0] + "の番"; $("sub").textContent = `目標 ${S.sec}秒`; lock = t + 350; form(); return; }
  t0 = t; $("rk").textContent = game ? game.names[game.i] : ""; $("sub").textContent = ""; $("sh").hidden = true; $("go").textContent = "ストップ"; $("go").className = "stop"; if (!game) $("st").textContent = "";
  document.querySelectorAll(".sg button").forEach((b) => { b.disabled = true; }); frame();
}
function stop(t) {
  const cs = Math.round((t - t0) / 10), d = cs - S.sec * 100; t0 = 0; cancelAnimationFrame(raf); lock = t + 450;
  document.querySelectorAll(".sg button").forEach((b) => { b.disabled = false; });
  $("go").className = ""; num(cs); ticks(Math.min(1, cs / 100 / S.sec)); $("sub").textContent = d ? `${f2(Math.abs(d))}秒${d > 0 ? "遅い" : "早い"}` : "ぴったり！"; $("rk").textContent = title(Math.abs(d));
  if (navigator.vibrate) navigator.vibrate(d ? 20 : [50, 50, 150]);
  if (game) {
    game.res.push({ n: game.names[game.i], cs, d }); $("rk").textContent = `${game.names[game.i]}：${title(Math.abs(d))}`; game.i++;
    if (game.i >= game.names.length) { finish(); return; }
    form(); $("st").textContent = `次は${game.names[game.i]}の番です`; return;
  }
  const k = recKey(), r = S.rec[k] || { b: 99999, l: [] }; const best = Math.abs(d) < r.b; r.b = Math.min(r.b, Math.abs(d)); r.l = [...r.l, d].slice(-10); S.rec[k] = r; keep();
  last = { cs, d, best }; $("sh").hidden = false; form();
}
function finish() {
  const R = [...game.res].sort((a, b) => Math.abs(a.d) - Math.abs(b.d)); let rk = 0; R.forEach((x, i) => { if (!i || Math.abs(x.d) !== Math.abs(R[i - 1].d)) rk = i + 1; x.r = rk; });
  $("rank").textContent = ""; for (const x of R) { const li = document.createElement("li"); for (const [t, v] of [["b", x.r + "位"], ["span", x.n], ["em", `${f2(x.cs)}秒（${x.d ? (x.d > 0 ? "＋" : "−") + f2(Math.abs(x.d)) : "±0.00"}）`]]) { const e = document.createElement(t); e.textContent = v; li.append(e); } $("rank").append(li); }
  const top = R.filter((x) => x.r === 1); last = { R }; game = null; $("rank").hidden = false; $("sh").hidden = false; form(); $("vs").hidden = true; $("rk").textContent = `優勝 ${top.map((x) => x.n).join("・")}`; $("st").textContent = ""; $("go").textContent = "同じメンバーでもう一度";
}
/* 押した瞬間の時刻で計る。描画が遅れても結果はずれない */
const at = (e) => e && e.timeStamp > 0 && Math.abs(performance.now() - e.timeStamp) < 1000 ? e.timeStamp : performance.now();
function press(e) { if (t0) return stop(at(e)); if (at(e) < lock || $("go").disabled) return; start(at(e)); }
let byPointer = 0;
for (const id of ["go", "dial"]) { $(id).addEventListener("pointerdown", (e) => { if (e.button) return; byPointer = performance.now(); press(e); }); $(id).addEventListener("click", (e) => { if (performance.now() - byPointer > 1500 && e.detail === 0) press(e); }); }
document.addEventListener("keydown", (e) => { if (e.key !== " " || e.repeat || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName) || (e.target.tagName === "BUTTON" && !/^(go|dial)$/.test(e.target.id)) || e.target.tagName === "A") return; e.preventDefault(); byPointer = performance.now(); press(e); });
document.addEventListener("keyup", (e) => { if (e.key === " " && /^(go|dial)$/.test(e.target.id)) e.preventDefault(); });

$("img").onclick = async () => {
  if (!last) return; const W = 1080, H = 1350, k = document.createElement("canvas"); k.width = W; k.height = H; const g = k.getContext("2d"), MIN = '"Shippori Mincho B1","Hiragino Mincho ProN","Yu Mincho",serif', BE = '"Bebas Neue","Arial Narrow",sans-serif', GO = '"Noto Sans JP","Hiragino Sans",sans-serif';
  const txt = last.R ? last.R.map((x) => x.n).join("") : ""; if (document.fonts) await Promise.race([Promise.all([document.fonts.load(`800 60px ${MIN}`, $("rk").textContent + "優勝"), document.fonts.load(`400 60px ${BE}`, "0123456789."), document.fonts.load(`700 40px ${GO}`, txt + "ぴったり秒チャレンジ遅早い目標位途中で消える")]).catch(() => {}), new Promise((r) => setTimeout(r, 4000))]);
  const q = g.createRadialGradient(W / 2, 600, 60, W / 2, 600, 860); q.addColorStop(0, "#341816"); q.addColorStop(1, "#0b0b0d"); g.fillStyle = q; g.fillRect(0, 0, W, H); g.textAlign = "center"; g.fillStyle = "#fff";
  const tx = (t, y, z, f, c = "#fff", x = W / 2, m = W - 120) => { g.fillStyle = c; do { g.font = f.replace("Z", z); z -= 2; } while (g.measureText(t).width > m && z > 18); g.fillText(t, x, y); };
  tx(`ぴったり${S.sec}秒チャレンジ`, 118, 52, `800 Zpx ${GO}`); tx(S.hide ? "途中で数字が消えるモード" : "数字が見えるモード", 174, 30, `500 Zpx ${GO}`, "#c9bcbc");
  if (last.R) { const n = last.R.length, h = Math.min(104, 960 / n); tx($("rk").textContent, 300, 66, `800 Zpx ${MIN}`); last.R.forEach((x, i) => { const y = 400 + i * h; g.textAlign = "left"; tx(x.r + "位", y, 44, `800 Zpx ${GO}`, x.r === 1 ? "#ff7a5e" : "#fff", 90, 120); tx(x.n, y, 44, `700 Zpx ${GO}`, "#fff", 220, 480); g.textAlign = "right"; tx(f2(x.cs), y, 62, `400 Zpx ${BE}`, "#fff", 990, 240); }); g.textAlign = "center"; }
  else {
    const cx = W / 2, cy = 620, R = 380; for (let i = 0; i < 100; i++) { const a = i * Math.PI / 50, r = R - (i % 10 ? 20 : 40); g.strokeStyle = i < Math.min(100, last.cs / S.sec) ? "#ff5a3c" : "#5a3a36"; g.lineWidth = i % 10 ? 5 : 10; g.beginPath(); g.moveTo(cx + R * Math.sin(a), cy - R * Math.cos(a)); g.lineTo(cx + r * Math.sin(a), cy - r * Math.cos(a)); g.stroke(); }
    const [a, b] = f2(last.cs).split("."); g.font = `400 330px ${BE}`; const wa = g.measureText(a).width; g.font = `400 186px ${BE}`; const wb = g.measureText("." + b).width, x0 = cx - (wa + wb) / 2; g.textAlign = "left"; g.fillStyle = "#fff"; g.font = `400 330px ${BE}`; g.fillText(a, x0, cy + 110); g.fillStyle = "#ff5a3c"; g.font = `400 186px ${BE}`; g.fillText("." + b, x0 + wa, cy + 110); g.textAlign = "center";
    tx($("sub").textContent, cy + 210, 46, `700 Zpx ${GO}`, "#ffb3a1"); tx($("rk").textContent, 1160, 110, `800 Zpx ${MIN}`);
  }
  tx("tooldock.github.io/10byo/", H - 44, 28, `500 Zpx ${GO}`, "#a99b9b"); k.toBlob((b) => TDSave.save([{ blob: b, name: "10byo.png" }]), "image/png");
};
reset();
'''
if __name__ == "__main__":
    make("10byo", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, head_extra='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Shippori+Mincho+B1:wght@800&display=swap">', pre_script='\n<script src="/js/save-file.js"></script>')
