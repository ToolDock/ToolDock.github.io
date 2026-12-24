import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
TITLE = "【マイライフ】調子の上げ方｜調子バイオリズムの仕組みとキャンディ3種の使いどき"
DESC = "パワプロ2026-2027のマイライフで調子を上げる方法のまとめ。設定が「調子バイオリズム」なら、調子は普通→好調→絶好調→好調→普通→不調…と波のように変わります。「ランダム」との違い、活躍で好調の期間が延びる仕組み、調子キープ・いきなり調子アップ・いきなり調子スーパーアップの使いどきを紹介します。"
# 調子の色は、スタメン画像ジェネレーターと同じ並び（絶好調＝ピンク〜絶不調＝紫）
CSS = BASE_CSS + '''
.answer{ border:2px solid var(--c); background:color-mix(in srgb, var(--c) 5%, #fff); padding:14px 16px; margin:0 0 18px; }
.answer p{ margin:0 0 6px; } .answer p:last-child{ margin:0; }
.answer .h{ font-weight:800; font-size:1.05rem; }
.wave{ margin:10px 0 16px; } .wave svg{ display:block; width:100%; height:auto; border:1px solid var(--line); background:#fff; }
.wave figcaption{ font-size:.85rem; color:#5c6470; margin-top:4px; }
.shot{ margin:10px 0 14px; } .shot img{ display:block; max-width:100%; height:auto; border:1px solid var(--line); }
.shot figcaption{ font-size:.85rem; color:#5c6470; margin-top:4px; }
.candy{ display:grid; grid-template-columns:repeat(auto-fit, minmax(230px, 1fr)); gap:8px; margin:10px 0 6px; } .candy img{ display:block; width:100%; max-width:379px; height:auto; }
.cmp{ width:100%; table-layout:fixed; border-collapse:collapse; margin:8px 0 14px; font-size:.92rem; background:#fff; } .cmp th, .cmp td{ border:1px solid var(--line); padding:8px; text-align:center; vertical-align:top; } .cmp th{ background:var(--surface-2, #f4f4f2); } .cmp img{ display:block; width:100%; height:auto; margin:0 auto 6px; } .cmp img[height="300"]{ max-width:220px; }
.ch{ display:inline-block; padding:0 8px; border-radius:99px; font-weight:700; font-size:.88rem; white-space:nowrap; color:#1d2330; }
.c5{ background:#f9b6d3; } .c4{ background:#fbc9a0; } .c3{ background:#f6e48b; } .c2{ background:#b5d3f5; } .c1{ background:#d3bdea; }
'''
LV = {5: ("絶好調", "#ee5f9b"), 4: ("好調", "#f08a3c"), 3: ("普通", "#c9a800"), 2: ("不調", "#3f86d6"), 1: ("絶不調", "#8557b8")}


def ch(n):
    return f'<span class="ch c{n}">{LV[n][0]}</span>'


def wave():
    seq = [3, 4, 5, 4, 3, 2, 1, 2, 3]
    X = lambda i: 74 + i * 32
    Y = lambda v: 24 + (5 - v) * 32
    o = ['<svg viewBox="0 0 350 180" role="img" aria-label="調子の波。普通、好調、絶好調、好調、普通、不調、絶不調、不調、普通の順に変わる">']
    for v, (name, col) in LV.items():
        o.append(f'<line x1="56" x2="342" y1="{Y(v)}" y2="{Y(v)}" stroke="#e3e5e9"/>')
        o.append(f'<text x="50" y="{Y(v) + 4}" text-anchor="end" font-size="12" font-weight="700" fill="#1d2330">{name}</text>')
    o.append('<polyline fill="none" stroke="#9aa1ad" stroke-width="2.5" points="' + " ".join(f"{X(i)},{Y(v)}" for i, v in enumerate(seq)) + '"/>')
    for i, v in enumerate(seq):
        o.append(f'<circle cx="{X(i)}" cy="{Y(v)}" r="8" fill="{LV[v][1]}" stroke="#fff" stroke-width="2"/>')
    return "\n".join(o) + "\n</svg>"


BODY = f'''<div class="td-banner">
    <h1>【マイライフ】調子の上げ方</h1>
    <p>パワプロ2026-2027のマイライフで、調子がどう変わるのかと、好調を長く保つ方法、キャンディの使いどきをまとめました。</p>
</div>

<div class="answer">
<p class="h">結論：調子を上げる方法は2つ</p>
<p><strong>1. キャンディを使う</strong>…「いきなり調子アップ」で1段階、「いきなり調子スーパーアップ」で2段階、その場で上がる。<strong>おすすめは、絶不調のとき</strong>。</p>
<p><strong>2. 設定を「調子バイオリズム」にして活躍する</strong>…成績が良いほど、好調の期間が延びて不調の期間が短くなる。</p>
<p>「調子バイオリズム」の調子は波のように上下するので、サクセスのようにずっと絶好調のままにはできません。</p>
</div>

<h2>調子バイオリズムでは、調子は波のように変わる</h2>
<figure class="wave">{wave()}<figcaption>調子の変わり方。絶不調まで下がると、また上がっていきます</figcaption></figure>
<p>設定が「調子バイオリズム」のときは、{ch(3)} → {ch(4)} → {ch(5)} → {ch(4)} → {ch(3)} → {ch(2)} → {ch(1)} → {ch(2)} → {ch(3)} の順に、1段階ずつ変わります。</p>

<h2>「調子バイオリズム」と「ランダム」の違い</h2>
<p>調子の変わり方は、「マイライフ設定」の「ルール1」にある<strong>「調子システム」</strong>で2つから選べます。<strong>波があるのは「調子バイオリズム」だけ</strong>で、「ランダム」は完全にランダムに変わります。</p>
<div class="table-scroll"><table class="plain">
<thead><tr><th>設定</th><th>調子の変わり方</th><th>活躍の影響</th></tr></thead>
<tbody>
<tr><td><strong>調子バイオリズム</strong></td><td>波のように、1段階ずつ変わる</td><td>成績が良いと好調の期間が延び、不調の期間が短くなる（悪いと逆）</td></tr>
<tr><td><strong>ランダム</strong></td><td>完全にランダム</td><td>なし</td></tr>
</tbody></table></div>
<p>活躍できているなら「調子バイオリズム」が得です。逆に、始めたばかりで打てない・抑えられないうちは、不調が長引くことがあります。</p>
<figure class="shot"><img src="/mylife-choshi/img/settei.jpg" width="960" height="540" alt="「マイライフ設定 → ルール1 → 調子システム」で選ぶ" loading="lazy"><figcaption>「マイライフ設定 → ルール1 → 調子システム」で選ぶ</figcaption></figure>

<h3>調子バイオリズムの画面の見方</h3>
<p>「マイデータ」の「調子バイオリズム」を開くと、今の調子があと何日続くか、次の調子が何日続くか、今の調子のあいだの成績の評価が分かります。</p>
<figure class="shot"><img src="/mylife-choshi/img/biorhythm.jpg" width="960" height="518" alt="評価が＋3なので、次の好調が10日から13日に延びている" loading="lazy"><figcaption>評価が＋3なので、次の好調が10日から13日に延びている</figcaption></figure>
<p>この写真の選手は「夏男」を持っているので、「特殊能力効果により絶不調となりません」とも出ています。春男・夏男・秋男は、その季節になると調子バイオリズムに良い影響があるようです。</p>

<h2>調子のキャンディ3種と使いどき</h2>
<div class="candy">
<img src="/mylife-choshi/img/candy-keep.jpg" width="377" height="84" alt="調子キープキャンディ" loading="lazy">
<img src="/mylife-choshi/img/candy-up.jpg" width="379" height="84" alt="いきなり調子アップキャンディ" loading="lazy">
<img src="/mylife-choshi/img/candy-super.jpg" width="379" height="84" alt="いきなり調子スーパーアップキャンディ" loading="lazy">
</div>
<p class="note">「マイデータ → アイテム → 使えるもの」にあります。</p>
<div class="table-scroll"><table class="plain">
<thead><tr><th>アイテム</th><th>効果</th><th>使いどき</th></tr></thead>
<tbody>
<tr><td><strong>調子キープ</strong></td><td>次の調子の変化を無効にする</td><td>{ch(5)}のとき</td></tr>
<tr><td><strong>いきなり調子アップ</strong></td><td>調子が1段階上がる</td><td>{ch(1)}のとき（不調に上がる）</td></tr>
<tr><td><strong>いきなり調子スーパーアップ</strong></td><td>調子が2段階上がる</td><td>{ch(1)}のとき（普通に戻る）</td></tr>
</tbody></table></div>
<p>どれも、無駄づかいしなければ余るほどもらえます。取っておかず、大事な試合ではどんどん使いましょう。</p>

<h3>調子アップは、好調のときに使うともったいない</h3>
<p>「調子バイオリズム」では、早く絶好調にしたくて調子アップ系を{ch(3)}や{ch(4)}のときに使いたくなりますが、波を1つ飛ばすことになり、せっかくの好調期が短くなってしまいます。</p>
<div class="table-scroll"><table class="plain">
<thead><tr><th>使い方</th><th>調子の変わり方</th></tr></thead>
<tbody>
<tr><td>使わない</td><td>{ch(3)} → {ch(4)} → {ch(5)} → {ch(4)} → {ch(3)}</td></tr>
<tr><td>普通のときにスーパーアップ</td><td>{ch(3)} → {ch(5)} → {ch(4)} → {ch(3)}（好調が1回減る）</td></tr>
</tbody></table></div>
<p>逆に、{ch(1)}のときに使えば、<strong>不調の期間のほうを短くできます</strong>。{ch(4)}と{ch(5)}にはそこまで大きな差がないのに対して、{ch(2)}と{ch(1)}は全然違います。絶好調を目指すよりも、不調期を短くするほうが大事です。</p>

<h3>絶不調は、とくに避けたい</h3>
<p>絶不調のときは、金特を含むほとんどの特殊能力の効果が無効になります。絶不調になったら、すぐに抜け出しましょう。「いきなり調子アップ」で不調に、「いきなり調子スーパーアップ」なら普通まで上がります。</p>
<p>同じ選手の、不調のときと絶不調のときを比べた写真です。</p>
<table class="cmp">
<thead><tr><th>{ch(2)}</th><th>{ch(1)}</th></tr></thead>
<tbody>
<tr><td><img src="/mylife-choshi/img/fuchou-tokunou.jpg" width="352" height="152" alt="不調のとき。打者の特殊能力が6個発動している" loading="lazy">特殊能力が<strong>6個</strong>発動</td><td><img src="/mylife-choshi/img/zeffuchou-tokunou.jpg" width="352" height="152" alt="絶不調のとき。打者の特殊能力が1つも発動していない" loading="lazy"><strong>1つも発動していない</strong></td></tr>
<tr><td><img src="/mylife-choshi/img/fuchou-meet.jpg" width="300" height="300" alt="不調のときのミートカーソル" loading="lazy">ミートカーソル</td><td><img src="/mylife-choshi/img/zeffuchou-meet.jpg" width="300" height="300" alt="絶不調のときのミートカーソル。不調のときより小さい" loading="lazy">ミートカーソルが<strong>小さい</strong></td></tr>
</tbody></table>
<p>不調のほうのミートカーソルのまわりにある青い影は、「初球○」が発動しているしるしです。絶不調のほうもまだストライクを取られていない場面ですが、「初球○」は発動していません。</p>
<p class="note">ストライクゾーンの枠の色が違うのは、球場によるものです。調子とは関係ありません。</p>
<p>さらに、絶不調のときは強振しても打球の伸びが悪く、パワーも落ちているように感じます。</p>
'''
ARTICLE = f'''<h2>調子の管理のしかた</h2>
<ul>
<li>設定は「調子バイオリズム」にして、活躍で好調の期間を延ばす</li>
<li>絶好調のあいだは、調子が変わる前に「調子キープ」を使い、もう一度絶好調を続ける</li>
<li>絶不調になったら、「いきなり調子アップ」か「いきなり調子スーパーアップ」ですぐに抜け出す</li>
</ul>

<h2>よくある質問</h2>
<h3>マイライフで調子を上げる方法は？</h3>
<p>「いきなり調子アップ」「いきなり調子スーパーアップ」のキャンディを使うと、その場で上がります。設定を「調子バイオリズム」にして活躍すれば、好調の期間も延びます。</p>
<h3>調子アップのキャンディは、いつ使うのが良いですか？</h3>
<p>絶不調のときです。好調のときに使うと波を1つ飛ばして好調期が短くなりますが、絶不調のときに使えば不調期を短くできます。</p>
<h3>好調と絶好調は、どのくらい違いますか？</h3>
<p>そこまで大きな差はありません。差が大きいのは不調と絶不調なので、キャンディは絶好調にするためではなく、不調期を短くするために使いましょう。</p>
<h3>絶不調だとどうなりますか？</h3>
<p>金特を含む、ほとんどの特殊能力の効果が無効になります。ミートカーソルも、不調のときより小さくなります。キャンディを使って、早めに抜け出すのがおすすめです。</p>
<h3>春男・夏男・秋男は、調子に影響しますか？</h3>
<p>影響します。その季節になると、調子バイオリズムに良い影響があるようです。夏男なら、夏の調子バイオリズムの画面に「特殊能力効果により絶不調となりません」と出ます。</p>
<h3>ずっと絶好調にできますか？</h3>
<p>「調子バイオリズム」の調子は、波のように上下します。絶好調のときに「調子キープ」を使うと、次の変化を1回なくせます。</p>
<h3>調子バイオリズムとランダムは、どちらが良いですか？</h3>
<p>活躍できているなら、好調の期間が延びる「調子バイオリズム」です。次の調子と残りの日数が分かるので、キャンディを使うタイミングも決めやすくなります。「ランダム」は完全にランダムなので、波も活躍の影響もありません。</p>

<h2>マイライフの他のまとめ</h2>
<ul>
<li><a href="/mylife/">マイライフ 攻略まとめ</a>｜始め方から金特・尻尾・クリスタル・ノビまで、進める順番に</li>
<li><a href="/mylife-start/">始め方・アピールポイント（初期能力の計算）</a></li>
<li><a href="/mylife-nobi/">ノビの上げ方</a></li>
<li><a href="/mylife-hon/">本のプレゼントのやり方</a>｜お礼にキャンディをもらえることも</li>
<li><a href="/mylife-mvp/">オールスターMVPの副賞</a></li>
<li><a href="/kintoku/">能力研究所の金特ミッション一覧</a></li>
<li><a href="/shippo/">尻尾の入手方法</a></li>
</ul>
'''
make("mylife-choshi", TITLE, DESC, CSS, BODY, ARTICLE, "")
