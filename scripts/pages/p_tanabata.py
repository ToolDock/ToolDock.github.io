import sys, json, re
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
TITLE = "【栄冠ナイン】七夕イベントの選択肢とおすすめ｜7月7日の願い3択の効果"
DESC = "パワプロ2026-2027の栄冠ナインで、7月7日に必ず起きる七夕イベント。短冊の願い3択（みんな野球がうまくなりますように・みんなの学力が上がりますように・甲子園大会に出場したい）の効果と、どれを選べばいいかを画像つきでまとめました。基本は「野球がうまく」、勝ちを優先するなら「甲子園」。どれを選んでもリスクはありません。"
CSS = BASE_CSS + '''
.answer{ border:2px solid var(--c); background:color-mix(in srgb, var(--c) 5%, #fff); padding:14px 16px; margin:0 0 18px; }
.answer p{ margin:0 0 6px; } .answer p:last-child{ margin:0; }
.answer .h{ font-weight:800; font-size:1.05rem; }
.wish-t th:first-child{ width:38%; } .wish-t th:last-child, .wish-t td.mk{ width:3em; text-align:center; white-space:nowrap; } .wish-t td.mk{ font-size:1.2rem; font-weight:800; color:var(--c); } .wish-t tr.rec td{ background:color-mix(in srgb, var(--c) 7%, #fff); }
.shot{ margin:10px 0 14px; } .shot img{ display:block; width:100%; height:auto; border:1px solid var(--line); }
.shot figcaption{ font-size:.85rem; color:#5c6470; margin-top:4px; }
.wish{ display:grid; gap:10px; margin:0 0 16px; }
.wish > div{ border:1px solid var(--line); background:#fff; padding:12px 14px; }
.wish b{ display:block; font-size:1.05rem; }
.wish .tag{ display:inline-block; font-size:.78rem; font-weight:700; padding:1px 8px; border-radius:99px; background:var(--c); color:#fff; margin-left:6px; vertical-align:2px; }
.wish .tag.sub{ background:#5c6470; }
.wish p{ margin:4px 0 0; }
'''
BODY = '''<div class="td-banner">
    <h1>【栄冠ナイン】七夕イベントの選択肢とおすすめ</h1>
    <p>パワプロ2026-2027の栄冠ナインで、毎年7月7日に起きる七夕イベント。短冊に書く3つの願いのどれを選べばいいかと、それぞれの効果を画像つきでまとめました。</p>
</div>

<div class="answer">
<p class="h">結論：基本は「みんな野球がうまくなりますように！」でOK</p>
<p>七夕は<strong>7月7日に、条件なしで必ず起きる</strong>イベントです。3つの願いから1つを選びます。</p>
<p>迷ったら<strong>「みんな野球がうまくなりますように！」</strong>（全員に、個別練習の経験値）。勝つことを優先するなら<strong>「甲子園大会に出場したい！」</strong>（全員の信頼度とテンションが上がる）でもかまいません。</p>
<p>どれを選んでも<strong>リスクはありません</strong>。そのかわり、どれも効果は小さめです。</p>
</div>

<h2>3つの願いと効果</h2>
<div class="table-scroll"><table class="plain wish-t">
<thead><tr><th>選択肢</th><th>効果（部員全員）</th><th>評価</th></tr></thead>
<tbody>
<tr class="rec"><td><strong>みんな野球がうまくなりますように！</strong></td><td>個別練習で練習している項目の経験値をもらえる</td><td class="mk">◎</td></tr>
<tr><td><strong>みんなの学力が上がりますように！</strong></td><td>偏差値が3.0上がる</td><td class="mk">△</td></tr>
<tr><td><strong>甲子園大会に出場したい！</strong></td><td>信頼度とテンションが上がる（信頼度が高いと試合で活躍しやすい）</td><td class="mk">○</td></tr>
</tbody></table></div>
<p class="note">◎ 基本はこれ　○ 勝つことを優先するなら　△ 選ぶ理由が少ない</p>
<figure class="shot"><img src="/eikan-tanabata/img/tanabata-wish.jpg" width="1280" height="720" alt="七夕イベントの選択肢。「みんな野球がうまくなりますように！」「みんなの学力が上がりますように！」「甲子園大会に出場したい！」の3つから選ぶ画面" loading="lazy" decoding="async"><figcaption>短冊に書く願いは3択。上から順に、練習の経験値・偏差値・信頼度とテンション。</figcaption></figure>
'''
ARTICLE = '''<h2>七夕イベントとは</h2>
<p>
七夕イベントは、栄冠ナインで<strong>毎年7月7日に起きる固定イベント</strong>です。
甲子園の出場や学校の評判などの条件はなく、7月7日になれば必ず起きます。
マネージャーに「今日は七夕ですね！短冊に何か願い事を書きますか？」と聞かれ、
短冊に書く願いを3つのなかから選びます。選んだ願いに応じて、部員全員に小さな効果があります。
</p>
<figure class="shot"><img src="/eikan-tanabata/img/tanabata-start.jpg" width="1280" height="720" alt="7月7日、マネージャーが「監督！今日は七夕ですね！短冊に何か願い事を書きますか？」と話しかける画面" loading="lazy" decoding="async"><figcaption>7月7日になると、マネージャーが七夕の願い事を聞いてきます。</figcaption></figure>

<h2>どれを選べばいい？</h2>
<h3>迷ったら「みんな野球がうまくなりますように！」</h3>
<p>
部員全員に、それぞれが個別練習で練習している項目の経験値が入ります。
選手を育てるのが栄冠ナインの基本なので、いちばん無難な選択です。
</p>

<h3>勝つことを優先するなら「甲子園大会に出場したい！」</h3>
<p>
部員全員の信頼度とテンションが上がります。<strong>信頼度が高い選手ほど、試合で活躍しやすくなります</strong>。
7月は夏の大会の直前なので、目の前の試合に勝ちたい年はこちらを選ぶのもありです。
</p>

<h3>「みんなの学力が上がりますように！」は選ぶ理由が少ない</h3>
<p>
部員全員の偏差値が3.0上がります。野球の力にはつながらないので、ほかの2つを優先してかまいません。
</p>

<h2>リスクはない。ただし効果は小さい</h2>
<p>
どの願いを選んでも、悪いことは起きません。そのかわり、どれを選んでも大きな差はつきません。
やり直してまで選び直すほどのイベントではないので、上のおすすめを目安に、気楽に選んでください。
</p>

<h2>栄冠ナインのほかのまとめ</h2>
<ul>
<li><a href="/eikan-kintoku/">金特の取り方一覧（全56種）</a>：欲しい金特から、取り方をまとめて探せます</li>
<li><a href="/eikan-tensei/">金特持ちの転生選手一覧</a>：最初から金特を持つ転生OB・転生プロ・転生コラボ65人</li>
<li><a href="/eikan-kokusai/">国際大会で金特を取る方法</a>：代表に選ばれる条件、評価ごとに覚える金特</li>
<li><a href="/eikan-kintoku-hon/">金特本の入手方法</a>：甲子園のOBの祝いの品とアイテム業者</li>
</ul>

<h2>よくある質問</h2>
'''
FAQ = [
 ("七夕イベントはいつ起きますか？", "毎年7月7日です。条件はなく、必ず起きます。"),
 ("七夕イベントはどの願いを選べばいいですか？", "基本は「みんな野球がうまくなりますように！」で、部員全員が個別練習の項目の経験値をもらえます。勝つことを優先するなら、全員の信頼度とテンションが上がる「甲子園大会に出場したい！」でもかまいません。"),
 ("七夕イベントで選んではいけない願いはありますか？", "ありません。どれを選んでもリスクはなく、そのかわり、どれも効果は小さめです。"),
]
ARTICLE += "".join(f"<h3>{q}</h3>\n<p>{a}</p>\n\n" for q, a in FAQ)
LD = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}
HEAD = '<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False) + '</script>'
make("eikan-tanabata", TITLE, DESC, CSS, BODY, ARTICLE, "", head_extra=HEAD)
