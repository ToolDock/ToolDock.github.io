import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from mkpage import make

TITLE = "画像モザイク加工｜なぞるだけで顔や名前を隠せる（モザイク・ぼかし・塗りつぶし）"
DESC = "写真やスクリーンショットを、指やマウスでなぞるだけで隠せる無料ツール。モザイク・ぼかし・塗りつぶしの3種類から選べ、太さと強さも調整できます。四角で囲んで隠すこともでき、やり直しも自由。登録不要で、画像はどこにも送信されません。"

CSS = '''
#drop{ display:block; padding:44px 16px; border:2px dashed var(--line-input); text-align:center; cursor:pointer; line-height:1.9; }
#drop.on, .stage.on{ outline:3px solid var(--c); }
#drop input, #more input{ position:absolute; width:1px; height:1px; opacity:0; }
#drop b{ font-size:1.15rem; }
.seg{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; }
.seg.two{ grid-template-columns:repeat(2,1fr); }
.seg button, .tools button{ padding:11px 4px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; color:var(--ink); font:inherit; font-weight:700; cursor:pointer; }
.seg button[aria-pressed="true"]{ background:var(--c); border-color:var(--c); color:#fff; }
.opts{ display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:8px 18px; margin:10px 0; }
.opts label{ display:flex; align-items:center; gap:8px; font-size:.92rem; font-weight:700; white-space:nowrap; }
.opts input[type="range"]{ flex:1; min-width:0; height:30px; accent-color:var(--c); }
.opts input[type="color"]{ width:52px; height:34px; padding:2px; border:1px solid var(--line-input); background:#fff; }
.stage{ position:relative; overflow:hidden; background:#d9d9d6; touch-action:none; user-select:none; -webkit-user-select:none; -webkit-touch-callout:none; cursor:crosshair; }
.stage canvas{ position:absolute; left:0; top:0; transform-origin:0 0; }
#box{ position:absolute; border:2px dashed #fff; outline:1px solid #111; pointer-events:none; }
#ring{ position:absolute; border:2px solid #fff; box-shadow:0 0 0 1px #111; border-radius:50%; pointer-events:none; transform:translate(-50%,-50%); }
.tools{ display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin:8px 0; }
.tools button{ font-size:.9rem; padding:9px 2px; }
.tools button:disabled{ opacity:.4; cursor:default; }
.end{ display:flex; flex-wrap:wrap; gap:8px; margin-top:12px; align-items:center; }
#save{ flex:1 1 200px; padding:14px; font-size:1.08rem; }
#more{ cursor:pointer; text-align:center; }
#clear, #more{ flex:1 1 120px; box-sizing:border-box; }
#msg{ margin:8px 0 0; min-height:1.6em; }
'''

BODY = '''<div class="td-banner">
    <h1><span class="nb">画像モザイク加工</span><span class="nb">（なぞって隠す）</span></h1>
    <p>写真やスクリーンショットの、隠したい所をなぞるだけ。モザイク・ぼかし・塗りつぶしの3種類から選べます。画像はどこにも送信されません。</p>
</div>

<label id="drop"><input type="file" id="file" accept="image/*,.heic,.heif"><b>画像を選ぶ</b><br>ドラッグや貼り付け（Ctrl+V）でも入ります</label>

<div id="edit" hidden>
  <div class="seg" id="types" role="group" aria-label="隠し方">
    <button type="button" data-type="mosaic" aria-pressed="true">モザイク</button>
    <button type="button" data-type="blur" aria-pressed="false">ぼかし</button>
    <button type="button" data-type="fill" aria-pressed="false">塗りつぶし</button>
  </div>
  <div class="opts">
    <label id="sizeBox">太さ <input type="range" id="size" min="8" max="120" value="38"></label>
    <label id="powerBox">強さ <input type="range" id="power" min="1" max="10" value="5"></label>
    <label id="colorBox" hidden>色 <input type="color" id="color" value="#000000"></label>
  </div>
  <div class="stage" id="stage"><canvas id="cv"></canvas><div id="box" hidden></div><div id="ring" hidden></div></div>
  <div class="tools">
    <button type="button" id="undo">1つ戻す</button>
    <button type="button" id="redo">やり直す</button>
    <button type="button" id="out">縮小</button>
    <button type="button" id="in">拡大</button>
  </div>
  <div class="seg two" id="modes" role="group" aria-label="範囲の決め方">
    <button type="button" data-mode="pen" aria-pressed="true">なぞる</button>
    <button type="button" data-mode="rect" aria-pressed="false">四角で囲む</button>
  </div>
  <div class="end">
    <button type="button" class="btn" id="save">画像を保存</button>
    <button type="button" class="btn sub" id="clear">全部消す</button>
    <label class="btn sub" id="more"><input type="file" id="file2" accept="image/*,.heic,.heif">別の画像</label>
  </div>
</div>
<p class="note" id="msg" aria-live="polite"></p>'''

ARTICLE = '''<h2>使い方</h2>
<ol>
<li>画像を選びます。パソコンでは、ドラッグや、コピーした画像の貼り付け（Ctrl+V）もできます</li>
<li>モザイク・ぼかし・塗りつぶしから選んで、隠したい所を指やマウスでなぞります</li>
<li>「画像を保存」を押します。元の画像はそのまま残ります</li>
</ol>
<p>はみ出したら「1つ戻す」で取り消せます。細かい所は、2本の指で広げるか「拡大」を押すと、なぞりやすくなります。文字の列のようなまっすぐな所は「四角で囲む」が便利です。</p>

<h2>3種類の使い分け</h2>
<table>
<thead><tr><th>隠し方</th><th>見た目</th><th>向いているもの</th></tr></thead>
<tbody>
<tr><td>モザイク</td><td>四角いマス目になる</td><td>人の顔、車のナンバー、背景の看板</td></tr>
<tr><td>ぼかし</td><td>なめらかにぼやける</td><td>写真の雰囲気を残したいとき、背景の人</td></tr>
<tr><td>塗りつぶし</td><td>1色で完全に隠れる</td><td>住所、電話番号、メールアドレス、パスワード、カード番号</td></tr>
</tbody>
</table>

<h2>文字を隠すときは「塗りつぶし」が安全</h2>
<p>モザイクやぼかしは、元の色を平均して見せているので、弱くかけると読み取られたり、文字を推測されたりすることがあります。個人情報や番号のように、<strong>絶対に知られたくないものは「塗りつぶし」</strong>を使ってください。塗りつぶした所には、元の情報が残りません。</p>
<p>モザイクで隠すときは、「強さ」を上げて、文字の形が分からないくらいのマス目にします。</p>

<h2>よくある質問</h2>
<p><strong>Q. 画像はサーバーに送られますか？</strong><br>
A. 送られません。読み込みも加工も、お使いの端末の中だけで行います。</p>
<p><strong>Q. 保存した画像から、元に戻されることはありますか？</strong><br>
A. 保存した画像に、元の画像や操作の記録は入りません。ただし、弱いモザイクやぼかしは、上に書いたように推測されることがあります。</p>
<p><strong>Q. 写真に入っている位置情報はどうなりますか？</strong><br>
A. 保存するときに画像を作り直すので、撮影した場所や日時などの情報は消えます。</p>
<p><strong>Q. 画質は落ちますか？</strong><br>
A. 大きさはそのままです。ただし、1,600万画素を超える写真は、スマホでも動くように少し縮めます。JPEGの写真は高画質のJPEGで、それ以外はPNGで保存します。</p>'''

SCRIPT = r'''(function () {
  const $ = id => document.getElementById(id);
  const cv = $("cv"), ctx = cv.getContext("2d"), stage = $("stage");
  let base = null, W = 0, H = 0, name = "image", jpeg = false, clear = false;
  let type = "mosaic", mode = "pen", done = [], undone = [], now = null;
  let fit = 1, zoom = 1, ox = 0, oy = 0;
  const canvas = (w, h) => { const c = document.createElement("canvas"); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
  const say = t => { $("msg").textContent = t || ""; };

  /* ---- 読み込み ---- */
  const script = src => new Promise((ok, ng) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = ng; document.head.appendChild(s); });
  const decode = blob => new Promise((ok, ng) => { const u = URL.createObjectURL(blob), i = new Image(); i.onload = () => { ok(i); setTimeout(() => URL.revokeObjectURL(u), 5000); }; i.onerror = () => { URL.revokeObjectURL(u); ng(); }; i.src = u; });
  async function load(file) {
    if (!file) return;
    if (done.length && !(await sure())) return;
    say("読み込んでいます…");
    let img;
    try { img = await decode(file); }
    catch (e) {
      try {
        if (!/heic|heif/i.test(file.type + file.name)) throw e;
        if (!window.heic2any) await script("/js/vendor/heic2any.min.js");
        const out = await window.heic2any({ blob: file, toType: "image/jpeg", quality: 0.95 });
        img = await decode(Array.isArray(out) ? out[0] : out);
      } catch (e2) { say("この画像は開けませんでした。JPEGやPNGの画像で試してください。"); return; }
    }
    const k = Math.min(1, Math.sqrt(16e6 / (img.naturalWidth * img.naturalHeight)));
    base = canvas(img.naturalWidth * k, img.naturalHeight * k); W = base.width; H = base.height;
    base.getContext("2d").drawImage(img, 0, 0, W, H);
    { const t = canvas(200, 200), g = t.getContext("2d"); g.drawImage(base, 0, 0, 200, 200); clear = g.getImageData(0, 0, 200, 200).data.some((v, i) => i % 4 === 3 && v < 255); }
    name = (file.name || "image").replace(/\.[^.]+$/, ""); jpeg = /jpe?g|heic|heif/i.test(file.type + file.name);
    cv.width = W; cv.height = H; done = []; undone = []; effects.clear();
    $("drop").hidden = true; $("edit").hidden = false; say("");
    zoom = 1; ox = oy = 0; layout(); redraw();
  }
  /* かけたモザイクが消えるので、2回押し（選び直し）で確かめる */
  let asked = 0;
  async function sure() { if (Date.now() - asked < 20000) return true; asked = Date.now(); say("いまの加工は消えます。よければ、もう一度画像を選んでください。"); return false; }

  /* ---- モザイク・ぼかしの元になる画像（強さごとに1回だけ作る） ---- */
  const effects = new Map();
  function effect(t, power) {
    const key = t + power; if (effects.has(key)) return effects.get(key);
    const block = Math.max(4, Math.max(W, H) * (0.004 + 0.0032 * power));
    const tw = Math.max(1, Math.round(W / block)), th = Math.max(1, Math.round(H / block));
    const smooth = (src, w, h) => { const c = canvas(w, h), g = c.getContext("2d"); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high"; g.drawImage(src, 0, 0, c.width, c.height); return c; };
    /* 半分ずつ縮めて、マスの中の色をきちんと平均する */
    let s = base; while (s.width > tw * 2 || s.height > th * 2) s = smooth(s, Math.max(tw, s.width / 2), Math.max(th, s.height / 2));
    s = smooth(s, tw, th);
    const e = Math.min(1, 1600 / Math.max(W, H)), ew = Math.round(W * e), eh = Math.round(H * e);
    let out;
    if (t === "mosaic") { out = canvas(ew, eh); const g = out.getContext("2d"); g.imageSmoothingEnabled = false; g.drawImage(s, 0, 0, ew, eh); }
    else { while (s.width * 2 < ew && s.height * 2 < eh) s = smooth(s, s.width * 2, s.height * 2); out = smooth(s, ew, eh); }
    if (effects.size > 5) effects.delete(effects.keys().next().value);
    effects.set(key, out);
    return out;
  }
  function ink(o) {
    if (o.type === "fill") return o.color;
    const e = effect(o.type, o.power), p = ctx.createPattern(e, "no-repeat");
    p.setTransform(new DOMMatrix([W / e.width, 0, 0, H / e.height, 0, 0]));
    return p;
  }

  /* 1つ分を描く。from：線の何番目の点から描くか */
  function paint(o, from) {
    const style = ink(o), a = Math.max(0, (from || 0) - 1);
    ctx.save(); ctx.lineCap = ctx.lineJoin = "round"; ctx.lineWidth = o.size;
    const shape = () => {
      if (o.rect) { ctx.fillRect(...o.rect); return; }
      ctx.beginPath(); ctx.moveTo(...o.pts[a]);
      if (o.pts.length - a < 2) { ctx.arc(o.pts[a][0], o.pts[a][1], o.size / 2, 0, 7); ctx.fill(); return; }
      for (let i = a + 1; i < o.pts.length; i++) ctx.lineTo(...o.pts[i]);
      ctx.stroke();
    };
    /* 透明な所がある画像では、元の色が残らないように消してから塗る（ふつうの写真でこれをすると、ふちに線が出る） */
    if (clear) { ctx.globalCompositeOperation = "destination-out"; ctx.fillStyle = ctx.strokeStyle = "#000"; shape(); ctx.globalCompositeOperation = "source-over"; }
    ctx.fillStyle = ctx.strokeStyle = style; shape();
    ctx.restore();
  }
  function redraw() {
    ctx.clearRect(0, 0, W, H); ctx.drawImage(base, 0, 0); done.forEach(o => paint(o));
    buttons();
  }
  function buttons() { $("undo").disabled = !done.length; $("redo").disabled = !undone.length; $("clear").disabled = !done.length; $("out").disabled = zoom <= 1; $("in").disabled = zoom >= 8; }

  /* ---- 表示の大きさ ---- */
  function layout() {
    const w = $("edit").clientWidth, h = Math.max(240, innerHeight * 0.6);
    fit = Math.min(w / W, h / H, Math.max(1, 300 / Math.max(W, H)));
    stage.style.width = "100%"; stage.style.height = Math.round(H * fit) + "px";
    cv.style.width = W * fit + "px"; cv.style.height = H * fit + "px";
    place();
  }
  function place() {
    const sw = stage.clientWidth, sh = stage.clientHeight, w = W * fit * zoom, h = H * fit * zoom;
    ox = w <= sw ? (sw - w) / 2 : Math.min(0, Math.max(sw - w, ox));
    oy = h <= sh ? (sh - h) / 2 : Math.min(0, Math.max(sh - h, oy));
    cv.style.transform = `translate(${ox}px,${oy}px) scale(${zoom})`;
    buttons();
  }
  function zoomTo(z, x, y) { z = Math.min(8, Math.max(1, z)); ox = x - (x - ox) * z / zoom; oy = y - (y - oy) * z / zoom; zoom = z; place(); }

  /* ---- なぞる ---- */
  const at = e => { const r = stage.getBoundingClientRect(); return [e.clientX - r.left - stage.clientLeft, e.clientY - r.top - stage.clientTop]; };
  const toImg = ([x, y]) => [(x - ox) / (fit * zoom), (y - oy) / (fit * zoom)];
  const fingers = new Map(); let pinch = null;
  function ring(e) {
    const r = $("ring"); r.hidden = !e || e.pointerType === "touch" || mode !== "pen";
    if (r.hidden) return;
    const [x, y] = at(e), d = $("size").value; r.style.cssText = `left:${x}px;top:${y}px;width:${d}px;height:${d}px`;
  }
  stage.addEventListener("pointerdown", e => {
    if (e.button) return;
    e.preventDefault(); try { stage.setPointerCapture(e.pointerId); } catch (x) { /* なくても描ける */ }
    fingers.set(e.pointerId, at(e));
    if (fingers.size === 2) {
      /* 2本目の指が付いたら、描きかけをやめて拡大・移動にする */
      if (now) { now = null; $("box").hidden = true; redraw(); }
      const [a, b] = [...fingers.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), z: zoom, m: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] };
      return;
    }
    if (fingers.size > 1 || pinch) return;
    const p = toImg(at(e));
    now = { id: e.pointerId, type, power: +$("power").value, color: $("color").value, size: $("size").value / (fit * zoom) };
    if (mode === "pen") { now.pts = [p]; paint(now); } else now.start = at(e);
  });
  stage.addEventListener("pointermove", e => {
    ring(e);
    if (!fingers.has(e.pointerId)) return;
    fingers.set(e.pointerId, at(e));
    if (pinch && fingers.size === 2) {
      const [a, b] = [...fingers.values()], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      ox += m[0] - pinch.m[0]; oy += m[1] - pinch.m[1]; pinch.m = m;
      zoomTo(pinch.z * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch.d, m[0], m[1]);
      return;
    }
    if (!now || now.id !== e.pointerId) return;
    if (now.pts) {
      const n = now.pts.length, list = e.getCoalescedEvents ? e.getCoalescedEvents() : [];
      (list.length ? list : [e]).forEach(q => now.pts.push(toImg(at(q))));
      paint(now, n);
    } else {
      const [x, y] = at(e), [a, b] = now.start, s = $("box"); s.hidden = false;
      s.style.cssText = `left:${Math.min(a, x)}px;top:${Math.min(b, y)}px;width:${Math.abs(x - a)}px;height:${Math.abs(y - b)}px`;
    }
  });
  function lift(e) {
    if (!fingers.delete(e.pointerId)) return;
    if (!fingers.size) pinch = null;
    if (!now || now.id !== e.pointerId) return;
    const o = now; now = null; $("box").hidden = true;
    if (o.start) {
      const a = toImg(o.start), b = toImg(at(e));
      const x = Math.max(0, Math.min(a[0], b[0])), y = Math.max(0, Math.min(a[1], b[1]));
      o.rect = [x, y, Math.min(W, Math.max(a[0], b[0])) - x, Math.min(H, Math.max(a[1], b[1])) - y].map(Math.round);
      if (o.rect[2] < 2 || o.rect[3] < 2) return;
      paint(o);
    }
    done.push(o); undone = []; asked = 0; buttons();
  }
  stage.addEventListener("pointerup", lift); stage.addEventListener("pointercancel", lift);
  stage.addEventListener("pointerleave", () => ring());
  stage.addEventListener("wheel", e => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); const [x, y] = at(e); zoomTo(zoom * Math.exp(-e.deltaY / 300), x, y); }, { passive: false });

  /* ---- ボタン ---- */
  const press = (box, key, set) => box.querySelectorAll("button").forEach(b => b.addEventListener("click", () => { box.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); set(b.dataset[key]); show(); }));
  function show() { $("powerBox").hidden = type === "fill"; $("colorBox").hidden = type !== "fill"; $("sizeBox").hidden = mode !== "pen"; }
  press($("types"), "type", v => { type = v; }); press($("modes"), "mode", v => { mode = v; });
  $("undo").addEventListener("click", () => { if (done.length) { undone.push(done.pop()); redraw(); } });
  $("redo").addEventListener("click", () => { if (undone.length) { done.push(undone.pop()); redraw(); } });
  /* 「全部消す」も「やり直す」で1つずつ戻せる */
  $("clear").addEventListener("click", () => { undone = undone.concat(done.reverse()); done = []; redraw(); });
  $("in").addEventListener("click", () => zoomTo(zoom * 1.6, stage.clientWidth / 2, stage.clientHeight / 2));
  $("out").addEventListener("click", () => zoomTo(zoom / 1.6, stage.clientWidth / 2, stage.clientHeight / 2));
  $("save").addEventListener("click", () => {
    const t = jpeg ? "image/jpeg" : "image/png";
    cv.toBlob(async blob => {
      if (!blob) { say("保存できませんでした。もう少し小さい画像で試してください。"); return; }
      const r = await TDSave.save([{ blob, name: name + "_mosaic" + (jpeg ? ".jpg" : ".png") }]);
      if (r !== "cancel") say("保存しました。");
    }, t, 0.93);
  });
  addEventListener("keydown", e => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z" && base) { e.preventDefault(); $(e.shiftKey ? "redo" : "undo").click(); } });
  [$("file"), $("file2")].forEach(f => f.addEventListener("change", () => { load(f.files[0]); f.value = ""; }));
  addEventListener("paste", e => { const f = [...(e.clipboardData ? e.clipboardData.files : [])].find(x => x.type.startsWith("image/")); if (f) load(f); });
  addEventListener("dragover", e => { e.preventDefault(); (base ? stage : $("drop")).classList.add("on"); });
  ["dragleave", "drop"].forEach(k => addEventListener(k, e => { e.preventDefault(); $("drop").classList.remove("on"); stage.classList.remove("on"); if (k === "drop") load(e.dataTransfer.files[0]); }));
  let lastW = innerWidth;
  addEventListener("resize", () => { if (base && innerWidth !== lastW) { lastW = innerWidth; zoom = 1; layout(); } });
  show();
})();'''

make("mosaic", TITLE, DESC, CSS, BODY, ARTICLE, SCRIPT, pre_script='\n<script src="/js/save-file.js"></script>')
