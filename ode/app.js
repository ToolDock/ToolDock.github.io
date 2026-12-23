/* 微分方程式ツールの画面。解くのは solve.js、式の計算は cas.js */
(function () {
    "use strict";

    const $ = id => document.getElementById(id);
    const { solve, TYPE, C } = window.ODE;
    const eqEl = $("eq"), iniEl = $("ini"), out = $("out");

    const EXAMPLES = ["y' = x y", "y' + 2y = e^x", "y' + y = x y^2", "y' = (x+y)/(x-y)", "(2x+y)dx + (x+2y)dy = 0", "y' = (x+y)^2", "y = x y' + y'^2",
        "y'' + 3y' + 2y = 0", "y'' + y = sin x", "y'' + y = tan x", "x^2 y'' + x y' - y = 0", "dT/dt = -k(T-20)"];
    const KEYS = [["y′", "y'"], ["y″", "y''"], ["dy/dx", "dy/dx"], ["x²", "^2"], ["xⁿ", "^("], ["√", "√("], ["eˣ", "e^("], ["sin", "sin "], ["cos", "cos "], ["tan", "tan "], ["ln", "ln "], ["π", "π"], ["(", "("], [")", ")"], ["=", " = "]];

    /* 記号のボタン。押した場所に文字を入れる */
    KEYS.forEach(([label, text]) => {
        const b = document.createElement("button");
        b.type = "button";
        b.textContent = label;
        b.addEventListener("click", () => {
            const a = eqEl.selectionStart ?? eqEl.value.length, z = eqEl.selectionEnd ?? a;
            eqEl.value = eqEl.value.slice(0, a) + text + eqEl.value.slice(z);
            eqEl.focus();
            eqEl.setSelectionRange(a + text.length, a + text.length);
            preview();
        });
        $("keys").appendChild(b);
    });

    const pretty = t => t.replace(/''/g, "″").replace(/'/g, "′").replace(/\^2/g, "²").replace(/-/g, "−");

    EXAMPLES.forEach(t => {
        const b = document.createElement("button");
        b.type = "button";
        b.textContent = pretty(t);
        b.addEventListener("click", () => { load(t); if (out.getBoundingClientRect().top > innerHeight * 0.6) out.scrollIntoView({ behavior: "smooth", block: "start" }); });
        $("ex").appendChild(b);
    });

    document.querySelectorAll(".tool-article .try").forEach(b => {
        const t = b.textContent;
        b.textContent = pretty(t);
        b.addEventListener("click", () => { load(t); out.scrollIntoView({ behavior: "smooth", block: "start" }); });
    });

    function load(t) { eqEl.value = t; iniEl.value = ""; run(); }

    /* 入れた式を、数式の形で見せる（かっこの付け忘れに気づけるように） */
    function preview() {
        const box = $("preview");
        try {
            const e = window.ODE.readEquation(eqEl.value), opt = { name: e.name, eq: true };
            const x = e.name.x || "<i>x</i>", y = e.name.y || "<i>y</i>";
            box.innerHTML = e.MN ? `(${C.html(e.MN[0], opt)}) d${x} + (${C.html(e.MN[1], opt)}) d${y} = 0` : `${C.html(e.lhs, opt)} = ${C.html(e.rhs, opt)}`;
        } catch (err) {
            box.textContent = eqEl.value.trim() ? err.message : "";
        }
    }

    /* 式は、＝ や ＋ の前で改行する */
    const math = h => el("div", "m", h.replace(/ ([=+−]) /g, " $1&nbsp;"));
    const el = (tag, cls, html) => { const d = document.createElement(tag); if (cls) d.className = cls; if (html !== undefined) d.innerHTML = html; return d; };

    function run(type) {
        preview();
        let r;
        try { r = solve(eqEl.value, { type: typeof type === "string" ? type : "", initial: iniEl.value }); }
        catch (e) { r = { error: "計算の途中で止まりました。式を少し簡単にして試してください", types: [] }; }
        out.textContent = "";

        if (r.type || (r.types && r.types.length)) out.appendChild(el("span", "type", TYPE[r.type || r.types[0]]));
        if (r.types && r.types.length > 1) {
            const alt = el("div", "alt", "ほかの解き方：");
            r.types.filter(t => t !== r.type).forEach(t => {
                const b = el("button", "", TYPE[t]);
                b.type = "button";
                b.addEventListener("click", () => run(t));
                alt.appendChild(b);
            });
            out.appendChild(alt);
        }

        if (r.answer) {
            const a = el("div", "ans");
            a.appendChild(el("p", "t", r.partial ? "答え（積分の形）" : "一般解"));
            a.appendChild(math(r.answer));
            out.appendChild(a);
            if (r.ok) out.appendChild(el("p", "ok", "✓ 元の方程式に代入して、成り立つことを確かめました"));
            if (r.note) out.appendChild(el("p", "", r.note));
        }
        if (r.initial) {
            const a = el("div", "ans");
            const line = r.initial.steps[r.initial.steps.length - 1];
            a.appendChild(el("p", "t", "初期条件を満たす解"));
            a.appendChild(math(line.h[line.h.length - 1]));
            out.appendChild(a);
        }
        if (r.error || r.initialError) {
            const w = el("p", "warn");
            w.textContent = r.error || "初期条件：" + r.initialError;
            out.appendChild(w);
        }

        const steps = [...(r.steps || []), ...(r.initial ? r.initial.steps : [])];
        if (steps.length) {
            /* 見出しの x・y を、入れた式の文字に合わせる（dT/dt なら t と T） */
            const rename = t => r.ind === "<i>x</i>" && r.dep === "<i>y</i>" ? t : t.replace(/(^|[^A-Za-z])([xy])(?![A-Za-z])/g, (all, b, v) => b + (v === "x" ? r.ind : r.dep));
            const ol = el("ol", "steps");
            steps.forEach(s => {
                const li = el("li");
                li.appendChild(el("p", "t", rename(s.t)));
                s.h.forEach(h => li.appendChild(math(h)));
                ol.appendChild(li);
            });
            out.appendChild(ol);
        }
        graph(r);
        remember();
    }

    /* アドレスに式を残す（そのままブックマーク・共有できる） */
    function remember() {
        const q = new URLSearchParams({ q: eqEl.value });
        if (iniEl.value.trim()) q.set("ic", iniEl.value);
        try { history.replaceState(null, "", "?" + q); } catch (e) { /* 残せなくても使える */ }
    }

    /* =========================
       グラフ
    ========================= */

    let redraw = null, resizeTimer = 0;
    addEventListener("resize", () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => redraw && redraw(), 150); });

    const RATIO = 0.72;
    const num = v => typeof v === "number" && isFinite(v);

    function graph(r) {
        redraw = null;
        const fs = curves(r);
        if (!fs) return;
        const box = el("div", "graph");
        box.appendChild(el("h3", "", "解のグラフ"));
        const cv = el("canvas");
        cv.setAttribute("role", "img");
        cv.setAttribute("aria-label", "解の曲線のグラフ");
        box.appendChild(cv);
        const view = fs.view, z = el("div", "zoom");
        [["縮小", 1.6], ["拡大", 1 / 1.6]].forEach(([t, k]) => {
            const b = el("button", "", t);
            b.type = "button";
            b.addEventListener("click", () => {
                const hx = view.hx * k;
                if (hx < 0.05 || hx > 5000) return;
                view.hx = hx; view.hy *= k;
                draw(cv, fs);
            });
            z.appendChild(b);
        });
        box.appendChild(z);
        box.appendChild(el("p", "", fs.text));
        out.appendChild(box);
        redraw = () => draw(cv, fs);
        redraw();
    }

    /* 描く範囲（中心と、中心から端まで）。見せたい y の値が収まるようにする */
    function range(x0, ys) {
        const hx = Math.max(5, Math.abs(x0) * 1.4);
        const v = { cx: 0, cy: 0, hx, hy: hx * RATIO };
        const top = Math.max(0, ...ys), bottom = Math.min(0, ...ys);
        if (top <= v.hy * 0.85 && bottom >= -v.hy * 0.85) return v;
        v.cy = (top + bottom) / 2;
        v.hy = (top - bottom) / 2 * (ys.length > 1 ? 1.25 : 2.2);
        return v;
    }

    /* どの x でも傾きが 0 になる y（定数の解）を探す。例：T = 20 */
    function flat(f) {
        const g = y => f(0.37, y), found = [];
        const grid = [];
        for (let e = -1; e <= 3.001; e += 0.02) grid.push(Math.pow(10, e));
        const ys = [...grid.map(v => -v).reverse(), 0, ...grid];
        for (let i = 1; i < ys.length && found.length < 6; i++) {
            let a = ys[i - 1], b = ys[i], ga = g(a);
            const gb = g(b);
            if (!num(ga) || !num(gb)) continue;
            if (gb === 0) { found.push(b); continue; }
            if (ga * gb >= 0) continue;
            for (let k = 0; k < 60; k++) { const m = (a + b) / 2, gm = g(m); if (gm * ga > 0) { a = m; ga = gm; } else b = m; }
            found.push((a + b) / 2);
        }
        return found.filter(y => [0.9, 1.7, 2.3].every(x => Math.abs(f(x, y)) < 1e-6 * (1 + Math.abs(y))));
    }

    /* 描く曲線を用意する。文字の定数（k など）は1として描く */
    function curves(r) {
        if (!r.F || r.bad) return null;
        const names = [...C.symbols(r.F)].filter(s => !["x", "y", "y'", "y''", "e", "π"].includes(s));
        const env0 = Object.fromEntries(names.map(s => [s, 1]));
        const k = names.length ? `定数の文字（${names.map(s => `<i>${s}</i>`).join("、")}）は 1 として描いています。` : "";
        const ic = r.ic && r.ic.length ? [C.ev(r.ic[0].at, env0), C.ev(r.ic[0].val, env0)] : null;
        const at0 = ic && ic.every(num) ? ic : null;
        if (r.order === 1) {
            if (!r.R) return null;
            const f = (x, y) => C.ev(r.R, { ...env0, x, y });
            const level = flat(f).filter(y => Math.abs(y) < 500);
            return { f, ic: at0, level, view: range(at0 ? at0[0] : 0, [...level, ...(at0 ? [at0[1]] : [])]),
                text: `短い線は、その点を通る解の傾きです。色の付いた曲線は解の例${at0 ? "、太い赤の曲線は初期条件を満たす解" : ""}です。${k}` };
        }
        if (r.order === 2 && r.y) {
            const at = Y => x => C.ev(Y, { ...env0, x });
            const put = (a, b) => C.subs(C.subs(r.y, "C1", C.N(a)), "C2", C.N(b));
            const one = r.initial && r.initial.y;
            const cs = [[1, 0], [0, 1], [1, 1], [1, -1]];
            const list = one ? [[at(r.initial.y), true]] : [];
            if (!one) cs.forEach(([a, b]) => { try { list.push([at(put(a, b))]); } catch (e) { /* 描けない組は飛ばす */ } });
            const name = cs.map(([a, b]) => `(${a}, ${String(b).replace("-", "−")})`).join("、");
            return { list, view: range(at0 ? at0[0] : 0, at0 ? [at0[1]] : []),
                text: (one ? "初期条件を満たす解の曲線です。" : `(<i>C</i>₁, <i>C</i>₂) = ${name} のときの曲線です。`) + k };
        }
        return null;
    }

    const COLORS = ["#6d28d9", "#0e7490", "#c2410c", "#15803d", "#be185d", "#1d4ed8", "#a16207", "#475569"];

    function draw(cv, fs) {
        /* 線や文字の太さが画面の幅で変わらないように、表示の大きさに合わせて描く */
        const W = cv.clientWidth || 560, H = Math.round(W * RATIO), dpr = Math.max(2, window.devicePixelRatio || 1);
        cv.width = W * dpr; cv.height = H * dpr;
        const c = cv.getContext("2d");
        c.scale(dpr, dpr);
        const { cx, cy, hx, hy } = fs.view;
        const ux = W / (2 * hx), uy = H / (2 * hy);
        const X = x => W / 2 + (x - cx) * ux, Y = y => H / 2 - (y - cy) * uy;
        const xOf = p => cx + (p - W / 2) / ux, yOf = p => cy - (p - H / 2) / uy;
        c.fillStyle = "#fff"; c.fillRect(0, 0, W, H);

        /* 目盛り */
        const ticks = (mid, half) => {
            const raw = half / 5, p = Math.pow(10, Math.floor(Math.log10(raw)));
            const step = [1, 2, 5, 10].map(v => v * p).find(v => v >= raw * 0.999), list = [];
            for (let i = Math.ceil((mid - half) / step); i * step <= mid + half; i++) list.push(i * step);
            return list;
        };
        const tx = ticks(cx, hx), ty = ticks(cy, hy);
        const label = t => String(+t.toPrecision(6)).replace("-", "−");
        const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
        c.lineWidth = 1;
        tx.forEach(t => { c.strokeStyle = t === 0 ? "#6b7280" : "#e5e7eb"; c.beginPath(); c.moveTo(X(t), 0); c.lineTo(X(t), H); c.stroke(); });
        ty.forEach(t => { c.strokeStyle = t === 0 ? "#6b7280" : "#e5e7eb"; c.beginPath(); c.moveTo(0, Y(t)); c.lineTo(W, Y(t)); c.stroke(); });
        const axes = () => {
            c.font = "11px 'Noto Sans JP',sans-serif"; c.lineWidth = 3; c.strokeStyle = "rgba(255,255,255,.85)"; c.fillStyle = "#374151";
            const put = (s, x, y) => { c.strokeText(s, x, y); c.fillText(s, x, y); };
            c.textAlign = "center";
            tx.forEach(t => { if (t !== 0 && X(t) > 12 && X(t) < W - 12) put(label(t), X(t), clamp(Y(0) + 14, 14, H - 5)); });
            c.textAlign = "right";
            ty.forEach(t => { if (t !== 0 && Y(t) > 10 && Y(t) < H - 10) put(label(t), clamp(X(0) - 5, 30, W - 4), Y(t) + 4); });
        };

        if (fs.f) {
            /* 傾きの場。以下は画面の座標（下向きが正）で計算する */
            const m = (p, q) => -fs.f(xOf(p), yOf(q)) * uy / ux;
            const d = W / 23;
            c.strokeStyle = "#a8b0bd";
            for (let p = d / 2; p < W; p += d) for (let q = d / 2; q < H; q += d) {
                const s = m(p, q);
                if (Number.isNaN(s)) continue;
                const l = isFinite(s) ? [1 / Math.hypot(1, s), s / Math.hypot(1, s)] : [0, 1];
                c.beginPath(); c.moveTo(p - l[0] * d * 0.36, q - l[1] * d * 0.36); c.lineTo(p + l[0] * d * 0.36, q + l[1] * d * 0.36); c.stroke();
            }
            /* いくつかの点から、ルンゲ＝クッタ法で解の曲線を伸ばす。
               傾きの向きに一定の長さずつ進むので、接線が縦になる所でも乱れない */
            const dir = (p, q, u) => {
                const s = m(p, q);
                if (Number.isNaN(s)) return null;
                const l = Math.hypot(1, s), v = isFinite(l) ? [1 / l, s / l] : [0, Math.sign(s)];
                return v[0] * u[0] + v[1] * u[1] < 0 ? [-v[0], -v[1]] : v;
            };
            const go = (p0, q0, s) => {
                const pts = [[p0, q0]], h = 1.2;
                let p = p0, q = q0, u = dir(p, q, [1, 0]);
                if (!u) return pts;
                if (s < 0) u = [-u[0], -u[1]];
                for (let i = 0; i < 3000; i++) {
                    const a = dir(p, q, u), b = a && dir(p + h / 2 * a[0], q + h / 2 * a[1], a), e = b && dir(p + h / 2 * b[0], q + h / 2 * b[1], a), g = e && dir(p + h * e[0], q + h * e[1], a);
                    if (!g) break;
                    const v = [0, 1].map(k => (a[k] + 2 * b[k] + 2 * e[k] + g[k]) / 6);
                    if (Math.hypot(v[0], v[1]) < 0.7) break;            /* 向きが定まらない点（特異点）で止める */
                    p += h * v[0]; q += h * v[1]; u = v;
                    pts.push([p, q]);
                    if (p < -4 || p > W + 4 || q < -4 || q > H + 4) break;
                }
                return pts;
            };
            const curve = (p0, q0, color, w) => {
                const pts = [...go(p0, q0, -1).reverse(), ...go(p0, q0, 1).slice(1)];
                if (pts.length < 3) return;
                c.strokeStyle = color; c.lineWidth = w; c.lineJoin = "round"; c.beginPath();
                pts.forEach(([p, q], i) => i ? c.lineTo(p, q) : c.moveTo(p, q));
                c.stroke();
            };
            const thin = fs.ic ? 1.2 : 2;
            [0.14, 0.29, 0.43, 0.57, 0.71, 0.86].forEach((t, i) => [0.507, 0.22, 0.78].forEach((s, j) => {
                if (j === 0 || i % 2 === j - 1) curve(s * W, t * H, COLORS[(i + j * 3) % COLORS.length], thin);
            }));
            axes();
            if (fs.ic) {
                const [p, q] = [X(fs.ic[0]), Y(fs.ic[1])];
                curve(p, q, "#dc2626", 3.5);
                c.fillStyle = "#dc2626"; c.beginPath(); c.arc(p, q, 4.5, 0, 7); c.fill();
            }
            return;
        }

        fs.list.forEach(([g, bold], i) => {
            c.strokeStyle = bold ? "#dc2626" : COLORS[i % COLORS.length]; c.lineWidth = bold ? 3 : 2; c.beginPath();
            let on = false, before = 0;
            for (let p = 0; p <= W; p += 0.5) {
                const y = g(xOf(p)), q = Y(y);
                if (!num(y) || Math.abs(q) > H * 6) { on = false; continue; }
                if (on && Math.abs(q - before) < H * 1.5) c.lineTo(p, q); else c.moveTo(p, q);
                on = true; before = q;
            }
            c.stroke();
        });
        axes();
    }

    /* =========================
       はじめ
    ========================= */

    const press = () => {
        run();
        if (document.activeElement === eqEl || document.activeElement === iniEl) document.activeElement.blur();
        if (out.getBoundingClientRect().top > innerHeight * 0.6) out.scrollIntoView({ behavior: "smooth", block: "start" });
    };
    $("go").addEventListener("click", press);
    [eqEl, iniEl].forEach(e => e.addEventListener("keydown", k => { if (k.key === "Enter" && !k.isComposing) press(); }));
    eqEl.addEventListener("input", preview);

    const params = new URLSearchParams(location.search);
    if (params.get("q")) { eqEl.value = params.get("q").slice(0, 300); iniEl.value = (params.get("ic") || "").slice(0, 200); }
    run();
    if (!params.get("q")) { try { history.replaceState(null, "", location.pathname); } catch (e) { /* そのままでよい */ } }
})();
