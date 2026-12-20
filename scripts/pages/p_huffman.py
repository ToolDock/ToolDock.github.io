import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
TITLE = "ハフマン符号化ツール｜記号と確率から符号と木の図を作成、平均符号長・エントロピーも"
DESC = "記号と出現確率（または回数・文章）を入れると、ハフマン符号を作り、ハフマン木の図を描く無料ツール。各記号の符号と符号長、平均符号長、エントロピー、符号化効率、木を作る手順（確率の小さい2つを合わせていく過程）も表示。図はPNG・SVGで保存できます。"
CSS = BASE_CSS + '''
.modes{ display:flex; gap:0; border-bottom:2px solid var(--line); margin:0 0 12px; }
.modes button{ flex:1; padding:9px 6px; border:0; background:none; font:inherit; font-weight:700; color:#5c6470; cursor:pointer; border-bottom:3px solid transparent; margin-bottom:-2px; }
.modes button.on{ color:var(--c); border-bottom-color:var(--c); }
.sym-table{ width:100%; border-collapse:collapse; margin:0 0 8px; }
.sym-table th, .sym-table td{ border:1px solid var(--line); padding:5px 6px; text-align:left; }
.sym-table th{ background:var(--surface-2, #f4f4f2); font-size:.85rem; }
.sym-table input{ font:inherit; font-size:16px; width:100%; box-sizing:border-box; padding:6px 8px; border:1px solid var(--line-input); border-radius:var(--r-ctl); }
.sym-table td.del{ width:44px; text-align:center; }
.sym-table td.del button{ border:0; background:none; font-size:1.1rem; cursor:pointer; color:#5c6470; }
.row-btns{ display:flex; flex-wrap:wrap; gap:8px; margin:0 0 12px; align-items:center; }
.opts{ display:flex; flex-wrap:wrap; gap:8px 18px; margin:0 0 12px; font-size:.92rem; }
.opts label{ display:flex; align-items:center; gap:6px; }
.opts select{ font:inherit; font-size:16px; padding:5px 8px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; }
textarea#text{ width:100%; box-sizing:border-box; min-height:90px; font:inherit; font-size:16px; padding:8px 10px; border:1px solid var(--line-input); border-radius:var(--r-ctl); }
.err{ color:#b91c1c; font-weight:700; margin:6px 0; }
.res-table{ width:100%; border-collapse:collapse; font-size:.92rem; }
.res-table th, .res-table td{ border:1px solid var(--line); padding:6px 9px; text-align:left; }
.res-table th{ background:var(--surface-2, #f4f4f2); white-space:nowrap; }
.res-table td.code{ font-family:ui-monospace, Menlo, Consolas, monospace; font-weight:700; letter-spacing:.06em; }
.res-table td.num{ text-align:right; white-space:nowrap; }
.stat .v small.fr{ display:block; font-size:.85rem; font-weight:700; color:#475569; margin-top:2px; }
.fr-line{ font-size:.9rem; color:#334155; margin:0 0 10px; line-height:1.8; }
.fr-line b{ font-family:ui-monospace, Menlo, Consolas, monospace; }
.tree-wrap{ overflow-x:auto; border:1px solid var(--line); background:#fff; margin:8px 0; }
.tree-wrap svg{ display:block; margin:0 auto; }
.player{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin:6px 0 4px; }
.player .btn{ padding:8px 14px; }
.player .btn:disabled{ opacity:.4; cursor:default; }
.player label{ display:flex; align-items:center; gap:6px; font-size:.9rem; margin-left:auto; }
.player select{ font:inherit; font-size:16px; padding:5px 8px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; }
.pcap{ font-weight:700; min-height:1.6em; margin:4px 0; }
.steps-list{ margin:6px 0 0; padding-left:1.4em; font-size:.92rem; }
.steps-list li{ margin:3px 0; }
.tool-article td{ white-space:normal; } .tool-article th{ white-space:nowrap; }
.encoded{ font-family:ui-monospace, Menlo, Consolas, monospace; word-break:break-all; background:#f8f8f6; border:1px solid var(--line); padding:8px 10px; }
'''
BODY = '''<div class="td-banner">
    <h1>ハフマン符号化ツール（符号と木の図）</h1>
    <p>記号と出現確率を入れると、ハフマン符号を作って、ハフマン木の図を描きます。平均符号長・エントロピー・符号化効率と、木を作る手順も表示します。</p>
</div>

<div class="modes" role="tablist"><button type="button" data-m="prob" class="on">記号と確率を入れる</button><button type="button" data-m="text">文章から数える</button></div>

<div id="mProb">
<table class="sym-table"><thead><tr><th>記号</th><th>確率（または回数）</th><th></th></tr></thead><tbody id="rows"></tbody></table>
<div class="row-btns">
<button type="button" class="btn sub" id="addRow">＋ 記号を足す</button>
<button type="button" class="btn sub" id="ex1">例：A〜E</button>
<button type="button" class="btn sub" id="ex2">例：2のべき乗</button>
<button type="button" class="btn sub" id="clear">全部消す</button>
</div>
<p class="note" style="margin-top:0">確率は 0.4 のような小数、40% のような百分率、1/4 のような分数、出現回数のどれでも入れられます。合計が1にならないときは、合計で割って確率に直します。</p>
</div>

<div id="mText" hidden>
<textarea id="text" placeholder="例：ABRACADABRA">ABRACADABRA</textarea>
<p class="note">1文字ずつ数えて、出てきた回数を確率にします（空白や改行も1つの記号として数えます）。</p>
</div>

<div class="opts">
<label>左の枝（0）に置くのは
<select id="zero"><option value="small">確率の小さいほう</option><option value="large">確率の大きいほう</option></select></label>
<label><input type="checkbox" id="showSteps" checked> 作る手順も表示</label>
</div>
<button type="button" class="btn" id="go">ハフマン符号を作る</button>
<p class="err" id="err"></p>

<div id="out" hidden>
<h2>ハフマン符号</h2>
<div class="stats" id="stats"></div>
<p class="fr-line" id="frLine"></p>
<div class="table-scroll"><table class="res-table"><thead><tr><th>記号</th><th>確率</th><th>符号</th><th>符号長</th><th>確率×符号長</th></tr></thead><tbody id="codes"></tbody></table></div>
<div id="encWrap" hidden><h3>文章を符号にすると</h3><p class="encoded" id="encoded"></p><p class="note" id="encNote"></p></div>

<h2>ハフマン木</h2>
<div class="player">
<button type="button" class="btn" id="pPlay">▶ 再生</button>
<button type="button" class="btn sub" id="pFirst" aria-label="最初へ">⏮</button>
<button type="button" class="btn sub" id="pPrev" aria-label="1つ戻る">◀</button>
<button type="button" class="btn sub" id="pNext" aria-label="1つ進む">▶</button>
<button type="button" class="btn sub" id="pLast" aria-label="完成へ">⏭</button>
<label>速さ <select id="pSpeed"><option value="5000" selected>とてもゆっくり</option><option value="3000">ゆっくり</option><option value="1800">ふつう</option><option value="1000">はやい</option></select></label>
</div>
<p class="pcap" id="pCap"></p>
<div class="tree-wrap" id="tree"></div>
<p class="note" style="margin-top:0">オレンジの枠が、次に合わせる「確率がいちばん小さい2つ」です。保存すると、完成した木の図が保存されます。</p>
<div class="row-btns"><button type="button" class="btn sub" id="savePng">図を画像で保存（PNG）</button><button type="button" class="btn sub" id="saveSvg">SVGで保存</button></div>

<div id="stepsWrap"><h2>木を作る手順</h2><ol class="steps-list" id="steps"></ol></div>
</div>
'''
ARTICLE = '''<h2>ハフマン符号化でやっていること</h2>
<p>ハフマン符号化は、<strong>よく出る記号には短い符号、めったに出ない記号には長い符号</strong>を割り当てて、全体を短くする方法です。モールス信号で、よく使う「E」が「・」1つだけなのと同じ考え方です。どの記号に何ビットを割り当てるかを、「確率の小さい2つを合わせる」という単純なくり返しで決めます。</p>
<p>ここからは、このツールの「例：A〜E」と同じ例で、何が行われているかを順に見ていきます。</p>

<h2>例：5種類の記号を送る</h2>
<p>A・B・C・D・E の5種類の記号を、0と1だけで送りたいとします。それぞれの出る確率は次のとおりです。</p>
<table>
<thead><tr><th>記号</th><th>A</th><th>B</th><th>C</th><th>D</th><th>E</th></tr></thead>
<tbody><tr><td>確率</td><td>0.4</td><td>0.2</td><td>0.2</td><td>0.1</td><td>0.1</td></tr></tbody>
</table>
<p>いちばん素直なのは、全部を同じ長さにする方法（固定長）です。5種類を区別するには、2ビット（4通り）では足りないので3ビット必要です。A＝000、B＝001…のように決めると、1記号あたり<strong>3ビット</strong>かかります。Aは全体の4割も出てくるのに、めったに出ないD・Eと同じ3ビットを使うのはもったいない、というのがハフマン符号化の出発点です。</p>

<h2>手順1〜4：確率の小さい2つを合わせていく</h2>
<p>やることは「いま残っている中で、確率がいちばん小さい2つを1つにまとめる」のくり返しだけです。まとめたものの確率は、2つの和にします。</p>
<table>
<thead><tr><th>手順</th><th>合わせる2つ ／ 合わせたあとに残っているもの</th></tr></thead>
<tbody>
<tr><td style="white-space:nowrap">はじめ</td><td>残り：A 0.4、B 0.2、C 0.2、D 0.1、E 0.1</td></tr>
<tr><td style="white-space:nowrap">1</td><td><strong>D 0.1 と E 0.1 → 0.2</strong><br>残り：A 0.4、B 0.2、C 0.2、{D,E} 0.2</td></tr>
<tr><td style="white-space:nowrap">2</td><td><strong>B 0.2 と C 0.2 → 0.4</strong><br>残り：A 0.4、{D,E} 0.2、{B,C} 0.4</td></tr>
<tr><td style="white-space:nowrap">3</td><td><strong>{D,E} 0.2 と A 0.4 → 0.6</strong><br>残り：{B,C} 0.4、{D,E,A} 0.6</td></tr>
<tr><td style="white-space:nowrap">4</td><td><strong>{B,C} 0.4 と {D,E,A} 0.6 → 1</strong><br>残り：全部が1つにまとまる（これが木の根）</td></tr>
</tbody>
</table>
<p>合わせるたびに、2つを子にもつ「親」ができます。最後に1つにまとまると、根から枝分かれして葉（A〜E）にたどり着く<strong>ハフマン木</strong>ができあがります。上のツールの「▶ 再生」を押すと、この手順が1つずつ図で動いて見られます。</p>
<p>ポイントは、<strong>確率の小さいD・Eが最初に合わさる</strong>ことです。早く合わさったものほど木の深いところ（根から遠いところ）に来るので、あとで長い符号になります。反対に、確率の大きいAは最後まで残るので、根の近くに来て短い符号になります。</p>

<h2>符号を読み取る</h2>
<p>できた木の、それぞれの枝分かれで、左の枝に0、右の枝に1を書きます。根から葉までたどったときの0と1の並びが、その記号の符号です。</p>
<table>
<thead><tr><th>記号</th><th>確率</th><th>根からのたどり方</th><th>符号</th><th>長さ</th></tr></thead>
<tbody>
<tr><td>A</td><td>0.4</td><td>右 → 右</td><td>11</td><td>2</td></tr>
<tr><td>B</td><td>0.2</td><td>左 → 左</td><td>00</td><td>2</td></tr>
<tr><td>C</td><td>0.2</td><td>左 → 右</td><td>01</td><td>2</td></tr>
<tr><td>D</td><td>0.1</td><td>右 → 左 → 左</td><td>100</td><td>3</td></tr>
<tr><td>E</td><td>0.1</td><td>右 → 左 → 右</td><td>101</td><td>3</td></tr>
</tbody>
</table>
<p>よく出るA・B・Cが2ビット、めったに出ないD・Eが3ビットになりました。</p>

<h2>実際に符号にしてみる</h2>
<p>「BEAD」という4文字を送ると、B＝00、E＝101、A＝11、D＝100 をつなげて、</p>
<p><strong>00 101 11 100 → 0010111100</strong>（10ビット）</p>
<p>になります。固定長（3ビット×4文字）なら12ビットなので、2ビット短くなりました。</p>

<h2>区切りがなくても元に戻せる理由</h2>
<p>受け取った側には「0010111100」という区切りのない並びしか届きません。それでも元に戻せるのは、<strong>どの符号も、ほかの符号の先頭部分になっていない</strong>からです（このような符号を「語頭符号」や「瞬時符号」と呼びます）。たとえば、Bの「00」で始まる符号はB以外にありません。</p>
<p>受け取った側は、前から1ビットずつ読み、根から木をたどります。葉に着いたらその記号を書き出し、また根に戻ります。</p>
<ol>
<li>0 → 0：葉「B」に着く → <strong>B</strong></li>
<li>1 → 0 → 1：葉「E」に着く → <strong>E</strong></li>
<li>1 → 1：葉「A」に着く → <strong>A</strong></li>
<li>1 → 0 → 0：葉「D」に着く → <strong>D</strong></li>
</ol>
<p>葉にしか記号がないので、途中で迷うことがありません。これが、木の形で符号を決める利点です。</p>

<h2>どれだけ短くなった？</h2>
<p>1記号あたりの平均の長さ（平均符号長）は、「確率 × 符号の長さ」を全部足して求めます。</p>
<p>0.4×2 ＋ 0.2×2 ＋ 0.2×2 ＋ 0.1×3 ＋ 0.1×3 ＝ <strong>2.2ビット</strong></p>
<p>固定長の3ビットより、約27%短くなりました。記号ごとに符号を決める方法の中で、平均がこれより短くなる決め方はありません。これが、ハフマン符号が「最適」と言われる理由です。</p>

<h2>同じ確率が並んだら？（答えが教科書と違うとき）</h2>
<p>手順2では、B・C・{D,E} の3つが同じ0.2でした。どの2つを先に合わせるか、どちらの枝を0にするかで、できる符号そのものは変わります。たとえば、Aが「0」の1ビットになり、ほかが3ビットになる木も作れます（この場合も平均符号長は2.2ビットです）。どの選び方でも平均符号長は同じなので、どれも正しいハフマン符号です。</p>
<p>このツールでは、同じ確率なら先に入れた記号（先にできた節点）を優先します。0を置く側は、上の「左の枝（0）に置くのは」で切り替えられます。</p>

<h2>平均符号長・エントロピー・符号化効率</h2>
<ul>
<li><strong>平均符号長 L</strong> ＝ Σ（確率 × 符号長）。1記号あたり平均で何ビット使うか</li>
<li><strong>エントロピー H</strong> ＝ −Σ（確率 × log₂ 確率）。どんな符号を使っても、平均符号長はこれより短くできない下限</li>
<li><strong>符号化効率</strong> ＝ H ÷ L。1（100%）に近いほど、むだのない符号</li>
</ul>
<p>ハフマン符号の平均符号長は、H ≦ L ＜ H＋1 の範囲に入ります。確率がすべて 1/2, 1/4, 1/8… のような2のべき乗のときは、L と H がぴったり一致して効率は100%になります（「例：2のべき乗」で確かめられます）。</p>

<h2>確率が分からないときは</h2>
<p>ハフマン符号は、記号の確率（または出現回数）が分かっていないと作れません。確率を知らずに、文字列を読みながら符号にしていく方法に、LZ符号化があります。<a href="/lz/">増分分解・LZ符号化ツール</a>で、同じように手順を再生しながら確かめられます。</p>

<h2>よくある質問</h2>
<h3>記号が1つだけのときは？</h3>
<p>符号を区別する必要がないので、このツールでは符号を「0」（1ビット）として表示します。</p>
<h3>入力した内容は送信されますか？</h3>
<p>送信されません。計算と図の作成は、すべてブラウザの中で行います。</p>
'''
SCRIPT = r'''
(function(){
  var $ = function(id){ return document.getElementById(id); };
  var mode = "prob";
  function addRow(sym, p){
    var tr = document.createElement("tr");
    tr.innerHTML = '<td><input type="text" class="s" maxlength="12" value=""></td><td><input type="text" class="p" inputmode="decimal" value=""></td><td class="del"><button type="button" aria-label="消す">×</button></td>';
    tr.querySelector(".s").value = sym || ""; tr.querySelector(".p").value = p == null ? "" : p;
    tr.querySelector("button").addEventListener("click", function(){ tr.remove(); });
    $("rows").appendChild(tr);
  }
  function setRows(list){ $("rows").innerHTML = ""; list.forEach(function(x){ addRow(x[0], x[1]); }); }
  setRows([["A","0.4"],["B","0.2"],["C","0.2"],["D","0.1"],["E","0.1"]]);
  $("addRow").onclick = function(){ addRow("", ""); };
  $("ex1").onclick = function(){ setRows([["A","0.4"],["B","0.2"],["C","0.2"],["D","0.1"],["E","0.1"]]); run(); };
  $("ex2").onclick = function(){ setRows([["a","1/2"],["b","1/4"],["c","1/8"],["d","1/16"],["e","1/16"]]); run(); };
  $("clear").onclick = function(){ setRows([["",""],["",""]]); };
  document.querySelectorAll(".modes button").forEach(function(b){ b.onclick = function(){
    mode = b.dataset.m; document.querySelectorAll(".modes button").forEach(function(x){ x.classList.toggle("on", x === b); });
    $("mProb").hidden = mode !== "prob"; $("mText").hidden = mode !== "text"; }; });

  function parseP(s){
    s = String(s).trim().replace(/，/g, ",").replace(/％/g, "%").replace(/[０-９．／]/g, function(c){ return String.fromCharCode(c.charCodeAt(0) - 0xFEE0); });
    if (!s) return NaN;
    if (/%$/.test(s)) return parseFloat(s) / 100;
    var m = s.match(/^(\d+(?:\.\d+)?)\s*\/\s*(\d+(?:\.\d+)?)$/); if (m) return +m[1] / +m[2];
    return /^\d*\.?\d+(e-?\d+)?$/i.test(s) ? parseFloat(s) : NaN;
  }
  /* ===== 分数（BigInt で正確に） ===== */
  function gcd(a, b){ a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b){ var t = a % b; a = b; b = t; } return a; }
  function F(n, d){ n = BigInt(n); d = BigInt(d == null ? 1 : d); if (d < 0n){ n = -n; d = -d; } var g = gcd(n, d) || 1n; return { n: n / g, d: d / g }; }
  var fadd = function(a, b){ return F(a.n * b.d + b.n * a.d, a.d * b.d); };
  var fmul = function(a, b){ return F(a.n * b.n, a.d * b.d); };
  var fdiv = function(a, b){ return F(a.n * b.d, a.d * b.n); };
  var fstr = function(a){ return a.d === 1n ? String(a.n) : a.n + "/" + a.d; };
  function decF(t){                                  // "0.125" → 1/8、"3" → 3
    var m = String(t).match(/^(\d*)\.?(\d*)$/); if (!m || (!m[1] && !m[2])) return null;
    return F(BigInt((m[1] || "0") + (m[2] || "")), 10n ** BigInt((m[2] || "").length));
  }
  function parseF(s){
    s = String(s).trim().replace(/％/g, "%").replace(/[０-９．／]/g, function(c){ return String.fromCharCode(c.charCodeAt(0) - 0xFEE0); });
    if (/%$/.test(s)){ var a = decF(s.slice(0, -1).trim()); return a ? fdiv(a, F(100)) : null; }
    var m = s.match(/^([\d.]+)\s*\/\s*([\d.]+)$/);
    if (m){ var x = decF(m[1]), y = decF(m[2]); return x && y && y.n ? fdiv(x, y) : null; }
    return decF(s);
  }
  function show(ch){ return ch === " " ? "␣（空白）" : ch === "\n" ? "↵（改行）" : ch === "\t" ? "⇥（タブ）" : ch; }

  function input(){
    if (mode === "text"){
      var t = $("text").value; if (!t) throw "文章を入れてください。";
      var cnt = {}, order = [];
      Array.from(t).forEach(function(c){ if (!(c in cnt)){ cnt[c] = 0; order.push(c); } cnt[c]++; });
      return { items: order.map(function(c){ return { sym: c, label: show(c), w: cnt[c], cnt: cnt[c], f: F(cnt[c]) }; }), text: t };
    }
    var items = [], seen = {};
    [].forEach.call($("rows").querySelectorAll("tr"), function(tr){
      var s = tr.querySelector(".s").value, p = tr.querySelector(".p").value;
      if (!s.trim() && !p.trim()) return;
      if (!s.trim()) throw "記号が空の行があります。";
      var v = parseP(p);
      if (!(v > 0)) throw "「" + s + "」の確率を、0より大きい数で入れてください。";
      if (seen[s]) throw "記号「" + s + "」が2回出てきます。";
      seen[s] = 1; items.push({ sym: s, label: s, w: v, f: parseF(p) });
    });
    if (!items.length) throw "記号と確率を入れてください。";
    return { items: items };
  }

  var last = null;
  function build(items){
    var tot = items.reduce(function(a, x){ return a + x.w; }, 0);
    var id = 0, nodes = items.map(function(x){ return { p: x.w / tot, item: x, id: id++, leaf: true }; });
    var pool = nodes.slice(), steps = [], frames = [];
    if (pool.length === 1) { var r1 = { p: 1, id: 0, kids: [nodes[0]] }; return { root: r1, leaves: nodes, steps: [], frames: [{ roots: [r1], pick: [] }] }; }
    var smallLeft = $("zero").value === "small";
    while (pool.length > 1){
      pool.sort(function(a, b){ return a.p - b.p || a.id - b.id; });
      frames.push({ roots: pool.slice(), pick: [pool[0].id, pool[1].id] });
      var a = pool.shift(), b = pool.shift();
      var lo = a, hi = b;                       // lo は確率が小さい（同じなら先にあった）方
      var n = { p: a.p + b.p, id: id++, kids: smallLeft ? [lo, hi] : [hi, lo] };
      steps.push([a, b, n]); pool.push(n);
    }
    frames.push({ roots: [pool[0]], pick: [] });
    return { root: pool[0], leaves: nodes, steps: steps, frames: frames };
  }
  function name(n){ return n.leaf ? n.item.label : "{" + leafNames(n).join(",") + "}"; }
  function leafNames(n){ return n.leaf ? [n.item.label] : n.kids.reduce(function(a, k){ return a.concat(leafNames(k)); }, []); }
  function fmt(p){ var s = (+p.toFixed(4)).toString(); return s; }

  function assign(n, code, depth){
    if (n.leaf){ n.code = code || "0"; n.depth = depth; return; }
    n.kids.forEach(function(k, i){ assign(k, code + (n.kids.length === 1 ? "0" : String(i)), depth + 1); });
  }

  /* ===== 木の図 =====
     layout：木（いくつか並んでいてもよい）の節点の位置を決める。size を渡すと、その大きさの中に置く（再生中に図の大きさを変えない）
     render：位置から SVG を作る。opt.pos で位置を差しかえ、opt.hide の節点は描かず、opt.grow の節点は線を途中まで（0〜1）伸ばす */
  var GX = 74, GY = 86, PAD = 46, R = 20;
  function layout(roots, size){
    var leafX = 0, maxD = 0, GAP = 0.5, list = [];
    roots.forEach(function(r, i){
      if (i) leafX += GAP;
      (function lay(n, d){ n.d = d; maxD = Math.max(maxD, d);
        if (n.leaf){ n.x = leafX++; }
        else { n.kids.forEach(function(k){ lay(k, d + 1); }); n.x = n.kids.reduce(function(a, k){ return a + k.x; }, 0) / n.kids.length; }
        list.push(n); })(r, 0);
    });
    var w0 = Math.max(1, leafX) * GX + PAD * 2 - GX + 40;
    var W = Math.max(w0, size ? size[0] : 0), Hh = Math.max(maxD * GY + PAD * 2 + 34, size ? size[1] : 0);
    var off = (W - w0) / 2, pos = {};
    list.forEach(function(n){ pos[n.id] = { x: off + PAD + 20 + n.x * GX, y: PAD + n.d * GY }; });
    return { roots: roots, list: list, pos: pos, W: W, H: Hh };
  }
  function render(L, opt){
    opt = opt || {};
    var pos = opt.pos || L.pos, picked = {}, hide = opt.hide || {}, grow = opt.grow || {};
    (opt.pick || []).forEach(function(id){ picked[id] = 1; });
    var esc = function(s){ return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); };
    var out = [];
    L.list.forEach(function(n){
      if (n.leaf || hide[n.id] === 1) return;
      var g = grow[n.id] == null ? 1 : grow[n.id];
      n.kids.forEach(function(k, i){
        var P = pos[n.id], C = pos[k.id];
        var x2 = P.x + (C.x - P.x) * g, y2 = P.y + (C.y - P.y) * g;
        out.push('<line x1="'+P.x+'" y1="'+P.y+'" x2="'+x2+'" y2="'+y2+'" stroke="#64748b" stroke-width="1.6"/>');
        if (g > 0.6){
          var bit = n.kids.length === 1 ? "0" : String(i), mx = (P.x + C.x) / 2, my = (P.y + C.y) / 2;
          out.push('<text x="'+(mx + (C.x < P.x ? -10 : 10))+'" y="'+(my - 4)+'" font-size="15" font-weight="700" opacity="'+Math.min(1, (g - 0.6) / 0.4)+'" fill="'+(bit === "0" ? "#2563eb" : "#dc2626")+'" text-anchor="middle">'+bit+'</text>');
        }
      });
    });
    L.list.forEach(function(n){
      if (hide[n.id] === 1) return;
      var x = pos[n.id].x, y = pos[n.id].y, hot = picked[n.id], al = hide[n.id] ? 1 - hide[n.id] : 1;
      var sw = hot ? 3.5 : 1.6, st = hot ? "#ea580c" : null;
      var gOpen = '<g opacity="' + al + '">';
      if (n.leaf){
        out.push(gOpen + '<rect x="'+(x-R)+'" y="'+(y-R)+'" width="'+(2*R)+'" height="'+(2*R)+'" rx="6" fill="'+(hot ? "#ffedd5" : "#fff7d6")+'" stroke="'+(st || "#b45309")+'" stroke-width="'+sw+'"/>'
          + '<text x="'+x+'" y="'+(y+5)+'" font-size="14" font-weight="700" text-anchor="middle" fill="#111">'+esc(n.item.label.length > 3 ? n.item.label.slice(0,3) : n.item.label)+'</text>'
          + '<text x="'+x+'" y="'+(y+R+15)+'" font-size="12" text-anchor="middle" fill="#475569">'+fmt(n.p)+'</text>'
          + (opt.final ? '<text x="'+x+'" y="'+(y+R+30)+'" font-size="12" font-family="monospace" font-weight="700" text-anchor="middle" fill="#111">'+n.code+'</text>' : '') + '</g>');
      } else {
        out.push(gOpen + '<circle cx="'+x+'" cy="'+y+'" r="'+R+'" fill="'+(hot ? "#ffedd5" : "#fff")+'" stroke="'+(st || "#334155")+'" stroke-width="'+sw+'"/>'
          + '<text x="'+x+'" y="'+(y+4)+'" font-size="12" text-anchor="middle" fill="#111">'+fmt(n.p)+'</text></g>');
      }
    });
    return '<svg xmlns="http://www.w3.org/2000/svg" width="'+L.W+'" height="'+L.H+'" viewBox="0 0 '+L.W+' '+L.H+'" font-family="sans-serif"><rect width="100%" height="100%" fill="#fff"/>' + out.join("") + '</svg>';
  }

  /* ===== 作る過程の再生 ===== */
  var anim = { frames: [], i: 0, timer: null, raf: 0, size: null, steps: [] };
  function frameText(i){
    var n = anim.frames.length - 1;
    if (i === n) return "完成：根から葉までの 0・1 が、その記号の符号です。";
    var st = anim.steps[i];
    return "手順 " + (i + 1) + " / " + n + "：いちばん小さい " + name(st[0]) + "（" + fmt(st[0].p) + "）と " + name(st[1]) + "（" + fmt(st[1].p) + "）を合わせて " + fmt(st[2].p) + " にする";
  }
  function setButtons(){
    var last = anim.i === anim.frames.length - 1;
    $("pPrev").disabled = $("pFirst").disabled = anim.i === 0;
    $("pNext").disabled = $("pLast").disabled = last;
  }
  function showFrame(i){
    cancelAnimationFrame(anim.raf); anim.raf = 0;
    anim.i = Math.max(0, Math.min(anim.frames.length - 1, i));
    var f = anim.frames[anim.i], last = anim.i === anim.frames.length - 1;
    $("tree").innerHTML = render(layout(f.roots, anim.size), { pick: f.pick, final: last });
    $("pCap").textContent = frameText(anim.i);
    setButtons();
  }
  var ease = function(t){ return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; };
  /* i → i+1 を滑らかにつなぐ：①2つ（と残りの木）が新しい位置へ動く ②親の丸が現れる ③親から2本の線が伸びる */
  function animateTo(i, dur, done){
    cancelAnimationFrame(anim.raf);
    var A = layout(anim.frames[i].roots, anim.size), B = layout(anim.frames[i + 1].roots, anim.size);
    var parent = anim.steps[i][2], pick = anim.frames[i].pick, last = i + 1 === anim.frames.length - 1;
    var t0 = performance.now();
    $("pCap").textContent = frameText(i);
    (function tick(now){
      var t = Math.min(1, (now - t0) / dur), pos = {}, hide = {}, grow = {};
      var m = ease(Math.min(1, t / 0.5));                      // ① 0〜0.5：移動
      B.list.forEach(function(n){
        var b = B.pos[n.id], a = A.pos[n.id] || b;
        pos[n.id] = { x: a.x + (b.x - a.x) * m, y: a.y + (b.y - a.y) * m };
      });
      var ap = Math.max(0, Math.min(1, (t - 0.45) / 0.2));     // ② 0.45〜0.65：親が現れる
      hide[parent.id] = ap <= 0 ? 1 : 1 - ap;
      grow[parent.id] = ease(Math.max(0, Math.min(1, (t - 0.6) / 0.4)));   // ③ 0.6〜1：線が伸びる
      $("tree").innerHTML = render(B, { pos: pos, hide: hide, grow: grow, pick: t < 0.6 ? pick : [], final: last && t >= 1 });
      if (t < 1) anim.raf = requestAnimationFrame(tick);
      else { anim.raf = 0; anim.i = i + 1; showFrame(i + 1); if (done) done(); }
    })(t0);
  }
  function stop(){ if (anim.timer){ clearTimeout(anim.timer); anim.timer = null; } $("pPlay").textContent = "▶ 再生"; }
  function speed(){ return +$("pSpeed").value; }
  function step(){                                             // 1手ぶん：動き（間隔の6割）→ 止まって見せる
    if (anim.i >= anim.frames.length - 1){ stop(); return; }
    animateTo(anim.i, Math.min(3200, speed() * 0.6), function(){
      if (!anim.timer) return;
      if (anim.i >= anim.frames.length - 1){ stop(); return; }
      anim.timer = setTimeout(step, speed() * 0.4);
    });
  }
  function play(){
    if (anim.timer){ stop(); return; }
    if (anim.i >= anim.frames.length - 1) showFrame(0);
    $("pPlay").textContent = "⏸ 止める";
    anim.timer = setTimeout(step, 400);
  }

  function run(){
    $("err").textContent = "";
    var inp; try { inp = input(); } catch (e) { $("err").textContent = e; $("out").hidden = true; return; }
    if (inp.items.length > 64){ $("err").textContent = "記号は64個までにしてください。"; return; }
    var t = build(inp.items); assign(t.root, "", 0);
    var L = 0, Hn = 0;
    /* 分数で：確率 p＝重み÷合計、L＝Σ p×符号長、H＝Σ p×log₂(1/p)（1/p が2のべき乗なら整数になる） */
    var exact = inp.items.every(function(x){ return x.f && x.f.n > 0n; }), Lf = null, Hf = null, Hterms = [];
    if (exact){
      var tot = inp.items.reduce(function(a, x){ return fadd(a, x.f); }, F(0));
      Lf = F(0); Hf = F(0); var groups = {};
      t.leaves.forEach(function(n){
        var pf = fdiv(n.item.f, tot); n.pf = pf;
        Lf = fadd(Lf, fmul(pf, F(n.code.length)));
        var key = fstr(pf); (groups[key] = groups[key] || { p: pf, c: 0 }).c++;
      });
      Object.keys(groups).forEach(function(k){
        var g = groups[k], inv = fdiv(F(1), g.p), coef = fmul(g.p, F(g.c));
        var isPow2 = inv.d === 1n && (inv.n & (inv.n - 1n)) === 0n;
        if (isPow2) Hf = fadd(Hf, fmul(coef, F(inv.n.toString(2).length - 1)));
        else Hterms.push((coef.n === 1n && coef.d === 1n ? "" : fstr(coef) + "·") + "log₂" + (inv.d === 1n ? String(inv.n) : "(" + fstr(inv) + ")"));
      });
    }
    t.leaves.forEach(function(n){ L += n.p * n.code.length; Hn -= n.p * Math.log2(n.p); });
    var fixed = Math.max(1, Math.ceil(Math.log2(t.leaves.length)));
    var eff = L ? Hn / L : 1;
    $("stats").innerHTML = [
      ["平均符号長 L", (+L.toFixed(4)) + " ビット" + (Lf && Lf.d !== 1n ? '<small class="fr">＝ ' + fstr(Lf) + ' ビット</small>' : "")],
      ["エントロピー H", (+Hn.toFixed(4)) + " ビット" + (Hf && !Hterms.length && Hf.d !== 1n ? '<small class="fr">＝ ' + fstr(Hf) + ' ビット</small>' : "")],
      ["符号化効率 H/L", (eff * 100).toFixed(2) + "%"], ["固定長（" + fixed + "ビット）より", ((1 - L / fixed) * 100).toFixed(1) + "% 短い"]
    ].map(function(x){ return '<div class="stat"><span class="k">' + x[0] + '</span><span class="v">' + x[1] + '</span></div>'; }).join("");
    var fl = [];
    if (Lf) fl.push("平均符号長 L ＝ <b>" + fstr(Lf) + "</b> ＝ " + (+L.toFixed(4)) + " ビット");
    if (Hf){
      var parts = []; if (Hf.n !== 0n || !Hterms.length) parts.push(fstr(Hf)); parts = parts.concat(Hterms);
      fl.push("エントロピー H ＝ <b>" + parts.join(" ＋ ") + "</b> ≒ " + (+Hn.toFixed(4)) + " ビット");
    }
    $("frLine").innerHTML = fl.length ? fl.join("<br>") : "確率を分数に直せない入力（1e-3 のような書き方など）なので、分数は表示していません。";
    $("codes").innerHTML = t.leaves.map(function(n){
      var esc = function(s){ return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;"); };
      return '<tr><td>' + esc(n.item.label) + '</td><td class="num">' + fmt(n.p) + (n.pf && n.pf.d !== 1n ? '<br><small>' + fstr(n.pf) + '</small>' : '') + (n.item.cnt ? '<br><small>' + n.item.cnt + '回</small>' : '') + '</td><td class="code">' + n.code + '</td><td class="num">' + n.code.length + '</td><td class="num">' + (+(n.p * n.code.length).toFixed(4)) + '</td></tr>';
    }).join("");
    if (inp.text){
      var map = {}; t.leaves.forEach(function(n){ map[n.item.sym] = n.code; });
      var bits = Array.from(inp.text).map(function(c){ return map[c]; }).join("");
      $("encoded").textContent = bits.length > 4000 ? bits.slice(0, 4000) + "…" : bits;
      $("encNote").textContent = Array.from(inp.text).length + "文字 → " + bits.length + "ビット（固定長" + fixed + "ビットなら " + Array.from(inp.text).length * fixed + "ビット）";
      $("encWrap").hidden = false;
    } else $("encWrap").hidden = true;
    var LF = layout([t.root]); last = render(LF, { final: true });
    stop(); anim.frames = t.frames; anim.steps = t.steps; anim.size = [LF.W, LF.H];
    showFrame(anim.frames.length - 1);
    $("steps").innerHTML = t.steps.map(function(s){
      return '<li>' + name(s[0]).replace(/</g,"&lt;") + '（' + fmt(s[0].p) + '）と ' + name(s[1]).replace(/</g,"&lt;") + '（' + fmt(s[1].p) + '）を合わせて ' + fmt(s[2].p) + '</li>'; }).join("") || "<li>記号が1つなので、木は根だけです。</li>";
    $("stepsWrap").hidden = !$("showSteps").checked;
    $("out").hidden = false;
  }
  $("go").onclick = run;
  $("pPlay").onclick = play;
  $("pFirst").onclick = function(){ stop(); showFrame(0); };
  $("pPrev").onclick = function(){ stop(); showFrame(anim.i - 1); };
  $("pNext").onclick = function(){ stop(); if (anim.i < anim.frames.length - 1) animateTo(anim.i, Math.min(3200, speed() * 0.6)); };
  $("pLast").onclick = function(){ stop(); showFrame(anim.frames.length - 1); };
  $("pSpeed").onchange = function(){};
  $("showSteps").onchange = function(){ $("stepsWrap").hidden = !this.checked; };
  $("zero").onchange = function(){ if (!$("out").hidden) run(); };
  $("saveSvg").onclick = function(){ if (!last) return;
    TDSave.save([{ blob: new Blob([last], { type: "image/svg+xml" }), name: "huffman-tree.svg" }]); };
  $("savePng").onclick = function(){ if (!last) return;
    var img = new Image(), url = URL.createObjectURL(new Blob([last], { type: "image/svg+xml" }));
    img.onload = function(){ var c = document.createElement("canvas"), k = 2; c.width = img.width * k; c.height = img.height * k;
      var x = c.getContext("2d"); x.scale(k, k); x.drawImage(img, 0, 0); URL.revokeObjectURL(url);
      c.toBlob(function(b){ TDSave.save([{ blob: b, name: "huffman-tree.png" }]); }, "image/png"); };
    img.src = url; };
  run();
})();
'''
make("huffman", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, pre_script='<script src="/js/save-file.js"></script>')
