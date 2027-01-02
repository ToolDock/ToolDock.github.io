"""/sekigae/（席替えメーカー）"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkpage import make
TITLE = "席替えメーカー｜名前を入れるだけの座席表作成・シャッフル【隣にしない・前の席の指定も】"
DESC = "名前を貼り付けて押すだけで席替えができる無料ツール。出席番号だけでも使えます。前の席にしたい人、隣にしない2人、動かさない人を指定でき、前回と同じ席も避けられます。座席表は画像で保存でき、先生側・生徒側の向きも切り替えられます。"
CSS = '''
.rm{ margin:0 calc(var(--pad) * -1); padding:14px var(--pad) 20px; background:#eadcc2; font-family:"Klee One","Yu Kyokasho","UD Digi Kyokasho N-R","Hiragino Maru Gothic ProN",sans-serif; font-weight:600; color:#33251a; }
.bd{ border:8px solid #a06a38; border-radius:4px; background:#245444; color:#fff; padding:12px 14px; text-align:center; font-size:1.25rem; line-height:1.5; box-shadow:inset 0 0 30px #0005; min-height:1.5em; } .rm.back{ display:flex; flex-direction:column; } .rm.back .bd{ order:3; margin-top:14px; } .rm.back .kt{ order:2; margin:14px auto 0; } .rm.back .tp{ order:5; } .rm.back .bt{ order:6; }
.kt{ width:110px; margin:12px auto 14px; padding:5px 0; background:#c89457; border:2px solid #8a5a2b; text-align:center; letter-spacing:.3em; text-indent:.3em; }
#mp{ display:grid; gap:8px 6px; } #mp.pa{ column-gap:3px; } #mp button{ min-width:0; height:54px; padding:0 2px; border:1.5px solid #b98c4e; border-bottom-width:5px; border-radius:4px; background:#f6dfb0; color:#33251a; font:inherit; cursor:pointer; overflow:hidden; white-space:normal; word-break:break-all; position:relative; line-height:1.15; }
#mp button.no{ background:#0000; border-style:dashed; border-width:1.5px; color:#96805c; } #mp button.em{ background:#fbf1da; } #mp button.fx{ background:#fff; border-color:#33251a; } #mp button.fx::after{ content:"固定"; position:absolute; right:2px; top:1px; font-size:.6rem; } #mp button.pk{ outline:3px solid #b5301c; } #mp button.pop{ animation:pp .28s ease-out; } @keyframes pp{ from{ transform:scale(.7); opacity:.2; } }
@media (prefers-reduced-motion:reduce){ #mp button.pop{ animation:none; } }
.tp{ margin:14px 0 0; } .tp > span{ display:block; font-size:.92rem; margin:0 0 4px; } .sgm{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; } .sgm button{ min-height:42px; padding:4px 2px; border:1.5px solid #8a5a2b; border-radius:4px; background:#fff8e8; color:#33251a; font:inherit; font-size:.9rem; cursor:pointer; } .sgm button[aria-pressed="true"]{ background:#8a5a2b; color:#fff; }
.bt{ display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:16px 0 0; } .bt button{ min-height:50px; border:1.5px solid #b9a27e; border-bottom-width:4px; border-radius:6px; background:#fff; color:#33251a; font:inherit; font-size:1rem; cursor:pointer; } #go{ grid-column:1/-1; min-height:60px; background:#b5301c; border-color:#7c1f11; color:#fff; font-size:1.3rem; letter-spacing:.1em; } .bt button:disabled{ opacity:.5; }
#msg{ margin:10px 0 0; min-height:1.6em; } #msg.ng{ color:#a31f0e; }
.set{ margin:20px 0 0; } .set h2{ font-size:1.1rem; margin:20px 0 8px; } .set textarea{ width:100%; min-height:9em; line-height:1.7; } .row{ display:flex; flex-wrap:wrap; gap:8px 14px; align-items:center; margin:8px 0 0; font-weight:700; font-size:.94rem; } .row label{ display:inline-flex; align-items:center; gap:6px; margin:0; font-size:.94rem; } .row select, .row input[type=number]{ font:inherit; font-size:16px; padding:6px 8px; } .row input[type=number]{ width:5em; }
.row button, .ch button, #pr button{ min-height:40px; padding:4px 12px; border:1px solid #b9b5aa; border-radius:4px; background:#fff; color:#1c1d1f; font:inherit; font-size:.9rem; font-weight:700; cursor:pointer; }
.ch{ display:flex; flex-wrap:wrap; gap:6px; } .ch button[aria-pressed="true"]{ background:#1f5f8f; border-color:#1f5f8f; color:#fff; }
#pr{ display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 0; } .row select{ max-width:9em; }
'''
BODY = '''<div class="td-banner">
    <h1>席替えメーカー</h1>
    <p>名前を貼り付けて「席替えする」を押すだけです。隣にしない2人や前の席にしたい人も決められます。</p>
</div>
<div class="rm" id="rm"><div class="bd" id="bd">席替え</div><div class="kt">教卓</div><div id="mp"></div>
<div class="tp"><span>机を押したときの動き</span><div class="sgm" id="tap"><button type="button" data-v="swap">入れかえる</button><button type="button" data-v="fix">固定する</button><button type="button" data-v="off">机をなくす</button></div><p id="msg" aria-live="polite"></p></div>
<div class="bt"><button type="button" id="go">席替えする</button><button type="button" id="img">画像で保存</button><button type="button" id="flip">先生から見た向きにする</button></div></div>
<div class="set f">
<h2><label for="nm">名前（1行に1人・60人まで）</label></h2>
<textarea id="nm" rows="6" placeholder="表計算ソフトの名簿をそのまま貼り付けられます"></textarea>
<div class="row"><span>番号だけで作る</span><input type="number" id="nn" min="2" max="60" value="30" aria-label="人数"><span>人</span><button type="button" id="mk">番号を入れる</button></div>
<div class="row"><label>横に並ぶ机 <select id="co"></select></label><label><input type="checkbox" id="pa"> 2列ずつくっつける</label></div>
<h2>前の席にしたい人</h2><div class="ch" id="fr"></div>
<h2>隣にしない2人</h2>
<div class="row"><select id="p1" aria-label="1人目"></select><span>と</span><select id="p2" aria-label="2人目"></select><button type="button" id="pad">決める</button></div><div id="pr"></div>
<div class="row"><label><input type="checkbox" id="di"> 前後とななめも離す</label></div>
<div class="row"><label><input type="checkbox" id="ol"> 前回と同じ席にしない</label></div>
</div>'''
ARTICLE = '''<h2>使い方</h2>
<ol>
<li>名前を1行に1人ずつ入れます。表計算ソフトの名簿から列をコピーして貼り付けても使えます。名前を入れたくないときは、番号だけでも作れます。</li>
<li>教室に合わせて横に並ぶ机の数を選びます。使わない机は「机をなくす」を選んでから押すと外せます。</li>
<li>必要なら前の席にしたい人や隣にしない2人を決めて「席替えする」を押します。</li>
<li>できた座席表は「画像で保存」で配ったり、印刷したりできます。</li>
</ol>
<h2>条件の決め方</h2>
<ul>
<li><strong>前の席にしたい人</strong>：目や耳の都合などで前がよい人を選びます。いちばん前の列から順に入り、人数が列より多いときは2列目に入ります。</li>
<li><strong>隣にしない2人</strong>：左右の席に並ばないようにします。「前後とななめも離す」を付けると、まわり8席すべてで離れます。</li>
<li><strong>固定する</strong>：その席の人は、次の席替えでも動きません。</li>
<li><strong>前回と同じ席にしない</strong>：いま表示している席と別の席になるようにします。固定した人には使いません。</li>
</ul>
<p>人数に対して条件が多すぎると、すべてを守れる並びが無いことがあります。そのときは席を変えずにお知らせするので、条件を減らしてください。</p>
<h2>先生から見た向きと生徒から見た向き</h2>
<p>教卓が上にある図は生徒から見た向き、教卓が下にある図は先生から見た向きです。切り替えると左右も入れかわるので、教卓に置く座席表をそのまま作れます。</p>
<h2>よくある質問</h2>
<p><strong>Q. 結果は本当にランダムですか？</strong><br>
A. はい。ブラウザの乱数で並べ、条件に合うものだけを選んでいます。条件を付けていない人どうしで、座りやすい席に差はつきません。</p>
<p><strong>Q. 入力した名前はどこかに送られますか？</strong><br>
A. 送りません。名前と座席はお使いのブラウザの中だけに保存します。共用のパソコンでは、使い終わったら名前を消してください。</p>
<p><strong>Q. 席がちょうど埋まらないときはどうなりますか？</strong><br>
A. 余った机は、いちばん後ろの列の右側（生徒から見た向き）が空席になります。別の場所を空けたいときは「机をなくす」で決められます。</p>'''
SCRIPT = r'''const $ = (i) => document.getElementById(i), KEY = "td-sekigae";
let S = { names: "", co: 6, pa: false, di: false, ol: false, fr: [], pr: [], off: [], fx: [], seat: null, back: false, tap: "swap", at: "" };
try { S = { ...S, ...JSON.parse(localStorage.getItem(KEY) || "{}") }; } catch (e) { /* 保存できない設定 */ }
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* 同上 */ } };
const ri = (n) => { const a = new Uint32Array(1), m = 4294967296 - 4294967296 % n; do crypto.getRandomValues(a); while (a[0] >= m); return a[0] % n; };
const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = ri(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
/* 同じ名前が2人いても区別できるように、人は「何行目か」で扱う */
const people = () => S.names.split(/\n/).map((x) => [...x.replace(/\t+/g, " ").trim()].slice(0, 12).join("")).filter(Boolean).slice(0, 60);
let P = people(), pick = null, busy = false;

/* 使う机（前から順に）。なくした机は飛ばす */
function desks() { const out = []; for (let i = 0; out.length < P.length; i++) if (!S.off.includes(i)) out.push(i); return out; }
const rowsN = () => { const d = desks(), m = Math.max(d.length ? d[d.length - 1] : 0, ...S.off, 0); return Math.max(1, Math.floor(m / S.co) + 1); };
function near(a, b) { const r = Math.abs(Math.floor(a / S.co) - Math.floor(b / S.co)), c = Math.abs(a % S.co - b % S.co); return S.di ? r <= 1 && c <= 1 : r === 0 && c === 1; }
const okPairs = (seat) => { const w = {}; for (const k in seat) w[seat[k]] = +k; return S.pr.every(([a, b]) => w[a] === undefined || w[b] === undefined || !near(w[a], w[b])); };

/* 席を決める。できなければ null */
function assign() {
  const D = desks(), old = S.seat || {}, base = {}; const placed = new Set();
  for (const d of S.fx) if (D.includes(d) && old[d] !== undefined && P[old[d]] !== undefined) { base[d] = old[d]; placed.add(old[d]); }
  const free = D.filter((d) => base[d] === undefined), fr = S.fr.filter((i) => i < P.length && !placed.has(i)), rest = P.map((_, i) => i).filter((i) => !placed.has(i) && !fr.includes(i));
  const byRow = {}; free.forEach((d) => { const r = Math.floor(d / S.co); (byRow[r] = byRow[r] || []).push(d); });
  const keys = Object.keys(byRow).map(Number).sort((a, b) => a - b);
  const same = (s) => S.ol && S.seat && Object.keys(s).some((k) => base[k] === undefined && old[k] === s[k]);
  for (let t = 0; t < 4000; t++) {
    const seat = { ...base }, F = shuffle([...fr]), used = new Set(); let q = 0;
    for (const r of keys) { if (q >= F.length) break; for (const d of shuffle([...byRow[r]])) { if (q >= F.length) break; seat[d] = F[q++]; used.add(d); } }
    const E = free.filter((d) => !used.has(d)), R = shuffle([...rest]); E.forEach((d, i) => { seat[d] = R[i]; });
    /* ぶつかった人だけを入れかえて直す */
    for (let k = 0; k < 60 && E.length > 1; k++) {
      const w = {}; for (const d in seat) w[seat[d]] = +d;
      const bad = [], ng = S.pr.find(([a, b]) => w[a] !== undefined && w[b] !== undefined && near(w[a], w[b])); if (ng) bad.push(w[ng[0]], w[ng[1]]);
      if (S.ol && S.seat) { const x = E.find((d) => old[d] === seat[d]); if (x !== undefined) bad.push(x); }
      const b = bad.filter((d) => E.includes(d)); if (!b.length) break; const x = b[ri(b.length)], y = E[ri(E.length)]; [seat[x], seat[y]] = [seat[y], seat[x]];
    }
    if (okPairs(seat) && !same(seat)) return seat;
  }
  return null;
}

const cellName = (d, seat) => seat && seat[d] !== undefined && P[seat[d]] !== undefined ? P[seat[d]] : "";
function map(seat, pop) {
  const R = rowsN(), D = new Set(desks()), g = $("mp"), n = S.co, cell = (g.clientWidth - (n - 1) * 6 - (S.pa ? n * 2 : 0)) / n - 8; g.textContent = ""; g.classList.toggle("pa", S.pa);
  g.style.gridTemplateColumns = [...Array(n)].map((_, i) => "minmax(0,1fr)" + (S.pa && i < n - 1 ? (((S.back ? n - 1 - i : i + 1) % 2 === 0) ? " 7px" : " 0px") : "")).join(" ");
  const order = []; for (let r = 0; r < R; r++) for (let c = 0; c < n; c++) order.push([r, c]);
  const wide = S.pa ? 2 : 1;
  for (const [r, c] of order) {
    const d = r * n + c, b = document.createElement("button"), off = S.off.includes(d), t = off ? "" : cellName(d, seat); b.type = "button"; b.dataset.d = d;
    b.style.gridRow = (S.back ? R - r : r + 1); b.style.gridColumn = (S.back ? n - 1 - c : c) * wide + 1;
    b.className = (off ? "no" : !D.has(d) ? "em" : "") + (S.fx.includes(d) && t ? " fx" : "") + (pick === d ? " pk" : "") + (pop && pop.has(d) ? " pop" : "");
    /* 長い名前は2行にする */
    const k = [...t].length, one = cell / Math.max(k, 1), two = k > 3 ? cell / Math.ceil(k / 2) : 0; b.textContent = t; if (t) b.style.fontSize = Math.min(one >= 13 ? 18 : 17, Math.max(one, Math.min(two, 17))).toFixed(1) + "px";
    b.setAttribute("aria-label", `前から${r + 1}列目 左から${c + 1}番目 ${off ? "机なし" : t || "空席"}`); g.append(b);
  }
}
const say = (t, ng) => { $("msg").textContent = t; $("msg").className = ng ? "ng" : ""; };
function form() {
  $("co").value = S.co; $("pa").checked = S.pa; $("di").checked = S.di; $("ol").checked = S.ol; $("rm").classList.toggle("back", S.back);
  $("flip").textContent = S.back ? "生徒から見た向きにする" : "先生から見た向きにする"; $("go").disabled = P.length < 2; $("img").disabled = !S.seat;
  $("tap").querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.v === S.tap)));
  $("fr").textContent = ""; P.forEach((n, i) => { const b = document.createElement("button"); b.type = "button"; b.dataset.i = i; b.textContent = n; b.setAttribute("aria-pressed", String(S.fr.includes(i))); $("fr").append(b); });
  if (!P.length) $("fr").textContent = "名前を入れると選べます";
  for (const id of ["p1", "p2"]) { const v = $(id).value; $(id).textContent = ""; const o = new Option("選ぶ", ""); $(id).append(o); P.forEach((n, i) => $(id).append(new Option(n, i))); $(id).value = P[v] !== undefined && v !== "" ? v : ""; }
  $("pr").textContent = ""; S.pr.forEach(([a, b], i) => { const x = document.createElement("button"); x.type = "button"; x.dataset.i = i; x.textContent = `${P[a]} と ${P[b]}　×`; x.setAttribute("aria-label", `${P[a]}と${P[b]}の指定を消す`); $("pr").append(x); });
  $("bd").textContent = S.at ? `${S.at} 席替え` : "席替え"; map(S.seat); keep();
}
/* 名前が変わったら、人に付けた条件は名前で付けかえる */
function renew() {
  const old = P, now = people(), to = {}; const used = new Set();
  old.forEach((n, i) => { const j = now[i] === n && !used.has(i) ? i : now.findIndex((m, k) => m === n && !used.has(k)); if (j >= 0) { to[i] = j; used.add(j); } });
  S.fr = S.fr.map((i) => to[i]).filter((i) => i !== undefined); S.pr = S.pr.map(([a, b]) => [to[a], to[b]]).filter(([a, b]) => a !== undefined && b !== undefined);
  if (S.seat) { const s = {}; for (const d in S.seat) if (to[S.seat[d]] !== undefined) s[d] = to[S.seat[d]]; S.seat = Object.keys(s).length ? s : null; S.fx = S.fx.filter((d) => s[d] !== undefined); }
  P = now; pick = null;
}
$("co").innerHTML = [...Array(9)].map((_, i) => `<option value="${i + 2}">${i + 2}列</option>`).join("");
$("nm").value = S.names;
$("nm").oninput = () => { S.names = $("nm").value; renew(); form(); };
$("mk").onclick = () => { const n = Math.max(2, Math.min(60, parseInt($("nn").value, 10) || 30)); if (P.length && !/^\d+(\n\d+)*\s*$/.test(S.names) && !confirm("入力した名前を消して番号に替えますか？")) return; S.names = $("nm").value = [...Array(n)].map((_, i) => i + 1).join("\n"); S.fr = []; S.pr = []; S.seat = null; S.fx = []; P = people(); form(); };
$("co").onchange = () => { S.co = +$("co").value; S.seat = null; S.fx = []; S.off = []; pick = null; form(); say("机の並びを変えたので席を決め直してください"); };
for (const id of ["pa", "di", "ol"]) $(id).onchange = () => { S[id] = $(id).checked; form(); };
$("fr").onclick = (e) => { const b = e.target.closest("button"); if (!b) return; const i = +b.dataset.i; S.fr = S.fr.includes(i) ? S.fr.filter((x) => x !== i) : [...S.fr, i]; b.setAttribute("aria-pressed", String(S.fr.includes(i))); keep(); };
$("pad").onclick = () => { const a = $("p1").value, b = $("p2").value; if (a === "" || b === "" || a === b) return say("隣にしない2人を選んでください", 1); if (!S.pr.some(([x, y]) => (x === +a && y === +b) || (x === +b && y === +a))) S.pr.push([+a, +b]); $("p1").value = $("p2").value = ""; form(); };
$("pr").onclick = (e) => { const b = e.target.closest("button"); if (b) { S.pr.splice(+b.dataset.i, 1); form(); } };
$("tap").onclick = (e) => { const b = e.target.closest("button"); if (b && !busy) { S.tap = b.dataset.v; pick = null; form(); } };
$("flip").onclick = () => { if (!busy) { S.back = !S.back; form(); } };
$("mp").onclick = (e) => {
  const b = e.target.closest("button"); if (!b || busy) return; const d = +b.dataset.d, has = S.seat && S.seat[d] !== undefined;
  if (S.tap === "off") {
    if (S.off.includes(d)) S.off = S.off.filter((x) => x !== d); else if (S.off.length < 40) S.off.push(d);
    if (S.seat) { S.seat = null; S.fx = []; say("机の並びを変えたので席を決め直してください"); } return form();
  }
  if (!S.seat) return say("先に「席替えする」を押してください", 1);
  if (S.tap === "fix") { if (!has) return; S.fx = S.fx.includes(d) ? S.fx.filter((x) => x !== d) : [...S.fx, d]; say(S.fx.includes(d) ? `${P[S.seat[d]]}の席を固定しました` : `${P[S.seat[d]]}の固定をやめました`); return form(); }
  if (S.off.includes(d)) return;
  if (pick === null) { if (!has) return; pick = d; say("入れかえる相手の机を押してください"); return form(); }
  if (pick !== d) { const a = S.seat[pick], c = S.seat[d]; S.seat[d] = a; if (c === undefined) delete S.seat[pick]; else S.seat[pick] = c; S.fx = S.fx.filter((x) => x !== pick && x !== d); say(okPairs(S.seat) ? "入れかえました" : "入れかえました。隣にしない2人が近くになっています", !okPairs(S.seat)); } else say("");
  pick = null; form();
};
$("go").onclick = async () => {
  if (busy) return; const seat = assign(); pick = null; if (!seat) return say("条件をすべて守れる並びが見つかりませんでした。条件を減らしてください", 1);
  busy = true; $("go").disabled = true; say(""); const D = desks(), calm = matchMedia("(prefers-reduced-motion:reduce)").matches, mv = D.filter((d) => !S.fx.includes(d));
  if (!calm) for (let t = 0; t < 7; t++) { const f = { ...seat }, v = shuffle(mv.map((d) => seat[d])); mv.forEach((d, i) => { f[d] = v[i]; }); map(f); await new Promise((r) => setTimeout(r, 90)); }
  const now = new Date(); S.at = `${now.getMonth() + 1}月${now.getDate()}日`; S.seat = seat; busy = false; form(); if (!calm) map(seat, new Set(mv)); say("席が決まりました");
};
$("img").onclick = async () => {
  if (!S.seat) return; const R = rowsN(), n = S.co, cw = Math.max(150, Math.floor(1040 / n)), ch = 104, gx = 12, gy = 16, gap = S.pa ? 26 : 0, gaps = S.pa ? Math.ceil(n / 2) - 1 : 0, M = 50, W = M * 2 + n * cw + (n - 1) * gx + gaps * gap, top = 250, H = top + R * (ch + gy) + 90;
  const k = document.createElement("canvas"); k.width = W; k.height = H; const g = k.getContext("2d"), F = '"Klee One","Yu Kyokasho","Hiragino Maru Gothic ProN",sans-serif'; if (document.fonts) await Promise.race([document.fonts.load(`600 40px ${F}`, P.join("") + "席替え教卓月日先生生徒から見た向き0123456789").catch(() => {}), new Promise((r) => setTimeout(r, 4000))]);
  g.fillStyle = "#eadcc2"; g.fillRect(0, 0, W, H); g.textAlign = "center"; g.textBaseline = "middle";
  const tx = (t, x, y, z, m, c) => { g.fillStyle = c; do { g.font = `600 ${z}px ${F}`; z -= 2; } while (g.measureText(t).width > m && z > 14); g.fillText(t, x, y); };
  const B = S.back, by = B ? H - 150 : 40; g.fillStyle = "#a06a38"; g.fillRect(M, by, W - M * 2, 110); g.fillStyle = "#245444"; g.fillRect(M + 12, by + 12, W - M * 2 - 24, 86); tx($("bd").textContent, W / 2, by + 57, 46, W - 200, "#fff");
  const ky = B ? H - 222 : 166; g.fillStyle = "#c89457"; g.fillRect(W / 2 - 100, ky, 200, 56); g.strokeStyle = "#8a5a2b"; g.lineWidth = 3; g.strokeRect(W / 2 - 100, ky, 200, 56); tx("教卓", W / 2, ky + 29, 30, 180, "#33251a");
  const y0 = B ? 50 : top; for (let r = 0; r < R; r++) for (let c = 0; c < n; c++) {
    const d = r * n + c; if (S.off.includes(d)) continue; const t = cellName(d, S.seat); let x = M + c * (cw + gx) + (S.pa ? Math.floor(c / 2) * gap : 0); if (B) x = W - x - cw; const y = y0 + (B ? R - 1 - r : r) * (ch + gy);
    g.fillStyle = "#b98c4e"; g.fillRect(x, y, cw, ch); g.fillStyle = t ? "#f6dfb0" : "#fbf1da"; g.fillRect(x + 3, y + 3, cw - 6, ch - 12); if (t) tx(t, x + cw / 2, y + ch / 2 - 3, 42, cw - 20, "#33251a");
  }
  g.textAlign = "right"; tx(B ? "先生から見た向き" : "生徒から見た向き", W - M, H - (B ? 20 : 48), 24, 400, "#6b543a"); k.toBlob((b) => TDSave.save([{ blob: b, name: "sekigae.png" }]), "image/png");
};
let rw = innerWidth; addEventListener("resize", () => { if (innerWidth !== rw && !busy) { rw = innerWidth; map(S.seat); } });
form();
'''
if __name__ == "__main__":
    make("sekigae", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, head_extra='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Klee+One:wght@600&display=swap">', pre_script='\n<script src="/js/save-file.js"></script>')
