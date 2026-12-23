import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
TITLE = "【マイライフ】ノビの上げ方｜モデルグラブで装備品特性「ノビ」を取る手順"
DESC = "パワプロ2026-2027のマイライフでノビを上げる方法は、モデルグラブの装備品特性「ノビ」と春季キャンプの2つだけ。牧場（兵庫・宮城）で牛の皮をもらい、グラブ職人（大阪）でモデルグラブを作ってランクⅣまで育てる手順と、牧場の募金額・日数、金特「怪童」までの流れをまとめました。"
CSS = BASE_CSS + '''
.answer{ border:2px solid var(--c); background:color-mix(in srgb, var(--c) 5%, #fff); padding:14px 16px; margin:0 0 18px; }
.answer p{ margin:0 0 6px; } .answer p:last-child{ margin:0; }
.answer .h{ font-weight:800; font-size:1.05rem; }
.steps{ counter-reset:st; list-style:none; padding:0; margin:0 0 16px; }
.steps li{ position:relative; padding:10px 12px 10px 48px; border:1px solid var(--line); margin-top:-1px; background:#fff; }
.steps li::before{ counter-increment:st; content:counter(st); position:absolute; left:12px; top:10px; width:26px; height:26px; border-radius:50%; background:var(--c); color:#fff; font-weight:800; text-align:center; line-height:26px; font-size:.9rem; }
.steps b{ display:block; }
.shot{ margin:10px 0 14px; } .shot img{ display:block; max-width:100%; height:auto; border:1px solid var(--line); }
.shot figcaption{ font-size:.85rem; color:#5c6470; margin-top:4px; }
'''
BODY = '''<div class="td-banner">
    <h1>【マイライフ】ノビの上げ方</h1>
    <p>ノビは、パワプロ2026-2027のマイライフでいちばん上げにくい能力です。上げる方法は2つしかありません。モデルグラブで装備品特性「ノビ」を取る手順を、画像つきでまとめました。</p>
</div>

<div class="answer">
<p class="h">結論：ノビを上げる方法は2つだけ</p>
<p><strong>1. モデルグラブの装備品特性「ノビ」</strong>（おすすめ）…グラブをランクⅣまで育て、そのグラブを持った状態でグラブ職人を訪ねるともらえる。装備するとノビの経験値がたまる。</p>
<p><strong>2. 春季キャンプ</strong>…もらえる経験値がとても少なく、ノビDからノビAまで最短でも15年ほどかかる。</p>
<p>試合でいくら活躍しても、ノビは上がりません。</p>
</div>

<h2>モデルグラブで装備品特性「ノビ」を取る手順</h2>
<ol class="steps">
<li><b>牧場（兵庫・宮城）を最大レベルにする</b>募金をして決まった日数がたつと、レベルが1つずつ上がります。最大になると牛の皮がもらえます。牛の皮は、そのあと何度でももらえます。</li>
<li><b>グラブ職人（大阪）でモデルグラブを作る</b>牛の皮を持ち、5,000万円以上お金がある状態で行くと、オーダーメイドグラブ（○○モデルグラブ）を作ってもらえます。</li>
<li><b>グラブを使って、壊れたら直してもらう</b>モデルグラブは使っていると壊れます。牛の皮と修理代500万円を持ってグラブ職人を訪ねると、修理のついでにランクが1つ上がります。ランクはⅠ〜Ⅳの4段階なので、ランクⅣまでに修理は3回（合計1,500万円）です。</li>
<li><b>ランクⅣのグラブを持った状態で、グラブ職人を訪ねる</b>装備品特性「ノビ」がもらえます。装備すると、ノビの特殊能力経験値がもらえるようになります。</li>
</ol>

<figure class="shot"><img src="/mylife-start/img/model-glove.jpg" width="720" height="179" alt="ランクⅣまで育てたモデルグラブ" loading="lazy"><figcaption>ランクⅣまで育てたモデルグラブ</figcaption></figure>
<figure class="shot"><img src="/mylife-start/img/soubi-nobi.jpg" width="721" height="171" alt="装備品特性「ノビ」" loading="lazy"><figcaption>ランクⅣのグラブを持ってグラブ職人を訪ねるともらえる装備品特性「ノビ」</figcaption></figure>

<h3 id="bokujo">牧場のレベルの上げ方</h3>
<div class="table-scroll"><table class="plain">
<thead><tr><th>レベル</th><th>募金</th><th>待つ日数</th></tr></thead>
<tbody>
<tr><td>1 → 2</td><td class="num">200万円</td><td class="num">60日</td></tr>
<tr><td>2 → 3</td><td class="num">500万円</td><td class="num">120日</td></tr>
<tr><td>3 → 4</td><td class="num">1,000万円</td><td class="num">180日</td></tr>
<tr><td>4 → 最大</td><td class="num">2,000万円</td><td class="num">240日</td></tr>
<tr><th>合計</th><th class="num">3,700万円</th><th class="num">600日</th></tr>
</tbody></table></div>
<p class="note">待つ日数は、募金してから次のレベルになるまでの日数です。</p>
'''
ARTICLE = '''<h2>ノビとは</h2>
<p>ノビは、ストレートが実際の球速より速く見えるようになる投手の能力です。ランクが上がるほど、打者からは速く見えて打ちにくくなります。ノビAの上には金特「怪童」があり、ストレートが球速よりずっと速く見えるようになります。能力としては最強格です。</p>

<h2>ノビが上げにくい理由</h2>
<p>ほかの多くの能力は、試合での活躍や練習で経験値がたまります。ノビは試合では上がらず、春季キャンプでもらえる経験値もとても少ないため、ふつうに進めているとほとんど上がりません。だからこそ、モデルグラブで装備品特性「ノビ」を取るのが大事になります。</p>

<h2>手順のコツ</h2>
<h3>牧場とグラブ職人は、出てくるまでに時間がかかる</h3>
<p>牧場とグラブ職人は、その地域の施設レベルの合計が一定以上にならないと出てきません。先に兵庫・宮城・大阪の施設に通って、レベルを上げておきましょう。</p>
<h3>早めに始める</h3>
<p>牧場の募金だけで合計3,700万円、待つ日数は合わせて600日（2年近く）かかります。そのうえでグラブを作り、壊れるたびに直してランクⅣまで育てる必要があります。うまく進めても、ノビの経験値がもらえるようになるのはプロ9〜10年目ごろがめやすです（経験上のめやす）。</p>
<h3>お金を貯めておく</h3>
<p>モデルグラブを作るときは、5,000万円以上持っている必要があります。さらに、修理のたびに500万円かかり、ランクⅣまでに3回（合計1,500万円）直す必要があります。牧場の募金（合計3,700万円）とは別に、所持金を貯めておきましょう。</p>

<h2>春季キャンプで上げる場合</h2>
<p>春季キャンプの練習でも、ノビの経験値はもらえます。ただし量がとても少なく、ノビDから始めるとノビAまで最短でも15年ほどかかります。「ノビのある速球」でノビBから始める選手なら、春季キャンプだけでも衰える前に上げきれます。</p>

<h2>全金特を狙う投手は、ノビをグラブで取る</h2>
<p>投手で全部の金特を狙うなら、春季キャンプは<strong>打たれ強さ</strong>と<strong>クイック</strong>に使い、ノビはグラブで取るのがおすすめです。打たれ強さとクイックもノビと同じく試合での活躍では上がりませんが、春季キャンプでは比較的上げやすいためです。</p>
<p>ノビAまで上げたら、能力研究所の金特ミッションで「怪童」を狙えます。条件は<a href="/kintoku/#怪童">マイライフ 金特ミッション一覧の怪童</a>で確かめてください。</p>

<h2>これから始めるなら：最初にノビBを持っておく</h2>
<p>新しく選手を作るなら、アピールポイント「ノビのある速球」を選ぶと、最初からノビBを持って始められます。球速も＋3km/h上がります。あとからノビを上げる手間が大きく減るので、投手ならいちばんのおすすめです。アピールポイントごとの初期能力は<a href="/mylife-start/#nobi">マイライフ 始め方・アピールポイント</a>で計算できます。</p>

<h2>よくある質問</h2>
<h3>マイライフでノビを上げる方法は？</h3>
<p>モデルグラブの装備品特性「ノビ」と、春季キャンプの2つだけです。試合での活躍では上がりません。</p>
<h3>装備品特性「ノビ」はどうやって取る？</h3>
<p>牧場（兵庫・宮城）を最大レベルにして牛の皮をもらい、5,000万円以上持ってグラブ職人（大阪）でモデルグラブを作ります。壊れるたびに牛の皮と500万円を持って直してもらうとランクが上がり、ランクⅣのグラブを持った状態でグラブ職人を訪ねるともらえます。</p>
<h3>春季キャンプだけでノビAまで上がる？</h3>
<p>ノビDからだと、最短でも15年ほどかかります。ノビBから始めれば、衰える前に上げきれます。</p>
<h3>怪童はどうやって取る？</h3>
<p>ノビAまで上げてから、能力研究所の金特ミッションを達成すると取れます。</p>

<h2>マイライフの他のまとめ</h2>
<ul>
<li><a href="/mylife/">マイライフ 攻略まとめ</a>｜始め方から金特・尻尾・クリスタル・ノビまで、進める順番に</li>
<li><a href="/mylife-start/">始め方・アピールポイント（初期能力の計算）</a></li>
<li><a href="/kintoku/">能力研究所の金特ミッション一覧</a></li>
<li><a href="/shippo/">尻尾の入手方法</a></li>
<li><a href="/crystal/">イベントクリスタルの入手方法</a></li>
</ul>
'''
make("mylife-nobi", TITLE, DESC, CSS, BODY, ARTICLE, "")
