import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS


def shot(name, w, h, cap, lazy=True):
    return f'<figure class="shot"><img src="/{ID}/img/{name}.jpg" width="{w}" height="{h}" alt="{cap}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""}><figcaption>{cap}</figcaption></figure>'


ID = "mylife-mvp"
TITLE = "【マイライフ】オールスターMVPの副賞一覧とおすすめ｜高級外車・スーパーカーの条件、いりませんを選ぶと？"
DESC = "パワプロ2026-2027のマイライフで、オールスターMVPの副賞でもらえるもの全5種と、選択肢に出る条件のまとめ。高級外車はドライブレベルC、スーパーカーはA。亥の尻尾や特殊能力ファイル条件クリアがもらえるドライブのイベント、おすすめの選び方、「いりません」を選んだときの結果も写真つきで紹介します。"
CSS = BASE_CSS + '''
.answer{ border:2px solid var(--c); background:color-mix(in srgb, var(--c) 5%, #fff); padding:14px 16px; margin:0 0 18px; }
.answer p{ margin:0 0 6px; } .answer p:last-child{ margin:0; }
.answer .h{ font-weight:800; font-size:1.05rem; }
.steps{ counter-reset:st; list-style:none; padding:0; margin:0 0 16px; }
.steps li{ position:relative; padding:10px 12px 12px 48px; border:1px solid var(--line); margin-top:-1px; background:#fff; }
.steps li::before{ counter-increment:st; content:counter(st); position:absolute; left:12px; top:10px; width:26px; height:26px; border-radius:50%; background:var(--c); color:#fff; font-weight:800; text-align:center; line-height:26px; font-size:.9rem; }
.steps b{ display:block; }
.shot{ margin:10px 0 14px; } .shot img{ display:block; max-width:100%; height:auto; border:1px solid var(--line); }
.shot figcaption{ font-size:.85rem; color:#5c6470; margin-top:4px; }
.warn{ color:#c00; font-weight:700; }
'''
BODY = f'''<div class="td-banner">
    <h1>【マイライフ】オールスターMVPの副賞</h1>
    <p>パワプロ2026-2027のマイライフで、オールスターのMVPを取ったときに選べる副賞と、選択肢に出る条件をまとめました。</p>
</div>

<div class="answer">
<p class="h">おすすめは、高級外車 → 次の年にスーパーカー</p>
<p>もらった車でドライブすると、<strong>高級外車は「特殊能力ファイル条件クリア」、スーパーカーは「亥の尻尾」</strong>がもらえるイベントが起きます。</p>
<p>「いりません」を選ぶと、何ももらえません。</p>
</div>

<h2>副賞の一覧と、選択肢に出る条件</h2>
<div class="table-scroll"><table class="plain">
<thead><tr><th>副賞</th><th>選択肢に出る条件</th></tr></thead>
<tbody>
<tr><td><strong>高級外車</strong></td><td>ドライブレベルC以上、ガレージに空きがある</td></tr>
<tr><td><strong>スーパーカー</strong></td><td>ドライブレベルA、ガレージに空きがある、高級外車を先にもらって<a href="#drive">ドライブのイベント</a>を見ている</td></tr>
<tr><td><strong>高級腕時計</strong></td><td>まだ持っていない</td></tr>
<tr><td><strong>パパラチアサファイアの指輪</strong></td><td>隠岐志保が彼女で、結婚の指輪を用意する段階まで進んでいる</td></tr>
<tr><td><strong>マルチビタミンゴールド</strong></td><td>なし</td></tr>
<tr><td>いりません</td><td>なし（何ももらえない）</td></tr>
</tbody></table></div>
<p>腕時計とマルチビタミンゴールドは、「アイテムの・・・」を選んだ先にあります。</p>
{shot("sentaku", 960, 477, "はじめの選択肢。「アイテムの・・・」と「高級外車の・・・」", False)}
{shot("item", 960, 477, "「アイテムの・・・」を選ぶと、マルチビタミンゴールドと高級腕時計が出る")}
{shot("supercar", 960, 477, "条件を満たすと「スーパーカーの・・・」が出る")}

<h2>車をもらうための準備</h2>
<p>ドライブレベルは、<strong>オールスターの前までに</strong>上げておく必要があります。</p>
<ol class="steps">
<li><b>ディーラーでコンパクトカーを買う</b>どの車でも、もらえる趣味の経験値は同じです。安いコンパクトカーで足ります。ディーラーがある地域は<a href="#dealer">下の表</a>のとおりです。</li>
<li><b>本拠地で、趣味の「ドライブ」を選ぶ</b>くり返してレベルを上げます。高級外車はC、スーパーカーはAが必要です。</li>
<li><b>ガレージに空きを作っておく</b>空きがないと、車は選択肢に出ません。</li>
<li><b>オールスターでMVPを取る</b></li>
</ol>
{shot("drive", 470, 385, "ドライブレベルは「マイデータ → プロフィール」で確かめられる")}

<h3 id="dealer">ディーラーがある地域</h3>
<div class="table-scroll"><table class="plain">
<tbody>
<tr><th style="white-space:nowrap">はじめからある</th><td>東京（巨人・ヤクルト）、神奈川、千葉、広島、北海道</td></tr>
<tr><th style="white-space:nowrap">あとから出てくる</th><td>宮城（地域のほかの施設を利用すると解放される）</td></tr>
</tbody></table></div>

<h3>1回目のMVPでは、ドライブレベルAでもスーパーカーは出ない</h3>
<p>ドライブレベルをAにしてからオールスターMVPを取っても、はじめは高級外車しか選べませんでした。高級外車でドライブのイベントを見たあと、もう一度MVPを取ると、スーパーカーが選択肢に出てきます。</p>
<p>つまり、スーパーカーには<strong>オールスターMVPが2回</strong>必要です。早めの年から狙っておきましょう。</p>

<h2 id="drive">もらった車でドライブすると、アイテムがもらえる</h2>
<p>副賞の車でドライブに行くと、男の子が話しかけてくるイベントが起きます。</p>
{shot("otokonoko", 960, 477, "「オールスターMVPでもらったクルマだよね！！」")}
<div class="table-scroll"><table class="plain">
<thead><tr><th>乗っていく車</th><th>もらえるもの</th></tr></thead>
<tbody>
<tr><td>高級外車</td><td><strong>特殊能力ファイル条件クリア</strong></td></tr>
<tr><td>スーパーカー</td><td><strong>亥（い）の尻尾</strong></td></tr>
</tbody></table></div>
{shot("jouken-clear", 960, 477, "高級外車でもらえる「特殊能力ファイル条件クリア」")}
{shot("i-shippo", 960, 477, "スーパーカーでもらえる「亥の尻尾」")}
<p>亥の尻尾は、成長タイプを晩成の側へ動かせるアイテムです。効果とほかの尻尾の取り方は<a href="/shippo/">尻尾の入手方法（全12種）</a>にまとめています。</p>
'''
ARTICLE = f'''<h2>どれを選ぶのがおすすめ？</h2>
<ul>
<li><strong>まだ車をもらっていない</strong>：高級外車。もらったらドライブに行き、イベントを見ておきます。スーパーカーを出すのにも必要です</li>
<li><strong>高級外車を持っている</strong>：スーパーカー。亥の尻尾がもらえます</li>
<li><strong>隠岐志保と結婚したい</strong>：パパラチアサファイアの指輪。結婚に必要な指輪が、この副賞で手に入ります</li>
<li><strong>車の条件を満たしていない</strong>：高級腕時計かマルチビタミンゴールド</li>
</ul>

<h2>「いりません」を選ぶとどうなる？</h2>
<p>何ももらえません。監督に「物欲も無くなったか？見上げたやつだ。」と感心されるだけです。</p>
{shot("irimasen", 960, 477, "「次へ」を選んだ先にある「いりません」")}
{shot("irimasen-ato", 960, 477, "「いりません」を選んだあとのセリフ")}

<h2>よくある質問</h2>
<h3>スーパーカーが選択肢に出ません</h3>
<p>ドライブレベルがAになっているか、ガレージに空きがあるか、高級外車を先にもらってドライブのイベントを見たかを確かめてください。1回目のMVPでは、ドライブレベルがAでも高級外車しか出ません。ドライブレベルBで乗れるのはスポーツカーまでで、スーパーカーにはAが必要です。</p>
<h3>ディーラーはどこにありますか？</h3>
<p>東京・神奈川・千葉・広島・北海道にあります。宮城は、地域のほかの施設を利用すると解放されます。</p>
<h3>副賞の指輪は、誰のためのものですか？</h3>
<p>隠岐志保と結婚するためのパパラチアサファイアの指輪です。隠岐志保が彼女で、指輪を用意する段階まで進むと選択肢に出ます。</p>
<h3>特殊能力ファイル条件クリアは、どこで手に入りますか？</h3>
<p>副賞の高級外車でドライブすると、男の子からもらえます。<a href="/mylife-hon/">本のプレゼント</a>のお礼でもらえることもあります。</p>

<h2>マイライフの他のまとめ</h2>
<ul>
<li><a href="/mylife/">マイライフ 攻略まとめ</a>｜始め方から金特・尻尾・クリスタルまで、進める順番に</li>
<li><a href="/shippo/">尻尾の入手方法</a></li>
<li><a href="/mylife-hon/">本のプレゼントのやり方</a></li>
<li><a href="/mylife-choshi/">調子の上げ方</a></li>
<li><a href="/kintoku/">能力研究所の金特ミッション一覧</a></li>
</ul>
'''
make(ID, TITLE, DESC, CSS, BODY, ARTICLE, "")
