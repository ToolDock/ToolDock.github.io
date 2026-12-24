import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS


def shot(name, w, h, cap, lazy=True):
    return f'<figure class="shot"><img src="/{ID}/img/{name}.jpg" width="{w}" height="{h}" alt="{cap}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""}><figcaption>{cap}</figcaption></figure>'


ID = "mylife-hon"
TITLE = "【マイライフ】本のプレゼントのやり方｜できないときは交友ではなくアイテム画面から"
DESC = "パワプロ2026-2027のマイライフで本をプレゼントするには、交友の画面ではなく「マイデータ → アイテム → 使えるもの」から本を選びます。写真つきの手順、本屋がある地域とない地域、必要な冊数が分かるゲージの見方、お礼にもらえる特殊能力ファイル条件クリア・調子キャンディ・尻尾までまとめました。"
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
    <h1>【マイライフ】本のプレゼントのやり方</h1>
    <p>パワプロ2026-2027のマイライフで、チームメイトに本をプレゼントする手順を写真つきでまとめました。</p>
</div>

<div class="answer">
<p class="h">交友の画面からは、プレゼントできません</p>
<p>本は、<strong>マイデータ → アイテム → 使えるもの</strong>で選んでプレゼントします。</p>
<p>本の上にカーソルを合わせると、画面の右上に「プレゼント」のボタンが出ます。</p>
</div>

<h2>本をプレゼントする手順</h2>
<ol class="steps">
<li><b>本屋で本を買う</b>本屋がある地域は<a href="#honya">下の表</a>のとおりです。</li>
<li><b>「マイデータ」を選ぶ</b>「交友」ではなく、その下にある「マイデータ」です。
{shot("mydata", 490, 270, "「交友」ではなく「マイデータ」を選ぶ", False)}</li>
<li><b>「アイテム」を選ぶ</b>
{shot("item", 960, 420, "マイデータのいちばん下の「アイテム」")}</li>
<li><b>「使えるもの」で本を選び、「プレゼント」のボタンを押す</b>右上に「プレゼント」と出ています。コントローラーの右側にある4つのボタンのうち、左のボタンです。
{shot("present", 960, 540, "本を選ぶと、右上に「プレゼント」が出る")}</li>
<li><b>「はい」を選ぶ</b><span class="warn">プレゼントすると日程が進みます。</span>先にやっておきたいことがあれば、済ませてからにしましょう。
{shot("nittei", 600, 265, "「※日程が進みます」と出る")}</li>
<li><b>プレゼントする相手を1人選ぶ</b>交友のある選手が並びます。
{shot("aite", 960, 540, "相手を選ぶ画面。「本」のゲージと、もらえる特殊能力が出る")}</li>
</ol>

<h2>必要な冊数は「本」のゲージで分かる</h2>
<p>特殊能力がつくまでに必要な本の数は、選手によって違います。相手を選ぶ画面の下にある<strong>「本」のゲージ</strong>を見て、少ない冊数で済む選手を探しましょう。ゲージの右には、その本でつく特殊能力の名前が出ます。</p>
<p>プレゼントしたあとにも、あと何回でいっぱいになるかを教えてくれます。</p>
{shot("point", 960, 214, "「ポイントMAXまであと1回」のように、残りの回数が出る")}

<h2 id="honya">本屋がある地域</h2>
<div class="table-scroll"><table class="plain">
<tbody>
<tr><th style="white-space:nowrap">ある</th><td>東京（巨人・ヤクルト）、愛知、広島、福岡、大阪、埼玉、北海道、地方</td></tr>
<tr><th style="white-space:nowrap">ない</th><td>神奈川、千葉、宮城、兵庫</td></tr>
</tbody></table></div>
<p>DeNA・ロッテ・楽天・阪神は、本拠地に本屋がありません。遠征でほかの地域に行ったときに、まとめて買っておきましょう。</p>
<p>本の品ぞろえは、地域によって違います。欲しい本がないときは、別の地域の本屋も見てみましょう。<strong>趣味の「読書」のレベルを上げると、買える本の種類が増えます。</strong></p>
'''
ARTICLE = f'''<h2>本をプレゼントすると、もらえるもの</h2>
<h3>お礼の品</h3>
<p>相手の選手が特殊能力を覚えたとき、お礼の品をもらえることがあります。<strong>特殊能力ファイル条件クリア</strong>、調子のキャンディ、尻尾などです。</p>
{shot("okaeshi", 960, 214, "お返しをくれるときのセリフ")}
<ul>
<li>調子のキャンディの使いどきは、<a href="/mylife-choshi/">調子の上げ方</a></li>
<li>尻尾のほかの取り方は、<a href="/shippo/">尻尾の入手方法（全12種）</a></li>
</ul>
<h3>イベントクリスタル</h3>
<p>プレゼントした本で相手の特殊能力が変わると、イベントクリスタルももらえます。必要な回数が多い選手なら（大）です。ほかの取り方は<a href="/crystal/">イベントクリスタルの入手方法</a>にまとめています。</p>

<h2>自分で読むこともできる</h2>
<p>本は、自分で「使用」すると、その特殊能力の経験値が上がります。上の写真の「強振人生に悔いなし」なら「強振多用」です。</p>

<h2>よくある質問</h2>
<h3>本をプレゼントできないのはなぜですか？</h3>
<p>交友の画面には、本をプレゼントする項目がありません。「マイデータ → アイテム → 使えるもの」で本を選び、右上に出る「プレゼント」のボタンを押してください。</p>
<h3>本はどこで買えますか？</h3>
<p>東京・愛知・広島・福岡・大阪・埼玉・北海道・地方にある本屋です。神奈川・千葉・宮城・兵庫にはありません。</p>
<h3>何冊プレゼントすれば、特殊能力がつきますか？</h3>
<p>選手によって違います。相手を選ぶ画面の「本」のゲージで確かめられます。</p>
<h3>プレゼントすると日程は進みますか？</h3>
<p>進みます。プレゼントする前の画面にも「※日程が進みます」と出ます。</p>

<h2>マイライフの他のまとめ</h2>
<ul>
<li><a href="/mylife/">マイライフ 攻略まとめ</a>｜始め方から金特・尻尾・クリスタルまで、進める順番に</li>
<li><a href="/crystal/">イベントクリスタルの入手方法</a></li>
<li><a href="/shippo/">尻尾の入手方法</a></li>
<li><a href="/mylife-choshi/">調子の上げ方</a></li>
<li><a href="/mylife-mvp/">オールスターMVPの副賞</a></li>
</ul>
'''
make(ID, TITLE, DESC, CSS, BODY, ARTICLE, "")
