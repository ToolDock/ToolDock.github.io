import sys, re, json
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make, BASE_CSS
R = ""
satei = open(R+"satei/index.html").read()
D = json.loads(re.search(r"var DATA = (\{.*?\});\n", satei).group(1))
ml = open(R+"kintoku/index.html").read()
ek = open(R+"eikan-kintoku/index.html").read()
def norm(n): return n.replace("Ｋ","K")
SV = {norm(n): v for n, v in D["batterKintoku"]}
PV = {norm(n): v for n, v in D["pitcherKintoku"]}

# 名前, もとになる特能, 効果（自分の言葉）, 要確認
B = [
("安打製造機","アベレージヒッター","ミート打ちで、ヒット性の当たりがかなり出やすくなる"),
("アーチスト","パワーヒッター","強振で、ホームラン性の打球がかなり出やすくなる"),
("広角砲","広角打法","強振で流し打ちをしても、打球の勢いがほとんど落ちない"),
("引っ張り屋","プルヒッター","強振で引っ張ると、かなり強い打球が飛ぶ"),
("芸術的流し打ち","流し打ち","ミート打ちで流すと、打球が切れずにヒットになりやすい（流し打ちより強い）"),
("勝負師","チャンスA","得点圏にランナーがいるとき、ミート+20・パワー+15"),
("恐怖の満塁男","満塁男","満塁のとき、ミート+20・パワー+20"),
("伝説のサヨナラ男","サヨナラ男","サヨナラ勝ちになる場面で、ミート+20・パワー+20"),
("代打の神様","代打○","代打で出たとき、ミート+25・パワー+20"),
("切り込み隊長","チャンスメーカー","ランナーがいないとき、ミート+15・パワー+10"),
("一球入魂","初球○","1ストライクを取られるまで、ミート+15・パワー+10"),
("火事場の馬鹿力","逆境○","試合の終盤に負けているとき、ミート+20・パワー+20"),
("大番狂わせ","意外性","スタメンで出て、5回以降の同点か終盤の負け・同点の場面でランナーがいると、パワーがSになる"),
("ヒートアップ","窮地○","ストライクが1つ増えるごとに、ミート+8・パワー+8"),
("メッタ打ち","固め打ち","その試合で2安打以上なら、3打席目からミート+20・パワー+5"),
("おかわり","マルチ弾","その試合でホームランを打っていると、パワーが大きく上がる"),
("渾身の決勝打","決勝打","6回以降の同点か負けている場面で、ランナーが還れば勝ち越しのとき、ミート+12"),
("逆襲","リベンジ","前の打席で抑えられた投手に、ミート+10・パワー+5"),
("左腕キラー","対左投手A","左投手に、ミート+20・パワー+15"),
("エースキラー","対エース○","エース級の投手に、ミート+15・パワー+15"),
("ストレートキラー","対ストレート○","ストレートを打つと、打球がとても強くなる（特殊なストレートは除く）"),
("高球必打","ハイボールヒッター","高めの球を打つと、打球がかなり速くなる"),
("低球必打","ローボールヒッター","低めの球を打つと、打球がかなり速くなる"),
("内角必打","インコースヒッター","内角の球を打つと、打球がかなり速くなる"),
("外角必打","アウトコースヒッター","外角の球を打つと、打球がかなり速くなる"),
("威圧感","存在感","相手投手の球速-2km/h・コントロール-10・スタミナ消費+15。自分の前の打者の打席でも効く"),
("精神的支柱","ムード○","味方投手のコントロール+10、味方打者のミート+10・パワー+5"),
("トリックスター","かく乱","塁に出ると、相手投手のスタミナが減りやすく、内野の守備も下がる（この能力の走者が増えるほど強く効く）"),
("電光石火","盗塁A","盗塁の足が大きく上がる。一塁走者のときは、相手投手のコントロール-10・スタミナ消費+10"),
("ロケットスタート","内野安打○","打ったあとの走り出しがとても速く、内野安打になりやすい"),
("高速ベースラン","走塁A","盗塁以外の走塁で、足が大きく上がる"),
("重戦車","ホーム突入","本塁のクロスプレーで、50%の確率で捕手がボールをこぼす"),
("気迫ヘッド","ヘッドスライディング","際どいタイミングで塁に着くとき、ヘッドスライディングをする"),
("魔術師","守備職人","守備で送球と背走が速くなり、動き出しも早くなる"),
("高速レーザー","レーザービーム","外野からの送球が、低くとても速くなる"),
("ストライク送球","送球A","送球がほとんどそれない"),
("バズーカ送球","—","捕手のとき、盗塁を刺す送球が低くなる"),
("球界の頭脳","キャッチャーA","捕手のとき、投手のコントロール+15・スタミナ消費-11（投手が不調なら球速+2km/h）"),
("鉄の壁","ホーム死守","捕手のとき、相手の「ホーム突入」「重戦車」が25%しか起きない"),
("ささやき戦術","—","捕手のとき、得点圏にランナーがいると、相手打者のミート-5・パワー-5"),
("鉄人","ケガしにくさA","ケガをとてもしにくくなる"),
]
P = [
("怪童","ノビA","ストレートが、球速よりずっと速く見える"),
("ハイスピンジャイロ","ジャイロボール","ストレートがジャイロ回転し、球速よりとても速く見える"),
("驚異の切れ味","キレ○","変化球の曲がり始めがとても遅く、打者の近くで曲がる"),
("怪物球威","重い球","球がとても重く、打たれても飛びにくい"),
("本塁打厳禁","逃げ球","失投がど真ん中に行く確率が2.5%に下がる（ふつうは10%）"),
("ドクターK","奪三振","2ストライクに追い込むと、球速+4km/h・変化量+2"),
("精密機械","低め○","低めへのコントロールがとても良くなる"),
("変幻自在","緩急○","速い球と遅い変化球を続けると、ストレートはかなり速く見え、変化球は曲がり始めがかなり遅くなる"),
("暴れ球","荒れ球","ストレートのノビがさらに良くなるが、コースはブレやすい（コントロール-20ほど）"),
("ディレイドアーム","球持ち○","球持ちがさらに長くなり、腕の振りが見えにくい"),
("クロスキャノン","クロスファイヤー","対角線のコース（右投手なら左打者の内角）に投げると、球速よりとても速く見える"),
("内角無双","内角攻め","内角に投げると、ナイスピッチになりやすく、球威も大きく上がる"),
("強心臓","対ピンチA","得点圏にランナーがいるとき、球速+2km/h・変化量+3"),
("不屈の魂","打たれ強さA","打たれても、動揺状態にほとんどならない"),
("左キラー","対左打者A","左打者に、球速+3km/h・コントロール+7・スタミナ消費-7"),
("主砲キラー","対強打者○","ミートB以上かパワーA以上の打者に、球速+3km/h・変化量+1。変化球も打者の近くで曲がる"),
("威圧感","存在感","2番手以降で投げるとき、相手打者のミート-20・パワー-20"),
("走者釘付","クイックA","投球モーションがさらに速くなり、盗塁されにくい"),
("勝利の星","勝ち運","投げている間、味方打者のミート+5・パワー+5"),
("終盤力","尻上がり","先発で、勝っているか3点差以内の負けのとき、終盤に球速+4km/h・コントロール+10・変化量+2"),
("トップギア","立ち上がり○","先発の1〜2回、球速+4km/h・コントロール+13・変化量+2"),
("ギアチェンジ","—","先発の5回以降、3点以内のリードか同点でランナーがいると、球速+1km/h・コントロール+10。変化球も打者の近くで曲がる"),
("ド根性","根性○","先発でスタミナが切れても、能力の下がり方が早めに止まる"),
("闘魂","闘志","スタミナが残っていて、2点差以内のリードか負け・自責点2以下のとき、球が重くなり、動揺しにくく、相手の「威圧感」も効かない"),
("完全燃焼","全開","得点圏にランナーがいてスタミナが30%以上残っていると、球が重くノビも良くなる（スタミナの減りは2倍）"),
("超投打躍動","投打躍動","投手で出て、2失点以下ならミート・パワーが、1安打以上ならコントロール・変化量が大きく上がる"),
("鉄腕","調子安定","調子による能力の変化がほとんどない"),
("ガソリンタンク","回復A","登板後のスタミナ回復がとても早い"),
("鉄人","ケガしにくさA","ケガをとてもしにくくなる"),
]
def row(side, t, vals):
    name, lower, eff = t[0], t[1], t[2]
    unsure = len(t) > 3
    v = vals.get(name)
    sv = f'{v}' if v else ('<span class="note">能力に含む</span>' if lower.endswith("A") else '<span class="note">—</span>')
    inml = f'<tr id="{name}">' in ml or f'<tr id="{name}-' in ml
    inek = f'id="kt-{name}"' in ek
    get = []
    if inml: get.append(f'<a href="/kintoku/#{name}">マイライフ</a>')
    if inek: get.append(f'<a href="/eikan-kintoku/#kt-{name}">栄冠ナイン</a>')
    gs = "・".join(get) or '<span class="note">サクセスなど</span>'
    rid = ("b-" if side=="b" else "p-") + name
    return (f'<tr id="{rid}" data-s="{side}" data-ml="{int(inml)}" data-ek="{int(inek)}" data-k="{name}{lower}{eff}">'
            f'<td class="kn">{name}</td><td>{eff}</td><td>{lower}</td><td class="num">{sv}</td><td>{gs}</td></tr>'), unsure
rows=[]; uns=[]
for t in B:
    r,u=row("b",t,SV); rows.append(r); u and uns.append(("野手",t))
for t in P:
    r,u=row("p",t,PV); rows.append(r); u and uns.append(("投手",t))
missing=[n for n,_ in D["batterKintoku"] if norm(n) not in {t[0] for t in B}]+[n for n,_ in D["pitcherKintoku"] if norm(n) not in {t[0] for t in P}]
assert not missing, missing
NB, NP = len(B), len(P)

title = "パワプロ2026-2027 金特一覧｜野手・投手の全金特の効果と査定、青特との対応・取り方"
desc = f"パワプロ2026-2027の金特（金色の特殊能力）一覧。野手{NB}種・投手{NP}種の効果、もとになる青特、査定値、マイライフ・栄冠ナインでの取り方をまとめました。金特名や効果で検索・絞り込みできます。"
css = BASE_CSS + '''
.ktabs{ display:flex; gap:0; border-bottom:2px solid var(--line); margin:0 0 12px; }
.ktabs button{ flex:1; padding:10px 6px; border:0; background:none; font:inherit; font-weight:700; color:#5c6470; cursor:pointer; border-bottom:3px solid transparent; margin-bottom:-2px; }
.ktabs button.on{ color:var(--c); border-bottom-color:var(--c); }
.kf{ display:flex; flex-wrap:wrap; gap:8px 14px; align-items:center; margin:0 0 10px; }
.kf input[type="search"]{ font:inherit; font-size:16px; padding:7px 9px; border:1px solid var(--line-input); border-radius:var(--r-ctl); flex:1 1 220px; min-width:0; }
.kf label{ font-size:.9rem; white-space:nowrap; }
table.kt{ width:100%; border-collapse:collapse; font-size:.9rem; }
table.kt th, table.kt td{ border:1px solid var(--line); padding:6px 8px; text-align:left; vertical-align:top; }
table.kt th{ background:var(--surface-2, #f4f4f2); white-space:nowrap; }
table.kt td.kn{ font-weight:800; color:#a8740a; white-space:nowrap; }
table.kt th:nth-child(2){ width:46%; }
table.kt td:nth-child(3), table.kt td:nth-child(5){ font-size:.85rem; }
table.kt td:nth-child(5), table.kt td.num{ white-space:nowrap; }
table.kt td.num .note{ font-size:.78rem; }
table.kt tr:target td{ background:#fff7d6; }
.kcount{ font-size:.85rem; color:#5c6470; margin:0 0 6px; }
@media (max-width:760px){
  table.kt thead{ display:none; }
  table.kt, table.kt tbody{ display:block; }
  table.kt tr{ display:grid; grid-template-columns:1fr auto; border:1px solid var(--line); border-top:0; padding:8px 10px; }
  table.kt tr:first-child{ border-top:1px solid var(--line); }
  table.kt tr[hidden]{ display:none; }
  table.kt td{ border:0; padding:0; }
  table.kt td.kn{ grid-column:1; font-size:1rem; }
  table.kt td.num{ grid-column:2; grid-row:1; font-size:.82rem; color:#5c6470; }
  table.kt td.num::before{ content:"査定 "; }
  table.kt td:nth-child(2){ grid-column:1 / -1; margin:2px 0; }
  table.kt td:nth-child(3){ grid-column:1 / -1; font-size:.82rem; color:#5c6470; }
  table.kt td:nth-child(3)::before{ content:"もとの青特："; }
  table.kt td:nth-child(5){ grid-column:1 / -1; font-size:.82rem; }
  table.kt td:nth-child(5)::before{ content:"取り方："; color:#5c6470; }
}
'''
body = f'''<div class="td-banner">
    <h1>パワプロ2026-2027 金特一覧</h1>
    <p>金特（金色の特殊能力）を、野手{NB}種・投手{NP}種まとめました。効果・もとになる青特・査定値・取り方がひと目で分かります。</p>
</div>
<div class="ktabs" role="tablist"><button type="button" data-t="b" class="on">野手の金特（{NB}）</button><button type="button" data-t="p">投手の金特（{NP}）</button></div>
<div class="kf">
<input type="search" id="kq" placeholder="金特名・効果・青特で検索（例：チャンス、ストレート）" aria-label="検索">
<label><input type="checkbox" id="kml"> マイライフで取れる</label>
<label><input type="checkbox" id="kek"> 栄冠ナインで取れる</label>
</div>
<p class="kcount" id="kcount"></p>
<div class="table-scroll"><table class="kt">
<thead><tr><th>金特</th><th>効果</th><th>もとの青特</th><th>査定</th><th>取り方</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div>
<p class="note">効果の数値は、攻略サイトや検証の情報を集めた推定値です。査定は、能力査定シミュレーターで使っている値（大きいほど査定が上がる）。「能力に含む」は、基礎能力のランクAの上にあたる金特で、査定は能力の値に含まれます。取り方のリンクは、マイライフの金特ミッション・栄冠ナインの転生選手の一覧の、その金特の行に飛びます。</p>
'''
article = '''<h2>金特とは</h2>
<p>金特は、青い特殊能力（青特）をさらに強くした、金色の特殊能力です。たとえば「パワーヒッター」が「アーチスト」に、「キレ○」が「驚異の切れ味」になります。基礎能力のランクAのさらに上にあたる金特（チャンスAの上の「勝負師」、ノビAの上の「怪童」など）もあります。</p>
<h2>査定値の見方</h2>
<p>査定値は、選手の総合力（査定）にどれだけ効くかのめやすです。同じ金特でも、査定の上がり方には差があります。</p>
<ul>
<li>野手は「安打製造機」「アーチスト」「広角砲」「引っ張り屋」が25で、もっとも高い</li>
<li>投手は「ドクターK」が25、「暴れ球」が24で高い</li>
<li>「威圧感」は20、「ささやき戦術」「バズーカ送球」「ギアチェンジ」は15と低め</li>
</ul>
<p>自分の選手の査定を計算したいときは、<a href="/satei/">パワプロ能力査定シミュレーター</a>で金特を選ぶと、査定がどれだけ上がるか分かります。</p>
<h2>金特の取り方</h2>
<h3>マイライフ：能力研究所の金特ミッション</h3>
<p>マイライフでは、能力研究所で金特ミッションを受けて、条件を達成すると金特が取れます。条件と対象の地域は<a href="/kintoku/">マイライフ 金特ミッション一覧</a>にまとめています。</p>
<h3>栄冠ナイン：転生選手</h3>
<p>栄冠ナインでは、転生選手が最初から金特を持っています。どの転生選手がどの金特を持っているかは<a href="/eikan-kintoku/">栄冠ナイン 金特一覧</a>で探せます。</p>
<h3>サクセス</h3>
<p>サクセスでは、イベントやコツで青特を取り、金特に上げるのが基本です。シナリオごとに取りやすい金特が違います。</p>
<h2>よくある質問</h2>
<h3>金特は青特がないと取れない？</h3>
<p>サクセスでは、多くの金特が青特からの上書きです。マイライフの金特ミッションは、青特がなくても条件を満たせば取れます。</p>
<h3>査定値の高い金特は？</h3>
<p>野手は安打製造機・アーチスト・広角砲・引っ張り屋（25）、投手はドクターK（25）です。</p>
'''
script = r'''
(function(){
  var cur = "b";
  try { var h = location.hash.slice(1); if (decodeURIComponent(h).indexOf("p-") === 0) cur = "p"; } catch(e){}
  var rows = [].slice.call(document.querySelectorAll("table.kt tbody tr"));
  var q = document.getElementById("kq"), ml = document.getElementById("kml"), ek = document.getElementById("kek");
  function apply(){
    var s = q.value.trim(), n = 0;
    rows.forEach(function(r){
      var ok = r.dataset.s === cur && (!s || r.dataset.k.indexOf(s) >= 0) && (!ml.checked || r.dataset.ml === "1") && (!ek.checked || r.dataset.ek === "1");
      r.hidden = !ok; if (ok) n++;
    });
    document.getElementById("kcount").textContent = n + "件";
    document.querySelectorAll(".ktabs button").forEach(function(b){ b.classList.toggle("on", b.dataset.t === cur); });
  }
  document.querySelectorAll(".ktabs button").forEach(function(b){ b.addEventListener("click", function(){ cur = b.dataset.t; apply(); }); });
  [q, ml, ek].forEach(function(el){ el.addEventListener("input", apply); el.addEventListener("change", apply); });
  apply();
})();
'''
make("kintoku-list", title, desc, css, body, article, script)
print("uns", [(s,t[0]) for s,t in uns])
