import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from mkpage import make

# 恵方：西暦の下1桁（十干）で決まる。0・5年=庚（西南西やや西 255°）、1・3・6・8年=丙（南南東やや南 165°）、
# 2・7年=壬（北北西やや北 345°）、4・9年=甲（東北東やや東 75°）
def ehou(y):
    d = y % 10
    if d in (4, 9): return ("東北東やや東", 75)
    if d in (0, 5): return ("西南西やや西", 255)
    if d in (2, 7): return ("北北西やや北", 345)
    return ("南南東やや南", 165)

TITLE = "恵方巻の方角2027はどっち？北北西やや北｜スマホで向きがわかる恵方コンパス"
DESC = "2027年（令和9年）の節分の恵方は「北北西やや北」（壬の方角）。スマホをかざすと恵方の向きを矢印で教えてくれるコンパスつき。恵方の決まり方、2026〜2035年の恵方の一覧、節分の日付、恵方巻の食べ方もまとめています。"

yrs = "\n".join(f'<tr><td>{y}年</td><td>{ehou(y)[0]}</td><td class="num">{ehou(y)[1]}°</td></tr>' for y in range(2026, 2036))

CSS = '''.compass-wrap{ text-align:center; }
.compass{ position:relative; width:min(78vw, 300px); aspect-ratio:1; margin:10px auto; border-radius:50%; background:radial-gradient(circle, #fffdf6 0 60%, #f4ecd8 61% 100%); border:3px solid #b45309; }
.compass .dial{ position:absolute; inset:0; transition:transform .15s linear; }
.arrow-svg{ position:absolute; inset:0; transition:transform .15s linear; }
.heading{ font-size:1.05rem; font-weight:700; margin:4px 0; }
.ok{ color:#15803d; font-weight:800; font-size:1.3rem; }
.dir-big{ font-size:2rem; font-weight:900; color:#b45309; margin:4px 0; }
'''

BODY = '''<div class="td-banner">
    <h1>恵方巻の方角2027：北北西やや北</h1>
    <p>2027年（令和9年）の節分の恵方は<strong>北北西やや北</strong>です。スマホでこのページを開いて「コンパスを使う」を押すと、恵方の向きを矢印で教えてくれます。</p>
</div>

<div class="compass-wrap">
    <p class="dir-big"><span class="nb">2027年の恵方：</span><span class="nb">北北西やや北（345°）</span></p>
    <div class="compass" id="compass" aria-label="恵方コンパス">
        <div class="dial" id="dial"></div>
        <svg class="arrow-svg" id="arrow" viewBox="0 0 100 100" aria-hidden="true">
            <polygon points="50,8 58,50 50,44 42,50" fill="#c0262d"/>
            <polygon points="50,92 58,50 50,56 42,50" fill="#d6d3cb"/>
            <circle cx="50" cy="50" r="4" fill="#7c2d12"/>
        </svg>
    </div>
    <p class="heading" id="heading">スマホを水平に持ってボタンを押してください</p>
    <p><button type="button" class="btn" id="start">コンパスを使う</button></p>
    <p class="note" id="cnote"><b style="color:#c0262d">赤い矢印</b>が恵方です。方位センサーのあるスマホ・タブレットで使えます。パソコンでは赤い矢印が「北を上にした地図」での恵方の向きを示します。</p>
</div>
'''

ARTICLE = f'''<h2>2027年の恵方は「北北西やや北」</h2>
<p>2027年（令和9年）の恵方は<strong>北北西やや北（壬〈みずのえ〉の方角）</strong>です。真北から時計回りに345°の向きで北よりほんの少し西を向きます。</p>
<p>2027年の節分は<strong>2月3日（水）</strong>です。この日の夜、恵方を向いて恵方巻を1本、黙って食べきると縁起がいいとされています。</p>

<h2>恵方の決まり方</h2>
<p>恵方はその年の「十干（じっかん）」で決まり、<strong>西暦の下1桁</strong>を見れば分かります。方角は4つしかありません。</p>
<table>
<thead><tr><th>西暦の下1桁</th><th>恵方</th><th>角度（北から時計回り）</th></tr></thead>
<tbody>
<tr><td>4・9</td><td>東北東やや東</td><td class="num">75°</td></tr>
<tr><td>0・5</td><td>西南西やや西</td><td class="num">255°</td></tr>
<tr><td>2・7</td><td>北北西やや北</td><td class="num">345°</td></tr>
<tr><td>1・3・6・8</td><td>南南東やや南</td><td class="num">165°</td></tr>
</tbody>
</table>

<h2>2026〜2035年の恵方</h2>
<table>
<thead><tr><th>年</th><th>恵方</th><th>角度</th></tr></thead>
<tbody>
{yrs}
</tbody>
</table>

<h2>恵方巻の食べ方</h2>
<ul>
<li>恵方を向いて食べる。</li>
<li>願いごとを思い浮かべながら、しゃべらずに食べる。</li>
<li>切らずに1本まるごと食べる（縁を切らないように）。</li>
</ul>
<p>小さい子どもやお年寄りはのどにつまらせないよう、無理せず切って食べましょう。</p>

<h2>コンパスのしくみと注意</h2>
<ul>
<li>スマホの方位センサー（電子コンパス）でスマホの向きを調べています。地図の北（真北）と、方位磁石が指す北（磁北）は日本では7〜9°ほどずれるので、このページでは8°ずらして真北に合わせています。</li>
<li>鉄の机や家電の近くでは向きがくるいやすくなります。少し離れて使ってください。</li>
<li>iPhoneでは、ボタンを押したあとに出る「動きと方向へのアクセス」を許可してください。</li>
</ul>
'''

SCRIPT = r'''(function () {
    const $ = (id) => document.getElementById(id);
    const EHOU = 345;          /* 2027年：北北西やや北 */
    const DECL = 8;            /* 日本の磁北のずれ（西へ約8°）。磁北の向き − 8 = 真北の向き */
    const dial = $("dial");
    [["北", 0], ["東", 90], ["南", 180], ["西", 270]].forEach(([t, a]) => {
        const wrap = document.createElement("div");
        wrap.style.cssText = `position:absolute;inset:0;transform:rotate(${a}deg)`;
        const lab = document.createElement("div"); lab.textContent = t;
        lab.style.cssText = `position:absolute;left:50%;top:6%;transform:translateX(-50%) rotate(${-a}deg);font-weight:800;font-size:1.1rem;color:${t === "北" ? "#c0262d" : "#444"}`;
        wrap.appendChild(lab); dial.appendChild(wrap);
    });
    const arrow = $("arrow");
    function setHeading(h) {        /* h：スマホの上側が向いている方角（真北から時計回り） */
        dial.style.transform = `rotate(${-h}deg)`;
        arrow.style.transform = `rotate(${EHOU - h}deg)`;
        let diff = ((EHOU - h) % 360 + 540) % 360 - 180;
        $("heading").innerHTML = Math.abs(diff) <= 8 ? '<span class="ok">いま、恵方を向いています！</span>'
            : `恵方まで、${diff > 0 ? "右" : "左"}に${Math.round(Math.abs(diff))}°まわってください`;
    }
    setHeading(0);
    $("heading").textContent = "北を上にした地図での恵方の向きです。スマホなら「コンパスを使う」を押してください";
    let got = false;
    function onOri(e) {
        let h = null;
        if (typeof e.webkitCompassHeading === "number") h = e.webkitCompassHeading - DECL;      /* iPhone：磁北から時計回り */
        else if (e.absolute && typeof e.alpha === "number") h = 360 - e.alpha - DECL;            /* Android：北が0、反時計回り */
        if (h === null) return;
        got = true; setHeading((h + 360) % 360);
    }
    $("start").addEventListener("click", async () => {
        if (window.TDShare && !window.__eh) { window.__eh = 1; TDShare.attach($("cnote"), () => "2027年の恵方は「北北西やや北」！スマホで向きがわかる恵方コンパス\n#恵方巻 #節分", { image: () => ({ art: "compass", year: 2027, v: "北北西やや北", deg: EHOU }) }).update(); }
        try {
            if (window.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission === "function") {
                const r = await DeviceOrientationEvent.requestPermission();
                if (r !== "granted") { $("cnote").textContent = "向きの許可が出なかったのでコンパスは使えません。地図の向き（北が上）で見てください。"; return; }
            }
        } catch (e) {}
        window.addEventListener("deviceorientationabsolute", onOri);
        window.addEventListener("deviceorientation", onOri);
        $("heading").textContent = "スマホを水平に持ってゆっくり回してください";
        setTimeout(() => { if (!got) $("cnote").textContent = "この端末では方位センサーが使えないようです。赤い矢印は北を上にした地図での恵方の向きです。"; }, 2500);
    });
})();'''

make("ehou", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT)
