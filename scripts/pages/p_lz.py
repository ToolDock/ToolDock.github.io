import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
TITLE = "増分分解・LZ符号化ツール｜文字列から句と符号語、符号長Lkを計算（LZ78）"
DESC = "文字列を入れると、増分分解で句に分け、LZ符号化（LZ78）の符号語（辞書の番号＋新しい記号）と、各句の符号長Lk＝⌈log₂k⌉＋⌈log₂M⌉、合計の符号長を計算する無料ツール。増分分解して番号を振り、順序対にし、2進列にするまでの過程を、講義でよく使う書き方のままアニメーションで再生できます。"
CSS = BASE_CSS + '''
textarea#src{ width:100%; box-sizing:border-box; min-height:70px; font-family:ui-monospace, Menlo, Consolas, monospace; font-size:17px; padding:8px 10px; border:1px solid var(--line-input); border-radius:var(--r-ctl); letter-spacing:.06em; }
.row-btns{ display:flex; flex-wrap:wrap; gap:8px; margin:8px 0 12px; align-items:center; }
.opts{ display:flex; flex-wrap:wrap; gap:8px 18px; margin:0 0 12px; font-size:.92rem; align-items:center; }
.opts input[type="text"]{ font:inherit; font-size:16px; padding:5px 8px; border:1px solid var(--line-input); border-radius:var(--r-ctl); width:9em; }
.err{ color:#b91c1c; font-weight:700; margin:6px 0; }
.phr{ font-family:ui-monospace, Menlo, Consolas, monospace; font-size:1.15rem; line-height:2.1; word-break:break-all; background:#f8f8f6; border:1px solid var(--line); padding:8px 10px; }
.phr span{ padding:2px 1px; border-radius:3px; }
.phr span.done{ background:#e0e7ff; }
.phr span.cur{ background:#fed7aa; outline:2px solid #ea580c; }
.phr span.rest{ color:#9ca3af; }
.phr .sep{ color:#94a3b8; padding:0 3px; background:none; }
.res-table{ width:100%; border-collapse:collapse; font-size:.92rem; }
.res-table th, .res-table td{ border:1px solid var(--line); padding:6px 9px; text-align:left; }
.res-table th{ background:var(--surface-2, #f4f4f2); white-space:nowrap; }
.res-table td.mono{ font-family:ui-monospace, Menlo, Consolas, monospace; font-weight:700; letter-spacing:.04em; }
.res-table td.num{ text-align:right; white-space:nowrap; }
.res-table tr.hl td{ background:#fff7ed; }
.res-table small{ color:#5c6470; font-weight:400; }
.lec{ border:1px solid var(--line); background:#f6faf6; padding:10px 14px 14px; margin:8px 0; }
.lec-h{ font-size:.85rem; font-weight:700; color:#475569; margin:10px 0 4px; }
.braces{ display:flex; flex-wrap:wrap; align-items:flex-start; gap:0 2px; font-family:ui-monospace, Menlo, Consolas, monospace; }
.ph{ display:flex; flex-direction:column; align-items:center; min-width:1.2em; }
.ph .w{ font-size:1.25rem; padding:0 2px; border-radius:4px; transition:background .4s, color .4s, box-shadow .4s; }
.ph svg{ display:block; width:100%; height:12px; overflow:visible; }
.ph svg path{ fill:none; stroke:#334155; stroke-width:1.4; stroke-dasharray:var(--len); stroke-dashoffset:var(--len); transition:stroke-dashoffset var(--dur, .8s) ease; }
.ph .n{ font-size:.9rem; color:#334155; opacity:0; transition:opacity var(--dur, .8s); min-height:1.3em; }
.ph.on svg path{ stroke-dashoffset:0; }
.ph.on .n{ opacity:1; }
.ph.rest .w{ color:#9ca3af; }
.ph.cur .w{ background:#fed7aa; box-shadow:0 0 0 2px #ea580c; }
.ph.ref .w{ background:#dbeafe; box-shadow:0 0 0 2px #2563eb; }
.braces .cm{ font-size:1.25rem; color:#94a3b8; align-self:flex-start; }
.braces .cm.off{ display:none; }
.ph.rest{ min-width:0; } .ph.rest .w{ padding:0; } .ph.rest svg, .ph.rest .n{ display:none; }
.braces{ gap:0; } .ph.on{ margin:0 1px; }
.pairs span.it{ white-space:nowrap; }
.pairs .sp.off{ opacity:0; }
.pairs{ font-family:ui-monospace, Menlo, Consolas, monospace; font-size:1.05rem; line-height:2; margin:0; word-break:break-word; }
.pairs span.it{ padding:1px 3px; border-radius:4px; opacity:0; transition:opacity var(--dur, .8s), background .4s; }
.pairs span.it.on{ opacity:1; }
.pairs span.it.cur{ background:#fed7aa; box-shadow:0 0 0 2px #ea580c; }
.pairs .sp{ color:#94a3b8; }
.player{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin:6px 0 4px; }
.player .btn{ padding:8px 14px; }
.player .btn:disabled{ opacity:.4; cursor:default; }
.player label{ display:flex; align-items:center; gap:6px; font-size:.9rem; margin-left:auto; }
.player select{ font:inherit; font-size:16px; padding:5px 8px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; }
.pcap{ font-weight:700; min-height:1.6em; margin:4px 0; }
.encoded{ font-family:ui-monospace, Menlo, Consolas, monospace; word-break:break-all; background:#f8f8f6; border:1px solid var(--line); padding:8px 10px; }
.tool-article td{ white-space:normal; } .tool-article th{ white-space:nowrap; }
.tool-article .mono{ font-family:ui-monospace, Menlo, Consolas, monospace; }
'''
BODY = '''<div class="td-banner">
    <h1>増分分解・LZ符号化ツール（LZ78）</h1>
    <p>文字列を入れると、増分分解で句に分け、LZ符号化の符号語と各句の符号長 L<sub>k</sub> を計算します。句が辞書に足されていく様子は、アニメーションで再生できます。</p>
</div>

<textarea id="src" spellcheck="false" aria-label="文字列">101101110101001100</textarea>
<div class="row-btns">
<button type="button" class="btn sub" id="ex1">例：101101110101001100</button>
<button type="button" class="btn sub" id="ex2">例：aababcabcd</button>
<button type="button" class="btn sub" id="ex3">例：0が多い長い列</button>
</div>
<div class="opts">
<label>記号の種類（アルファベット）<input type="text" id="alpha" placeholder="自動" aria-label="記号の種類"></label>
<span class="note">空欄なら、文字列に出てくる記号から決めます（例：0と1なら M＝2）。</span>
</div>
<button type="button" class="btn" id="go">増分分解して符号化する</button>
<p class="err" id="err"></p>

<div id="out" hidden>
<h2>増分分解の結果</h2>
<div class="stats" id="stats"></div>

<h2>増分分解とLZ符号化の過程</h2>
<div class="player">
<button type="button" class="btn" id="pPlay">▶ 再生</button>
<button type="button" class="btn sub" id="pFirst" aria-label="最初へ">⏮</button>
<button type="button" class="btn sub" id="pPrev" aria-label="1つ戻る">◀</button>
<button type="button" class="btn sub" id="pNext" aria-label="1つ進む">▶</button>
<button type="button" class="btn sub" id="pLast" aria-label="完成へ">⏭</button>
<label>速さ <select id="pSpeed"><option value="5000" selected>とてもゆっくり</option><option value="3000">ゆっくり</option><option value="1800">ふつう</option><option value="1000">はやい</option></select></label>
</div>
<p class="pcap" id="pCap"></p>
<div class="lec" id="lec">
<p class="lec-h">① 増分分解（下の数字は句の番号）</p>
<div class="braces" id="braces"></div>
<p class="lec-h">② 句を（前の句の番号, 足した記号）の順序対で表す</p>
<p class="pairs" id="pairs"></p>
<p class="lec-h">③ k番目の順序対を L<sub>k</sub> ビットの2進列で表す（LZ符号語）</p>
<p class="pairs" id="bins"></p>
</div>
<p class="note" style="margin-top:0">オレンジが、いま作っている句、青が、その句のもとになった前の句です。順序対の番号0は「空の句（何もない）」を表します。</p>

<h2>LZ符号化の符号語と符号長</h2>
<div class="table-scroll"><table class="res-table"><thead><tr><th>k</th><th>句</th><th>符号語（辞書の番号, 新しい記号）</th><th>2進数の符号語</th><th>L<sub>k</sub></th></tr></thead><tbody id="tbl"></tbody></table></div>
<p class="note">L<sub>k</sub> ＝ ⌈log₂ k⌉ ＋ ⌈log₂ M⌉ ＝（k個の番号から1つを選ぶのに要るビット数）＋（M種類の記号から1つを選ぶのに要るビット数）。⌈ ⌉ は切り上げです（<a href="#lk">くわしく</a>）。</p>
<h3>符号化した結果</h3>
<p class="encoded" id="enc"></p>
<p class="note" id="encNote"></p>
</div>
'''
ARTICLE = '''<h2>増分分解とLZ符号化でやっていること</h2>
<p><a href="/huffman/">ハフマン符号</a>は、記号の出る確率が分かっていないと使えません。<strong>LZ符号化</strong>（ジヴとレンペルが考えた方法。ここで扱うのはLZ78と呼ばれる形）は、確率を知らなくても、文字列を前から読みながら「すでに出てきた並び」を辞書にためて使い回すことで、全体を短くします。そのために文字列を区切る方法が<strong>増分分解</strong>です。</p>

<h2>増分分解のしくみ</h2>
<p>増分分解は、文字列を前から順に、<strong>「これまでに出てきた句」＋「1文字」</strong>の形の、まだ出てきていない句に区切っていく方法です。</p>
<ol>
<li>はじめ、辞書には空の句（0番）だけがある</li>
<li>いまの位置から、辞書にある句と一致するいちばん長い並びを探す</li>
<li>その並びに、次の1文字を足したものを新しい句にする（これは辞書にまだない）</li>
<li>新しい句に番号を付けて辞書に足し、その次の文字から2に戻る</li>
</ol>
<h3>例：101101110101001100</h3>
<table>
<thead><tr><th>k</th><th>読むところ</th><th>辞書にある、いちばん長い一致</th><th>新しい句</th></tr></thead>
<tbody>
<tr><td>1</td><td class="mono">1…</td><td>空（0番）</td><td class="mono">1</td></tr>
<tr><td>2</td><td class="mono">0…</td><td>空（0番）</td><td class="mono">0</td></tr>
<tr><td>3</td><td class="mono">11…</td><td class="mono">1（1番）</td><td class="mono">11</td></tr>
<tr><td>4</td><td class="mono">01…</td><td class="mono">0（2番）</td><td class="mono">01</td></tr>
<tr><td>5</td><td class="mono">110…</td><td class="mono">11（3番）</td><td class="mono">110</td></tr>
<tr><td>6</td><td class="mono">10…</td><td class="mono">1（1番）</td><td class="mono">10</td></tr>
<tr><td>7</td><td class="mono">100…</td><td class="mono">10（6番）</td><td class="mono">100</td></tr>
<tr><td>8</td><td class="mono">1100</td><td class="mono">110（5番）</td><td class="mono">1100</td></tr>
</tbody>
</table>
<p>区切ると <span class="mono">1, 0, 11, 01, 110, 10, 100, 1100</span> の8つの句になり、それぞれに1〜8の番号が付きます。どの句も、前に出てきた句（または空）に1文字足した形になっていて、同じ句は2回出てきません。上のツールで「▶ 再生」を押すと、句の下に括弧と番号が1つずつ付いていく様子が見られます。</p>

<h2>LZ符号化のしくみ</h2>
<p>それぞれの句は「前に出てきた句＋1文字」なので、<strong>（前の句の番号, 足した1文字）</strong>の順序対で表せます。たとえば 11 は「1番の句（1）に1を加えたもの」なので (1, 1)、先頭の 1 は「空の句（0番）に1を加えたもの」なので (0, 1) です。</p>
<table>
<thead><tr><th>k</th><th>句</th><th>順序対（前の句の番号, 足した記号）</th></tr></thead>
<tbody>
<tr><td>1</td><td class="mono">1</td><td class="mono">(0, 1)</td></tr>
<tr><td>2</td><td class="mono">0</td><td class="mono">(0, 0)</td></tr>
<tr><td>3</td><td class="mono">11</td><td class="mono">(1, 1)</td></tr>
<tr><td>4</td><td class="mono">01</td><td class="mono">(2, 1)</td></tr>
<tr><td>5</td><td class="mono">110</td><td class="mono">(3, 0)</td></tr>
<tr><td>6</td><td class="mono">10</td><td class="mono">(1, 0)</td></tr>
<tr><td>7</td><td class="mono">100</td><td class="mono">(6, 0)</td></tr>
<tr><td>8</td><td class="mono">1100</td><td class="mono">(5, 0)</td></tr>
</tbody>
</table>
<p>受け取った側も、同じ順に辞書を作りながら読めば元に戻せます。たとえば7つ目の (6, 0) は「6番の句（10）に0を足したもの」なので 100 です。辞書を別に送る必要はありません。</p>

<h2 id="lk">符号長 L<sub>k</sub> の計算方法</h2>
<p>k番目の句の符号語を0と1で表すときの長さが L<sub>k</sub> です。</p>
<p><strong>L<sub>k</sub> ＝ ⌈log₂ k⌉ ＋ ⌈log₂ M⌉</strong>（M は記号の種類の数）</p>
<p>ことばで書くと、次のようになります。</p>
<p><strong>k番目の句の長さ ＝（k個の中から1つを選ぶのに要るビット数）＋（M種類の記号から1つを選ぶのに要るビット数）</strong></p>

<h3>⌈ ⌉ と log₂ の意味</h3>
<ul>
<li><strong>⌈ ⌉（天井記号）</strong>は「切り上げ」です。中の数以上で、いちばん小さい整数にします。⌈2.3⌉＝3、⌈2.9⌉＝3、⌈3⌉＝3（整数はそのまま）。床（下）ではなく天井（上）に合わせる、と覚えると分かりやすいです。</li>
<li><strong>log₂ k</strong> は「2を何回かけると k になるか」です。log₂ 8 ＝ 3（2×2×2＝8）、log₂ 4 ＝ 2、log₂ 5 ＝ 約2.32。</li>
<li>2つを合わせた <strong>⌈log₂ k⌉</strong> は、<strong>k通りのものを0と1で区別するのに、最低何ビット要るか</strong>です。nビットあれば 2ⁿ 通りを区別できるので、2ⁿ が k 以上になる、いちばん小さい n を探すのと同じです。</li>
</ul>
<table>
<thead><tr><th>k（区別したい数）</th><th>⌈log₂ k⌉（要るビット数）</th><th>作れる並び</th></tr></thead>
<tbody>
<tr><td>1</td><td>0</td><td>区別しなくてよい</td></tr>
<tr><td>2</td><td>1</td><td>0・1</td></tr>
<tr><td>3〜4</td><td>2</td><td>00・01・10・11</td></tr>
<tr><td>5〜8</td><td>3</td><td>000〜111の8通り</td></tr>
<tr><td>9〜16</td><td>4</td><td>16通り</td></tr>
<tr><td>17〜32</td><td>5</td><td>32通り</td></tr>
</tbody>
</table>
<p>たとえば k＝5 のとき、2ビットでは 00・01・10・11 の4通りしか作れず足りないので、3ビット（8通り）が必要です。だから ⌈log₂ 5⌉＝⌈2.32…⌉＝3 です。k＝1 のときは1通りしかなく、区別する必要がないので0ビットです。</p>

<h3>2つの部分の意味</h3>
<ul>
<li><strong>⌈log₂ k⌉</strong>（番号のビット数）：辞書の番号の部分。k番目の句を作るとき、辞書には 0番〜(k−1)番の k 個の句があるので、そのどれかを指すのに ⌈log₂ k⌉ ビット要ります。k＝1 のときは空の句しかないので0ビットです。</li>
<li><strong>⌈log₂ M⌉</strong>（記号のビット数）：足した1文字の部分。M種類の記号を区別するのに要るビット数です。0と1だけなら M＝2 で1ビットです。</li>
</ul>
<p>例（M＝2）の L<sub>k</sub> と、2進列にした符号語は次のとおりです。番号の部分を ⌈log₂ k⌉ ビット、記号の部分を1ビットで書き、間をカンマで区切っています。</p>
<table>
<thead><tr><th>k</th><th>順序対</th><th>⌈log₂ k⌉</th><th>L<sub>k</sub></th><th>2進列</th></tr></thead>
<tbody>
<tr><td>1</td><td class="mono">(0, 1)</td><td>0</td><td>1</td><td class="mono">1</td></tr>
<tr><td>2</td><td class="mono">(0, 0)</td><td>1</td><td>2</td><td class="mono">0,0</td></tr>
<tr><td>3</td><td class="mono">(1, 1)</td><td>2</td><td>3</td><td class="mono">01,1</td></tr>
<tr><td>4</td><td class="mono">(2, 1)</td><td>2</td><td>3</td><td class="mono">10,1</td></tr>
<tr><td>5</td><td class="mono">(3, 0)</td><td>3</td><td>4</td><td class="mono">011,0</td></tr>
<tr><td>6</td><td class="mono">(1, 0)</td><td>3</td><td>4</td><td class="mono">001,0</td></tr>
<tr><td>7</td><td class="mono">(6, 0)</td><td>3</td><td>4</td><td class="mono">110,0</td></tr>
<tr><td>8</td><td class="mono">(5, 0)</td><td>3</td><td>4</td><td class="mono">101,0</td></tr>
</tbody>
</table>
<p>つなげると、LZ符号語は <span class="mono">1 | 0,0 | 01,1 | 10,1 | 011,0 | 001,0 | 110,0 | 101,0</span> です。k＝1 は番号が0ビットなので、記号の 1 だけになります。合計は 1＋2＋3＋3＋4＋4＋4＋4 ＝ <strong>25ビット</strong>です。</p>

<h2>短い文字列だと、かえって長くなる</h2>
<p>元の文字列は18文字（18ビット）なのに、符号化すると25ビットに増えました。LZ符号化は、辞書がたまるまでは句が短く、番号を書くぶんだけ損をします。文字列が長くなり、同じような並びがくり返し出てくると、1つの句が長くなって得をするようになります。「例：0が多い長い列」で、元より短くなることを確かめられます。</p>
<p>LZ符号化は、確率を知らなくても、文字列が十分長ければ1文字あたりの符号長がエントロピーに近づくことが知られています（ユニバーサル符号）。ZIP や PNG などで使われている圧縮も、この考え方がもとになっています。</p>

<h2>よくある質問</h2>
<h3>最後の句が、辞書にある句と同じになりました</h3>
<p>文字列の終わりでは、新しい句を作る前に文字がなくなることがあります。このツールでは、その最後の句も（最後の1文字を除いた句の番号, 最後の1文字）として符号語にし、表に「最後の句」と書きます。</p>
<h3>記号の種類 M はどう決まりますか？</h3>
<p>「記号の種類」が空欄なら、文字列に出てくる記号の数を M にします。0と1の列でも、実際に0しか出てこないときは M＝1 になってしまうので、そういうときは「記号の種類」に 01 と入れてください。記号の2進数は、記号の種類に書いた順（空欄なら文字コードの順）に 0, 1, 2… と番号を振って作ります。</p>
<h3>入力した内容は送信されますか？</h3>
<p>送信されません。計算と図の作成は、すべてブラウザの中で行います。</p>
'''
SCRIPT = r'''
(function(){
  var $ = function(id){ return document.getElementById(id); };
  var esc = function(s){ return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;"); };
  var show = function(c){ return c === " " ? "␣" : c === "\n" ? "↵" : c === "\t" ? "⇥" : c; };
  var frac = function(a, b){ var g = function(x, y){ return y ? g(y, x % y) : x; }, d = g(a, b) || 1; return b / d === 1 ? String(a / d) : (a / d) + "/" + (b / d); };
  var ceilLog2 = function(n){ return n <= 1 ? 0 : Math.ceil(Math.log2(n) - 1e-12); };
  var bin = function(v, w){ if (!w) return ""; var s = v.toString(2); while (s.length < w) s = "0" + s; return s; };
  $("ex1").onclick = function(){ $("src").value = "101101110101001100"; $("alpha").value = ""; run(); };
  $("ex2").onclick = function(){ $("src").value = "aababcabcd"; $("alpha").value = ""; run(); };
  $("ex3").onclick = function(){
    var s = "", x = 7; for (var i = 0; i < 400; i++){ x = (x * 1103515245 + 12345) % 2147483648; s += (x / 2147483648 < 0.1) ? "1" : "0"; }
    $("src").value = s; $("alpha").value = "01"; run(); };

  var R = null, anim = { i: 0, raf: 0, timer: null };
  /* k番目の符号語を、講義の書き方「番号の2進,記号の2進」で（k＝1は番号が0ビットなので記号だけ） */
  function binCode(ph, k){
    var ib = ceilLog2(k), sym = R.mb ? bin(R.alpha.indexOf(ph.ch), R.mb) : "";
    return (ib ? bin(ph.ref, ib) + "," : "") + sym;
  }
  function parse(s){
    var chars = Array.from(s), dict = { "": 0 }, nodes = [{ id: 0, w: "", parent: -1, ch: "", kids: [] }], out = [], i = 0;
    while (i < chars.length){
      var j = i, w = "";
      while (j < chars.length && (w + chars[j]) in dict){ w += chars[j]; j++; }
      if (j >= chars.length){                     // 最後：辞書にある句で終わった
        var last = w.slice(0, -Array.from(w).pop().length);
        var lc = Array.from(w).pop();
        out.push({ w: w, ref: dict[last], ch: lc, start: i, end: j, last: true, node: dict[w] });
        break;
      }
      var nw = w + chars[j];
      var nd = { id: nodes.length, w: nw, parent: dict[w], ch: chars[j], kids: [] };
      nodes[dict[w]].kids.push(nd); nodes.push(nd); dict[nw] = nd.id;
      out.push({ w: nw, ref: dict[w], ch: chars[j], start: i, end: j + 1, last: false, node: nd.id });
      i = j + 1;
    }
    return { chars: chars, phrases: out, nodes: nodes };
  }

  function run(){
    $("err").textContent = "";
    var s = $("src").value;
    if (!s){ $("err").textContent = "文字列を入れてください。"; $("out").hidden = true; return; }
    if (Array.from(s).length > 5000){ $("err").textContent = "5000文字までにしてください。"; return; }
    var alpha = Array.from($("alpha").value.trim());
    var used = Array.from(new Set(Array.from(s)));
    if (alpha.length){
      alpha = Array.from(new Set(alpha));
      var miss = used.filter(function(c){ return alpha.indexOf(c) < 0; });
      if (miss.length){ $("err").textContent = "記号の種類に入っていない記号があります：" + miss.map(show).join(" "); $("out").hidden = true; return; }
    } else alpha = used.slice().sort();
    var M = alpha.length, mb = ceilLog2(M);
    var P = parse(s); R = { P: P, alpha: alpha, M: M, mb: mb };
    var total = 0, bits = [];
    var rows = P.phrases.map(function(ph, i){
      var k = i + 1, ib = ceilLog2(k), Lk = ib + mb; total += Lk;
      var code = bin(ph.ref, ib) + bin(alpha.indexOf(ph.ch), mb); bits.push(code);
      return '<tr data-k="' + k + '"><td class="num">' + k + '</td><td class="mono">' + esc(Array.from(ph.w).map(show).join("")) + (ph.last ? ' <small>（最後の句・辞書と同じ）</small>' : '') + '</td><td class="mono">(' + ph.ref + ', ' + esc(show(ph.ch)) + ')</td><td class="mono">' + binCode(ph, k) + '</td><td class="num">' + ib + '＋' + mb + '＝' + Lk + '</td></tr>';
    });
    $("tbl").innerHTML = rows.join("");
    var n = P.chars.length, raw = n * mb;
    $("stats").innerHTML = [["文字数", n + "文字"], ["記号の種類 M", M + "（" + alpha.map(show).join("・") + "）"], ["句の数 c", P.phrases.length + "個"],
      ["符号長の合計 ΣL<sub>k</sub>", total + " ビット"], ["元の長さ（1文字" + mb + "ビット）", raw + " ビット"], ["1文字あたり", (+(total / n).toFixed(4)) + " ビット" + (frac(total, n).indexOf("/") > 0 ? "（＝" + frac(total, n) + "）" : "")]]
      .map(function(x){ return '<div class="stat"><span class="k">' + x[0] + '</span><span class="v">' + esc(x[1]) + '</span></div>'; }).join("");
    var b = bits.join("");
    var sl = P.phrases.map(function(ph, i){ return binCode(ph, i + 1); }).join(" | ");
    $("enc").innerHTML = esc(sl.length > 6000 ? sl.slice(0, 6000) + "…" : sl) + '<br><small>区切りを外すと：' + esc(b.length > 6000 ? b.slice(0, 6000) + "…" : b) + '</small>';
    $("encNote").textContent = "合計 " + total + " ビット。元の " + raw + " ビットより" + (total < raw ? ((1 - total / raw) * 100).toFixed(1) + "% 短い" : total > raw ? ((total / raw - 1) * 100).toFixed(1) + "% 長い（短い文字列では、辞書の番号を書くぶん長くなります）" : "同じ長さ");
    $("out").hidden = false;
    stop(); buildLec(); showFrame(P.phrases.length, true);
  }

  /* ===== 講義の書き方での表示と再生 =====
     ① 文字列を句ごとに並べ、下に括弧と番号  ② (番号, 記号) の順序対  ③ 2進列。
     k 個目まで出す。k 個目は「いま」の色、もとになった句は青。動きは CSS の transition に任せる */
  function buildLec(){
    var P = R.P;
    $("braces").innerHTML = P.phrases.map(function(ph, i){
      var w = Array.from(ph.w).map(show).join(""), wd = Math.max(1, Array.from(ph.w).length) * 13 + 4;
      var d = "M1,1 Q1,6 " + (wd / 2 - 3) + ",6 L" + (wd / 2) + ",11 L" + (wd / 2 + 3) + ",6 Q" + (wd - 1) + ",6 " + (wd - 1) + ",1";
      return (i ? '<span class="cm" data-i="' + (i + 1) + '">,</span>' : '') + '<span class="ph" data-i="' + (i + 1) + '"><span class="w">' + esc(w) + '</span>'
        + '<svg viewBox="0 0 ' + wd + ' 12" preserveAspectRatio="none" style="--len:' + Math.ceil(wd * 1.6) + '"><path d="' + d + '"/></svg><span class="n">' + (i + 1) + '</span></span>';
    }).join("");
    $("pairs").innerHTML = P.phrases.map(function(ph, i){ return (i ? '<span class="sp" data-i="' + (i + 1) + '">, </span>' : '') + '<span class="it" data-i="' + (i + 1) + '">(' + ph.ref + ', ' + esc(show(ph.ch)) + ')</span>'; }).join("");
    $("bins").innerHTML = P.phrases.map(function(ph, i){ return (i ? '<span class="sp" data-i="' + (i + 1) + '"> | </span>' : '') + '<span class="it" data-i="' + (i + 1) + '">' + esc(binCode(ph, i + 1)) + '</span>'; }).join("");
  }
  function cap(k){
    var n = R.P.phrases.length;
    if (k === 0) return "はじめ：前から読んで、まだ出てきていない句に区切っていきます。";
    var ph = R.P.phrases[k - 1], w = Array.from(ph.w).map(show).join(""), pre = Array.from(ph.w).slice(0, -1).map(show).join("");
    var how = pre ? ph.ref + "番の「" + pre + "」に「" + show(ph.ch) + "」を加えたもの" : "空の句（0番）に「" + show(ph.ch) + "」を加えたもの";
    var lk = ceilLog2(k) + R.mb;
    return "句 " + k + " / " + n + "：「" + w + "」は " + how + (ph.last ? "（最後の句）" : "") + " → (" + ph.ref + ", " + show(ph.ch) + ") → " + lk + "ビットで「" + binCode(ph, k) + "」";
  }
  function setBtns(){ var n = R.P.phrases.length; $("pPrev").disabled = $("pFirst").disabled = anim.i === 0; $("pNext").disabled = $("pLast").disabled = anim.i >= n; }
  function hl(k){ [].forEach.call($("tbl").querySelectorAll("tr"), function(tr){ tr.classList.toggle("hl", +tr.dataset.k === k); }); }
  var speed = function(){ return +$("pSpeed").value; };
  function showFrame(k, instant){
    var n = R.P.phrases.length; anim.i = Math.max(0, Math.min(n, k));
    $("lec").style.setProperty("--dur", instant ? "0s" : (Math.min(3200, speed() * 0.6) / 1000) + "s");
    var ph = anim.i ? R.P.phrases[anim.i - 1] : null, ref = ph ? ph.ref : 0;
    [].forEach.call($("braces").querySelectorAll(".ph"), function(el){
      var i = +el.dataset.i;
      el.classList.toggle("on", i <= anim.i); el.classList.toggle("rest", i > anim.i);
      el.classList.toggle("cur", !instant && i === anim.i);
      el.classList.toggle("ref", !instant && ref > 0 && i === ref);
    });
    [].forEach.call($("lec").querySelectorAll(".cm, .sp"), function(el){ el.classList.toggle("off", +el.dataset.i > anim.i); });
    ["pairs", "bins"].forEach(function(id){ [].forEach.call($(id).querySelectorAll(".it"), function(el){
      var i = +el.dataset.i; el.classList.toggle("on", i <= anim.i); el.classList.toggle("cur", !instant && i === anim.i); }); });
    $("pCap").textContent = instant && anim.i === n ? "完成：上から順に、増分分解・順序対・LZ符号語です。「▶ 再生」で、1つずつ作る過程を見られます。" : cap(anim.i);
    hl(instant ? 0 : anim.i); setBtns();
  }
  function stop(){ if (anim.timer){ clearTimeout(anim.timer); anim.timer = null; } $("pPlay").textContent = "▶ 再生"; }
  function step(){
    var n = R.P.phrases.length;
    if (anim.i >= n){ stop(); return; }
    showFrame(anim.i + 1);
    anim.timer = setTimeout(anim.i >= n ? stop : step, speed());
  }
  $("pPlay").onclick = function(){
    if (anim.timer){ stop(); return; }
    if (anim.i >= R.P.phrases.length) showFrame(0, true);
    $("pPlay").textContent = "⏸ 止める"; anim.timer = setTimeout(step, 500);
  };
  $("pFirst").onclick = function(){ stop(); showFrame(0, true); };
  $("pPrev").onclick = function(){ stop(); showFrame(anim.i - 1, true); };
  $("pNext").onclick = function(){ stop(); showFrame(anim.i + 1); };
  $("pLast").onclick = function(){ stop(); showFrame(R.P.phrases.length, true); };
  $("go").onclick = run;
  run();
})();
'''
make("lz", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT)
