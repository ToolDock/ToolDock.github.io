/* 箱ひげ図 作成ツール */
(function () {
    "use strict";
    const $ = id => document.getElementById(id);
    const STORE = "tooldock:hakohige:v1", MAX = 8;
    const FIVE = [["min", "最小値"], ["q1", "Q1"], ["med", "中央値"], ["q3", "Q3"], ["max", "最大値"], ["mean", "平均（任意）"]];
    const FLAGS = ["mean", "outlier", "dots", "labels", "vertical", "mono"], TEXTS = ["method", "title", "unit", "lo", "hi"];

    const SAMPLE = {
        tab: "data",
        data: [{ name: "1組", text: "45, 52, 58, 61, 63, 67, 70, 72, 75, 78, 84" }, { name: "2組", text: "28, 55, 60, 64, 66, 68, 69, 71, 73, 80, 91, 96" }],
        five: [{ name: "データ1", min: "0", q1: "25", med: "50", q3: "75", max: "100", mean: "" }]
    };
    let st = JSON.parse(JSON.stringify(SAMPLE));
    try {
        const s = JSON.parse(localStorage.getItem(STORE) || "null");
        if (s && Array.isArray(s.data) && s.data.length && Array.isArray(s.five) && s.five.length) {
            st = { tab: s.tab === "five" ? "five" : "data", data: s.data.slice(0, MAX), five: s.five.slice(0, MAX) };
            FLAGS.forEach(k => { if (k in s) $(k).checked = !!s[k]; });
            TEXTS.forEach(k => { if (typeof s[k] === "string") $(k).value = s[k]; });
        }
    } catch (e) { /* 保存できなくても使える */ }
    function save() {
        const o = { ...st };
        FLAGS.forEach(k => { o[k] = $(k).checked; });
        TEXTS.forEach(k => { o[k] = $(k).value; });
        try { localStorage.setItem(STORE, JSON.stringify(o)); } catch (e) { /* 保存できなくても使える */ }
    }

    /* =========================
       数字を読む・四分位数
    ========================= */

    const half = t => String(t).replace(/[！-～]/g, c => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/[−–—]/g, "-");
    function parse(text) {
        const good = [], bad = [];
        half(text).replace(/(\d),(?=\d{3}(?!\d))/g, (all, d, i, whole) => /[\t\n]/.test(whole) && !/,\s/.test(whole) ? d : all)
            .split(/[\s,、;]+/).filter(Boolean).forEach(t => {
                const n = Number(t);
                if (/^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(t) && isFinite(n)) good.push(n); else bad.push(t);
            });
        return { good, bad };
    }

    const middle = a => a.length % 2 ? a[(a.length - 1) / 2] : (a[a.length / 2 - 1] + a[a.length / 2]) / 2;
    const clean = v => +v.toPrecision(12);

    function quartiles(a, method) {
        const n = a.length;
        if (n === 1) return [a[0], a[0], a[0]];
        if (method === "school" || method === "hinge") {
            const k = method === "school" ? Math.floor(n / 2) : Math.ceil(n / 2);
            return [middle(a.slice(0, k)), middle(a), middle(a.slice(n - k))];
        }
        const at = p => {
            const x = method === "inc" ? (n - 1) * p : Math.min(n - 1, Math.max(0, (n + 1) * p - 1));
            const i = Math.floor(x), r = x - i;
            return r ? a[i] + (a[i + 1] - a[i]) * r : a[i];
        };
        return [at(0.25), middle(a), at(0.75)];
    }

    function summary(list, method) {
        const a = list.slice().sort((p, q) => p - q);
        const [q1, med, q3] = quartiles(a, method).map(clean);
        const iqr = q3 - q1, lo = q1 - 1.5 * iqr, hi = q3 + 1.5 * iqr;
        const mean = a.reduce((s, v) => s + v, 0) / a.length;
        const inside = a.filter(v => v >= lo - 1e-9 && v <= hi + 1e-9);
        return { n: a.length, sorted: a, min: a[0], q1, med, q3, max: a[a.length - 1], mean,
            sd: Math.sqrt(a.reduce((s, v) => s + (v - mean) ** 2, 0) / a.length),
            out: a.filter(v => v < lo - 1e-9 || v > hi + 1e-9), wlo: Math.min(q1, inside[0] ?? q1), whi: Math.max(q3, inside[inside.length - 1] ?? q3) };
    }

    /* いまの入力から、描く箱の一覧を作る */
    function boxes() {
        if (st.tab === "data") {
            return st.data.map((g, i) => {
                const { good, bad } = parse(g.text);
                const name = g.name.trim() || "データ" + (i + 1);
                return { name, bad, count: good.length, box: good.length ? summary(good, $("method").value) : null };
            });
        }
        return st.five.map((g, i) => {
            const name = g.name.trim() || "データ" + (i + 1);
            const v = {}; let blank = false;
            FIVE.forEach(([k]) => { const t = half(g[k] ?? "").trim(); v[k] = t === "" ? null : Number(t); if (k !== "mean" && (v[k] === null || !isFinite(v[k]))) blank = true; });
            if (blank) return { name, error: "5つの値をすべて入れてください", box: null };
            if (!(v.min <= v.q1 && v.q1 <= v.med && v.med <= v.q3 && v.q3 <= v.max)) return { name, error: "最小値 ≦ Q1 ≦ 中央値 ≦ Q3 ≦ 最大値 の順になるように入れてください", box: null };
            return { name, box: { ...v, mean: isFinite(v.mean) ? v.mean : null, out: [], wlo: v.min, whi: v.max, five: true } };
        });
    }

    const fmt = v => v === null || v === undefined ? "—" : (Math.abs(v) >= 1e6 ? v.toLocaleString("ja-JP", { maximumFractionDigits: 1 }) : String(+v.toFixed(Math.abs(v) >= 100 ? 1 : 2))).replace("-", "−");

    /* =========================
       図
    ========================= */

    const FONT = "'Noto Sans JP','Hiragino Kaku Gothic ProN','Hiragino Sans',Meiryo,sans-serif";

    function ticks(lo, hi, room) {
        const raw = (hi - lo) / Math.max(2, room), p = Math.pow(10, Math.floor(Math.log10(raw)));
        const step = [1, 2, 5, 10].map(v => v * p).find(v => v >= raw * 0.999), out = [];
        for (let i = Math.ceil(lo / step - 1e-9); i * step <= hi + step * 1e-9; i++) out.push(+(i * step).toPrecision(12));
        return { step, out };
    }

    /* 近すぎる数字を押し広げる。list：[位置, 幅, 文字] */
    function spread(list, gap, lo, hi) {
        const a = list.slice().sort((p, q) => p.at - q.at);
        for (let k = 0; k < 60; k++) {
            let moved = false;
            for (let i = 1; i < a.length; i++) {
                const need = (a[i - 1].size + a[i].size) / 2 + gap, d = a[i].at - a[i - 1].at;
                if (d < need - 0.01) { const m = (need - d) / 2; a[i - 1].at -= m; a[i].at += m; moved = true; }
            }
            a.forEach(q => { q.at = Math.min(hi - q.size / 2, Math.max(lo + q.size / 2, q.at)); });
            if (!moved) break;
        }
        return a;
    }

    /* W：横幅（px）。高さは箱の数から決める。返り値は高さ */
    function paint(cv, W, scale, list) {
        const vert = $("vertical").checked, mono = $("mono").checked, showN = $("labels").checked, showMean = $("mean").checked;
        const split = st.tab === "data" && $("outlier").checked, dots = st.tab === "data" && $("dots").checked;
        const title = $("title").value.trim(), unit = $("unit").value.trim();
        const C = mono ? { fill: "#fff", line: "#111", med: "#111", mean: "#111", dot: "rgba(0,0,0,.45)", out: "#111" } : { fill: "#bfdbfe", line: "#1e3a8a", med: "#dc2626", mean: "#15803d", dot: "rgba(30,58,138,.45)", out: "#1e3a8a" };
        const c = cv.getContext("2d"), n = list.length;
        c.font = `bold 13px ${FONT}`;

        const all = list.flatMap(g => [g.box.min, g.box.max]);
        let lo = Math.min(...all), hi = Math.max(...all);
        const span = hi - lo || Math.abs(hi) || 1;
        const setLo = $("lo").value === "" ? null : Number($("lo").value), setHi = $("hi").value === "" ? null : Number($("hi").value);
        lo -= span * 0.05; hi += span * 0.05;
        if (setLo !== null && setLo < hi) lo = setLo;
        if (setHi !== null && setHi > lo) hi = setHi;

        const top = title ? 46 : 16;
        let H, L, Rr, T, B, slot;
        if (vert) {
            H = Math.round(Math.min(520, Math.max(340, W * 0.72)));
            const t = ticks(lo, hi, 7);
            c.font = `12px ${FONT}`;
            L = 14 + (unit ? 20 : 0) + Math.max(...t.out.map(v => c.measureText(fmt(v)).width)) + 8; Rr = 14; T = top; B = 40;
            slot = (W - L - Rr) / n;
        } else {
            const nameW = Math.min(W * 0.26, Math.max(...list.map(g => c.measureText(g.name).width)));
            L = 14 + nameW + 12; Rr = 20; T = top; B = unit ? 54 : 36;
            slot = showN ? 92 : 68;
            H = T + slot * n + B;
        }
        cv.width = Math.round(W * scale); cv.height = Math.round(H * scale);
        c.setTransform(scale, 0, 0, scale, 0, 0);
        c.fillStyle = "#fff"; c.fillRect(0, 0, W, H);
        c.lineJoin = "miter"; c.textBaseline = "middle";

        const len = vert ? H - T - B : W - L - Rr;
        const at = v => vert ? H - B - (v - lo) / (hi - lo) * len : L + (v - lo) / (hi - lo) * len;
        const cut = (t, w) => { let s = t; while (s.length > 1 && c.measureText(s + (s === t ? "" : "…")).width > w) s = s.slice(0, -1); return s === t ? t : s + "…"; };
        /* 向きのちがいは、線・四角を引く関数で吸収する（a：値の向き、b：箱の並ぶ向き） */
        const seg = (a1, b1, a2, b2) => { c.beginPath(); vert ? (c.moveTo(b1, a1), c.lineTo(b2, a2)) : (c.moveTo(a1, b1), c.lineTo(a2, b2)); c.stroke(); };
        const dot = (a, b, r, how) => { c.beginPath(); c.arc(vert ? b : a, vert ? a : b, r, 0, 7); c[how](); };

        if (title) { c.fillStyle = "#111"; c.font = `bold 17px ${FONT}`; c.textAlign = "center"; c.fillText(cut(title, W - 24), W / 2, 24); }

        /* 目もり */
        const t = ticks(lo, hi, vert ? 7 : Math.min(10, len / 38));
        c.font = `12px ${FONT}`; c.lineWidth = 1;
        const end = vert ? W - Rr : H - B, start = vert ? L : T;
        t.out.forEach(v => {
            c.strokeStyle = "#dfe3e8"; seg(at(v), start, at(v), end);
            c.fillStyle = "#333";
            if (vert) { c.textAlign = "right"; c.fillText(fmt(v), L - 8, at(v)); } else { c.textAlign = "center"; c.fillText(fmt(v), at(v), H - B + 15); }
        });
        c.strokeStyle = "#333"; c.lineWidth = 1.5;
        if (vert) { c.beginPath(); c.moveTo(L, T); c.lineTo(L, H - B); c.lineTo(W - Rr, H - B); c.stroke(); }
        else { c.beginPath(); c.moveTo(L, H - B); c.lineTo(W - Rr, H - B); c.stroke(); }
        if (unit) {
            c.fillStyle = "#333"; c.textAlign = "center"; c.font = `13px ${FONT}`;
            if (vert) { c.save(); c.translate(16, T + len / 2); c.rotate(-Math.PI / 2); c.fillText(unit, 0, 0); c.restore(); } else c.fillText(unit, L + len / 2, H - 15);
        }

        list.forEach((g, i) => {
            const b = g.box, mid = (vert ? L : T) + slot * (i + 0.5) - (!vert && showN ? 2 : 0) - (vert && showN ? Math.min(18, slot * 0.14) : 0);
            const w = vert ? Math.min(46, slot * 0.4) / 2 : 17;
            const w1 = split ? b.wlo : b.min, w2 = split ? b.whi : b.max;
            /* 名前 */
            c.fillStyle = "#111"; c.font = `bold 13px ${FONT}`;
            if (vert) { c.textAlign = "center"; c.fillText(cut(g.name, slot - 6), Math.max(mid, L + slot * i + Math.min(slot - 6, c.measureText(g.name).width) / 2), H - B + 20); }
            else { c.textAlign = "right"; c.fillText(cut(g.name, L - 24), L - 12, mid); }

            c.save();
            c.beginPath(); vert ? c.rect(L, T - 2, W - L - Rr, len + 4) : c.rect(L - 1, T, len + 2, H - T - B); c.clip();
            /* ひげ */
            c.strokeStyle = C.line; c.lineWidth = 2;
            seg(at(w1), mid, at(b.q1), mid); seg(at(b.q3), mid, at(w2), mid);
            seg(at(w1), mid - w * 0.6, at(w1), mid + w * 0.6); seg(at(w2), mid - w * 0.6, at(w2), mid + w * 0.6);
            /* 箱 */
            c.fillStyle = C.fill;
            const [p, q] = [at(b.q1), at(b.q3)];
            const rect = vert ? [mid - w, q, w * 2, p - q] : [p, mid - w, q - p, w * 2];
            c.fillRect(...rect); c.strokeRect(...rect);
            /* 点 */
            if (dots) { c.fillStyle = C.dot; b.sorted.forEach((v, k) => { if (!split || !b.out.includes(v)) dot(at(v), mid + (((k * 37) % 11) / 10 - 0.5) * w * 1.1, 2.6, "fill"); }); }
            /* 中央値 */
            c.strokeStyle = C.med; c.lineWidth = 3.5; seg(at(b.med), mid - w, at(b.med), mid + w);
            if (split) { c.strokeStyle = C.out; c.lineWidth = 1.8; b.out.forEach(v => dot(at(v), mid, 4, "stroke")); }
            if (showMean && b.mean !== null) {
                const m = at(b.mean); c.strokeStyle = C.mean; c.lineWidth = 2.5;
                seg(m - 5, mid - 5, m + 5, mid + 5); seg(m - 5, mid + 5, m + 5, mid - 5);
            }
            c.restore();

            /* 数値 */
            if (showN) {
                c.font = `12px ${FONT}`;
                const put = [[w1, 0], [b.q1, 0], [b.med, 1], [b.q3, 0], [w2, 0]].filter(z => z[0] >= lo && z[0] <= hi).map(([v, m]) => ({ text: fmt(v), at: at(v), m, size: vert ? 13 : c.measureText(fmt(v)).width }));
                if (vert) {
                    c.textAlign = "left";
                    spread(put.filter((z, k, a) => a.findIndex(y => y.text === z.text) === k), 0, T - 6, H - B + 2).forEach(z => { c.fillStyle = z.m ? C.med : "#111"; c.fillText(z.text, mid + w + 6, z.at); });
                } else {
                    c.textAlign = "center";
                    spread(put.filter((z, k, a) => !z.m && a.findIndex(y => !y.m && y.text === z.text) === k), 6, L - 10, W - 4).forEach(z => { c.fillStyle = "#111"; c.fillText(z.text, z.at, mid + w + 13); });
                    const m = put.find(z => z.m);
                    if (m) { c.fillStyle = C.med; c.font = `bold 12px ${FONT}`; c.fillText(m.text, m.at, mid - w - 11); }
                }
            }
        });
        return H;
    }

    /* =========================
       画面
    ========================= */

    const el = (tag, cls, text) => { const d = document.createElement(tag); if (cls) d.className = cls; if (text !== undefined) d.textContent = text; return d; };

    function drawForm() {
        const data = st.tab === "data", box = $("groups"), list = st[st.tab];
        $("tabData").setAttribute("aria-selected", data); $("tabFive").setAttribute("aria-selected", !data);
        document.querySelectorAll(".dataOnly").forEach(e => { e.hidden = !data; e.style.display = data ? "" : "none"; });
        $("methodBox").parentNode.style.display = data ? "" : "none";
        $("add").style.display = list.length >= MAX ? "none" : "";
        box.textContent = "";
        list.forEach((g, i) => {
            const d = el("div", "g"), top = el("div", "top"), who = "データ" + (i + 1);
            const name = el("input", "name"); name.value = g.name; name.placeholder = who; name.maxLength = 20; name.setAttribute("aria-label", who + "の名前");
            name.addEventListener("input", () => { g.name = name.value; show(); });
            top.append(name);
            if (list.length > 1) {
                const x = el("button", "del", "×"); x.type = "button"; x.setAttribute("aria-label", who + "を消す");
                x.addEventListener("click", () => { list.splice(i, 1); drawForm(); });
                top.append(x);
            }
            d.append(top);
            if (data) {
                const t = el("textarea"); t.value = g.text; t.placeholder = "例：45, 52, 58, 61"; t.spellcheck = false; t.setAttribute("aria-label", who + "の数字");
                t.addEventListener("input", () => { g.text = t.value; show(); });
                t.addEventListener("paste", ev => {
                    /* 表（タブ区切り）が貼られたら、列ごとに分ける */
                    const s = (ev.clipboardData || window.clipboardData).getData("text");
                    const rows = s.replace(/\r/g, "").split("\n").filter(r => r.trim() !== "").map(r => r.split("\t"));
                    const cols = Math.max(...rows.map(r => r.length));
                    if (rows.length < 2 || cols < 2) return;
                    ev.preventDefault();
                    const isNum = v => v.trim() !== "" && parse(v.replace(/,/g, "")).bad.length === 0;
                    const head = !rows[0].some(isNum);
                    const made = [];
                    for (let k = 0; k < cols && made.length < MAX; k++) {
                        const vals = rows.slice(head ? 1 : 0).map(r => (r[k] || "").replace(/,/g, "")).filter(isNum);
                        if (vals.length) made.push({ name: head ? (rows[0][k] || "").trim().slice(0, 20) : "", text: vals.map(v => v.trim()).join(", ") });
                    }
                    if (!made.length) return;
                    /* 最初の例のままなら全部を、そうでなければ、いま貼った欄だけを置き換える */
                    const untouched = JSON.stringify(list) === JSON.stringify(SAMPLE.data);
                    list.splice(untouched ? 0 : i, untouched ? list.length : 1, ...made); list.length = Math.min(list.length, MAX);
                    drawForm();
                });
                d.append(t);
            } else {
                const f = el("div", "five");
                FIVE.forEach(([k, label]) => {
                    const l = el("label", "", label), inp = el("input");
                    inp.inputMode = "decimal"; inp.value = g[k] ?? ""; inp.autocomplete = "off";
                    inp.addEventListener("input", () => { g[k] = inp.value; show(); });
                    l.append(inp); f.append(l);
                });
                d.append(f);
            }
            d.append(el("p", "msg"));
            box.append(d);
        });
        show();
    }

    let current = [];
    function show() {
        save();
        const all = boxes();
        all.forEach((g, i) => {
            const m = $("groups").children[i].querySelector(".msg");
            m.className = "msg" + (g.error || (g.bad && g.bad.length) ? " bad" : "");
            m.textContent = g.error || (g.bad ? (g.bad.length ? `数字として読めないものは除きました：${g.bad.slice(0, 5).join("、")}` : g.count ? `${g.count}個` : "") : "");
        });
        current = all.filter(g => g.box);
        const on = current.length > 0;
        $("figure").hidden = !on; $("save").parentNode.hidden = !on; $("stat").hidden = !on; $("how").hidden = !on || st.tab !== "data";
        if (!on) return;
        render(); table(); process();
    }

    function render() {
        const cv = $("chart");
        const W = Math.max(260, cv.clientWidth || 800);
        paint(cv, W, Math.max(2, window.devicePixelRatio || 1), current);
    }

    function table() {
        const data = st.tab === "data";
        const cols = data ? [["個数", b => String(b.n)], ["最小値", b => fmt(b.min)], ["Q1", b => fmt(b.q1)], ["中央値", b => fmt(b.med)], ["Q3", b => fmt(b.q3)], ["最大値", b => fmt(b.max)], ["平均値", b => fmt(b.mean)], ["四分位範囲", b => fmt(b.q3 - b.q1)], ["範囲", b => fmt(b.max - b.min)], ["標準偏差", b => fmt(b.sd)], ["外れ値", b => b.out.length ? b.out.map(fmt).join(", ") : "なし"]]
            : [["四分位範囲", b => fmt(b.q3 - b.q1)], ["四分位偏差", b => fmt((b.q3 - b.q1) / 2)], ["範囲", b => fmt(b.max - b.min)]];
        const t = el("table"), h = el("tr"); h.append(el("th", "", ""));
        cols.forEach(([n]) => h.append(el("th", "", n)));
        const th = el("thead"); th.append(h); t.append(th);
        const tb = el("tbody");
        current.forEach(g => { const r = el("tr"); r.append(el("th", "", g.name)); cols.forEach(([, f]) => r.append(el("td", "", f(g.box)))); tb.append(r); });
        t.append(tb); $("stat").textContent = ""; $("stat").append(t);
    }

    /* 求める過程。並べたデータを、前半・中央値・後半で色分けする */
    function process() {
        const box = $("howBody"), m = $("method").value; box.textContent = "";
        if (st.tab !== "data") return;
        current.forEach(({ name, box: b }) => {
            const a = b.sorted, n = a.length;
            box.append(el("h3", "", name));
            const chips = (list, cls) => { const s = el("span", cls); s.textContent = list.map(fmt).join(", "); return s; };
            const p = el("p"); p.append("小さい順に並べる：");
            const odd = n % 2 === 1, k = Math.floor(n / 2);
            if (n > 1) p.append(chips(a.slice(0, k), "lo"), " ");
            if (odd) p.append(chips([a[k]], "md"), " ");
            if (n > 1) p.append(chips(a.slice(n - k), "hi"));
            box.append(p);
            box.append(el("p", "", odd ? `${n}個（奇数）なので、中央値は${k + 1}番目の ${fmt(b.med)}` : `${n}個（偶数）なので、中央値は${k}番目と${k + 1}番目の平均で (${fmt(a[k - 1])} + ${fmt(a[k])}) ÷ 2 = ${fmt(b.med)}`));
            if (n < 2) return;
            if (m === "school" || m === "hinge") {
                const w = m === "school" ? k : Math.ceil(n / 2), side = (s, label) => {
                    const h = Math.floor(s.length / 2);
                    return `${label}の${s.length}個${m === "hinge" && odd ? "（中央値を含む）" : ""}の中央値は ` + (s.length % 2 ? fmt(middle(s)) : `(${fmt(s[h - 1])} + ${fmt(s[h])}) ÷ 2 = ${fmt(middle(s))}`);
                };
                box.append(el("p", "", side(a.slice(0, w), "Q1：前半分")), el("p", "", side(a.slice(n - w), "Q3：後ろ半分")));
            } else {
                const f = m === "inc" ? p1 => (n - 1) * p1 + 1 : p1 => (n + 1) * p1;
                [["Q1", 0.25, b.q1], ["Q3", 0.75, b.q3]].forEach(([q, p1, v]) => box.append(el("p", "", `${q}：${m === "inc" ? `(${n} − 1) × ${p1} + 1` : `(${n} + 1) × ${p1}`} = ${fmt(f(p1))}番目の値なので ${fmt(v)}（番目が小数のときは、前後の値を比例で分けます）`)));
            }
        });
    }

    FLAGS.concat(TEXTS).forEach(k => $(k).addEventListener("input", show));
    $("tabData").addEventListener("click", () => { st.tab = "data"; drawForm(); });
    $("tabFive").addEventListener("click", () => { st.tab = "five"; drawForm(); });
    $("add").addEventListener("click", () => { const l = st[st.tab]; if (l.length < MAX) { l.push(st.tab === "data" ? { name: "", text: "" } : { name: "", min: "", q1: "", med: "", q3: "", max: "", mean: "" }); drawForm(); $("groups").lastElementChild.querySelector("textarea, .five input").focus(); } });
    $("clear").addEventListener("click", () => { st[st.tab] = [st.tab === "data" ? { name: "", text: "" } : { name: "", min: "", q1: "", med: "", q3: "", max: "", mean: "" }]; drawForm(); });
    $("save").addEventListener("click", () => {
        const cv = document.createElement("canvas");
        paint(cv, $("vertical").checked ? Math.max(480, Math.min(900, 150 * current.length + 120)) : 760, 2, current);
        const out = window.TDMark ? window.TDMark.extend(cv) : cv;
        out.toBlob(blob => window.TDSave.save([{ blob, name: "hakohige.png" }]), "image/png");
    });
    let timer = 0;
    addEventListener("resize", () => { clearTimeout(timer); timer = setTimeout(() => current.length && render(), 150); });
    drawForm();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => current.length && render());
})();
