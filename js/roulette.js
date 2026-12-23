/* ルーレットの共通部分（/roulette/・/i_roulette/・/h_roulette/ で使う）
   盤面を描く・回す・音・結果の表示・共有をまとめている。どう止まるかは各ページで決める。

   const w = TDWheel({ canvas, result, share: { icon, name } });
   w.set([{ name, weight }]) … 項目を入れ替えて描き直す
   w.spin(plan, end, names)  … 回す。plan(t) は、回し始めてから t 秒後の { angle, done } を返す関数。
                               end は止まったとき、names は共有の文章に出す候補（なければ盤面の項目） */
"use strict";

window.TDWheel = function (opt) {
    const canvas = opt.canvas, ctx = canvas.getContext("2d"), result = opt.result;
    const SIZE = 400, R = 180, MID = SIZE / 2, TAU = Math.PI * 2;

    /* 定番のWebルーレットと同じ5色（黒い字が読める明るさ） */
    const PALETTE = ["#4A68DC", "#EA8A7A", "#AEF7A1", "#F1DFB9", "#D5A7DD"];
    const FONT = "'Noto Sans JP','Hiragino Sans',sans-serif";

    let items = [], colors = [], edges = [0], angle = 0, spinning = false, muted = false;

    /* ---- 項目 ---- */

    /* 項目の数が色の数で割り切れないと、最後と最初で同じ色が並ぶことがあるので、最後だけずらす */
    function paint(n) {
        const list = Array.from({ length: n }, (_, i) => PALETTE[i % PALETTE.length]);
        if (n > 1 && list[n - 1] === list[0]) {
            const alt = PALETTE.find((c, k) => k > 0 && c !== list[n - 2] && c !== list[0]);
            if (alt) list[n - 1] = alt;
        }
        return list;
    }

    function set(list) {
        items = list.map(v => typeof v === "string" ? { name: v, weight: 1 } : v);
        colors = paint(items.length);
        const sum = items.reduce((s, v) => s + v.weight, 0) || 1;
        edges = [0];
        items.forEach(v => edges.push(edges[edges.length - 1] + v.weight / sum * TAU));
        draw();
    }

    /* 矢印（右＝角度0）が指している項目 */
    function indexAt(a) {
        const p = ((-a % TAU) + TAU) % TAU;
        for (let i = 0; i < items.length; i++) if (p < edges[i + 1]) return i;
        return items.length - 1;
    }

    /* i 番目の項目のまん中寄りで止まる角度。端から15%は避ける */
    function angleFor(i, rnd) {
        const a = edges[i], b = edges[i + 1], m = (b - a) * 0.15;
        return -(a + m + rnd * (b - a - m * 2));
    }

    /* ---- 描く ---- */

    /* Webフォントは、キャンバスで使うだけでは読み込まれないことがある。まだなら読み込んでから描き直す */
    const tried = new Set();
    function loadFont() {
        if (!document.fonts) return;
        const text = items.map(v => v.name).join(""), f = `500 19px ${FONT}`;
        if (!text || tried.has(text) || document.fonts.check(f, text)) return;
        tried.add(text);
        document.fonts.load(f, text).then(() => draw()).catch(() => { /* 端末のフォントのまま */ });
    }

    /* 長い名前は、字を小さくし、それでも入らなければ … で切る */
    function fit(text, size) {
        const room = 138;
        let s = size;
        ctx.font = `500 ${s}px ${FONT}`;
        while (s > 11 && ctx.measureText(text).width > room) { s -= 0.5; ctx.font = `500 ${s}px ${FONT}`; }
        if (ctx.measureText(text).width <= room) return [text, s];
        let t = [...text];
        while (t.length > 1 && ctx.measureText(t.join("") + "…").width > room) t.pop();
        return [t.join("") + "…", s];
    }
    let labels = new Map();

    function draw() {
        /* 画面の細かさに合わせて描く（スマホで字がぼやけないように） */
        const dpr = Math.min(3, Math.max(1, window.devicePixelRatio || 1)), px = Math.round(SIZE * dpr);
        if (canvas.width !== px) { canvas.width = canvas.height = px; }
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, SIZE, SIZE);
        if (!items.length) {
            ctx.beginPath(); ctx.arc(MID, MID, R, 0, TAU); ctx.fillStyle = "#e5e5e2"; ctx.fill();
            return;
        }
        if (!spinning) { loadFont(); labels = new Map(); }

        items.forEach((v, i) => {
            const a = angle + edges[i], b = angle + edges[i + 1];
            ctx.beginPath();
            if (items.length > 1) ctx.moveTo(MID, MID);
            ctx.arc(MID, MID, R, a, b);
            ctx.closePath();
            ctx.fillStyle = colors[i]; ctx.fill();
            ctx.lineWidth = 0.8; ctx.strokeStyle = "rgba(0,0,0,0.3)"; ctx.stroke();

            const size = Math.min(19, (b - a) * 125);
            if (size < 5) return;
            if (!labels.has(i)) labels.set(i, fit(v.name, size));
            const [text, s] = labels.get(i);
            ctx.save();
            ctx.translate(MID, MID); ctx.rotate((a + b) / 2);
            ctx.textAlign = "right"; ctx.textBaseline = "alphabetic";
            ctx.font = `500 ${s}px ${FONT}`; ctx.fillStyle = "#1c1d1f";
            ctx.fillText(text, 164, s * 0.36);
            ctx.restore();
        });

        ctx.beginPath(); ctx.arc(MID, MID, 11, 0, TAU); ctx.fillStyle = "#7d7d7d"; ctx.fill();
    }

    /* ---- 音 ---- */

    let audio = null;
    function unlock() {
        if (muted) return;
        try {
            if (!audio) audio = new (window.AudioContext || window.webkitAudioContext)();
            audio.resume();
        } catch (e) { audio = null; }
    }
    function tone(type, from, to, vol, sec) {
        if (muted || !audio || audio.state !== "running") return;
        const o = audio.createOscillator(), g = audio.createGain(), t = audio.currentTime;
        o.type = type; o.frequency.setValueAtTime(from, t);
        if (to) o.frequency.exponentialRampToValueAtTime(to, t + sec * 0.65);
        g.gain.setValueAtTime(vol, t);
        if (to) g.gain.exponentialRampToValueAtTime(0.001, t + sec);
        o.connect(g); g.connect(audio.destination);
        o.start(t); o.stop(t + sec);
    }

    /* ---- 結果 ---- */

    let shareBox = null, shareEl = null, lastText = "";
    function show(i, names) {
        const c = colors[i], n = parseInt(c.slice(1), 16);
        result.style.setProperty("--accent", c);
        result.style.boxShadow = `0 10px 26px rgba(${n >> 16},${n >> 8 & 255},${n & 255},0.35), 0 2px 8px rgba(15,23,42,0.08)`;
        result.querySelector(".result-badge__text").textContent = items[i].name;
        /* アニメーションをやり直すため、いちど外してから付け直す */
        result.classList.remove("show"); void result.offsetWidth; result.classList.add("show");

        const list = names || items.map(v => v.name), MAX = 15;
        lastText = `${opt.share.icon} ${opt.share.name}の結果は「${items[i].name}」でした！\n候補：` + (list.length > MAX ? list.slice(0, MAX).join("・") + `ほか${list.length - MAX}件` : list.join("・"));
        /* 共有の部品（/js/share.js）は head.js があとから読み込むので、使うときに確かめる */
        if (!window.TDShare || (opt.share.off && opt.share.off())) return;
        if (!shareBox) { shareBox = window.TDShare.attach(opt.share.after, () => lastText); shareEl = opt.share.after.nextElementSibling; }
        shareEl.style.display = "";
        shareBox.update();
    }

    /* 前の結果と共有ボタンを消す */
    function clear() {
        result.classList.remove("show");
        if (shareEl) shareEl.style.display = "none";
    }

    /* ---- 回す ---- */

    function spin(plan, end, names) {
        if (spinning || !items.length) return false;
        unlock();
        spinning = true;
        result.classList.remove("show");
        let start = null, last = indexAt(angle);
        const step = now => {
            if (start === null) start = now;
            const p = plan((now - start) / 1000);
            angle = p.angle;
            const i = indexAt(angle);
            if (i !== last) { tone("square", opt.tick ? opt.tick() : 900, 0, 0.03, 0.014); last = i; }
            draw();
            if (!p.done) { requestAnimationFrame(step); return; }
            spinning = false;
            angle = ((angle % TAU) + TAU) % TAU;
            show(i, names);
            tone("triangle", 600, 1200, 0.08, 0.4);
            if (end) end(i, items[i]);
        };
        requestAnimationFrame(step);
        return true;
    }

    addEventListener("resize", () => { if (!spinning) draw(); });

    return {
        set, draw, spin, clear, indexAt, angleFor, TAU,
        get angle() { return angle; }, get items() { return items; }, get spinning() { return spinning; },
        set muted(v) { muted = !!v; }, get muted() { return muted; }
    };
};

/* 「A,B,C」「A、B、C」や改行で区切られた項目を読む */
window.TDWheel.split = text => text.split(/[,，、\n]/).map(v => v.trim()).filter(Boolean);

/* かたよりのない乱数（0以上1未満） */
window.TDWheel.random = () => {
    try { const a = new Uint32Array(2); crypto.getRandomValues(a); return (a[0] * 2097152 + (a[1] >>> 11)) / 9007199254740992; }
    catch (e) { return Math.random(); }
};
