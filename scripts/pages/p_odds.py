import sys, json, re
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
TITLE = "オッズ計算ツール｜払戻金の計算と「G1で賭けていたら？」有馬記念・東京大賞典など"
DESC = "オッズと買った金額を入れるだけで、当たったときの払戻金がわかります。2026年の有馬記念で賭けた馬が勝っていたら？伝説の大波乱に賭けていたら？も試せます。転がし・合成オッズ・資金配分の計算にも対応。競馬・競輪・ボートレースに。"

CSS = BASE_CSS + '''
.mode{ display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); margin:0 0 16px; border-bottom:3px solid var(--c); }
.mode button{ padding:11px 4px; border:0; background:none; font:inherit; font-weight:700; font-size:.95rem; color:#5c6470; cursor:pointer; }
.mode button[aria-selected="true"]{ background:var(--c); color:#fff; }
.board{ position:relative; background:#101318; color:#fff; padding:16px 16px 14px; margin:0 0 16px; text-align:center; }
.board .k{ color:#c9ced6; }
.board .k, .board .s{ font-family:"DotGothic16","Noto Sans JP",sans-serif; font-size:16px; }
.board canvas{ display:block; width:100%; margin:8px 0; }
.board .v{ position:absolute; width:1px; height:1px; overflow:hidden; clip-path:inset(50%); white-space:nowrap; }
.board .s span, .board .k span{ display:inline-block; }
.board .s > span{ margin:0 .45em; }
.board .s{ color:#e6e9ee; min-height:1.6em; }
.board .s b{ color:#7CFC9A; font-weight:400; } .board .s b.m{ color:#ff9a8a; }
.rows{ display:grid; gap:8px; }
.r{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.15fr) 40px; gap:4px 8px; align-items:end; border:1px solid var(--line); background:#fff; padding:10px 12px; }
.r label, .bud label{ font-size:.8rem; font-weight:700; min-width:0; }
.r .in, .bud .in{ display:flex; align-items:center; gap:5px; font-weight:400; font-size:.92rem; }
.r input, .bud input{ width:100%; min-width:0; height:44px; font:inherit; font-size:18px; font-weight:700; text-align:right; padding:6px 9px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; box-sizing:border-box; font-variant-numeric:tabular-nums; }
.r .del{ width:40px; height:44px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; font:inherit; font-size:1.1rem; color:#5c6470; cursor:pointer; }
.r .out{ grid-column:1 / -1; font-size:.92rem; font-variant-numeric:tabular-nums; min-height:1.6em; }
.r .out:empty{ display:none; }
.r .del:disabled{ display:none; }
.r:has(.del:disabled){ grid-template-columns:minmax(0,1fr) minmax(0,1.15fr); }
.r.two:has(.del:disabled){ grid-template-columns:auto minmax(0,1fr); }
.r .out b{ font-size:1.05rem; }
.r.two{ grid-template-columns:auto minmax(0,1fr) 40px; }
.r.two .no{ align-self:center; font-weight:800; white-space:nowrap; }
.tag{ display:inline-block; margin-left:6px; padding:0 7px; font-size:.78rem; font-weight:700; background:#b3261e; color:#fff; }
.bud{ margin:0 0 12px; max-width:320px; }
.acts{ display:flex; flex-wrap:wrap; gap:8px; margin:12px 0 0; }
.quick button{ touch-action:manipulation; }
.quick .q{ align-self:center; font-size:.85rem; font-weight:700; }
h2.wh{ margin:18px 0 8px; font-size:1.05rem; border:0; padding:0; }
.hs{ display:grid; grid-template-columns:repeat(auto-fill, minmax(min(100%, 210px), 1fr)); gap:6px; }
.lg{ display:grid; grid-template-columns:repeat(auto-fill, minmax(min(100%, 300px), 1fr)); gap:8px; }
.hs button, .lg button{ display:grid; grid-template-columns:minmax(0,1fr) auto; gap:0 8px; align-items:center; padding:8px 12px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; color:var(--ink); font:inherit; font-size:.95rem; font-weight:700; text-align:left; cursor:pointer; }
.hs button i, .lg button i{ font-style:normal; font-variant-numeric:tabular-nums; white-space:nowrap; }
.lg button small{ grid-column:1 / -1; font-size:.8rem; font-weight:400; line-height:1.5; }
.lg button span small{ display:block; }
.hs button[aria-pressed="true"], .lg button[aria-pressed="true"]{ border-color:var(--c); box-shadow:inset 0 0 0 2px var(--c); background:color-mix(in srgb, var(--c) 6%, #fff); }
.bets{ display:grid; grid-template-columns:repeat(6, minmax(0,1fr)); gap:6px; }
.bets button{ min-height:42px; padding:4px 2px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; color:var(--ink); font:inherit; font-size:.92rem; font-weight:700; cursor:pointer; }
.bets button[aria-pressed="true"]{ background:var(--c); border-color:var(--c); color:#fff; }
.race{ width:100%; max-width:420px; height:48px; margin:0 0 8px; padding:6px 10px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; color:var(--ink); font:inherit; font-size:17px; font-weight:700; }
.when{ display:grid; grid-template-columns:1fr 1fr; max-width:420px; margin:0 0 8px; border:1px solid var(--c); border-radius:var(--r-ctl); overflow:hidden; }
.when button{ min-height:42px; border:0; background:#fff; color:var(--c); font:inherit; font-weight:700; cursor:pointer; }
.when button[aria-pressed="true"]{ background:var(--c); color:#fff; }
#nextO label{ font-size:.86rem; }
.hs button:disabled{ opacity:.55; cursor:default; }
.how{ margin:8px 0; font-size:.9rem; }
#comboQ{ margin-top:8px; }
.hs .pk{ display:inline-block; margin-right:6px; padding:0 6px; background:var(--c); color:#fff; font-size:.78rem; }
@media (max-width:600px){ .bets{ grid-template-columns:repeat(3, minmax(0,1fr)); } }
@media (max-width:600px){ .hs{ grid-template-columns:1fr 1fr; } .hs button{ grid-template-columns:1fr; padding:7px 10px; font-size:.9rem; line-height:1.45; } }
.dream{ margin:16px 0 0; border:1px solid var(--line); background:#fff; padding:12px 16px; }
.dream h2{ margin:0 0 6px; font-size:1.02rem; border:0; padding:0; }
.dream ul{ margin:0; padding-left:1.2em; }
.real{ margin:10px 0 0; font-size:.92rem; }
.real summary{ cursor:pointer; font-weight:700; }
.warn{ color:#b3261e; font-weight:700; font-size:.9rem; margin:8px 0 0; }
@media (max-width:600px){ .mode button{ font-size:.86rem; } .quick button{ padding:6px 11px; } }
'''

BODY = '''<div class="td-banner">
    <h1>オッズ計算ツール</h1>
    <p>オッズと買った金額を入れると、当たったときの払戻金がわかります。伝説のレースや2026年の有馬記念に賭けていたら？も試せます</p>
</div>

<div class="mode" role="tablist" aria-label="計算の種類">
  <button type="button" role="tab" id="t-pay" aria-controls="p-pay" aria-selected="true">払戻金</button>
  <button type="button" role="tab" id="t-what" aria-controls="p-what" aria-selected="false">もしも</button>
  <button type="button" role="tab" id="t-roll" aria-controls="p-roll" aria-selected="false">転がし</button>
  <button type="button" role="tab" id="t-split" aria-controls="p-split" aria-selected="false">資金配分</button>
</div>

<div class="board" aria-live="polite">
  <div class="k" id="bk"></div>
  <div class="v" id="bv"></div>
  <canvas id="led" height="60" aria-hidden="true"></canvas>
  <div class="s" id="bs"></div>
</div>

<section id="p-pay" role="tabpanel" aria-labelledby="t-pay">
  <div class="rows" id="payRows"></div>
  <div class="quick" id="payAmt"><span class="q">金額</span></div>
  <div class="acts"><button type="button" class="btn sub" id="payAdd">買い目を足す</button><button type="button" class="btn sub" data-clear="pay">はじめから</button></div>
  <h2 class="wh">夢を見る：有名なレースでいうと</h2>
  <div class="lg" id="guide"></div>
</section>

<section id="p-what" role="tabpanel" aria-labelledby="t-what" hidden>
  <div class="bud"><label>賭けた金額<span class="in"><input type="text" inputmode="numeric" id="whatAmt" autocomplete="off">円</span></label></div>
  <div class="quick" id="whatQ"><span class="q">金額</span></div>
  <h2 class="wh">G1で、賭けた馬が来たら？</h2>
  <div class="when" role="group" aria-label="過去かこれからか"><button type="button" id="w-past" aria-pressed="true">過去のG1</button><button type="button" id="w-next" aria-pressed="false">これからのG1</button></div>
  <div id="pastBox">
    <select class="race" id="race" aria-label="過去のG1"></select>
    <div class="bets" id="bets" role="group" aria-label="券種"></div>
    <p class="how" id="how"></p>
    <div class="hs" id="arima"></div>
    <div class="quick" id="comboQ"></div>
  </div>
  <div id="nextBox" hidden>
    <select class="race" id="next" aria-label="向こう1か月のG1"></select>
    <p class="how" id="nextInfo"></p>
    <div class="bud" id="nextO"><label>オッズ（馬券を買う画面で見た数字）<span class="in"><input type="text" inputmode="decimal" id="nextOdds" autocomplete="off" placeholder="例 12.5">倍</span></label></div>
    <div class="hs" id="nextH"></div>
  </div>
  <h2 class="wh">あの伝説のレースに賭けていたら？</h2>
  <div class="lg" id="legend"></div>
  <p class="note">オッズと払戻金は主催者（JRA・地方競馬）が発表した確定の値です。自分が買うことで下がるぶんは考えていません。</p>
</section>

<section id="p-roll" role="tabpanel" aria-labelledby="t-roll" hidden>
  <p class="note" style="margin-top:0">当たった払戻金を次のレースに全部つぎ込んだら、いくらになるかを計算します。</p>
  <div class="bud"><label>最初に買う金額<span class="in"><input type="text" inputmode="numeric" id="rollAmt" autocomplete="off">円</span></label></div>
  <div class="rows" id="rollRows"></div>
  <div class="quick" id="rollQuick"><span class="q">例</span></div>
  <div class="acts"><button type="button" class="btn sub" id="rollAdd">レースを足す</button><button type="button" class="btn sub" data-clear="roll">はじめから</button></div>
</section>

<section id="p-split" role="tabpanel" aria-labelledby="t-split" hidden>
  <p class="note" style="margin-top:0">どれが当たっても払戻金がほぼ同じになるように、予算を100円単位で分けます。</p>
  <div class="bud"><label>予算<span class="in"><input type="text" inputmode="numeric" id="splitAmt" autocomplete="off">円</span></label></div>
  <div class="rows" id="splitRows"></div>
  <div class="acts"><button type="button" class="btn sub" id="splitAdd">買い目を足す</button><button type="button" class="btn sub" data-clear="split">はじめから</button></div>
</section>

<p class="warn" id="warn" hidden></p>

<div class="dream" id="dream" hidden>
  <h2 id="dreamT"></h2>
  <ul id="dreamL"></ul>
  <details class="real"><summary>現実を見る</summary><p id="realT" style="margin:6px 0 0"></p></details>
</div>
<div id="shareBox"></div>
<p class="note">オッズは締め切りまで変わるので、実際の払戻金とは違うことがあります。馬券などの投票券を買えるのは20歳からです。</p>
'''

ARTICLE = '''<h2>オッズと払戻金の計算方法</h2>
<p>オッズは「買った金額が何倍になって戻るか」を表す数字です。計算はかけ算だけでできます。</p>
<p><strong>払戻金 ＝ 買った金額 × オッズ</strong></p>
<p>たとえばオッズ4.5倍の馬券を1,000円買って当たると、払戻金は1,000円 × 4.5 ＝ 4,500円です。
この4,500円には<strong>買った1,000円も含まれている</strong>ので、利益は3,500円です。</p>
<table>
<thead><tr><th>オッズ</th><th>100円買ったとき</th><th>1,000円買ったとき</th><th>1万円買ったとき</th></tr></thead>
<tbody>
<tr><td>1.5倍</td><td class="num">150円</td><td class="num">1,500円</td><td class="num">1万5,000円</td></tr>
<tr><td>3.0倍</td><td class="num">300円</td><td class="num">3,000円</td><td class="num">3万円</td></tr>
<tr><td>10倍</td><td class="num">1,000円</td><td class="num">1万円</td><td class="num">10万円</td></tr>
<tr><td>100倍（万馬券）</td><td class="num">1万円</td><td class="num">10万円</td><td class="num">100万円</td></tr>
<tr><td>1,000倍</td><td class="num">10万円</td><td class="num">100万円</td><td class="num">1,000万円</td></tr>
<tr><td>1万倍</td><td class="num">100万円</td><td class="num">1,000万円</td><td class="num">1億円</td></tr>
</tbody>
</table>
<p>払戻金は100円あたりの金額で発表されます。「払戻金 450円」なら4.5倍という意味です。</p>

<h2>万馬券・100万馬券ってどれくらい？</h2>
<p>100円が1万円以上になるのが万馬券です。その上は払戻金に合わせて「10万馬券」「100万馬券」と呼ばれます。有名なレースでいうと、このくらいです。</p>
<table>
<thead><tr><th>呼び方</th><th>有名なレースの例</th><th>オッズ</th><th>100円なら</th></tr></thead>
<tbody>
<tr><td>約5倍</td><td>1990年 有馬記念<br>オグリキャップの単勝</td><td class="num">5.5倍</td><td class="num">550円</td></tr>
<tr><td>約10倍</td><td>1993年 有馬記念<br>トウカイテイオーの単勝</td><td class="num">9.4倍</td><td class="num">940円</td></tr>
<tr><td>万馬券</td><td>1991年 有馬記念<br>ダイユウサクの単勝</td><td class="num">137.9倍</td><td class="num">1万3,790円</td></tr>
<tr><td>10万馬券</td><td>2009年 エリザベス女王杯<br>クィーンスプマンテとテイエムプリキュアの馬連</td><td class="num">1,020.3倍</td><td class="num">10万2,030円</td></tr>
<tr><td>100万馬券</td><td>2012年 天皇賞（春）<br>ビートブラックが勝ったときの三連単</td><td class="num">14,525.2倍</td><td class="num">145万2,520円</td></tr>
<tr><td>1000万馬券</td><td>2015年 ヴィクトリアマイル<br>ストレイトガールが勝ったときの三連単</td><td class="num">207,058.1倍</td><td class="num">2,070万5,810円</td></tr>
<tr><td>JRA史上最高</td><td>2026年 小倉6レース<br>カシノリアーナが勝ったときの三連単</td><td class="num">583,670.6倍</td><td class="num">5,836万7,060円</td></tr>
</tbody>
</table>
<p>単勝の万馬券はGIでもめったに出ません。三連単は組み合わせが多いので万馬券も珍しくなく、2023年の有馬記念は2番人気ドウデュースが勝って421.1倍（4万2,110円）でした。</p>

<h2>複勝・ワイドのオッズに幅があるのはなぜ？</h2>
<p>複勝やワイドは当たりが複数あり、どの組み合わせで決まるかによって払戻金が変わります。
そのためオッズが「2.1-3.4」のように幅で表示されます。
このツールでは<strong>「2.1-3.4」とそのまま入れれば</strong>、いちばん低い場合と高い場合の両方を計算します。</p>

<h2>伝説のレースに1,000円賭けていたら</h2>
<p>「もしも」のタブでは、2026年の有馬記念に出た16頭と、人気薄の馬が勝って語り継がれるレースで試せます。1,000円を賭けていたときの払戻金は次のとおりです。</p>
<table>
<thead><tr><th>レース</th><th>勝ち馬</th><th>オッズ</th><th>1,000円なら</th></tr></thead>
<tbody>
<!--LEGEND-->
</tbody>
</table>
<p>オッズはJRAが発表した確定の値です。2026年の有馬記念は1番人気のクロワデュノールが勝ち、単勝は4.0倍でした。2着バステール・3着ダノンデサイルで、三連複は29.0倍、三連単は51.5倍です。いちばん高かった三連単の組み合わせは15万3,702倍で、100円が1,537万200円になる計算でした。
なお、たくさん買うとオッズそのものが下がります。小倉6レースの三連単は当たりが1票だけだったので、実際に1,000円ぶん買っていたら倍率はずっと低くなっていました。</p>

<h2>転がしとは</h2>
<p>当たった払戻金を次のレースに全部つぎ込む買い方です。オッズがかけ算でふくらむので、低いオッズでも連勝すると大きくなります。</p>
<table>
<thead><tr><th>2.0倍を連勝</th><th>100円から</th><th>1万円から</th></tr></thead>
<tbody>
<tr><td>5連勝</td><td class="num">3,200円</td><td class="num">32万円</td></tr>
<tr><td>10連勝</td><td class="num">10万2,400円</td><td class="num">1,024万円</td></tr>
<tr><td>14連勝</td><td class="num">163万8,400円</td><td class="num">1億6,384万円</td></tr>
<tr><td>20連勝</td><td class="num">1億485万7,600円</td><td class="num">104億8,576万円</td></tr>
</tbody>
</table>
<p>100円でも2.0倍を20回続けて当てれば1億円です。ただし<strong>1回でも外れると0円</strong>になります。</p>
<p>実際のレースでも夢はふくらみます。2003年の日本ダービー（ネオユニヴァース 2.6倍）・安田記念（アグネスデジタル 9.4倍）・宝塚記念（ヒシミラクル 16.3倍）の単勝を続けて当てていれば、50万円が1億9,918万6,000円になっていました。</p>

<h2>合成オッズとトリガミ</h2>
<p>同じレースで何点か買ったとき、全体をまとめて1つの馬券とみなしたオッズが<strong>合成オッズ</strong>です。
どれが当たっても払戻金が同じになるように買った場合の倍率で、次の式で求めます。</p>
<p><strong>合成オッズ ＝ 1 ÷（1÷オッズA ＋ 1÷オッズB ＋ …）</strong></p>
<p>3.0倍・6.0倍・12.0倍の3点なら、1 ÷（1/3 ＋ 1/6 ＋ 1/12）＝ 約1.71倍です。1万円を分けて買えば、どれが当たっても約1万7,100円が戻ります。</p>
<p>当たっても買った合計より払戻金が少ないことを<strong>トリガミ</strong>といいます。
合成オッズが1倍を下回る買い方は、どう分けてもトリガミになります。買い目を足すほど合成オッズは下がるので、増やしすぎに注意です。</p>

<h2>払戻率と「現実を見る」の計算</h2>
<p>売り上げのうち払戻金にあてられる割合を払戻率といいます。残りは主催者の運営費などになります。</p>
<table>
<thead><tr><th>種類</th><th>払戻率</th></tr></thead>
<tbody>
<tr><td>JRAの単勝・複勝</td><td class="num">80%</td></tr>
<tr><td>JRAの枠連・馬連・ワイド</td><td class="num">77.5%</td></tr>
<tr><td>JRAの馬単・三連複</td><td class="num">75%</td></tr>
<tr><td>JRAの三連単</td><td class="num">72.5%</td></tr>
<tr><td>JRAのWIN5</td><td class="num">70%</td></tr>
<tr><td>地方競馬</td><td class="num">70〜80%（主催者と券種で違う）</td></tr>
<tr><td>競輪・ボートレース</td><td class="num">約75%</td></tr>
<tr><td>オートレース</td><td class="num">約70%</td></tr>
</tbody>
</table>
<p>オッズは人気で決まるので、払戻率をオッズで割るとおおよその当たる確率がわかります。
「現実を見る」では払戻率を75%として、100倍なら75% ÷ 100 ＝ 0.75%（約133回に1回）のように計算しています。</p>

<h2>払戻金に税金はかかる？</h2>
<p>宝くじの当せん金は非課税ですが、<strong>競馬や競輪などの払戻金は課税の対象</strong>です。ふつうは「一時所得」として次のように計算します。</p>
<p><strong>課税の対象 ＝（払戻金 − 当たった投票券の購入額 − 特別控除 最高50万円）÷ 2</strong></p>
<p>たとえば1,000円の馬券が500万円になった場合は（500万円 − 1,000円 − 50万円）÷ 2 ＝ 約225万円が、給料などのほかの所得に足されます。
外れた投票券の購入額は、ふつうは引けません。1年間のほかの一時所得（保険の満期金など）とも合わせて考えます。
申告が必要かどうかは人によって違うので、大きく当たったときは国税庁のサイトや税務署で確かめてください。</p>

<h2>よくある質問</h2>
<!--FAQ-->
'''
FAQ = [
 ("オッズ1.0倍（元返し）とは何ですか？", "当たっても買った金額がそのまま戻るだけの状態です。利益は0円です。人気が集中した馬の複勝などで起こります。"),
 ("万馬券は何倍ですか？", "100円が1万円以上になる馬券のことで、オッズでいうと100倍以上です。10万円以上なら「10万馬券」、100万円以上なら「100万馬券」と呼ばれます。"),
 ("JRAの史上最高の払戻金はいくらですか？", "2026年1月31日の小倉6レース（3歳未勝利）で出た三連単の5,836万7,060円です（100円あたり。2026年12月時点）。1着カシノリアーナ（18番人気）、2着スッサンエア（17番人気）、3着コンフィアンサ（10番人気）の組み合わせで、当たったのは1票だけでした。"),
 ("馬連や三連単でも計算できますか？", "できます。払戻金は券種に関係なく「買った金額×オッズ」なので、単勝・馬連・ワイド・三連複・三連単のどれでも同じように入れてください。"),
 ("計算した金額と実際の払戻金が違うのはなぜですか？", "オッズは締め切りまで変わり続けるためです。確定したオッズを入れれば、実際の払戻金と同じになります。"),
 ("入れた数字はどこかに送られますか？", "送られません。計算はすべてブラウザの中で行っています。"),
]
def man(n):
    a, b = divmod(n, 10000); o, a = divmod(a, 10000)
    return (f"{o:,}億" if o else "") + (f"{a:,}万" if a else "") + (f"{b:,}" if b else "") + "円"
LEGEND = json.loads(re.search(r"const LEGEND = (\[.*?\])\.map", open(__file__, encoding="utf-8").read())[1])
def lrow(x):
    tri = isinstance(x[2], str); o = float(x[2].split()[-1]) if tri else x[2]
    return f'<tr><td>{x[0]}</td><td>{x[1]}</td><td class="num">{"三連単 " if tri else ""}{o:,.1f}倍</td><td class="num">{man(round(o * 10) * 100)}</td></tr>'
ARTICLE = ARTICLE.replace("<!--LEGEND-->", "\n".join(map(lrow, LEGEND)))
ARTICLE = ARTICLE.replace("<!--FAQ-->", "\n".join(f"<h3>{q}</h3>\n<p>{a}</p>" for q, a in FAQ))
LD = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
HEAD = '<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False) + '</script>'
HEAD += '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=DotGothic16&display=swap" rel="stylesheet">'

RACES = open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../../odds/races.json")).read().strip().replace("</", "<\\/")
PLAN = open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../../odds/schedule.json")).read().strip().replace("</", "<\\/")

SCRIPT = r'''
(() => {
const $ = id => document.getElementById(id);
const MAX_ODDS = 1e7, MAX_AMT = 1e8, MAX_YEN = 9e15, MAX_ROWS = 20;
const RATE = 0.75;   /* 「現実を見る」で使う払戻率 */
/* 全角・カンマ・「倍」「円」・いろいろな横棒を受け付ける */
const norm = s => String(s).normalize("NFKC").replace(/[,\s倍円]/g, "").replace(/[\u2010-\u2015\u2212\u301c\u30fc~]/g, "-");
/* オッズ → 100円あたりの払戻金 [低い, 高い]（10円未満は切り捨て）。読めなければ null、空なら undefined */
function readOdds(s) {
  s = norm(s); if (!s) return undefined;
  if (!/^\d+(\.\d+)?(-\d+(\.\d+)?)?$/.test(s)) return null;
  const v = s.split("-").map(x => Math.floor(Math.round(Number(x) * 1000) / 100 + 1e-9) * 10);
  if (v.some(x => x < 100 || x > MAX_ODDS * 100)) return null;
  if (v.length === 1) v.push(v[0]);
  return v[0] <= v[1] ? v : [v[1], v[0]];
}
/* 金額。「1万」「5000万」も読む。100円単位に切り捨てる */
function readAmt(s) {
  s = norm(s); if (!s) return undefined;
  const m = s.match(/^(\d+(?:\.\d+)?)(億|万|千)?$/); if (!m) return null;
  const raw = Math.round(Number(m[1]) * ({ "億": 1e8, "万": 1e4, "千": 1e3 }[m[2]] || 1));
  if (raw < 100 || raw > MAX_AMT) return null;
  return Math.floor(raw / 100) * 100;
}
function yen(n) {
  if (n < 0) return "−" + yen(-n);
  if (n < 10000) return n.toLocaleString() + "円";
  const u = [[1e12, "兆"], [1e8, "億"], [1e4, "万"]]; let o = "";
  for (const [k, t] of u) { const q = Math.floor(n / k); if (q) { o += q.toLocaleString() + t; n -= q * k; } }
  return o + (n ? n.toLocaleString() : "") + "円";
}
const num = n => yen(n).slice(0, -1);
const span = (a, b) => a === b ? yen(a) : yen(a) + "〜" + yen(b);
/* 掲示板に出す金額：1億円以上は大きい2つの単位だけにする（億は万まで、兆は億まで。四捨五入） */
const unitOf = n => n >= 1e12 ? 1e8 : n >= 1e8 ? 1e4 : 1;
const short = r => { const f = n => { const u = unitOf(n); return Math.round(n / u) * u; }; return span(f(r.lo), f(r.hi)); };
const about = r => { const t = short(r); return t === span(r.lo, r.hi) ? t : "約" + t; };   /* 共有する文章用 */

/* JRA発表の確定オッズ・払戻金（2026-12-27に確認）。*/
/* 「もしも」のレース。過去は odds/races.json（新しい順。h は馬番順の [馬名, 単勝, 着順]）、これからは odds/schedule.json（出走馬が決まったら h に馬番順で馬名を足す） */
const RACES = __RACES__, LIVE = RACES;
const PLAN = __PLAN__;
const race = () => LIVE.find(r => r.id === S.race) || LIVE[0];
const dpick = r => r.d ?? r.h.reduce((b, h, i) => h[1] > r.h[b][1] ? i : b, 0);   /* 最初に選んでおく馬。決めていなければいちばん人気が無かった馬 */
/* 券種：[名前, 選ぶ頭数, 着順どおりか]。単勝のほかのオッズは odds/<レースのid>.json（scripts/odds_jra.py・odds_nar.py が作る） */
const BET = { tan: ["単勝", 1], uren: ["馬連", 2], utan: ["馬単", 2, 1], wide: ["ワイド", 2], fuku3: ["三連複", 3], tan3: ["三連単", 3, 1] };
const AOS = {}; let aoWait = null, aoErr = false;
const combo = (n, k, ord, from = 0) => { if (!k) return [[]]; const r = []; for (let i = ord ? 0 : from; i < n; i++) for (const t of combo(n, k - 1, ord, i + 1)) if (!t.includes(i)) r.push([i, ...t]); return r; };
function loadAO() {
  const id = race().id; if (AOS[id] || aoWait === id) return;
  aoErr = false; aoWait = id;
  fetch(`/odds/${id}.json`).then(r => { if (!r.ok) throw 0; return r.json(); }).then(d => {
    const o = {}; for (const k in BET) if (d[k]) { const c = combo(d.n, BET[k][1], BET[k][2]); o[k] = { list: c, od: d[k], at: new Map(c.map((x, i) => [x.join(), i])) }; } AOS[id] = o;
  }).catch(() => { aoErr = true; }).finally(() => { if (aoWait === id) aoWait = null; if (S.mode === "what") calc(); });
}
/* 「万馬券」などの目安になる有名なレース（JRA公式の払戻金） */
const GUIDE = [["約5倍", "1990年 有馬記念", "オグリキャップの単勝", 5.5], ["約10倍", "1993年 有馬記念", "トウカイテイオーの単勝", 9.4], ["万馬券", "1991年 有馬記念", "ダイユウサクの単勝", 137.9], ["10万馬券", "2009年 エリザベス女王杯", "クィーンスプマンテとテイエムプリキュアの馬連", 1020.3], ["100万馬券", "2012年 天皇賞（春）", "ビートブラックが勝ったときの三連単", 14525.2], ["1000万馬券", "2015年 ヴィクトリアマイル", "ストレイトガールが勝ったときの三連単", 207058.1], ["JRA史上最高", "2026年 小倉6レース", "カシノリアーナが勝ったときの三連単", 583670.6]];
const LEGEND = [["1989年 エリザベス女王杯", "サンドピアリス", 430.6, "20番人気からの大逆転。GIの単勝では今も最高記録"], ["1990年 有馬記念", "オグリキャップ", 5.5, "引退レースを4番人気で勝利"], ["1991年 有馬記念", "ダイユウサク", 137.9, "14番人気が1番人気メジロマックイーンを破ってレコード勝ち"], ["1993年 有馬記念", "トウカイテイオー", 9.4, "364日ぶりのレースで復活の勝利"], ["2000年 スプリンターズS", "ダイタクヤマト", 257.5, "16番人気での勝利。1番人気アグネスワールドを破る大波乱"], ["2003年 天皇賞（春）", "ヒシミラクル", 16.1, "7番人気が1番人気ダイタクバートラムを破って勝利"], ["2003年 宝塚記念", "ヒシミラクル", 16.3, "6番人気。単勝に1,222万円を賭けた人がいて話題になったレース"], ["2007年 有馬記念", "マツリダゴッホ", "三連単 8008.8", "9番人気が勝ち、2着ダイワスカーレット・3着ダイワメジャー"], ["2009年 エリザベス女王杯", "クィーンスプマンテ", "三連単 15457.6", "11番人気クィーンスプマンテと12番人気テイエムプリキュアが1着・2着。3着が1番人気ブエナビスタ"], ["2012年 天皇賞（春）", "ビートブラック", 159.6, "14番人気が4馬身差の圧勝"], ["2014年 フェブラリーS", "コパノリッキー", 272.1, "16番人気での勝利"], ["2015年 ヴィクトリアマイル", "ストレイトガール", "三連単 207058.1", "2着は12番人気ケイアイエレガント、3着は18番人気ミナレット。当時のGI史上最高の払戻金"], ["2026年 小倉6レース（3歳未勝利）", "カシノリアーナ", "三連単 583670.6", "JRA史上最高の払戻金。1着カシノリアーナ（18番人気）・2着スッサンエア（17番人気）・3着コンフィアンサ（10番人気）で、当たりは1票だけ"], ["2025年 東京大賞典", "ディクテオン", 77.3, "大井の7番人気が1番人気ミッキーファイトをクビ差で破る"]].map(x => ({ race: x[0], name: x[1], o: parseFloat(String(x[2]).replace(/^\D+/, "")), tri: typeof x[2] === "string", note: x[3] }));

/* 状態。同じブラウザなら続きから使える */
const INIT = () => ({ mode: "pay", pay: [{ o: "", a: "1000" }], whatAmt: "1000", race: LIVE[0].id, what: "a" + dpick(LIVE[0]), bet: "tan", pk: [dpick(LIVE[0])], when: "past", next: "", nh: -1, no: "", rollAmt: "100", roll: ["", ""], splitAmt: "10000", split: ["", ""] });
const KEY = "td-odds"; let S = INIT();
try { const s = JSON.parse(localStorage.getItem(KEY) || "null"); if (s && Array.isArray(s.pay) && s.pay.length && Array.isArray(s.roll) && Array.isArray(s.split)) S = Object.assign(S, s); if (!s.race) S.race = "arima-2026"; if (race().id !== S.race || !BET[S.bet] || !Array.isArray(S.pk) || !S.pk.every(i => race().h[i]) || (S.what[0] === "a" && !race().h[S.what.slice(1)])) { S.race = race().id; S.bet = "tan"; S.pk = [dpick(race())]; if (S.what[0] !== "l") S.what = "a" + S.pk[0]; } } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };

/* 入力欄を作る。計算のたびに作り直すとカーソルが飛ぶので、行の増減のときだけ */
const inp = (label, unit, cls, ph) => `<label>${label}<span class="in"><input type="text" inputmode="${cls === "o" ? "text" : "numeric"}" class="${cls}" autocomplete="off" placeholder="${ph}">${unit}</span></label>`;
function drawRows() {
  $("payRows").innerHTML = S.pay.map(() => `<div class="r">${inp("オッズ", "倍", "o", "例 4.5")}${inp("買った金額", "円", "a", "例 1000")}<button type="button" class="del" aria-label="この買い目を消す">×</button><div class="out"></div></div>`).join("");
  $("rollRows").innerHTML = S.roll.map((_, i) => `<div class="r two"><span class="no">${i + 1}戦目</span>${inp("オッズ", "倍", "o", "例 2.0")}<button type="button" class="del" aria-label="このレースを消す">×</button><div class="out"></div></div>`).join("");
  $("splitRows").innerHTML = S.split.map((_, i) => `<div class="r two"><span class="no">${i + 1}</span>${inp("オッズ", "倍", "o", "例 6.0")}<button type="button" class="del" aria-label="この買い目を消す">×</button><div class="out"></div></div>`).join("");
  [...$("payRows").children].forEach((el, i) => {
    el.querySelector(".o").value = S.pay[i].o; el.querySelector(".a").value = S.pay[i].a;
    el.querySelector(".o").oninput = e => { S.pay[i].o = e.target.value; calc(); };
    el.querySelector(".a").oninput = e => { S.pay[i].a = e.target.value; calc(); };
    el.querySelector(".del").disabled = S.pay.length < 2;
    el.querySelector(".del").onclick = () => { S.pay.splice(i, 1); drawRows(); calc(); };
  });
  for (const k of ["roll", "split"]) [...$(k + "Rows").children].forEach((el, i) => {
    el.querySelector(".o").value = S[k][i];
    el.querySelector(".o").oninput = e => { S[k][i] = e.target.value; calc(); };
    el.querySelector(".del").disabled = S[k].length < 2;
    el.querySelector(".del").onclick = () => { S[k].splice(i, 1); drawRows(); calc(); };
  });
  $("rollAmt").value = S.rollAmt; $("splitAmt").value = S.splitAmt;
  payLabel(); $("payAdd").disabled = S.pay.length >= MAX_ROWS; $("rollAdd").disabled = S.roll.length >= MAX_ROWS; $("splitAdd").disabled = S.split.length >= MAX_ROWS;
}

/* それぞれの計算 → { k, lo, hi, cost, s:補足のHTML, prob:当たる確率の目安, bad:読めない入力がある, cut:100円未満を切り捨てた } */
const sp = (...a) => a.filter(Boolean).map(x => `<span>${x}</span>`).join("");   /* まとまりごとに折り返す */
const profit = (p, cost) => `<b class="${p < cost ? "m" : ""}">${p > cost ? "＋" : ""}${yen(p - cost)}</b>`;
function cutOf(s) { const a = readAmt(s); return a != null && Math.round(Number(norm(s))) !== a && /^\d+$/.test(norm(s)); }
function pay() {
  const R = S.pay.map(r => ({ o: readOdds(r.o), a: readAmt(r.a) })), ok = R.filter(r => r.o && r.a);
  const bad = R.some(r => r.o === null || r.a === null), cost = R.reduce((t, r) => t + (r.a || 0), 0);
  let best = null, prob = 0;
  [...$("payRows").children].forEach((el, i) => {
    const { o, a } = R[i], out = el.querySelector(".out");
    if (!o || !a) { out.textContent = ""; return; }
    const lo = o[0] * a / 100, hi = o[1] * a / 100;
    prob += RATE * 100 / ((o[0] + o[1]) / 2);
    if (!best || hi > best.hi) best = { lo, hi, a };
    out.innerHTML = R.length > 1 ? `当たると <b>${span(lo, hi)}</b>${hi < cost ? '<span class="tag">トリガミ</span>' : ""}` : "";
  });
  const res = { bad, cut: S.pay.some(r => cutOf(r.a)), cost };
  if (!best) return Object.assign(res, { k: "当たったときの払戻金" });
  const multi = ok.length > 1;
  const syn = multi && ok.every(r => r.o[0] === r.o[1]) ? "合成オッズ " + (1 / ok.reduce((t, r) => t + 100 / r.o[0], 0)).toFixed(2) + "倍" : "";
  return Object.assign(res, { k: multi ? "いちばん高いのが当たったとき" : "当たったときの払戻金", lo: best.lo, hi: best.hi, win: best.a, prob: Math.min(prob, 1),
    s: best.lo === best.hi ? sp(`買った合計 ${yen(cost)}`, `利益 ${profit(best.hi, cost)}`, syn) : sp(`買った合計 ${yen(cost)}`, `利益 ${profit(best.lo, cost)}〜${profit(best.hi, cost)}`) });
}
/* 有馬記念の馬連〜三連単。上位3頭（着順）と、選んだ馬を比べる */
const top3 = () => [1, 2, 3].map(n => race().h.findIndex(h => h[2] === n));
/* ワイドは幅のあるオッズなので、的中した組は発表の払戻金（races.json の wide）を使う */
function hitOf(bet, pk) { const TOP3 = top3();
  const [, n, ord] = BET[bet]; return ord ? pk.every((x, i) => TOP3[i] === x) : pk.every(x => TOP3.slice(0, bet === "uren" ? 2 : 3).includes(x)); }
/* 地方競馬のオッズは表示に上限がある（馬連・馬単・ワイドは9,999.9倍、三連複・三連単は999,999.9倍）。その値は「1万倍以上」「100万倍以上」と書き、その倍率で計算する */
const CAP = { uren: 9999.9, utan: 9999.9, wide: 9999.9, fuku3: 999999.9, tan3: 999999.9 };
function multi(a, res) {
  const [name, n, ord] = BET[S.bet], pk = S.pk.slice(0, n), H = race().h, nm = pk.map(i => H[i][0]), TOP3 = top3(), AO = AOS[race().id];
  res.k = `${race().name}　${name}` + (nm.length ? "　" + nm.map((x, i) => x + (i < nm.length - 1 ? (ord ? "→" : "・") : "")).join("　") : "");
  if (pk.length < n) return Object.assign(res, { hint: `あと${n - pk.length}頭えらんでください` });
  if (!AO) { loadAO(); return Object.assign(res, aoErr ? { hint: "オッズを読み込めませんでした", msg: "オッズを読み込めませんでした。通信を確かめて、もう一度馬を選んでください。" } : { hint: "オッズを読み込んでいます" }); }
  if (!a) return res;
  const D = AO[S.bet], key = (ord ? pk : pk.slice().sort((x, y) => x - y)).join(), v = (S.bet === "wide" && race().wide[key]) || D.od[D.at.get(key)], o = [].concat(v), cap = o[o.length - 1] === CAP[S.bet]; if (cap) o.forEach((x, i) => { if (x === CAP[S.bet]) o[i] = Math.round(x); });
  const q = o.map(x => Math.round(x * 100) * a / 100);
  if (!o[0]) return Object.assign(res, { hint: "この組み合わせは発売されていません" });
  const lo = q[0], hi = q[q.length - 1], f = x => x.toLocaleString(undefined, { minimumFractionDigits: 1 }), hit = hitOf(S.bet, pk);
  return Object.assign(res, { lo, hi, win: a, hit, cap, msg: cap ? `オッズの表示は${f(CAP[S.bet])}倍までなので、本当の倍率は分かりません。払戻金はこの金額以上です。` : "", prob: Math.min(1, RATE / ((o[0] + o[o.length - 1]) / 2)), s: sp(`${name} ${cap && o.length === 1 ? num(o[0]) + "倍以上" : o.map(f).join("〜") + "倍" + (cap ? "以上" : "")}を${yen(a)}`, `利益 ${lo === hi ? profit(hi, a) : profit(lo, a) + "〜" + profit(hi, a)}`, hit ? "本当に当たりでした！" : `実際は${TOP3.slice(0, S.bet === "uren" || S.bet === "utan" ? 2 : 3).map((i, r) => `${r + 1}着${H[i][0]}`).join(" ")}`) });
}
function drawBets() {
  const [, n, ord] = BET[S.bet], on = S.what[0] === "a" || S.what === "m", tan = S.bet === "tan";
  document.querySelectorAll("#bets button").forEach(b => b.setAttribute("aria-pressed", b.dataset.b === S.bet));
  $("how").textContent = { tan: "1着になる馬を選びます。", uren: "1着と2着に入る2頭を選びます（順番は問いません）。", utan: "1着・2着の順に2頭を選びます。", wide: "3着までに入る2頭を選びます（順番は問いません）。", fuku3: "3着までに入る3頭を選びます（順番は問いません）。", tan3: "1着・2着・3着の順に3頭を選びます。" }[S.bet] + (tan ? "" : "馬名についている倍率は単勝です。");
  { const q = $("comboQ").querySelectorAll("button"); if (q.length) { q[0].textContent = tan ? "勝った馬" : "実際の当たり"; q[4].hidden = tan; } }   /* 単勝は選び直しが要らない */
  document.querySelectorAll("#arima button").forEach((b, i) => {
    const q = on && !tan ? S.pk.indexOf(i) : -1;
    b.setAttribute("aria-pressed", tan ? S.what === "a" + i : q >= 0);
    b.firstChild.innerHTML = (q >= 0 ? `<span class="pk">${ord ? q + 1 + "着" : "選択"}</span>` : "") + race().h[i][0];
  });
  $("race").value = race().id;
  document.querySelectorAll("#legend button").forEach(b => b.setAttribute("aria-pressed", b.dataset.k === S.what));
}
/* これからのG1：日本時間の今日から1か月先まで。結果が入ったレース（races.json にある名前）は出さない */
const TODAY = new Date(Date.now() + 324e5).toISOString().slice(0, 10), LIMIT = (d => { d.setUTCMonth(d.getUTCMonth() + 1); return d.toISOString().slice(0, 10); })(new Date(TODAY + "T00:00:00Z"));
const AHEAD = PLAN.filter(r => r.date >= TODAY && !RACES.some(x => x.name === r.name)), NEXT = AHEAD.filter(r => r.date <= LIMIT);
const nextRace = () => NEXT.find(r => r.name === S.next) || NEXT[0];
const dayOf = r => { const d = new Date(r.date + "T00:00:00Z"); return `${d.getUTCMonth() + 1}月${d.getUTCDate()}日（${"日月火水木金土"[d.getUTCDay()]}）`; };
function drawNext() {
  const r = nextRace(), on = S.what === "n"; $("next").hidden = $("nextO").hidden = $("nextH").hidden = !r;
  if (!r) { $("nextInfo").textContent = "向こう1か月にG1はありません。" + (AHEAD[0] ? `次は${dayOf(AHEAD[0])}の${AHEAD[0].name}（${AHEAD[0].place}）です。` : ""); return; }
  $("next").value = r.name;
  $("nextInfo").textContent = `${dayOf(r)}${r.time ? r.time + "発走" : ""}・${r.place}競馬場。` + (r.h ? "馬を選んでオッズを入れると、勝ったときの金額が出ます。" : "オッズを入れると、当たったときの金額が出ます。出走馬は決まりしだい入れます。");
  document.querySelectorAll("#nextH button").forEach((b, i) => b.setAttribute("aria-pressed", on && S.nh === i));
}
function drawNextHorses() { const r = nextRace(); $("nextH").innerHTML = r && r.h ? r.h.map((h, i) => `<button type="button" aria-pressed="false"><span>${i + 1}　${h}</span></button>`).join("") : "";
  document.querySelectorAll("#nextH button").forEach((b, i) => b.onclick = () => { S.what = "n"; S.nh = S.nh === i ? -1 : i; calc(); if (!readOdds(S.no)) $("nextOdds").focus(); else toBoard(); }); }
function upcoming(a, res) {
  const r = nextRace(), h = r && r.h && r.h[S.nh], o = readOdds(S.no);
  if (!r) return Object.assign(res, { k: "これからのG1", hint: "向こう1か月にG1はありません" });
  res.k = `${r.name}　${h ? h + "が勝ったら" : "当たったら"}`; res.bad = res.bad || o === null;
  if (!o || !a) return Object.assign(res, { hint: o ? "金額を入れると計算します" : "オッズを入れると計算します" });
  const lo = o[0] * a / 100, hi = o[1] * a / 100;
  return Object.assign(res, { lo, hi, win: a, prob: Math.min(1, RATE * 200 / (o[0] + o[1])), s: sp(`${(o[0] / 100).toLocaleString(undefined, { minimumFractionDigits: 1 })}${hi > lo ? "〜" + (o[1] / 100).toLocaleString(undefined, { minimumFractionDigits: 1 }) : ""}倍を${yen(a)}`, `利益 ${lo === hi ? profit(hi, a) : profit(lo, a) + "〜" + profit(hi, a)}`, `${dayOf(r)}${r.time ? r.time + "発走" : ""}`) });
}
function what() {
  const a = readAmt(S.whatAmt), k = S.what[0], i = Number(S.what.slice(1)), L = k === "l" ? LEGEND[i] : null, H = L ? null : race().h[i] || race().h[0];
  drawBets(); drawNext();
  const nx = S.when === "next"; $("w-past").setAttribute("aria-pressed", !nx); $("w-next").setAttribute("aria-pressed", nx); $("pastBox").hidden = nx; $("nextBox").hidden = !nx;
  const res = { bad: a === null, cut: cutOf(S.whatAmt), cost: a || 0, k: L ? `${L.race}　${L.name}` : `${race().name}　${H[0]}が勝っていたら` };
  if (k === "m") return multi(a, res);
  if (k === "n") return upcoming(a, res);
  if (!a) return res;
  const o = L ? L.o : H[1], p = Math.round(o * 100) * a / 100;
  return Object.assign(res, { lo: p, hi: p, win: a, prob: Math.min(1, RATE / o), s: sp(`${L && L.tri ? "三連単" : "単勝"} ${o.toLocaleString(undefined, { minimumFractionDigits: 1 })}倍を${yen(a)}`, `利益 ${profit(p, a)}`, L ? "" : H[2] === 1 ? "本当に勝ちました！" : H[2] ? `実際は${H[2]}着でした` : "実際は完走していません") });
}
function roll() {
  const a0 = readAmt(S.rollAmt), O = S.roll.map(readOdds), bad = a0 === null || O.some(o => o === null);
  let lo = a0, hi = a0, n = 0, prob = 1, over = false, lnSum = 0;
  [...$("rollRows").children].forEach((el, i) => {
    const out = el.querySelector(".out"), o = O[i]; out.textContent = "";
    if (!a0 || !o || over) return;
    /* 100円単位でしか買えないので、100円未満は手元に残して次の資金に足す */
    const step = (m, r) => { const bet = Math.floor(m / 100) * 100; return bet / 100 * r + m - bet; };
    const l2 = step(lo, o[0]), h2 = step(hi, o[1]);
    if (h2 > MAX_YEN) { over = true; out.textContent = "金額が大きすぎて計算できません"; return; }
    [lo, hi] = [l2, h2]; n++;
    prob *= Math.min(1, RATE * 100 / ((o[0] + o[1]) / 2)); lnSum += Math.log((o[0] + o[1]) / 200);
    out.innerHTML = `${n}連勝で <b>${span(lo, hi)}</b>`;
  });
  const res = { bad, over, cut: cutOf(S.rollAmt), cost: a0 || 0 };
  if (!n) return Object.assign(res, { k: "全部当たったとき" });
  let more = "";
  const avg = lnSum / n;
  if (hi < 1e8 && avg > 0.0005) { const m = Math.ceil(Math.log(1e8 / ((lo + hi) / 2)) / avg); if (m > 0 && m <= 200) more = `この調子ならあと${m}連勝で1億円`; }
  return Object.assign(res, { k: n + "連勝したとき", lo, hi, prob, s: sp(`最初の${yen(a0)}から ${profit(hi, a0)}`, more) });
}
function split() {
  const B = readAmt(S.splitAmt), O = S.split.map(readOdds), bad = B === null || O.some(o => o === null);
  const els = [...$("splitRows").children]; els.forEach(el => el.querySelector(".out").textContent = "");
  const ix = O.map((o, i) => o ? i : -1).filter(i => i >= 0), res = { bad, cut: cutOf(S.splitAmt), cost: B || 0, k: "どれが当たっても戻る金額" };
  if (!B || !ix.length) return res;
  const units = B / 100;
  if (units < ix.length) return Object.assign(res, { msg: `${ix.length}点買うには${yen(ix.length * 100)}以上の予算が必要です。` });
  const od = i => O[i][0], inv = ix.reduce((t, i) => t + 1 / od(i), 0);   /* 幅のあるオッズは低いほうで考える */
  /* いちばん低い払戻金ができるだけ高くなるように分ける：全員がt円以上になる口数の合計が予算に収まる最大のtを探し、余りは低い所から足す */
  const need = t => ix.map(i => Math.max(1, Math.ceil(t / od(i)))), sum = a => a.reduce((x, y) => x + y, 0);
  let tl = 0, th = Math.ceil(units / inv) + 1;
  while (th - tl > 1) { const t = Math.floor((tl + th) / 2); if (sum(need(t)) <= units) tl = t; else th = t; }
  const u = {}; need(tl).forEach((v, j) => u[ix[j]] = v);
  for (let left = units - sum(need(tl)); left > 0; left--) u[ix.reduce((a, b) => u[a] * od(a) <= u[b] * od(b) ? a : b)]++;
  const P = ix.map(i => u[i] * od(i));
  ix.forEach((i, j) => els[i].querySelector(".out").innerHTML = `<b>${yen(u[i] * 100)}</b> 買う → 当たると ${yen(P[j])}${P[j] < B ? '<span class="tag">トリガミ</span>' : ""}`);
  const lo = Math.min(...P), hi = Math.max(...P);
  return Object.assign(res, { lo, hi, prob: Math.min(1, RATE * 100 * inv), s: sp(`合成オッズ ${(1 / inv / 100).toFixed(2)}倍`, `利益 ${lo === hi ? profit(lo, B) : profit(lo, B) + "〜" + profit(hi, B)}`) });
}

/* 当たったお金で何ができるか（値段は目安） */
const WISH = [[390, "うどん", "杯"], [500, "牛丼", "杯"], [5000, "焼肉食べ放題", "回"], [20000, "高級メロン", "個"], [50000, "回らない寿司", "回"], [200000, "ゲーム機を全部そろえる", ""], [500000, "オーダーメイドのスーツ", "着"], [1500000, "軽自動車", "台"], [5000000, "ファーストクラスで世界一周", "回"], [15000000, "高級SUV", "台"], [35000000, "スーパーカー", "台"], [80000000, "都内の新築一戸建て", "軒"], [300000000, "都心のタワマン最上階", "戸"], [5000000000, "プライベートジェット", "機"]];
function dream(r) {
  const n = r.hi, box = $("dream");
  box.hidden = !n; if (!n) return;
  const L = [], can = WISH.filter(w => w[0] <= n);
  if (n >= 100000) { const m = Math.floor(n / 10000), cm = m / 100; L.push(`1万円札で${num(m)}枚${cm >= 1 ? `。重ねると約${cm >= 100000 ? Math.round(cm / 100000).toLocaleString() + "km" : cm >= 100 ? (cm / 100).toFixed(1).replace(/\.0$/, "") + "m" : (Math.round(cm * 10) / 10) + "cm"}` : ""}`); }
  if (can.length) {
    const top = can[can.length - 1], c = Math.floor(n / top[0]);
    L.push(top[2] ? `${top[1]}${num(c)}${top[2]}ぶん` : top[1]);
    if (can.length > 3) { const w = can[1]; L.push(`${w[1]}なら${num(Math.floor(n / w[0]))}${w[2]}。毎日食べても${(d => d >= 365 ? num(Math.floor(d / 365)) + "年" : d + "日")(Math.floor(n / w[0]))}もちます`); }
  } else L.push("うどん1杯まであと" + yen(390 - n));
  $("dreamT").textContent = yen(n) + "あれば";
  $("dreamL").innerHTML = L.map(x => `<li>${x}</li>`).join("");
  const p = r.prob, inv = 1 / p, taxable = Math.floor((n - (r.win || r.cost) - 500000) / 2);
  $("realT").textContent = `当たる確率の目安は${p >= 0.0001 ? "約" + (p * 100).toFixed(p >= 0.1 ? 0 : p >= 0.01 ? 1 : 2) + "%" : "0.01%未満"}で、${inv < 1.05 ? "ほぼ毎回" : "約" + (inv < 10 ? inv.toFixed(1).replace(/\.0$/, "") : inv < 1e8 ? yen(Math.round(inv)).slice(0, -1) : yen(Number(inv.toPrecision(2))).slice(0, -1)) + "回に1回"}です（払戻率75%として計算）。`
    + (S.mode !== "roll" && taxable > 0 ? `税金もかかります。一時所得として約${yen(Math.floor(taxable / 1000) * 1000)}が、ほかの所得に足されます。` : "")
    + (S.mode === "roll" && n - r.cost > 500000 ? "利益が大きいと税金（一時所得）もかかります。" : "");
}

/* 電光掲示板。字の形は DotGothic16（SIL Open Font License 1.1、The DotGothic16 Project Authors）から取った16段のドット。円・万・億・兆は小さく描いた自作 */
const DOT = {"0":[8,"0 38 44 82 82 82 82 82 82 82 82 82 44 38 0 0"],"1":[8,"0 38 8 8 8 8 8 8 8 8 8 8 8 8 0 0"],"2":[8,"0 38 44 82 82 82 4 8 30 40 80 80 80 fe 0 0"],"3":[8,"0 38 44 82 82 2 4 38 4 2 82 82 44 38 0 0"],"4":[8,"0 2 6 6 a a 12 12 22 22 42 ff 2 2 0 0"],"5":[8,"0 fc 80 80 80 80 b8 c4 82 2 2 82 44 38 0 0"],"6":[8,"0 38 44 82 82 80 b8 c4 82 82 82 82 44 38 0 0"],"7":[8,"0 fe 2 4 4 8 8 8 10 10 10 20 20 20 0 0"],"8":[8,"0 38 44 82 82 82 44 38 44 82 82 82 44 38 0 0"],"9":[8,"0 38 44 82 82 82 82 82 46 3a 2 82 44 38 0 0"],",":[4,"0 0 0 0 0 0 0 0 0 0 0 6 6 2 4 0"],"円":[9,"0 0 0 0 0 0 fe 92 92 fe 82 82 82 86 0 0"],"万":[10,"0 0 0 0 0 0 1fe 40 40 7c 44 44 84 118 0 0"],"億":[13,"0 0 0 210 2fe 444 5fe cf8 488 4f8 488 4f8 54a 532 0 0"],"兆":[13,"0 0 0 0 120 924 528 330 120 330 528 924 222 43e 0 0"],"〜":[16,"0 0 0 0 0 0 1c02 2302 40c4 4038 0 0 0 0 0 0"],"―":[16,"0 0 0 0 0 0 0 0 0 ffff 0 0 0 0 0 0"]};
const GL = {}; for (const c in DOT) { const [w, h] = DOT[c]; GL[c] = { w, r: h.split(" ").map(x => parseInt(x, 16).toString(2).padStart(w, "0")) }; }
const wide = t => [...t].reduce((n, c) => n + (GL[c] ? GL[c].w : 8), 0);
let raf = 0, last = null, now = "―";
/* g に、幅Wで text を描いて高さを返す。layout：粒の大きさを決める文字（数字が回っている間も大きさを変えない） */
function paint(g, W, text, layout, maxCell, onSize) {
  let lines = [layout], tl = [text];
  if (layout.includes("〜")) { const cut = x => { const k = x.indexOf("〜"); return [x.slice(0, k), x.slice(k)]; }; if (W / (wide(layout) + 4) < maxCell * .43) { lines = cut(layout); tl = cut(text); } }
  const cell = Math.min(maxCell, Math.max(1.5, W / (Math.max(...lines.map(wide)) + 4)));
  const cols = Math.floor(W / cell), rows = lines.length * 18 + 2, off = (W - cols * cell) / 2;
  onSize(rows * cell);
  const on = new Set();
  tl.forEach((t, li) => { let x = Math.floor((cols - wide(t)) / 2) + (t.startsWith("〜") ? 0 : 1); for (const c of t) { const d = GL[c]; if (d) d.r.forEach((r, y) => { for (let k = 0; k < d.w; k++) if (r[k] === "1") on.add((y + 2 + li * 18) * 1000 + x + k); }); x += d ? d.w : 8; } });
  const dots = (lit, color, rad) => { g.fillStyle = color; g.beginPath(); for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) if (on.has(y * 1000 + x) === lit) { const cx = off + (x + .5) * cell, cy = (y + .5) * cell; g.moveTo(cx + rad, cy); g.arc(cx, cy, rad, 0, 6.3); } g.fill(); };
  dots(false, "#29231c", cell * .3); dots(true, "#ffae1f", cell * .46);
}
function led(text, layout) {
  const cv = $("led"), W = cv.clientWidth; if (!W) return;
  const dpr = Math.max(2, window.devicePixelRatio || 1), g = cv.getContext("2d");
  paint(g, W, text, layout, 7, h => { cv.width = Math.round(W * dpr); cv.height = Math.round(h * dpr); cv.style.height = h + "px"; g.scale(dpr, dpr); });
}
/* 共有する画像（1200×630）。掲示板をそのまま大きくしたもの */
function card() {
  const r = last; if (!r || !r.hi) return null;
  const W = 1200, H = 630, c = document.createElement("canvas"); c.width = W; c.height = H;
  const g = c.getContext("2d"), txt = (t, y, size, color) => { do { g.font = `400 ${size}px "DotGothic16","Noto Sans JP",sans-serif`; size -= 2; } while (g.measureText(t).width > W - 100 && size > 20); g.fillStyle = color; g.fillText(t, W / 2, y); };
  g.fillStyle = "#101318"; g.fillRect(0, 0, W, H); g.textAlign = "center"; g.textBaseline = "middle";
  const subs = r.s.split("</span>").map(x => x.replace(/<[^>]+>/g, "")).filter(x => x && !x.startsWith("正確には")), t = short(r);
  txt(r.k.replace(/([・→])　/g, "$1"), 66, 48, "#ffffff");
  g.save(); paint(g, W - 80, t, t, 16, h => { g.translate(40, 285 - h / 2); }); g.restore();
  txt(subs.slice(0, 2).join("　"), 482, 42, "#e6e9ee");
  if (subs[2]) txt(subs[2], 534, 38, "#7CFC9A");
  txt("オッズ計算ツール　tooldock.github.io/odds/", 594, 30, "#c9ced6");
  return c;
}
function count(text) {   /* 数字がばらばらに回って、左から順に止まる */
  cancelAnimationFrame(raf);
  $("bv").textContent = text;
  if (text === now) { led(text, text); return; }
  now = text;
  if (text === "―" || matchMedia("(prefers-reduced-motion: reduce)").matches) { led(text, text); return; }
  const t0 = performance.now(), n = text.length;
  const f = t => { const k = (t - t0) / 600; if (k >= 1) { led(text, text); return; } led([...text].map((c, i) => /\d/.test(c) && k < .25 + .75 * (i + 1) / n ? Math.floor(Math.random() * 10) : c).join(""), text); raf = requestAnimationFrame(f); };
  raf = requestAnimationFrame(f);
}
addEventListener("resize", () => { cancelAnimationFrame(raf); led(now, now); });
let box = null;
function calc() {
  const r = ({ pay, what, roll, split })[S.mode](); last = r;
  $("bk").innerHTML = r.k.split("　").map(x => `<span>${x}</span>`).join("　");
  count(r.hi ? short(r) : "―");
  if (r.hi && !r.cap && short(r) !== span(r.lo, r.hi)) { const x = `<span>正確には${span(r.lo, r.hi)}</span>`; r.s = r.s.includes("<span>利益") ? r.s.replace("<span>利益", x + "<span>利益") : r.s + x; }
  $("bs").innerHTML = r.hi ? r.s : r.hint || (S.mode === "what" && !readAmt(S.whatAmt) || S.mode === "pay" && !S.pay.some(x => readAmt(x.a)) ? "金額を入れると計算します" : "オッズを入れると計算します");
  const w = r.msg || (r.bad ? "読めない数字があります。オッズは1.0倍以上、金額は100円〜1億円で入れてください。" : r.cut ? "投票券は100円単位なので、100円未満は切り捨てて計算しています。" : "");
  $("warn").textContent = w; $("warn").hidden = !w;
  dream(r); save();
  if (window.TDShare) { if (!box) box = TDShare.attach($("shareBox"), text, { image: card }); if (r.hi) box.update(); }
  const sb = $("shareBox").nextElementSibling; if (sb && sb.classList.contains("td-share-result")) sb.style.display = r.hi ? "" : "none";
}
function text() {
  const r = last; if (!r || !r.hi) return "オッズ計算ツール";
  if (S.what === "n" && S.mode === "what") { const n = nextRace(), h = n.h && n.h[S.nh]; return `${n.name}で${h ? h + "が勝ったら" : "当たったら"}、${yen(r.cost)}が${about(r)}に！`; }
  if (S.what === "m" && S.mode === "what") { const [name, , ord] = BET[S.bet], n = S.pk.map(i => race().h[i][0]).join(ord ? "→" : "・"); return r.hit ? `${race().name}の${name}（${n}）は本当に的中。${yen(r.cost)}が${about(r)}！` : `${race().name}で${name}（${n}）が当たっていたら、${yen(r.cost)}が${about(r)}${r.cap ? "以上" : ""}に！`; }
  if (S.mode === "what") { const L = S.what[0] === "l" && LEGEND[Number(S.what.slice(1))]; return L ? `${L.race}の${L.tri ? "三連単" : L.name}に${yen(r.cost)}賭けていたら${about(r)}！` : `${race().name}で${(race().h[Number(S.what.slice(1))] || race().h[0])[0]}が勝っていたら、${yen(r.cost)}が${about(r)}に！`; }
  if (S.mode === "roll") return `${yen(r.cost)}を${r.k.replace("したとき", "")}まで転がすと${about(r)}！`;
  if (S.mode === "split") return `${yen(r.cost)}を${S.split.filter(o => readOdds(o)).length}点に分けると、どれが当たっても${about(r)}！`;
  return `${yen(r.cost)}買って当たれば${about(r)}！`;
}
const TABS = ["pay", "what", "roll", "split"];
function mode(m, focus) {
  S.mode = m;
  for (const k of TABS) { const on = k === m; $("t-" + k).setAttribute("aria-selected", on); $("t-" + k).tabIndex = on ? 0 : -1; $("p-" + k).hidden = !on; if (on && focus) $("t-" + k).focus(); }
  calc();
}
TABS.forEach((k, i, a) => { $("t-" + k).onclick = () => mode(k); $("t-" + k).onkeydown = e => { const d = { ArrowRight: 1, ArrowLeft: 3 }[e.key]; if (d) mode(a[(i + d) % 4], true); }; });
const od = o => o.toLocaleString(undefined, { minimumFractionDigits: 1 }) + "倍";
const toBoard = () => { const t = document.querySelector(".board"); if (t.getBoundingClientRect().top < 0) t.scrollIntoView({ block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }); };
const chip = (box, t, f) => { const b = document.createElement("button"); b.type = "button"; b.textContent = t; b.onclick = f; $(box).append(b); };
/* 金額のボタン：押すたびに足す（上限は1億円）。買い目が2つ以上あるときは、最後に触った買い目に足す */
const ADD = [["＋100円", 100], ["＋500円", 500], ["＋1,000円", 1000], ["＋1万円", 10000], ["＋10万円", 100000]];
const plus = (s, v) => String(Math.min(MAX_AMT, (readAmt(s) || 0) + v));
let payAt = -1;
const payRow = () => payAt >= 0 && payAt < S.pay.length ? payAt : S.pay.length - 1;
const payLabel = () => { $("payAmt").firstElementChild.textContent = S.pay.length > 1 ? `金額（${payRow() + 1}つめの買い目）` : "金額"; };
const setPay = f => () => { const i = payRow(); S.pay[i].a = f(S.pay[i].a); $("payRows").children[i].querySelector(".a").value = S.pay[i].a; calc(); };
ADD.forEach(([t, v]) => chip("payAmt", t, setPay(a => plus(a, v))));
chip("payAmt", "0に戻す", setPay(() => ""));
$("payRows").addEventListener("focusin", e => { const r = e.target.closest(".r"); if (r) { payAt = [...$("payRows").children].indexOf(r); payLabel(); } });
GUIDE.forEach(([t, r, h, o]) => { const b = document.createElement("button"); b.type = "button"; b.innerHTML = `<span>${t}<small>${r}</small></span><i>${od(o)}</i><small>${h}</small>`; b.onclick = () => { S.pay[S.pay.length - 1].o = String(o); drawRows(); calc(); toBoard(); }; $("guide").append(b); });
[["2.0倍を5連勝", "100", Array(5).fill("2.0")], ["2.0倍を20連勝", "100", Array(20).fill("2.0")], ["2003年 ダービー→安田記念→宝塚記念に50万円", "500000", ["2.6", "9.4", "16.3"]]].forEach(([t, a, o]) => chip("rollQuick", t, () => { S.rollAmt = a; S.roll = o.slice(); drawRows(); calc(); }));
$("rollAmt").oninput = e => { S.rollAmt = e.target.value; calc(); };
$("splitAmt").oninput = e => { S.splitAmt = e.target.value; calc(); };
$("payAdd").onclick = () => { payAt = -1; S.pay.push({ o: "", a: S.pay[S.pay.length - 1].a }); drawRows(); calc(); $("payRows").lastChild.querySelector(".o").focus(); };
$("rollAdd").onclick = () => { S.roll.push(""); drawRows(); calc(); $("rollRows").lastChild.querySelector(".o").focus(); };
$("splitAdd").onclick = () => { S.split.push(""); drawRows(); calc(); $("splitRows").lastChild.querySelector(".o").focus(); };
document.querySelectorAll("[data-clear]").forEach(b => b.onclick = () => { const d = INIT(), k = b.dataset.clear; S[k] = d[k]; if (k !== "pay") S[k + "Amt"] = d[k + "Amt"]; drawRows(); calc(); });
const pickBtn = (k, html) => `<button type="button" data-k="${k}" aria-pressed="false">${html}</button>`;
/* レースと馬のボタン。レースを替えたら馬のボタンを作り直す */
/* レースは年ごとにまとめた選択欄（増えても長くならない） */
const yearOf = r => r.id.slice(-4);
$("race").innerHTML = [...new Set(LIVE.map(yearOf))].map(y => `<optgroup label="${y}年">${LIVE.filter(r => yearOf(r) === y).map(r => `<option value="${r.id}">${r.name}</option>`).join("")}</optgroup>`).join("");
$("next").innerHTML = NEXT.map(r => `<option value="${r.name}">${r.name}　${r.date.slice(5).split("-").map(Number).join("/")}</option>`).join("");
$("next").onchange = e => { S.next = e.target.value; S.nh = -1; S.no = $("nextOdds").value = ""; S.what = "n"; drawNextHorses(); calc(); };
$("nextOdds").value = S.no; $("nextOdds").oninput = e => { S.no = e.target.value; S.what = "n"; calc(); };
$("w-past").onclick = () => { S.when = "past"; S.what = S.bet === "tan" ? "a" + (S.pk[0] ?? dpick(race())) : "m"; if (S.what === "m") loadAO(); calc(); };
$("w-next").onclick = () => { S.when = "next"; S.what = "n"; calc(); };
$("race").onchange = e => { S.race = e.target.value; S.pk = S.bet === "tan" ? [dpick(race())] : []; S.what = S.bet === "tan" ? "a" + S.pk[0] : "m"; if (S.bet !== "tan") loadAO(); drawHorses(); calc(); };
/* 馬を押す：選んでいれば外す。もういっぱいなら最後の1頭と入れ替える */
function drawHorses() {
  $("arima").innerHTML = race().h.map((h, i) => pickBtn("a" + i, `<span></span><i>${h[1] ? od(h[1]) : "取消"}</i>`)).join("");
  document.querySelectorAll("#arima button").forEach((b, i) => { b.disabled = !race().h[i][1]; b.onclick = () => {
    if (S.bet === "tan") { S.pk = [i]; S.what = "a" + i; calc(); toBoard(); return; }
    const n = BET[S.bet][1], q = S.pk.indexOf(i), was = S.what === "m"; S.what = "m";
    if (q >= 0) { if (was) S.pk.splice(q, 1); } else { if (S.pk.length >= n) S.pk.length = n - 1; S.pk.push(i); }
    calc(); if (S.pk.length === n) toBoard();
  }; });
}
$("legend").innerHTML = LEGEND.map((l, i) => pickBtn("l" + i, `<span><small>${l.race}</small>${l.name}</span><i>${l.tri ? "三連単 " : ""}${od(l.o)}</i><small>${l.note}</small>`)).join("");
document.querySelectorAll("#legend button").forEach(b => b.onclick = () => { S.what = b.dataset.k; calc(); toBoard(); });
$("bets").innerHTML = Object.keys(BET).map(k => `<button type="button" data-b="${k}" aria-pressed="false">${BET[k][0]}</button>`).join("");
document.querySelectorAll("#bets button").forEach(b => b.onclick = () => {
  S.bet = b.dataset.b; S.pk = S.pk.slice(0, BET[S.bet][1]);
  if (S.bet === "tan") { S.pk = [S.pk[0] ?? dpick(race())]; S.what = "a" + S.pk[0]; } else { S.what = "m"; loadAO(); }
  calc();
});
const TAN = () => { const H = race().h; return { list: H.map((_, i) => [i]), od: H.map(h => h[1]) }; };
const setPk = f => () => { if (S.bet === "tan") { S.pk = f(TAN()).slice(); S.what = "a" + S.pk[0]; calc(); toBoard(); return; } const AO = AOS[race().id]; if (!AO) { loadAO(); return; } S.what = "m"; S.pk = f(AO[S.bet]).slice(); calc(); toBoard(); };
const best = up => D => { const v = i => [].concat(D.od[i])[0]; let k = D.list.findIndex((_, i) => v(i)); D.list.forEach((_, i) => { if (v(i) && (up ? v(i) > v(k) : v(i) < v(k))) k = i; }); return D.list[k]; };
chip("comboQ", "実際の当たり", setPk(() => top3().slice(0, BET[S.bet][1])));
chip("comboQ", "いちばん人気", setPk(best(false)));
chip("comboQ", "いちばん高い", setPk(best(true)));
chip("comboQ", "おまかせ", setPk(D => { const L = D.list.filter((_, i) => [].concat(D.od[i])[0]); return L[Math.floor(Math.random() * L.length)]; }));
chip("comboQ", "選び直す", () => { S.what = "m"; S.pk = []; calc(); });
$("whatAmt").oninput = e => { S.whatAmt = e.target.value; calc(); };
const setWhat = f => () => { S.whatAmt = $("whatAmt").value = f(S.whatAmt); calc(); };
ADD.forEach(([t, v]) => chip("whatQ", t, setWhat(a => plus(a, v))));
chip("whatQ", "0に戻す", setWhat(() => ""));
$("whatAmt").value = S.whatAmt;
try { document.fonts.load('30px "DotGothic16"', "オッズ計算ツール tooldock.github.io/odds/有馬記念が勝っていたら実際は着でした本当に！"); } catch (e) {}   /* 共有の画像で使う字 */
if (S.what === "n" && !(nextRace() && nextRace().name === S.next)) { S.nh = -1; S.no = $("nextOdds").value = ""; }   /* 前に見たレースが終わっていたら入れ直す */
if (nextRace()) S.next = nextRace().name;
drawHorses(); drawNextHorses();
if (LIVE.some(r => "#" + r.id === location.hash)) { S.mode = "what"; S.when = "past"; S.race = location.hash.slice(1); S.bet = "tan"; S.pk = [dpick(race())]; S.what = "a" + S.pk[0]; drawHorses(); }   /* /odds/#arima-2026 のように、レースを開いた状態で開ける */
drawRows(); mode(TABS.includes(S.mode) ? S.mode : "pay");
})();
'''
SCRIPT = SCRIPT.replace("__RACES__", RACES).replace("__PLAN__", PLAN)
make("odds", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, HEAD)
