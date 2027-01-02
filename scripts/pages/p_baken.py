"""/baken-tensu/（馬券の点数計算・資金配分）"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import comb
from mkpage import make
TITLE = "馬券の点数計算｜3連単・3連複のボックス・フォーメーション・ながしは何点？【早見表】"
DESC = "馬番を塗るだけで馬券の点数と金額がわかる無料の計算ツール。3連単・3連複・馬単・馬連・ワイドのボックス、フォーメーション、ながし（マルチ）に対応。元が取れるオッズと買い目の一覧、予算を振り分ける資金配分、早見表、買い目を馬券風の画像にする機能つき。"
CSS = '''
.seg{ display:grid; grid-auto-flow:column; grid-auto-columns:1fr; gap:6px; margin:0 0 10px; }
.seg button{ min-height:44px; padding:4px 2px; border:1.5px solid #0c4a33; border-radius:4px; background:#fff; color:#0c4a33; font:inherit; font-size:clamp(.76rem, 3.5vw, .95rem); font-weight:700; line-height:1.25; cursor:pointer; white-space:nowrap; letter-spacing:-.02em; }
.seg button[aria-pressed="true"]{ background:#0c4a33; color:#fff; }
.opt{ display:flex; flex-wrap:wrap; gap:8px 18px; align-items:center; margin:4px 0 12px; font-weight:700; font-size:.92rem; } .opt label{ display:inline-flex; align-items:center; gap:6px; margin:0; }
.opt select{ font:inherit; font-size:16px; padding:6px 8px; }
.mk{ background:#fffef6; border:1px solid #d77a8a; padding:8px; }
.hr, .ln{ display:grid; grid-template-columns:44px repeat(var(--n),1fr); align-items:center; } .hr b{ text-align:center; color:#b53c53; font-size:.92rem; }
.ln{ border-top:1px dashed #ecc3ca; min-height:40px; } .ln em{ font:700 1rem/26px inherit; font-style:normal; font-weight:700; line-height:26px; width:32px; text-align:center; border:1px solid #888; margin-left:4px; }
.ln button{ justify-self:stretch; height:40px; padding:0; border:0; background:none; cursor:pointer; display:flex; align-items:center; justify-content:center; touch-action:manipulation; }
.ln i{ width:min(84px, 84%); height:24px; border:1.5px solid #d77a8a; border-radius:12px; color:#b53c53; font-style:normal; font-weight:700; font-size:.86rem; line-height:21px; text-align:center; box-sizing:border-box; }
.ln button[aria-pressed="true"] i{ background:#1b1b1b; border-color:#1b1b1b; color:#fff; } .ln button:focus-visible{ outline:2px solid #0c4a33; }
.mkf{ display:flex; gap:8px; margin:8px 0 0; } .mkf button, .yen button{ min-height:42px; padding:4px 12px; border:1px solid #b9b5aa; border-radius:4px; background:#fff; color:#1c1d1f; font:inherit; font-size:.9rem; font-weight:700; cursor:pointer; }
.yen{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin:14px 0 0; font-weight:700; } .yen b{ min-width:6.5em; font-size:1.15rem; }
.res{ position:sticky; bottom:0; z-index:5; margin:14px calc(var(--pad) * -1) 0; padding:12px var(--pad); background:#0c4a33; color:#fff; }
.res .r1{ display:flex; flex-wrap:wrap; align-items:baseline; justify-content:space-between; gap:0 14px; } .res strong{ font-size:1.9rem; line-height:1.25; font-weight:800; font-variant-numeric:tabular-nums; } .res strong small{ font-size:1rem; margin-left:3px; } .res p{ margin:2px 0 0; font-size:.92rem; }
details.kai{ margin:14px 0 0; border:1px solid var(--line); padding:8px 12px; } details.kai summary{ cursor:pointer; font-weight:700; min-height:32px; } #list{ display:grid; grid-template-columns:repeat(auto-fill, minmax(92px,1fr)); gap:2px 8px; margin:8px 0 0; font-variant-numeric:tabular-nums; max-height:320px; overflow:auto; }
.od{ display:grid; grid-template-columns:1.6em 1fr 1fr 40px; gap:8px; align-items:center; margin:0 0 8px; } .od input{ width:100%; min-width:0; font:inherit; font-size:16px; padding:8px; border:1px solid var(--line-input); border-radius:4px; box-sizing:border-box; } .od button{ height:40px; border:0; background:none; font-size:1.2rem; cursor:pointer; }
#hb{ width:100%; border-collapse:collapse; margin:12px 0 0; } #hb th, #hb td{ border:1px solid var(--line); padding:7px 8px; text-align:right; font-variant-numeric:tabular-nums; } #hb th:first-child, #hb td:first-child{ text-align:left; overflow-wrap:anywhere; } #hb th{ background:#eef3ee; font-size:.85rem; } #hb .bad{ color:#b3261e; font-weight:700; }
#odds{ margin:14px 0 0; }
.tk{ margin:22px 0 0; border-top:2px solid #0c4a33; padding:14px 0 0; } .tk h2{ margin:0 0 8px; font-size:1.15rem; } .tk canvas{ width:100%; height:auto; display:block; margin:12px 0; }
.tkf{ display:grid; grid-template-columns:1fr 1fr; gap:8px; } .tkf label{ margin:0; font-weight:700; font-size:.88rem; } .tkf select, .tkf input{ display:block; width:100%; min-width:0; box-sizing:border-box; font:inherit; font-size:16px; padding:8px; border:1px solid var(--line-input); border-radius:4px; background:#fff; } #tks{ width:100%; min-height:52px; border:0; border-radius:4px; background:#0c4a33; color:#fff; font:inherit; font-size:1.05rem; font-weight:700; cursor:pointer; } #tks:disabled{ opacity:.45; }
.td-banner{ background:#0c4a33 !important; }
'''
BODY = '''<div class="td-banner">
    <h1>馬券の<span class="nb">点数計算</span></h1>
    <p>買い方を選んで馬番を塗ると、何点でいくらになるかがすぐに出ます。</p>
</div>
<div class="seg" id="way"><button type="button" data-v="box">ボックス</button><button type="button" data-v="form">フォーメー<wbr>ション</button><button type="button" data-v="nag">ながし</button><button type="button" data-v="hai">資金配分</button></div>
<div id="pT">
<div class="seg" id="kind"><button type="button" data-v="t3">3連単</button><button type="button" data-v="f3">3連複</button><button type="button" data-v="t2">馬単</button><button type="button" data-v="f2">馬連</button><button type="button" data-v="w">ワイド</button></div>
<div class="opt"><label>出走 <select id="heads" aria-label="出走する頭数"></select></label>
<label id="oJ">軸 <select id="jn"><option value="1">1頭</option><option value="2">2頭</option></select></label>
<label id="oP">軸の着順 <select id="jp"></select></label>
<label id="oM"><input type="checkbox" id="multi"> マルチ（軸の着順を問わない）</label></div>
<div class="mk"><div class="hr" id="hr"></div><div id="rows"></div></div>
<div class="mkf"><button type="button" id="clr">全部消す</button></div>
<div class="yen"><span>1点あたり</span><b id="per"></b><button type="button" data-a="100">＋100円</button><button type="button" data-a="500">＋500円</button><button type="button" data-a="1000">＋1,000円</button><button type="button" data-a="0">100円に戻す</button></div>
<div class="res" aria-live="polite"><div class="r1"><strong id="ten"></strong><strong id="sum"></strong></div><p id="msg"></p></div>
<details class="kai" id="kai"><summary>買い目の一覧を見る</summary><div id="list"></div></details>
</div>
<div id="pH" hidden>
<p>買い目とオッズを入れると、どれが当たっても払戻がほぼ同じになるように予算を振り分けます。</p>
<div id="ods"></div>
<div class="mkf"><button type="button" id="add">＋ 買い目を足す</button><button type="button" id="hclr">全部消す</button></div>
<div class="yen"><span>予算</span><b id="bud"></b><button type="button" data-a="1000">＋1,000円</button><button type="button" data-a="5000">＋5,000円</button><button type="button" data-a="10000">＋10,000円</button><button type="button" data-a="0">1,000円に戻す</button></div>
<div class="res" aria-live="polite"><div class="r1"><strong id="hs"></strong><strong id="hg"></strong></div><p id="hm"></p></div>
<div class="table-scroll"><table id="hb"></table></div>
</div>
<section class="tk"><h2>馬券の画像にする</h2>
<div class="tkf"><label>競馬場<select id="tv"><option>東京</option><option>中山</option><option>京都</option><option>阪神</option><option>中京</option><option>新潟</option><option>福島</option><option>小倉</option><option>札幌</option><option>函館</option><option>大井</option><option>川崎</option><option>船橋</option><option>浦和</option><option>門別</option><option>盛岡</option><option>水沢</option><option>金沢</option><option>笠松</option><option>名古屋</option><option>園田</option><option>姫路</option><option>高知</option><option>佐賀</option></select></label><label>レース<select id="tr"><option value="1">1R</option><option value="2">2R</option><option value="3">3R</option><option value="4">4R</option><option value="5">5R</option><option value="6">6R</option><option value="7">7R</option><option value="8">8R</option><option value="9">9R</option><option value="10">10R</option><option value="11" selected>11R</option><option value="12">12R</option></select></label><label>レース名<input type="text" id="tn" maxlength="16" placeholder="有馬記念"></label><label>日付<input type="date" id="td"></label></div>
<canvas id="tc" width="1600" height="1060" role="img" aria-label="馬券風の画像"></canvas>
<button type="button" id="tks">馬券の画像を保存する・送る</button></section>
<p id="odds">当たったときの払戻金は<a href="/odds/">オッズ計算</a>で見られます。</p>'''
f = lambda n: f"{n:,}"
T1 = "".join(f"<tr><th>{n}頭</th><td>{f(n*(n-1)*(n-2)) if n>2 else '―'}</td><td>{f(comb(n,3)) if n>2 else '―'}</td><td>{f(n*(n-1))}</td><td>{f(comb(n,2))}</td></tr>" for n in range(2, 19))
T2 = "".join(f"<tr><th>{n}頭</th><td>{f(n*(n-1))}</td><td>{f(3*n*(n-1))}</td><td>{f(comb(n,2))}</td><td>{f(n)}</td><td>{f(6*n)}</td><td>{f(n)}</td></tr>" for n in range(2, 18))
ARTICLE = f'''<h2>ボックスの点数早見表</h2>
<p>選んだ馬のすべての組み合わせを買う方法です。金額は1点100円なら点数の100倍です。</p>
<table><thead><tr><th>選ぶ数</th><th>3連単</th><th>3連複</th><th>馬単</th><th>馬連・ワイド</th></tr></thead><tbody>{T1}</tbody></table>
<h2>3連単・3連複ながしの点数早見表</h2>
<p>軸になる馬を決め、相手を何頭か選ぶ買い方です。「1頭軸」の3連単は軸の着順を1つに決めた場合の点数です。</p>
<table><thead><tr><th>相手</th><th>3連単<br>1頭軸</th><th>3連単<br>1頭軸マルチ</th><th>3連複<br>1頭軸</th><th>3連単<br>2頭軸</th><th>3連単<br>2頭軸マルチ</th><th>3連複<br>2頭軸</th></tr></thead><tbody>{T2}</tbody></table>
<h2>点数の計算のしかた</h2>
<ul>
<li><strong>3連単ボックス</strong>：n ×（n−1）×（n−2）。5頭なら 5×4×3＝60点</li>
<li><strong>3連複ボックス</strong>：3連単の点数 ÷ 6。5頭なら10点</li>
<li><strong>馬単ボックス</strong>：n ×（n−1）。5頭なら20点</li>
<li><strong>馬連・ワイドボックス</strong>：馬単の点数 ÷ 2。5頭なら10点</li>
<li><strong>フォーメーション</strong>：1着・2着・3着に選んだ馬の組み合わせから、同じ馬が重なるものを除いて数えます。例えば3連単で1着2頭、2着4頭、3着6頭とし、1着の馬は2着にも、2着の馬は3着にも入れた場合は 2×3×4＝24点です</li>
</ul>
<h2>何倍つけば元が取れるか</h2>
<p>同じ金額で買うとき、当たった組のオッズが点数と同じなら収支はちょうど0円です。60点買ったなら60倍が境目で、それより低いと当たっても損をします（トリガミ）。ワイドは1レースで3組が当たりになるので、2組以上当たったときは払戻の合計で考えます。</p>
<h2>資金配分とは</h2>
<p>オッズの低い組に多く、高い組に少なく賭け、どれが当たっても払戻がほぼ同じになるようにする買い方です。全部をまとめて1つの馬券と見たときの倍率を「合成オッズ」と呼び、1÷（1÷オッズ の合計）で求めます。合成オッズが1倍を下回る買い方は、どう配分しても損になります。</p>
<h2>馬券の画像にする</h2>
<p>競馬場・レース番号・レース名・日付を選ぶと、塗った買い目がそのまま馬券風の画像になります。予想をSNSやLINEで見せるときに使えます。券面のQRコードはこのページのURLで、本物の馬券としては使えません。</p>
<h2>よくある質問</h2>
<p><strong>Q. フォーメーションとボックスはどちらが得ですか？</strong><br>
A. 当たる確率の考え方は同じで、点数が違うだけです。1着に来る馬をしぼれるならフォーメーションのほうが点数を減らせます。</p>
<p><strong>Q. マルチとは何ですか？</strong><br>
A. 軸の馬が何着に来ても当たりになるように、着順を入れかえた組も全部買う方法です。3連単の1頭軸なら点数は3倍、2頭軸なら着順を決めたときの6倍になります。</p>
<p><strong>Q. 枠連は計算できますか？</strong><br>
A. このツールは馬番で買う券だけに対応しています。</p>
<p class="note">馬券の購入は20歳からです。オッズは締め切りまで動くので、金額は目安として使ってください。</p>'''
SCRIPT = r'''const $ = (i) => document.getElementById(i), KEY = "td-baken", yen = (n) => n.toLocaleString("ja-JP");
const KIND = { t3: ["3連単", 3, 1], f3: ["3連複", 3, 0], t2: ["馬単", 2, 1], f2: ["馬連", 2, 0], w: ["ワイド", 2, 0] };
let S = { way: "box", kind: "t3", heads: 18, jn: 1, jp: 0, multi: false, per: 100, bud: 1000, sel: {}, ods: [["", ""], ["", ""], ["", ""]] };
try { S = { ...S, ...JSON.parse(localStorage.getItem(KEY) || "{}") }; } catch (e) { /* 保存できない設定 */ }
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* 同上 */ } };

/* 買い目を数える。cols は列ごとに選んだ馬番。返すのは [[馬番…], …] */
function kaime(kind, way, cols, o) {
  const [, n, ordered] = KIND[kind], out = new Map();
  const put = (a) => { if (new Set(a).size !== n) return; const k = ordered ? a : [...a].sort((x, y) => x - y); out.set(k.join("-"), k); };
  const walk = (lists, a = []) => { if (a.length === lists.length) return put(a); for (const x of lists[a.length]) walk(lists, [...a, x]); };
  if (way === "box") walk(Array(n).fill(cols[0]));
  else if (way === "form") walk(cols.slice(0, n));
  else {
    const j = Math.min(o.jn, n - 1), ax = cols[0], pa = cols[1].filter((x) => !ax.includes(x)); if (ax.length !== j) return [];
    const base = Array(n).fill(pa);
    if (!ordered) { ax.forEach((x, i) => { base[i] = [x]; }); walk(base); }
    else if (o.multi) walk2(n, [...ax, ...pa], ax, put);
    else if (j === 1) { base[o.jp] = ax; walk(base); }
    else { const p = [[0, 1], [0, 2], [1, 2]][o.jp]; base[p[0]] = ax; base[p[1]] = ax; walk(base); }   // 軸2頭は、2頭の着順を入れかえた組も買う
  }
  return [...out.values()].sort((a, b) => { for (let i = 0; i < n; i++) if (a[i] !== b[i]) return a[i] - b[i]; return 0; });
}
function walk2(n, all, ax, put, a = []) { if (a.length === n) { if (ax.every((x) => a.includes(x))) put(a); return; } for (const x of all) if (!a.includes(x)) walk2(n, all, ax, put, [...a, x]); }

const WC = ["#fff", "#222", "#d9231a", "#1b62b5", "#f5d400", "#1a8a41", "#f08300", "#f29db5"], WT = ["#111", "#fff", "#fff", "#fff", "#111", "#fff", "#111", "#111"];
/* 枠の色。9頭からは外の枠に2頭ずつ、17頭からは外の枠に3頭入る */
function waku(h, n) { const m = Array(8).fill(1).map((v, i) => n <= 8 ? 1 : n <= 16 ? (i >= 16 - n ? 2 : 1) : (i >= 24 - n ? 3 : 2)); let s = 0; for (let k = 0; k < 8; k++) { s += m[k]; if (h <= s) return k; } return 7; }
const colNames = () => { const [, n, o] = KIND[S.kind]; return S.way === "box" ? ["選ぶ馬"] : S.way === "form" ? [...Array(n)].map((_, i) => o ? `${i + 1}着` : `${i + 1}頭目`) : ["軸", "相手"]; };
const colKey = () => S.way + (S.way === "form" ? KIND[S.kind][1] : "");
const cols = () => { const k = colKey(), n = colNames().length; if (!S.sel[k]) S.sel[k] = []; while (S.sel[k].length < n) S.sel[k].push([]); return S.sel[k]; };

function draw() {
  const hai = S.way === "hai", [, n, ordered] = KIND[S.kind];
  $("way").querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.v === S.way)));
  $("kind").querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.v === S.kind)));
  $("pT").hidden = hai; $("pH").hidden = !hai; keep(); if (hai) return haibun();
  const nag = S.way === "nag", jn = Math.min(S.jn, n - 1);
  $("oJ").hidden = !nag || n < 3; $("oM").hidden = !nag || !ordered; $("oP").hidden = !nag || !ordered || S.multi;
  const P = jn === 2 ? ["1・2着", "1・3着", "2・3着"] : ["1着", "2着", "3着"].slice(0, n); if (S.jp >= P.length) S.jp = 0;
  $("jp").innerHTML = P.map((t, i) => `<option value="${i}">${t}</option>`).join(""); $("jp").value = S.jp; $("jn").value = jn; $("multi").checked = S.multi; $("heads").value = S.heads;
  const names = colNames(), C = cols();
  $("hr").style.setProperty("--n", names.length); $("hr").innerHTML = "<span></span>" + names.map((t) => `<b>${t}</b>`).join("");
  $("rows").innerHTML = [...Array(S.heads)].map((_, i) => { const h = i + 1, w = waku(h, S.heads); return `<div class="ln" style="--n:${names.length}"><em style="background:${WC[w]};color:${WT[w]}">${h}</em>${names.map((t, c) => `<button type="button" data-c="${c}" data-h="${h}" aria-label="${t} ${h}番" aria-pressed="${C[c].includes(h)}"><i>${h}</i></button>`).join("")}</div>`; }).join("");
  calc();
}
let K = [];
function calc() {
  const C = cols().map((a) => a.filter((h) => h <= S.heads)), [name, n] = KIND[S.kind]; K = kaime(S.kind, S.way, C, { jn: Math.min(S.jn, n - 1), jp: S.jp, multi: S.multi });
  const t = K.length; $("per").textContent = yen(S.per) + "円";
  $("ten").innerHTML = `${yen(t)}<small>点</small>`; $("sum").innerHTML = `${yen(t * S.per)}<small>円</small>`;
  const nag = S.way === "nag", need = nag && C[0].length < Math.min(S.jn, n - 1);
  $("msg").textContent = t ? `${name}：${yen(t)}倍より高いオッズの組が当たれば得になります` : need ? `軸を${Math.min(S.jn, n - 1)}頭選んでください` : nag ? "相手の馬を選んでください" : "馬番を押して塗ってください";
  $("kai").hidden = !t; if ($("kai").open) list(); keep(); tickLater();
}
function list() { const s = KIND[S.kind][2] ? "→" : "-"; $("list").textContent = ""; const f = document.createDocumentFragment(); for (const k of K) { const d = document.createElement("span"); d.textContent = k.join(s); f.append(d); } $("list").append(f); }
$("kai").addEventListener("toggle", () => { if ($("kai").open) list(); });
$("heads").innerHTML = [...Array(14)].map((_, i) => `<option value="${i + 5}">${i + 5}頭</option>`).join("");
$("way").onclick = (e) => { const b = e.target.closest("button"); if (b) { S.way = b.dataset.v; draw(); } };
$("kind").onclick = (e) => { const b = e.target.closest("button"); if (b) { S.kind = b.dataset.v; draw(); } };
$("heads").onchange = () => { S.heads = +$("heads").value; draw(); };
$("jn").onchange = () => { S.jn = +$("jn").value; S.jp = 0; const a = cols()[0]; while (a.length > S.jn) a.shift(); draw(); };
$("jp").onchange = () => { S.jp = +$("jp").value; calc(); }; $("multi").onchange = () => { S.multi = $("multi").checked; draw(); };
$("rows").onclick = (e) => {
  const b = e.target.closest("button"); if (!b) return; const h = +b.dataset.h, c = +b.dataset.c, C = cols(), a = C[c], i = a.indexOf(h);
  if (i >= 0) a.splice(i, 1); else { a.push(h); if (S.way === "nag") { const o = C[1 - c].indexOf(h); if (o >= 0) C[1 - c].splice(o, 1); if (c === 0) while (a.length > Math.min(S.jn, KIND[S.kind][1] - 1)) a.shift(); } }
  $("rows").querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(C[+x.dataset.c].includes(+x.dataset.h)))); calc();
};
$("clr").onclick = () => { S.sel[colKey()] = []; draw(); };
$("pT").querySelector(".yen").onclick = (e) => { const b = e.target.closest("button"); if (!b) return; const a = +b.dataset.a; S.per = a ? Math.min(1000000, S.per + a) : 100; calc(); };

/* 資金配分。100円ずつ、払戻がいちばん少ない組に足していく */
function split(odds, budget) {
  const u = Math.floor(budget / 100), m = odds.map(() => 1); if (!odds.length || u < odds.length) return null;
  const inv = odds.reduce((a, o) => a + 1 / o, 0); let left = u - odds.length;
  odds.forEach((o, i) => { const k = Math.max(0, Math.min(left, Math.floor(u / o / inv) - 2)); m[i] += k; left -= k; });
  while (left-- > 0) { let b = 0; for (let i = 1; i < odds.length; i++) if (m[i] * odds[i] < m[b] * odds[b]) b = i; m[b]++; }
  return m.map((x) => x * 100);
}
function rowsH() {
  $("ods").innerHTML = S.ods.map((_, i) => `<div class="od"><b>${i + 1}</b><input type="text" maxlength="16" placeholder="買い目（3-7-11）" aria-label="${i + 1}つ目の買い目" data-i="${i}" data-k="0"><input type="text" inputmode="decimal" placeholder="オッズ（12.5）" aria-label="${i + 1}つ目のオッズ" data-i="${i}" data-k="1"><button type="button" data-d="${i}" aria-label="${i + 1}つ目を消す">×</button></div>`).join("");
  $("ods").querySelectorAll("input").forEach((x) => { x.value = S.ods[+x.dataset.i][+x.dataset.k]; });
}
const num = (t) => parseFloat(String(t).normalize("NFKC").replace(/,/g, ""));
function haibun() {
  $("bud").textContent = yen(S.bud) + "円"; keep(); tickLater();
  const L = S.ods.map(([n, o], i) => [n.trim() || `${i + 1}つ目`, num(o)]).filter(([, o]) => o >= 1), m = split(L.map((x) => x[1]), S.bud);
  $("hb").innerHTML = ""; $("hs").textContent = "―"; $("hg").textContent = "";
  if (!L.length) { $("hm").textContent = "オッズを入れてください"; return; }
  if (!m) { $("hm").textContent = `${L.length}点買うには${yen(L.length * 100)}円以上の予算がいります`; return; }
  const g = 1 / L.reduce((a, x) => a + 1 / x[1], 0), pay = L.map((x, i) => Math.floor(Math.round(m[i] * x[1] * 10) / 10)), lo = Math.min(...pay), hi = Math.max(...pay);
  $("hs").innerHTML = `${lo === hi ? yen(lo) : yen(lo) + "〜" + yen(hi)}<small>円</small>`; $("hg").innerHTML = `<small>合成オッズ </small>${(Math.floor(g * 100) / 100).toFixed(2)}<small>倍</small>`;
  $("hm").textContent = hi <= S.bud ? "どれが当たっても予算を超えません。買い目を減らすと改善します" : lo <= S.bud ? "当たっても予算を超えない組があります" : `どれが当たっても${yen(lo - S.bud)}円以上のプラスです`;
  const tr = (c) => { const r = document.createElement("tr"); c.forEach(([t, k, tag]) => { const d = document.createElement(tag || "td"); d.textContent = t; if (k) d.className = k; r.append(d); }); $("hb").append(r); };
  tr([["買い目", "", "th"], ["オッズ", "", "th"], ["金額", "", "th"], ["払戻", "", "th"]]);
  L.forEach((x, i) => tr([[x[0]], [x[1].toFixed(1)], [yen(m[i]) + "円"], [yen(pay[i]) + "円", pay[i] <= S.bud ? "bad" : ""]]));
}
$("ods").addEventListener("input", (e) => { const x = e.target; S.ods[+x.dataset.i][+x.dataset.k] = x.value; haibun(); });
$("ods").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; S.ods.splice(+b.dataset.d, 1); if (!S.ods.length) S.ods.push(["", ""]); rowsH(); haibun(); });
$("add").onclick = () => { if (S.ods.length < 50) { S.ods.push(["", ""]); rowsH(); haibun(); $("ods").lastChild.querySelector("input").focus(); } };
$("hclr").onclick = () => { S.ods = [["", ""], ["", ""], ["", ""]]; rowsH(); haibun(); };
$("pH").querySelector(".yen").onclick = (e) => { const b = e.target.closest("button"); if (!b) return; const a = +b.dataset.a; S.bud = a ? Math.min(10000000, S.bud + a) : 1000; haibun(); };

/* 馬券風の画像。QRコードの中身はこのページのURLで、券面にも引きかえられないことを書く */
const GO = '"Noto Sans JP","Hiragino Sans","Yu Gothic",sans-serif';
let tq = 0;
function tickLater() { clearTimeout(tq); tq = setTimeout(ticket, 120); }
function rng(s) { return () => { s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9e3779b9 | 0; return ((s ^ s >>> 13) >>> 0) / 4294967296; }; }
function qr(g, x, y, z) { const m = QRCode.create("https://tooldock.github.io/baken-tensu/", { errorCorrectionLevel: "M" }).modules, c = z / m.size; for (let r = 0; r < m.size; r++) for (let k = 0; k < m.size; k++) if (m.data[r * m.size + k]) g.fillRect(x + k * c, y + r * c, c + .4, c + .4); }
function ticket() {
  const cv = $("tc"), W = 1600, H = 1060, TW = 1440, TH = 880, hai = S.way === "hai", [, n, ordered] = KIND[S.kind];
  const L = hai ? S.ods.map(([a, o], i) => [a.trim() || `${i + 1}つ目`, num(o)]).filter(([, o]) => o >= 1) : [], m = hai ? split(L.map((x) => x[1]), S.bud) : null;
  const total = hai ? (m ? S.bud - S.bud % 100 : 0) : K.length * S.per, C = hai ? [] : cols().map((a) => a.filter((h) => h <= S.heads).sort((a, b) => a - b)); $("tks").disabled = !total;
  /* 印刷の層 */
  const pr = document.createElement("canvas"); pr.width = TW; pr.height = TH; const g = pr.getContext("2d"); g.fillStyle = g.strokeStyle = "#16161a"; g.textBaseline = "alphabetic";
  /* sx は横の縮め方。幅 w に入らないときはさらに縮める */
  const tx = (t, x, y, z, w = 9999, sx = 1, al = "left", b = 800) => { g.save(); g.font = `${b} ${z}px ${GO}`; const q = Math.min(sx, w / g.measureText(t).width), ww = g.measureText(t).width * q; g.translate(al === "right" ? x - ww : al === "center" ? x - ww / 2 : x, y); g.scale(q, 1); g.fillText(t, 0, 0); g.restore(); return ww; };
  const tate = (t, x, y, z, h, c) => { const ch = [...t], st = Math.min(z * 1.08, h / ch.length), zz = Math.min(z, st / 1.02); g.save(); g.fillStyle = c; g.font = `800 ${zz}px ${GO}`; g.textAlign = "center"; g.textBaseline = "middle"; const y0 = y + (h - st * ch.length) / 2; ch.forEach((k, i) => { g.save(); g.translate(x, y0 + st * (i + .5)); if (k === "ー") { g.rotate(Math.PI / 2); g.scale(1, -1); } else if (/[ォョ]/.test(k)) g.translate(zz * .1, -zz * .08); g.fillText(k, 0, 0); g.restore(); }); g.restore(); };
  const d = $("td").value ? $("td").value.split("-").map(Number) : null;
  tx($("tv").value, 48, 130, 104, 250, .92); g.fillRect(48, 160, 250, 168); g.save(); g.globalCompositeOperation = "destination-out"; tx($("tr").value, 173, 298, 150, 200, .9, "center", 900); g.restore(); tx("レース", 173, 392, 56, 240, 1, "center");
  if (d) { tx(`${d[0]}年`, 48, 470, 42, 250); tx(`${d[1]}月${d[2]}日`, 48, 524, 48, 250); }
  const nm = $("tn").value.trim(); if (nm) tx(nm, 510, 112, 66, 870, .95);
  const way = hai ? "" : K.length === 1 ? "" : S.way === "box" ? "ボックス" : S.way === "form" ? "フォーメーション" : "ながし"; g.fillRect(330, 48, 92, 560); tate(hai ? "買い目" : KIND[S.kind][0], 376, 70, 88, hai ? 330 : 330, "#f3f1ea");
  if (way) tate(way, 460, 150, 50, 458, "#16161a");
  if (!hai && S.way === "nag" && S.multi && ordered && way) { g.strokeRect(336 + 4, 440, 72, 150); tate("マルチ", 376, 446, 44, 138, "#f3f1ea"); }
  g.lineWidth = 3; const X0 = 510, AW = TW - X0 - 48, Y0 = nm ? 150 : 60, AH = 608 - Y0;
  if (hai && m) {
    const max = 16, sh = L.slice(0, max), two = sh.length > 8, rows = two ? 8 : Math.max(4, sh.length), rh = Math.min(88, AH / rows), cw = two ? AW / 2 - 16 : AW;
    sh.forEach((x, i) => { const cx = X0 + (two && i >= 8 ? cw + 32 : 0), y = Y0 + rh * (i % 8 + .72), z = Math.min(58, rh * .72); tx(x[0], cx, y, z, cw * .55, .95); tx(yen(m[i]) + "円", cx + cw, y, z * .9, cw * .42, .95, "right"); g.fillRect(cx, y + rh * .2, cw, 1.5); });
    if (L.length > max) tx(`ほか${L.length - max}点`, TW - 48, 640, 30, 300, 1, "right");
  } else if (K.length === 1) {
    const k = K[0], s = ordered ? "▶" : "−", z = n === 3 ? 190 : 230, c = AW / n; k.forEach((h, i) => { if (ordered) tx(`${i + 1}着`, X0 + c * (i + .5), Y0 + 70, 48, 200, 1, "center"); tx(String(h), X0 + c * (i + .5), Y0 + AH / 2 + 110, z, c * .72, .9, "center", 900); if (i) tx(s, X0 + c * i, Y0 + AH / 2 + 80, 48, 60, 1, "center"); });
  } else if (!hai) {
    const P = ["1着", "2着", "3着"], jn = Math.min(S.jn, n - 1), lab = S.way === "box" ? [""] : S.way === "form" ? (ordered ? P : ["1頭目", "2頭目", "3頭目"]).slice(0, n) : [ordered && !S.multi ? `軸 ${jn === 2 ? ["1・2着", "1・3着", "2・3着"][S.jp] : P[S.jp]}` : "軸", "相手"];
    const G = C.slice(0, lab.length); let z = S.way === "box" ? 168 : 136, per; for (; z > 40; z -= 2) { per = Math.floor((AW - (lab[0] ? 0 : 0)) / (z + 10)); const h = G.reduce((a, x) => a + (lab[0] ? 50 : 0) + Math.ceil(x.length / per) * (z * .92 + 10) + 12, 0); if (h <= AH) break; }
    let y = Y0; G.forEach((x, i) => { if (lab[i]) { tx(lab[i], X0, y + 38, 38, 400); g.fillRect(X0 + 190, y + 24, AW - 190, 2); y += 50; } x.forEach((h, k) => { const a = X0 + (k % per) * (z + 10), b = y + Math.floor(k / per) * (z * .92 + 10); g.strokeRect(a + 1.5, b + 1.5, z - 3, z * .92 - 3); tx(String(h), a + z / 2, b + z * .76, z * .84, z * .86, .92, "center", 900); }); y += Math.ceil(x.length / per) * (z * .92 + 10) + 12; });
  }
  g.fillRect(48, 640, TW - 96, 3); qr(g, 52, 668, 168); qr(g, 246, 668, 168);
  const st = (t, w) => "★".repeat(Math.max(0, w - t.length)) + t;
  if (!hai && total) { tx("各組", 470, 728, 46); tx(st(yen(S.per), 8) + "円", 700, 728, 52, 420, .9); }
  if (total) { tx("合計", 470, 806, 52); tx(st(yen(total / 100), 5) + "枚", 600, 808, 56, 320, .84); tx(st(yen(total), 8) + "円", TW - 48, 808, 64, 440, .86, "right"); } else tx("馬番を塗ると券面ができます", 470, 790, 50, 900);
  tx("tooldock.github.io/baken-tensu　シミュレーション画像（引きかえできません）", 470, 850, 25, 920, 1, "left", 500);
  /* 感熱紙のかすれ */
  const r = rng(7); g.globalCompositeOperation = "destination-out"; for (let y = 0; y < TH; y += 3) { g.globalAlpha = r() * .16; g.fillRect(0, y, TW, 1); } for (let i = 0; i < 5200; i++) { g.globalAlpha = .25 + r() * .5; g.fillRect(r() * TW, r() * TH, 1 + r() * 2.2, 1 + r() * 1.6); }
  /* 紙の層 */
  const pa = document.createElement("canvas"); pa.width = TW; pa.height = TH; const q = pa.getContext("2d"); let gr = q.createLinearGradient(0, 0, TW, TH); gr.addColorStop(0, "#f7f6ef"); gr.addColorStop(.5, "#f1f2ea"); gr.addColorStop(1, "#e9ebe3"); q.fillStyle = gr; q.fillRect(0, 0, TW, TH);
  q.lineWidth = 1.1; for (let k = -10; k < 62; k++) { q.strokeStyle = k % 2 ? "#9fcbb755" : "#a9bfe055"; q.beginPath(); for (let x = 0; x <= TW; x += 12) { const y = k * 16 + Math.sin(x / 74 + k * .35) * 15 + Math.sin(x / 31) * 4; x ? q.lineTo(x, y) : q.moveTo(x, y); } q.stroke(); }
  q.save(); q.rotate(-.32); q.fillStyle = "#6fa98a2e"; q.font = `800 40px ${GO}`; for (let y = 0; y < 1500; y += 92) for (let x = -400 + (y / 92 % 2) * 130; x < TW; x += 262) q.fillText("TOOLDOCK", x, y); q.restore();
  const no = q.getImageData(0, 0, TW, TH), D = no.data; for (let i = 0; i < D.length; i += 4) { const v = (r() - .5) * 9; D[i] += v; D[i + 1] += v; D[i + 2] += v; } q.putImageData(no, 0, 0);
  q.globalAlpha = .93; q.globalCompositeOperation = "multiply"; q.drawImage(pr, 0, 0); q.globalAlpha = 1; gr = q.createLinearGradient(0, 0, TW, 0); gr.addColorStop(0, "#0000"); gr.addColorStop(.58, "#0000"); gr.addColorStop(.66, "#00000012"); gr.addColorStop(.74, "#0000"); q.fillStyle = gr; q.fillRect(0, 0, TW, TH);
  /* 机の上に置く */
  const c = cv.getContext("2d"); gr = c.createRadialGradient(620, 320, 80, 800, 530, 1100); gr.addColorStop(0, "#5a4331"); gr.addColorStop(1, "#21160e"); c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = gr; c.fillRect(0, 0, W, H); const r2 = rng(3); for (let i = 0; i < 260; i++) { c.globalAlpha = .05 + r2() * .1; c.fillStyle = r2() < .5 ? "#000" : "#c79a6b"; const y = r2() * H; c.beginPath(); c.ellipse(r2() * W, y, 200 + r2() * 500, .6 + r2() * 1.3, .004, 0, 7); c.fill(); } c.globalAlpha = 1;
  c.translate(W / 2, H / 2); c.rotate(-.022); const box = () => { c.beginPath(); c.roundRect ? c.roundRect(-TW / 2, -TH / 2, TW, TH, 14) : c.rect(-TW / 2, -TH / 2, TW, TH); };
  c.save(); c.shadowColor = "#000b"; c.shadowBlur = 46; c.shadowOffsetY = 20; c.shadowOffsetX = 8; c.fillStyle = "#eee"; box(); c.fill(); c.restore(); c.save(); box(); c.clip(); c.drawImage(pa, -TW / 2, -TH / 2); c.restore(); c.setTransform(1, 0, 0, 1, 0, 0);
}
const now = new Date(); $("td").value = S.td || `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`; $("tv").value = S.tv || "東京"; $("tr").value = S.tr || "11"; $("tn").value = S.tn || "";
for (const i of ["tv", "tr", "tn", "td"]) $(i).addEventListener("input", () => { S[i] = $(i).value; keep(); tickLater(); });
$("tks").onclick = () => { clearTimeout(tq); ticket(); $("tc").toBlob((b) => TDSave.save([{ blob: b, name: "baken.png" }]), "image/png"); };
if (document.fonts) document.fonts.ready.then(tickLater);
rowsH(); draw();
'''
if __name__ == "__main__":
    make("baken-tensu", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, pre_script='\n<script src="/js/vendor/qrcode.min.js"></script>\n<script src="/js/save-file.js"></script>')
