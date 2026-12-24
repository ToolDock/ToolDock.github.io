import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
TITLE = "【マイライフ】調子の上げ方｜調子バイオリズムの仕組みとキャンディ3種の使いどき"
DESC = "パワプロ2026-2027のマイライフで調子を上げる方法のまとめ。調子は普通→好調→絶好調→好調→普通→不調…と波のように変わります。設定の「調子バイオリズム」と「ランダム」の違い、活躍で好調の期間が延びる仕組み、調子キープ・いきなり調子アップ・いきなり調子スーパーアップの使いどきを紹介します。"
# 調子の色は、スタメン画像ジェネレーターと同じ並び（絶好調＝ピンク〜絶不調＝紫）
CSS = BASE_CSS + '''
.answer{ border:2px solid var(--c); background:color-mix(in srgb, var(--c) 5%, #fff); padding:14px 16px; margin:0 0 18px; }
.answer p{ margin:0 0 6px; } .answer p:last-child{ margin:0; }
.answer .h{ font-weight:800; font-size:1.05rem; }
.wave{ margin:10px 0 16px; } .wave svg{ display:block; width:100%; height:auto; border:1px solid var(--line); background:#fff; }
.wave figcaption{ font-size:.85rem; color:#5c6470; margin-top:4px; }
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
<p><strong>1. キャンディを使う</strong>…「いきなり調子アップ」で1段階、「いきなり調子スーパーアップ」で2段階、その場で上がる。</p>
<p><strong>2. 設定を「調子バイオリズム」にして活躍する</strong>…成績が良いほど、好調の期間が延びて不調の期間が短くなる。</p>
<p>調子は波のように上下するので、サクセスのようにずっと絶好調のままにはできません。</p>
</div>

<h2>調子は波のように変わる</h2>
<figure class="wave">{wave()}<figcaption>調子の変わり方。絶不調まで下がると、また上がっていきます</figcaption></figure>
<p>基本は、{ch(3)} → {ch(4)} → {ch(5)} → {ch(4)} → {ch(3)} → {ch(2)} → {ch(1)} → {ch(2)} → {ch(3)} の順に、1段階ずつ変わります。</p>

<h2>「調子バイオリズム」と「ランダム」の違い</h2>
<p>調子の変わり方は、設定で2つから選べます。どちらも波の順番は同じで、違うのは<strong>活躍が期間に影響するかどうか</strong>です。</p>
<div class="table-scroll"><table class="plain">
<thead><tr><th>設定</th><th>成績が良いとき</th><th>成績が悪いとき</th></tr></thead>
<tbody>
<tr><td><strong>調子バイオリズム</strong></td><td>好調の期間が延び、不調の期間が短くなる</td><td>好調の期間が短くなり、不調の期間が長くなる</td></tr>
<tr><td><strong>ランダム</strong></td><td>変わらない</td><td>変わらない</td></tr>
</tbody></table></div>
<p>活躍できているなら「調子バイオリズム」が得です。逆に、始めたばかりで打てない・抑えられないうちは、不調が長引くことがあります。</p>

<h2>調子のキャンディ3種と使いどき</h2>
<div class="table-scroll"><table class="plain">
<thead><tr><th>アイテム</th><th>効果</th><th>使いどき</th></tr></thead>
<tbody>
<tr><td><strong>調子キープ</strong></td><td>次の調子の変化を無効にする</td><td>{ch(5)}のとき</td></tr>
<tr><td><strong>いきなり調子アップ</strong></td><td>調子が1段階上がる</td><td>{ch(4)}のとき（絶好調になる）</td></tr>
<tr><td><strong>いきなり調子スーパーアップ</strong></td><td>調子が2段階上がる</td><td>{ch(3)}のとき（絶好調になる）</td></tr>
</tbody></table></div>
<p>どれも、無駄づかいしなければ余るほどもらえます。取っておかず、大事な試合ではどんどん使いましょう。</p>
'''
ARTICLE = f'''<h2>絶好調を長く保つには</h2>
<ol>
<li>設定を「調子バイオリズム」にする</li>
<li>普通なら「いきなり調子スーパーアップ」、好調なら「いきなり調子アップ」で、絶好調にする</li>
<li>絶好調のあいだに活躍して、期間を延ばす</li>
<li>調子が変わる前に「調子キープ」を使い、もう一度絶好調を続ける</li>
</ol>

<h2>絶不調になったときは</h2>
<p>絶不調からは、「いきなり調子スーパーアップ」を1つ使っても普通までしか上がりません。絶好調まで一気に上げるなら、2つ必要です。</p>

<h2>よくある質問</h2>
<h3>マイライフで調子を上げる方法は？</h3>
<p>「いきなり調子アップ」「いきなり調子スーパーアップ」のキャンディを使うと、その場で上がります。設定を「調子バイオリズム」にして活躍すれば、好調の期間も延びます。</p>
<h3>ずっと絶好調にできますか？</h3>
<p>何もしなければ、調子は波のように上下します。絶好調のときに「調子キープ」を使うと、次の変化を1回なくせます。</p>
<h3>調子バイオリズムとランダムは、どちらが良いですか？</h3>
<p>活躍できているなら、好調の期間が延びる「調子バイオリズム」です。成績が良くないあいだは不調が長引くので、「ランダム」にしておく手もあります。</p>

<h2>マイライフの他のまとめ</h2>
<ul>
<li><a href="/mylife/">マイライフ 攻略まとめ</a>｜始め方から金特・尻尾・クリスタル・ノビまで、進める順番に</li>
<li><a href="/mylife-start/">始め方・アピールポイント（初期能力の計算）</a></li>
<li><a href="/mylife-nobi/">ノビの上げ方</a></li>
<li><a href="/kintoku/">能力研究所の金特ミッション一覧</a></li>
<li><a href="/shippo/">尻尾の入手方法</a></li>
</ul>
'''
make("mylife-choshi", TITLE, DESC, CSS, BODY, ARTICLE, "")
