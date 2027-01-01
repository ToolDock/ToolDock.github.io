"""気持ち別の顔文字・絵文字のページ（/kaomoji-okoru/ など）を作る。データは scripts/kaomoji/collect.py、動きは kaomoji/kao.js"""
import html, json, os, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkpage import make
from kaomoji_moods import MOODS, qa

CSS = '''
.jump{ display:flex; flex-wrap:wrap; gap:6px; margin:0 0 12px; }
.jump a{ padding:7px 12px; border:1px solid var(--line-input); border-radius:99px; background:#fff; color:var(--ink); text-decoration:none; font-size:.9rem; font-weight:700; }
#q{ width:100%; box-sizing:border-box; font:inherit; font-size:16px; padding:10px 12px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; }
.lv{ margin:20px 0 0; scroll-margin-top:70px; }
.lv h2, #recent h2, .mk h2{ font-size:1.12rem; margin:0 0 2px; padding:0 0 0 10px; border:0; border-left:5px solid var(--lc, var(--c)); background:none; line-height:1.5; }
.lv p.d{ margin:0 0 8px; font-size:.88rem; color:#5c6470; }
.chips{ display:flex; flex-wrap:wrap; gap:8px; }
button.k{ min-height:46px; max-width:100%; padding:8px 13px; border:1px solid var(--line-input); border-radius:10px; background:#fff; color:#1b1f24; font:inherit; font-size:1.06rem; line-height:1.35; cursor:pointer; overflow-wrap:anywhere; }
button.k:hover{ border-color:var(--c); } button.k:active{ background:color-mix(in srgb, var(--c) 14%, #fff); }
.more{ display:block; margin:10px 0 0; padding:9px 16px; border:1px solid var(--line-input); border-radius:99px; background:#fff; color:var(--ink); font:inherit; font-size:.9rem; font-weight:700; cursor:pointer; }
.emo button.k{ font-size:1.7rem; min-width:58px; padding:6px 8px 5px; line-height:1.2; }
.emo button.k small{ display:block; font-size:.72rem; line-height:1.3; color:#3f4752; }
#recent{ margin:14px 0 0; } #hit{ margin-top:14px; }
.mk{ margin:26px 0 0; padding:16px; border:2px solid var(--c); border-radius:10px; scroll-margin-top:70px; }
#made{ margin:12px 0; padding:18px 8px; background:#fff; border:1px solid var(--line); text-align:center; font-size:clamp(1.5rem, 7vw, 2.4rem); line-height:1.4; overflow-wrap:anywhere; }
.mkb{ display:grid; grid-template-columns:1fr 1fr; gap:8px; } .mkb .btn{ padding:13px 6px; }
.prow{ margin:12px 0 0; } .pn{ display:block; font-size:.88rem; font-weight:700; margin-bottom:4px; }
.ps{ display:flex; gap:6px; overflow-x:auto; padding-bottom:6px; }
.ps button{ flex:none; min-width:46px; min-height:42px; padding:4px 10px; border:1px solid var(--line-input); border-radius:8px; background:#fff; color:#1b1f24; font:inherit; font-size:1rem; white-space:pre; cursor:pointer; }
.ps button[aria-pressed="true"]{ border-color:var(--c); background:var(--c); color:#fff; }
#toast{ position:fixed; left:50%; bottom:90px; transform:translateX(-50%); z-index:9999; max-width:88vw; padding:11px 18px; border-radius:10px; background:#1b1f24; color:#fff; font-weight:700; text-align:center; overflow-wrap:anywhere; }
.hoka{ margin-top:24px; } .hoka b{ display:block; margin-bottom:8px; }
.tool-article td.f{ white-space:nowrap; font-size:1.05rem; }
'''
CREDIT = '''
<h2>このページの顔文字について</h2>
<p class="note">「もっと見る」で出る顔文字は、次の公開データから選び、気持ちや強さで分け直したものです。Kaomoji data from <a href="https://fontvibe.ai/tools/kaomoji" rel="nofollow">FontVibe</a> (<a href="https://creativecommons.org/licenses/by/4.0/deed.ja" rel="nofollow">CC BY 4.0</a>)／Mozc（Copyright 2010-2018, Google Inc. BSD 3-Clause License）</p>'''
e = html.escape
chips = lambda L: "".join(f'<button type="button" class="k">{e(x)}</button>' for x in L)


def page(c):
    data = json.loads(Path("kaomoji/data", c["mood"] + ".json").read_text())
    lv, tsuyosa = "", c["mood"] == "okoru"
    for i, (name, color, desc, L) in enumerate(c["levels"], 1):
        assert len(set(L)) == len(L), (name, [x for x in L if L.count(x) > 1])
        n = sum(r[2] == i for r in data) if tsuyosa else 0
        lv += f'''<section class="lv" id="lv{i}" data-lv="{i}" style="--lc:{color}"><h2>{name}</h2><p class="d">{desc}</p>
<div class="chips">{chips(L)}</div>{f'<button type="button" class="more">もっと見る（全部で{n:,}個）</button>' if n else ""}</section>
'''
    if not tsuyosa:
        seen = {x.replace(" ", "") for l in c["levels"] for x in l[3]}
        L = [r[0] for r in data if not r[1] and r[0].replace(" ", "") not in seen][:24]
        lv += f'''<section class="lv" id="motto" data-lv="0"><h2>もっとたくさん見る</h2><p class="d">よく使われている順です。</p>
<div class="chips">{chips(L)}</div><button type="button" class="more">もっと見る（全部で{len(data):,}個）</button></section>
'''
    emo = "".join(f'<button type="button" class="k" data-t="{x}">{x}<small>{n}</small></button>' for x, n in c["emoji"])
    jump = "".join(f'<a href="#lv{i}">{l[0]}</a>' for i, l in enumerate(c["levels"], 1)) + '<a href="#emo">絵文字</a><a href="#tsukuru">作る・ガチャ</a>'
    body = f'''<div class="td-banner">
    <h1>{c["h1"]}</h1>
    <p>{c["lead"]}</p>
</div>
<nav class="jump" aria-label="ページの中の移動">{jump}</nav>
<input type="search" id="q" placeholder="{c["ph"]}" aria-label="顔文字を探す" autocomplete="off">
<section id="recent" hidden><h2>最近コピーしたもの</h2><div class="chips" id="recentList" style="margin-top:8px"></div></section>
<section id="hit" hidden><p class="note" id="hitNote"></p><div class="chips" id="hitList"></div><button type="button" class="more" id="hitMore" hidden>もっと見る</button></section>
<div id="levels">
{lv}<section class="lv emo" id="emo"><h2>{c["word"]}の絵文字</h2><p class="d">下の言葉は、ふだんの使われ方です。</p><div class="chips">{emo}</div></section>
<section class="lv" id="kumi"><h2>絵文字の組み合わせ</h2><p class="d">2つ3つ並べると、気持ちがはっきり伝わります。</p><div class="chips">{chips(c["kumi"])}</div></section>
<section class="lv" id="kigou"><h2>{c["kigou"][0]}</h2><p class="d">{c["kigou"][1]}</p><div class="chips">{chips(c["kigou"][2])}</div></section>
</div>
<section class="mk" id="tsukuru"><h2>{c["word"]}の顔文字を作る</h2>
<div id="made" aria-live="polite"></div>
<div class="mkb"><button type="button" class="btn sub" id="gacha">ガチャを回す</button><button type="button" class="btn" id="copyMade">コピー</button></div>
<div id="parts"></div></section>
<nav class="hoka" aria-label="ほかの気持ち"><b>ほかの気持ちの顔文字</b><div class="jump">{"".join(f'<a href="/{i}/">{e(t)}</a>' for i, t in NAV if i != c["id"])}</div></nav>
<div id="toast" role="status" hidden></div>'''
    art = c["article"] + CREDIT
    kao = json.dumps({"mood": c["mood"], "parts": c["parts"]}, ensure_ascii=False).replace("<", "\\u003c")
    make(c["id"], c["title"], c["desc"], CSS, body, art, f"window.KAO = {kao};", pre_script="")
    p = Path(c["id"], "index.html"); s = p.read_text()
    a = '<div id="related-tools">'; assert s.count(a) == 1
    p.write_text(s.replace(a, f'<script src="/kaomoji/kao.js?v={V}"></script>\n' + a))


OKORU = {
    "id": "kaomoji-okoru", "mood": "okoru", "word": "怒り",
    "title": "怒りの顔文字 (# ﾟДﾟ) と絵文字 😡💢｜押すだけでコピー",
    "desc": "怒りの顔文字と絵文字を強さ順にまとめました。(・へ・) ちょっとムッから (｀Д´) ぷんぷん、(╬ಠ益ಠ) 激怒、(╯°□°)╯︵ ┻━┻ ちゃぶ台返しまで、押すだけでコピーできます。怒りの顔文字を自分で作るメーカーとガチャつき。",
    "h1": '<span class="nb">怒りの顔文字と絵文字</span>',
    "lead": "押すだけでコピーできます。上から順に、怒りが強くなっていきます。",
    "ph": "言葉や記号で探す（ぷん、むか、┻━┻ など）",
    "levels": [
        ("ちょっとムッ", "#e0a100", "すねている、あきれている、少し引っかかっているとき。", [
            "(・へ・)", "(￣^￣)", "(¬_¬)", "(눈_눈)", "(ಠ_ಠ)", "(-_-メ)", "(ー_ー゛)", "(￣︿￣)", "(；¬_¬)", "(－－〆)", "( ˘•ω•˘ )", "(´-ε-`)", "(・ε・｀)", "(￣ε￣)", "(－ε－)ﾌﾞｰﾌﾞｰ", "(￣ー￣メ)ﾁｯ"]),
        ("ぷんぷん", "#ef7d00", "かわいく怒るとき。友だちや恋人に送っても、こわくなりません。", [
            "(｀・ω・´)", "(｀ε´)", "(`ω´)", "٩(๑`^´๑)۶", "٩(๑òωó๑)۶", "(*｀へ´*)", "(#･∀･)", "(｀^´)", "(`・д・´)", "ヽ(`⌒´)ﾉ", "(๑•̀ㅂ•́)و", "(#^.^#)", "(○｀ε´○)ﾌﾟﾝﾌﾟﾝ", "(｀3´)ﾌﾟﾝｽｶ", "ヽ(｀⌒´)ﾉﾑｷｰ", "(•̀ᴗ•́)و ̑̑ﾌﾟﾝ"]),
        ("怒り", "#e0321c", "はっきり怒っているとき。", [
            "(# ﾟДﾟ)", "(｀Д´)", "(#`Д´)", "ヽ(`Д´)ﾉ", "(#`皿´)", "(｀皿´)", "(# ﾟ皿ﾟ)", "(；｀皿´)", "Σ(▼□▼メ)", "(▼皿▼メ)", "(`Д´*)", "(＃`Д´)ﾉ", "(#`Д´)凸", "(っ`Д´)っ", "(｀Д´)ｺﾞﾙｧ", "(# ﾟДﾟ)ﾑｯｷｰ"]),
        ("激怒", "#a30f0f", "もう許せないとき。冗談が通じる相手だけにしておきましょう。", [
            "(╬ಠ益ಠ)", "ლ(ಠ益ಠლ)", "(◣_◢)", "(╬◣д◢)", "(╬ﾟ◥益◤ﾟ)", "щ(ಠ益ಠщ)", "٩(ఠ益ఠ)۶", "(ノಠ益ಠ)ノ", "ヽ(#ಠ益ಠ)ﾉ", "ψ(｀∇´)ψ", "(　ﾟ皿ﾟ)ｷｰｯ!!", "(#ﾟДﾟ)ｺﾞﾙｧ!!", "(╬￣皿￣)", "(ꐦ°᷄д°᷅)", "(ꐦ ಠ皿ಠ )", "ヽ(ﾟ皿ﾟ)ﾉ━━!!"]),
        ("ちゃぶ台返し", "#6b2a8c", "全部ひっくり返したいとき。最後の2つは、あとで元に戻す用です。", [
            "(╯°□°)╯︵ ┻━┻", "(ノಠ益ಠ)ノ彡┻━┻", "(ノ｀Д´)ノ彡┻━┻", "(ノ-_-)ノ~┻━┻", "(ﾉ｀□´)ﾉ⌒┻━┻", "(╯‵□′)╯︵┻━┻", "┻━┻ ︵ヽ(`Д´)ﾉ︵ ┻━┻", "(┛◉Д◉)┛彡┻━┻", "(ノToT)ノ ~┻┻", "(ノ；ω；)ノ ~┻━┻", "(╯°Д°)╯︵ /(.□ . \\)", "ʕノ•ᴥ•ʔノ ︵ ┻━┻", "┬─┬ノ( º _ ºノ)", "┬─┬ノ(ಠ_ಠノ)"]),
    ],
    "emoji": [("😒", "しらける"), ("🙄", "あきれる"), ("🤨", "どういうこと"), ("😑", "無言"), ("🫤", "なんだかなあ"), ("😣", "がまん"), ("😤", "ぷんぷん"), ("😾", "ぷいっ"), ("🙎", "ふくれる"), ("😠", "怒る"), ("😡", "かなり怒る"), ("💢", "怒りマーク"), ("🗯️", "どなる"),
              ("👿", "激怒"), ("🤬", "暴言"), ("🤯", "爆発"), ("👹", "鬼"), ("👺", "天狗"), ("👊", "パンチ"), ("✊", "こぶし"), ("👎", "ダメ"), ("🙅", "お断り"), ("🔥", "燃える"), ("🌋", "噴火"), ("⚡", "雷"), ("💥", "どかん"), ("💣", "爆発寸前"), ("🧨", "着火")],
    "kumi": ["😤💨", "😠💢", "😡💢💢", "😡🔥", "🙄💭", "😒👎", "😾💢", "👿🔥", "😡👊💥", "💣💥😡", "🌋😡🌋", "👹🔥👹", "😡🗯️", "😤🙅", "😠➡️😮‍💨", "😡➡️🍰➡️😊"],
    "kigou": ("怒りのマークと記号", "顔文字の前やうしろに足すと、怒っている感じが強くなります。", ["💢", "╬", "#", "♯", "メ", "〆", "ꐦ", "益", "皿", "凸", "Д", "▼", "◣", "◢", "┻━┻", "┳━┳", "︵", "彡", "ｺﾞｺﾞｺﾞ…", "ﾑｶｯ", "ﾌﾟﾝﾌﾟﾝ", "ｲﾗｯ", "ﾋﾞｷﾋﾞｷ", "‼️", "⁉️"]),
    "parts": {
        "me": {"name": "目", "list": [["｀", "´"], ["ಠ", "ಠ"], ["▼", "▼"], ["눈", "눈"], ["ò", "ó"], ["•̀", "•́"], ["◣", "◢"], ["≧", "≦"], ["＞", "＜"], ["￣", "￣"], ["ﾟ", "ﾟ"], ["¬", "¬"], ["－", "－"], ["°", "°"], ["◥", "◤"], ["Φ", "Φ"]]},
        "kuchi": {"name": "口", "list": ["Д", "皿", "益", "へ", "ω", "ε", "^", "□", "_", "д", "o", "△", "3", "︿", "ヘ", "ㅂ", "∀"]},
        "hoho": {"name": "怒りマーク・ほっぺ", "nashi": 0.25, "list": [["", ""], ["#", ""], ["╬", ""], ["", "メ"], ["💢", ""], ["ꐦ", ""], ["*", "*"], ["；", ""], ["○", "○"], ["๑", "๑"], ["", "〆"], ["#", "#"]]},
        "rin": {"name": "輪かく", "nashi": 0.6, "list": [["(", ")"], ["（", "）"], ["ʕ", "ʔ"], ["[", "]"], ["|", "|"], ["<(", ")>"], ["༼", "༽"], ["川", "川"]]},
        "te": {"name": "手", "nashi": 0.25, "list": [["", ""], ["ヽ", "ﾉ"], ["٩", "۶"], ["", "ﾉ"], ["ლ", "ლ"], ["щ", "щ"], ["ψ", "ψ"], ["Σ", ""], ["", "凸"], ["", "و"], ["(ﾉ", "ﾉ"], ["ｏ", "ｏ"], ["", "σ"]]},
        "ato": {"name": "うしろに足す", "nashi": 0.45, "list": ["", " ┻━┻", "彡┻━┻", "︵ ┻━┻", "ﾌﾟﾝﾌﾟﾝ", "ﾑｷｰ", "ｺﾞﾙｧ", "ﾑｶｯ", "ﾌﾝｯ", "ﾌﾞｰﾌﾞｰ", "ﾁｯ", "!!", "💢", "💨", "🔥", "=3"]},
    },
    "article": '''<h2>誤解されやすい怒りの絵文字と顔文字</h2>
<p>怒りの絵文字は、送った側と受け取った側で意味がずれやすいものです。迷ったら次の表で確かめてください。</p>
<table><thead><tr><th>文字</th><th>気をつけること</th></tr></thead><tbody>
<tr><td class="f">😤</td><td>日本では「ぷんぷん」の意味でよく使われますが、文字コードでの名前は「勝ち誇った顔」です。「やってやるぞ」「ふふん」と受け取る人もいます</td></tr>
<tr><td class="f">😡 と 😠</td><td>赤い😡のほうが強く見えます。軽く怒るなら😠か😤にしておくと安心です</td></tr>
<tr><td class="f">🤬</td><td>記号で口が隠れているのは「人に言えないほどひどい言葉」という意味です。相手に向けるとけんかになりかねません</td></tr>
<tr><td class="f">凸</td><td>中指を立てた手の形です。海外ではとても失礼な合図なので、冗談が通じる相手だけにしましょう</td></tr>
<tr><td class="f">(｀・ω・´)</td><td>怒っているように見えますが、ふつうは「キリッ」「がんばるぞ」の意味で使います</td></tr>
<tr><td class="f">(#^ω^)</td><td>笑顔に「#」が付くと「笑っているけれど怒っている」になります。静かな怒りなので、かえってこわく見えます</td></tr>
</tbody></table>
<h2>怒りの顔文字の作り方</h2>
<p>怒った顔は、次の4つの組み合わせでできています。上のメーカーで部品を入れかえると、違いがよくわかります。</p>
<ul>
<li><strong>つり上がった目</strong>：「｀」と「´」を並べると、まゆ毛がつり上がります。逆の「´」「｀」にすると悲しい顔になるので、向きに注意してください</li>
<li><strong>口</strong>：「へ」はすねた口、「Д」はどなる口、「皿」「益」は歯を食いしばった口です。右へ行くほど強い怒りになります</li>
<li><strong>怒りマーク</strong>：「#」「╬」「メ」は、ひたいに浮いた血管のしるしです。漫画の💢と同じ役目をします</li>
<li><strong>手と物</strong>：「ヽ」「ﾉ」で腕を振り上げ、「┻━┻」を足すとちゃぶ台返しになります</li>
</ul>
<h2>よくある質問</h2>
<p><strong>Q. コピーした顔文字はどこで使えますか？</strong><br>
A. LINE・X・Instagram・メールなど、文字を入力できる所ならどこでも貼り付けられます。</p>
<p><strong>Q. 顔文字が四角や空白になるのはなぜですか？</strong><br>
A. 受け取った人の端末に、その文字の形が入っていないからです。「ꐦ」「ఠ」のような外国の文字を使ったものに多く、(｀Д´) のような昔からある形なら、ほぼどの端末でも同じように見えます。</p>
<p><strong>Q. かわいく怒りたいときはどれがいいですか？</strong><br>
A. 「ぷんぷん」の ٩(๑`^´๑)۶ や (○｀ε´○)ﾌﾟﾝﾌﾟﾝ がおすすめです。絵文字なら😤💨がやわらかく見えます。</p>
''',
}


def iriguchi():
    """/kaomoji/（顔文字メーカーと、絵文字・記号のぜんぶ）"""
    L = [OKORU] + MOODS
    allp = {c["mood"]: c["parts"] for c in L}
    mix = {}
    for k in ("me", "kuchi", "hoho", "rin", "te", "ato"):
        out = []
        for c in L:
            out += [x for x in c["parts"][k]["list"] if x not in out]
        mix[k] = {**WARAU["parts"][k], "list": out}
    mix["hoho"]["name"] = "ほっぺ・汗・怒りマーク"
    allp["mix"] = mix
    n = {f.stem: len(json.loads(f.read_text())) for f in Path("kaomoji/data").glob("*.json")}
    kao = sum(v for k, v in n.items() if k not in ("emoji", "kigou"))
    moods = '<button type="button" data-m="mix" aria-pressed="true">ぜんぶ</button>' + "".join(f'<button type="button" data-m="{c["mood"]}" aria-pressed="false">{c["word"]}</button>' for c in L)
    cats = "".join(f'<button type="button" data-m="{k}" aria-pressed="false">{t}</button>' for k, t in HOKA)
    ecats = "".join(f'<button type="button" data-g="{g}" aria-pressed="false">{t}</button>' for g, t in EGROUP)
    cards = "".join(f'<a href="/{c["id"]}/"><b>{c["word"]}</b><span>{e("　".join(c["rei"]))}</span></a>' for c in L)
    body = f'''<div class="td-banner">
    <h1>顔文字メーカー</h1>
    <p>目・口・手を選ぶだけで、自分だけの顔文字が作れます。できた顔文字は押すだけでコピーできます。</p>
</div>
<section class="mk" id="tsukuru" style="margin-top:0"><h2>顔文字を作る</h2>
<div class="seg" id="moods" role="group" aria-label="気持ち">{moods}</div>
<div id="made" aria-live="polite"></div>
<div class="mkb"><button type="button" class="btn sub" id="gacha">ガチャを回す</button><button type="button" class="btn" id="copyMade">コピー</button></div>
<div id="parts"></div></section>
<section id="recent" hidden><h2>最近コピーしたもの</h2><div class="chips" id="recentList" style="margin-top:8px"></div></section>
<section class="lv" id="kimochi"><h2>気持ちで探す</h2><p class="d">顔文字と絵文字を、気持ちの強さの順に並べたページです。</p><div class="cards">{cards}</div></section>
<section class="lv" id="hokano"><h2>ほかの顔文字</h2><p class="d">全部で{kao:,}個あります。見たい種類を押してください。</p>
<div class="seg" id="kCats" role="group" aria-label="顔文字の種類">{cats}</div>
<input type="search" id="kq" placeholder="この中から探す" aria-label="この種類の顔文字を探す" autocomplete="off" hidden><p class="note" id="kNote"></p><div class="chips" id="kList"></div><button type="button" class="more" id="kMore" hidden>もっと見る</button></section>
<section class="lv emo2" id="emoji"><h2>絵文字と記号をぜんぶ見る</h2><p class="d">絵文字{n["emoji"]:,}種類と、キーボードでは出しにくい記号{n["kigou"]:,}個です。</p>
<input type="search" id="eq" placeholder="言葉で探す（ねこ、お茶、ハート、矢印 など）" aria-label="絵文字を探す" autocomplete="off">
<div class="seg" id="eCats" role="group" aria-label="絵文字の種類">{ecats}</div>
<label class="skin"><input type="checkbox" id="skin"> 肌の色違いも出す</label><p class="note" id="eNote"></p><div class="chips" id="eList"></div><button type="button" class="more" id="eMore" hidden>もっと見る</button></section>
<div id="toast" role="status" hidden></div>'''
    art = '''<h2>顔文字の作り方</h2>
<p>顔文字は「輪かくの中に、目・口・目を並べる」のが基本の形です。そこへほっぺや手を足すと、気持ちがはっきりします。</p>
<table><thead><tr><th>部品</th><th>気持ちの変わり方</th></tr></thead><tbody>
<tr><td>目</td><td>^ ^ は笑顔、｀ ´ は怒り、´ ｀ は困り顔や泣き顔、ﾟ ﾟ は驚き、- - は眠い顔になります。｀と´は左右を入れかえるだけで、怒りと悲しみが入れかわります</td></tr>
<tr><td>口</td><td>ω はおだやか、▽ と ∀ は大きく笑う口、Д はさけぶ口、へ はすねた口、﹏ はふるえる口です</td></tr>
<tr><td>ほっぺ・しるし</td><td>* や 〃 は照れ、; は汗や涙、# や ╬ は怒りマークです</td></tr>
<tr><td>手</td><td>ヽ ﾉ と ＼ ／ はバンザイ、٩ و はガッツポーズ、づ づ はハグ、m m はお辞儀です</td></tr>
<tr><td>うしろ</td><td>zzz は寝息、=3 はため息、┻━┻ はちゃぶ台、☆彡 は流れ星です</td></tr>
</tbody></table>
<h2>特別な文字の入力のしかた</h2>
<p>よく使う部品は、ひらがなを変換するだけでも出せます。出てこないものは上の「記号」から押してコピーしてください。</p>
<table><thead><tr><th>文字</th><th>読み</th></tr></thead><tbody>
<tr><td>ω　Σ　ε　σ</td><td>おめが　しぐま　いぷしろん　しぐま</td></tr>
<tr><td>Д　д</td><td>でー</td></tr>
<tr><td>∀　∇</td><td>すべて　なぶら</td></tr>
<tr><td>▽　△　☆　♪</td><td>さんかく　さんかく　ほし　おんぷ</td></tr>
<tr><td>（´・ω・｀）</td><td>「かおもじ」や「しょぼーん」で、できあがった顔が出る端末もあります</td></tr>
</tbody></table>
<p class="note">変換の候補に出るかどうかは、お使いの端末や文字入力アプリによって違います。</p>
''' + qa(("作った顔文字はほかの人と同じになりますか？", "部品の組み合わせは何百万通りもあるので、同じものができることはめったにありません。作った顔文字は自由に使えます。"), ("絵文字が四角になるのはなぜですか？", "新しくできた絵文字に、お使いの端末がまだ対応していないためです。端末を更新すると見えるようになることがあります。"), ("作った顔文字を保存できますか？", "コピーした顔文字は「最近コピーしたもの」に12個まで残ります。よく使うものは、スマホの辞書に登録しておくと便利です。")) + CREDIT
    data = json.dumps({"parts": mix, "all": allp}, ensure_ascii=False).replace("<", "\\u003c")
    make("kaomoji", ITITLE, IDESC, CSS + ICSS, body, art, f"window.KAO = {data};")
    p = Path("kaomoji/index.html"); s = p.read_text()
    a = '<div id="related-tools">'; assert s.count(a) == 1
    p.write_text(s.replace(a, f'<script src="/kaomoji/kao.js?v={V}"></script>\n<script src="/kaomoji/all.js?v={V}"></script>\n' + a))


V = 2   # kao.js・all.js を直したら上げる
ITITLE = "顔文字メーカー｜目・口・手を選んで自分だけの顔文字を作る"
IDESC = "目・口・ほっぺ・手を選ぶだけで、自分だけの顔文字が作れるメーカー。気持ちを選んで回すガチャつき。笑う・泣く・怒る・照れるなどの顔文字一覧と、すべての絵文字・飾りの記号も、押すだけでコピーできます。"
ICSS = '''
.seg{ display:flex; flex-wrap:wrap; gap:6px; margin:10px 0; }
.seg button{ padding:8px 12px; border:1px solid var(--line-input); border-radius:99px; background:#fff; color:var(--ink); font:inherit; font-size:.9rem; font-weight:700; cursor:pointer; }
.seg button[aria-pressed="true"]{ background:var(--c); border-color:var(--c); color:#fff; }
.cards{ display:grid; grid-template-columns:repeat(auto-fit, minmax(min(100%, 250px), 1fr)); gap:8px; }
.cards a{ display:block; padding:11px 14px; border:1px solid var(--line-input); border-radius:10px; background:#fff; color:var(--ink); text-decoration:none; }
.cards b{ display:block; } .cards span{ font-size:.95rem; color:#3f4752; }
#eq, #kq{ width:100%; box-sizing:border-box; font:inherit; font-size:16px; padding:10px 12px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; }
.emo2 button.k{ font-size:1.6rem; min-width:54px; padding:5px 8px; }
.skin{ font-size:.9rem; } .note{ margin:6px 0; }
'''
HOKA = [("aisatsu", "あいさつ"), ("ouen", "応援・なぐさめ"), ("komaru", "困る・しらける"), ("doya", "得意げ・ウインク"), ("kowai", "こわい"), ("doubutsu", "動物"), ("taberu", "食べる・飲む"), ("ongaku", "音楽"), ("kaku", "書く"), ("kakureru", "かくれる・走る"), ("tatakau", "たたかう"), ("kirakira", "きらきら"), ("hoka", "そのほか")]
EGROUP = [("Smileys & Emotion", "顔・気持ち"), ("People & Body", "人・手"), ("Animals & Nature", "動物・自然"), ("Food & Drink", "食べ物"), ("Activities", "遊び・行事"), ("Travel & Places", "乗り物・場所"), ("Objects", "物"), ("Symbols", "マーク"), ("Flags", "旗"), ("kigou", "飾りの記号")]
for c, r in zip([OKORU] + MOODS, [["(# ﾟДﾟ)", "😡💢"], ["(´；ω；｀)", "😭💧"], ["(≧▽≦)", "😂🤣"], ["ヽ(´▽｀)ノ", "🎉😆"], ["Σ(ﾟДﾟ)", "😲❗"], ["m(_ _)m", "🙏"], ["(*´ω｀*)", "🥰💕"], ["(´-ω-｀)", "😴💤"]]):
    c["rei"] = r
WARAU = next(c for c in MOODS if c["mood"] == "warau")
NAV = [("kaomoji-okoru", "怒り (# ﾟДﾟ)"), ("kaomoji-naku", "泣く (´；ω；｀)"), ("kaomoji-warau", "笑う (≧▽≦)"), ("kaomoji-yorokobu", "喜ぶ ヽ(´▽｀)ノ"), ("kaomoji-odoroku", "驚く Σ(ﾟДﾟ)"),
       ("kaomoji-ayamaru", "謝る・お願い m(_ _)m"), ("kaomoji-tereru", "照れる・好き (*´ω｀*)"), ("kaomoji-nemui", "疲れた・眠い (´-ω-｀)"), ("kaomoji", "顔文字メーカー")]
if __name__ == "__main__":
    for c in [OKORU] + MOODS:
        page(c)
    iriguchi()
