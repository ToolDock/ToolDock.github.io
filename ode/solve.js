/* 微分方程式を解く（/ode/ 用）。式の計算は cas.js

   - 入力された式から型を見分け、途中式（steps）と答えを組み立てる
   - 答えは、元の方程式に代入して成り立つかを数値で確かめる。確かめられない答えは出さない */

(function (root, make) {
    if (typeof module === "object" && module.exports) module.exports = make(require("./cas.js"));
    else root.ODE = make(root.CAS);
})(typeof self !== "undefined" ? self : this, function (C) {
    "use strict";

    const { N, S, ZERO, ONE, E, add, sub, mul, div, neg, pow, sqrt, exp, fn, isN, has, subs, map, ev, diff, expand, factorOut, tidy, isZero, near, poly, integrate, same, key } = C;

    const x = S("x"), y = S("y"), y1 = S("y'"), y2 = S("y''"), Cc = S("C"), C1 = S("C1"), C2 = S("C2");

    const TYPE = {
        direct: "直接積分できる形",
        separable: "変数分離形",
        linear: "一階線形",
        bernoulli: "ベルヌーイ型",
        homogeneous: "同次形",
        exact: "完全微分形",
        factor: "積分因子で完全微分形になる形",
        shift: "ax+by を置き換える形",
        clairaut: "クレロー型",
        second_direct: "2回積分できる形",
        second_hom: "二階定係数線形（斉次）",
        second_nonhom: "二階定係数線形（非斉次）",
        variation: "定数変化法",
        euler: "オイラー型",
        reduce: "y′ = p と置いて階数を下げる形"
    };

    class Stop extends Error {}
    const stop = m => { throw new Stop(m); };

    /* =========================
       方程式を読む
    ========================= */

    function readEquation(text) {
        let s = C.normalize(text).replace(/\s+/g, " ").trim();
        if (!s) stop("方程式を入れてください");

        let dep = "", ind = "";
        s = s.replace(/d\s*\^\s*\(?2\)?\s*([a-zA-Z])\s*\/\s*\(?\s*d\s*([a-zA-Z])\s*\^\s*\(?2\)?\s*\)?/g, (_, a, b) => { dep = a; ind = b; return ` ${a}'' `; });
        s = s.replace(/d\s*([a-zA-Z])\s*\/\s*d\s*([a-zA-Z])/g, (_, a, b) => { dep = a; ind = b; return ` ${a}' `; });

        const prime = /([a-zA-Z])\s*'/.exec(s);
        if (!dep && prime) dep = prime[1];

        let form = "";
        let diffs = null;
        if (!dep) {
            const m = [...new Set([...s.matchAll(/d\s*([a-zA-Z])/g)].map(z => z[1]))];
            if (m.length === 2) {
                /* M dx + N dy = 0 の形 */
                [ind, dep] = m.includes("y") ? [m.find(z => z !== "y"), "y"] : m.includes("t") ? ["t", m.find(z => z !== "t")] : m;
                diffs = true;
                s = s.replace(new RegExp(`d\\s*${ind}`, "g"), " ξ ").replace(new RegExp(`d\\s*${dep}`, "g"), " η ");
            } else stop("y′ や dy/dx が見つかりません。「y' = x y」や「dy/dx = x y」のように入れてください");
        }
        if (!ind) {
            const bare = s.replace(/(arcsin|arctan|arccos|sinh|cosh|tanh|asin|acos|atan|sqrt|sin|cos|tan|sec|csc|cot|exp|log|ln|abs)/g, " ");
            ind = dep !== "x" && /x/.test(bare) ? "x" : /t/.test(bare) || dep === "x" ? "t" : "x";
        }
        if (dep === ind) stop("どの文字がどの文字の関数か分かりません");

        /* y(x) や y''(x) と書いてあるとき */
        s = s.replace(new RegExp(`${dep}('*)\\s*\\(\\s*${ind}\\s*\\)`, "g"), `${dep}$1`);

        const sides = s.split("=");
        if (sides.length !== 2) stop(sides.length < 2 ? "「=」を入れてください（例：y' + 2y = 0）" : "「=」は1つだけにしてください");

        const ok = n => n === "C" ? stop("C は積分定数に使うので、ほかの文字に変えてください")
            : new RegExp(`^${dep}'{1,2}$`).test(n) ? true
            : /'/.test(n) ? stop(n[0] === dep ? "三階以上の微分方程式には対応していません" : `「${n}」は使えません。微分する文字は1つにしてください`) : true;
        const L = C.parse(sides[0], ok), R = C.parse(sides[1], ok);

        const rename = a => map(a, q => {
            if (q.t !== "s") return q;
            const m = /^(.)('*)$/.exec(q.s);
            if (!m) return q;
            if (m[1] === dep) return S("y" + m[2]);
            if (m[1] === ind) return S("x");
            /* 元の式で定数として使われている x・y は、別の文字に逃がす */
            if (m[1] === "x") return S("χ");
            if (m[1] === "y") return S("ψ");
            return q;
        });

        const name = {};
        if (ind !== "x") name.x = `<i>${ind}</i>`;
        if (dep !== "y") name.y = `<i>${dep}</i>`;
        name["χ"] = "<i>x</i>"; name["ψ"] = "<i>y</i>";

        let lhs = rename(L), rhs = rename(R), F = sub(lhs, rhs);

        let MN = null;
        if (diffs) {
            const xi = S("ξ"), eta = S("η");
            const M = diff(F, "ξ"), Nn = diff(F, "η");
            if (has(M, "ξ") || has(M, "η") || has(Nn, "ξ") || has(Nn, "η") || !isZero(sub(F, add(mul(M, xi), mul(Nn, eta))))) stop("dx と dy は、それぞれ1回ずつ掛ける形にしてください（例：(2x+y)dx + (x+2y)dy = 0）");
            MN = [M, Nn];
            F = add(M, mul(Nn, y1));
            form = "dxdy";
        }
        return { F, lhs, rhs, MN, form, name, dep, ind };
    }

    /* 初期条件「y(0)=1, y'(0)=0」を読む */
    function readInitial(text, eq) {
        const s = C.normalize(text || "").replace(/、/g, ",").replace(/\s+/g, "");
        if (!s) return [];
        const out = [];
        s.split(/[,;]/).filter(Boolean).forEach(p => {
            const m = /^([a-zA-Z])('*)\((.+)\)=(.+)$/.exec(p);
            if (!m || m[1] !== eq.dep) stop(`初期条件は「${eq.dep}(0)=1, ${eq.dep}'(0)=0」のように入れてください`);
            const at = C.parse(m[3]), val = C.parse(m[4]);
            if (has(at, eq.ind) || has(val, eq.ind) || has(val, eq.dep)) stop("初期条件には、数を入れてください");
            out.push({ order: m[2].length, at, val });
        });
        return out;
    }

    /* =========================
       表示の部品
    ========================= */

    let opt = {};
    let ind = "<i>x</i>", dep = "<i>y</i>";
    const h = (a, p) => C.html(a, { ...opt, wrap: p || 0 });
    const eq = (a, b) => `${h(a)} = ${h(b)}`;
    const int = (a, v, wrap) => `∫ ${a.t === "+" || wrap || h(a)[0] === "−" ? "(" + h(a) + ")" : h(a)} d${v}`;
    const Y1 = () => h(y1), DY = () => `<span class="fr"><span>d${dep}</span><span>d${ind}</span></span>`;
    const plusC = a => `${isN(a, 0) ? "" : h(a) + " + "}<i>C</i>`;

    const noAbs = a => map(a, q => q.t === "f" && q.f === "lna" ? fn("ln", q.x) : q);

    /* 積分して、できなければ止める */
    function mustInt(a, v, what) {
        const r = integrate(a, v);
        if (!r) stop(`${what || "途中の積分"}が、このツールで扱える関数の範囲では求められませんでした`);
        return tidy(r);
    }

    /* 分母をそろえた形も試して、短いほうを使う */
    function simp(a) {
        const p = tidy(a);
        let q = p;
        try { q = tidy(factorOut(together(a))); } catch (e) { return p; }
        return C.sizeOf(q) < C.sizeOf(p) ? q : p;
    }

    /* x の多項式は、くくらずに展開して並べる（x(x−2)/2 → x²/2 − x） */
    const flat = a => { const e = expand(a); return poly(a, "x") && C.sizeOf(e) < 30 ? e : a; };

    const free = (a, ...v) => v.every(s => !has(a, s));

    /* =========================
       G(y) = F(x) + C を y について解く

       返すもの：
       y … y を表す式（C を含む） ／ sq … y² などの形で出すとき [左辺, 右辺]
       pm … ± が付くか ／ C … C を x, y で表した式（初期条件に使う）
    ========================= */

    function solveFor(G, F, v = "y") {
        const V = S(v);
        G = tidy(G); F = tidy(F);
        const open = expand(G);
        const allLog = open.t === "+" && open.a.every(q => splitLog(q, v));
        const terms = allLog ? open.a : G.t === "+" ? G.a : [G];
        const lines = [];

        /* 1. 対数だけの式：指数の形にそろえる */
        const logs = terms.map(q => {
            const [c, rest] = C.split(q);
            return rest.t === "f" && (rest.f === "ln" || rest.f === "lna") && has(rest.x, v) ? { c, L: rest.x, k: ONE }
                : splitLog(q, v);
        });
        if (logs.every(Boolean)) {
            /* k_i ln|L_i| の和。係数の「単位」 u をくくって、L_i の整数乗の積にする */
            let u = logs[0].c;
            const sym = logs[0].k;
            if (logs.every(z => same(z.k, sym))) {
                logs.forEach(z => { u = gcdRat(u, z.c); });
                if (logs[0].c.sign < 0) u = u.neg();
                const ns = logs.map(z => z.c.div(u));
                const unit = mul({ t: "n", v: u }, sym);
                const prod = tidy(mul(...logs.map((z, i) => pow(z.L, { t: "n", v: ns[i] }))));
                const rhsExp = noAbs(expand(div(F, unit)));
                const rhsE = factorOut(exp(rhsExp));                 // C·E(x)
                const E1 = mul(Cc, rhsE);
                const Cexpr = div(prod, rhsE);
                if (!unit || !isN(unit, 1)) lines.push(`${logsHtml(logs, ns)} = ${plusC(expand(div(F, unit)))}`);
                lines.push(`${h(prod)} = ${h(E1)}　<small>（±<i>e</i><sup><i>C</i></sup> を、あらためて <i>C</i> と置く）</small>`);
                const Y = isolate(prod, E1, v);
                if (Y) return { ...Y, lines: Y.same ? lines : lines.concat(), C: Cexpr };
                return { rel: [prod, E1], lines, C: Cexpr };
            }
        }

        /* 2. y を含む項が1つ：逆関数で解く */
        const w = terms.filter(q => has(q, v)), rest = add(...terms.filter(q => !has(q, v)));
        if (w.length === 1) {
            const fs = w[0].t === "*" ? w[0].a : [w[0]];
            const k = mul(...fs.filter(q => !has(q, v))), g = fs.filter(q => has(q, v));
            if (g.length === 1) {
                const Fk = tidy(expand(div(sub(F, rest), k)));
                const R = add(Fk, Cc);
                const Cexpr = sub(g[0], Fk);
                const line = !isN(k, 1) || !isN(rest, 0) ? [`${h(g[0])} = ${h(R)}${isN(k, 1) ? "" : "　<small>（<i>C</i> は任意の定数なので、割ったあとも <i>C</i> と書く）</small>"}`] : [];
                const Y = isolate(g[0], R, v);
                if (Y) return { ...Y, lines: line, C: Cexpr };
                return { rel: [g[0], R], lines: line, C: Cexpr };
            }
        }
        return { rel: [G, add(F, Cc)], lines, C: sub(G, F) };
    }

    /* (1/k) ln|…| のように、文字の係数が付いた対数 */
    function splitLog(q, v) {
        const fs = q.t === "*" ? q.a : [q];
        const i = fs.findIndex(z => z.t === "f" && (z.f === "ln" || z.f === "lna") && has(z.x, v));
        if (i < 0) return null;
        const k = mul(...fs.filter((_, j) => j !== i));
        if (has(k, v)) return null;
        const [c, rest] = C.split(k);
        return { c, L: fs[i].x, k: rest };
    }

    const logsHtml = (logs, ns) => h(add(...logs.map((z, i) => mul({ t: "n", v: ns[i] }, fn("lna", z.L)))));

    function gcdRat(a, b) {
        const g = (p, q) => { p = p < 0n ? -p : p; q = q < 0n ? -q : q; while (q) [p, q] = [q, p % q]; return p; };
        return new C.Rat(g(a.n * b.d, b.n * a.d), a.d * b.d);
    }

    /* g(v) = R を v について解く。解けなければ null */
    function isolate(g, R, v) {
        const V = S(v);
        if (same(g, V)) return { y: R, same: true };
        const p = poly(g, v);
        if (p && p.length === 2) return { y: tidy(div(sub(R, p[0]), p[1])) };
        if (p && p.length === 3 && isN(p[1], 0)) {
            const sq = tidy(div(sub(R, p[0]), p[2]));
            return { y: sqrt(sq), sq: [pow(V, N(2)), sq], pm: true };
        }
        if (g.t === "^" && !has(g.e, v) && g.e.t === "n") {
            /* (pv+q)^n = R */
            const l = C.linear(g.b, v), n = g.e.v;
            if (l) {
                const root = pow(R, { t: "n", v: n.inv() });
                const even = n.n % 2n === 0n;
                const y0 = div(sub(root, l[1]), l[0]);
                if (even && !isN(l[1], 0)) {
                    /* (y−1)² = … ：y = 1 ± √… */
                    return { y: y0, pm: true, center: div(neg(l[1]), l[0]), arm: div(root, l[0]) };
                }
                return { y: even ? y0 : tidy(y0), pm: even, sq: even && isN(l[0], 1) && n.n > 0n ? [g, R] : null };
            }
        }
        if (g.t === "^" && !has(g.b, v)) {
            const l = C.linear(g.e, v);                               // e^(pv+q) = R
            if (l) return { y: div(sub(div(fn("ln", R), fn("ln", g.b)), l[1]), l[0]) };
        }
        if (g.t === "f") {
            const back = { atan: "tan", asin: "sin", ln: "exp", tan: "atan" }[g.f];
            if (back) return isolate(g.x, fn(back, R), v);
        }
        /* v + √(v²+k) = R なら v = (R − k/R)/2 */
        if (g.t === "+" && g.a.length === 2 && g.a.some(q => same(q, V))) {
            const q = g.a.find(z => !same(z, V));
            const p2 = q.t === "^" && isN(q.e, new C.Rat(1, 2)) ? poly(q.b, v) : null;
            if (p2 && p2.length === 3 && isN(p2[1], 0) && isN(p2[2], 1)) return { y: tidy(mul(N(1, 2), sub(R, div(p2[0], R)))) };
        }
        /* k·h(v) + r = R：移項して割る */
        if (g.t === "+") {
            const w = g.a.filter(q => has(q, v));
            if (w.length === 1 && g.a.length > 1) {
                const r = add(...g.a.filter(q => !has(q, v)));
                return isolate(w[0], tidy(sub(R, r)), v);
            }
        }
        if (g.t === "*" && g.a.some(q => !has(q, v))) {
            const k = mul(...g.a.filter(q => !has(q, v)));
            return isolate(mul(...g.a.filter(q => has(q, v))), tidy(div(R, k)), v);
        }

        /* L1/L2 = R：1次分数式 */
        const nd = numDen(g);
        const a = poly(nd[0], v), b = poly(nd[1], v);
        if (a && b && a.length <= 2 && b.length === 2) {
            const [a0, a1 = ZERO] = a, [b0, b1] = b;
            /* (a1 v + a0) = R (b1 v + b0) */
            return { y: fractionTidy(sub(mul(R, b0), a0), sub(a1, mul(R, b1))) };
        }
        return null;
    }

    /* 分子・分母を見やすくする（分母の先頭をプラスに、e の負のべきをなくす） */
    function fractionTidy(n, d) {
        n = expand(n); d = expand(d);
        const lead = d.t === "+" ? d.a.find(q => q.t === "n") || d.a[0] : d;
        if (C.coefOf(lead).sign < 0) { n = expand(neg(n)); d = expand(neg(d)); }
        return mul(factorOut(n), pow(d, N(-1)));
    }

    /* 式を分子と分母に分ける */
    function numDen(a) {
        const f = factorOut(together(a));
        const up = [], down = [];
        (f.t === "*" ? f.a : [f]).forEach(q => {
            if (q.t === "n") { up.push({ t: "n", v: new C.Rat(q.v.n) }); down.push({ t: "n", v: new C.Rat(q.v.d) }); }
            else if (q.t === "^" && C.coefOf(q.e).sign < 0) down.push(pow(q.b, neg(q.e)));
            else up.push(q);
        });
        return [mul(...up), mul(...down)];
    }

    /* 分母をそろえて1つの分数にする */
    function together(a) {
        if (a.t !== "+") return a.t === "*" ? mul(...a.a.map(together)) : a;
        const dens = new Map();
        a.a.forEach(q => (q.t === "*" ? q.a : [q]).forEach(z => {
            if (z.t !== "^" || z.e.t !== "n" || z.e.v.sign > 0) return;
            const e = z.e.v.neg(), old = dens.get(key(z.b));
            if (!old || old[1].cmp(e) < 0) dens.set(key(z.b), [z.b, e]);
        }));
        if (!dens.size) return a;
        const d = mul(...[...dens.values()].map(([b, e]) => pow(b, { t: "n", v: e })));
        return mul(expand(add(...a.a.map(q => mul(q, d)))), pow(d, N(-1)));
    }

    /* =========================
       一階：型を見分ける
    ========================= */

    /* R = f(x)·g(y) に分ける */
    function separate(R) {
        for (const form of [R, factorOut(R), factorOut(expand(R)), factorOut(together(R))]) {
            const f = [], g = [];
            let ok = true;
            (form.t === "*" ? form.a : [form]).forEach(q => {
                if (!has(q, "y")) f.push(q);
                else if (!has(q, "x")) g.push(q);
                else if (q.t === "^" && free(q.b, "x", "y") && q.e.t === "+") {
                    q.e.a.forEach(z => { const w = pow(q.b, z); if (!has(z, "y")) f.push(w); else if (!has(z, "x")) g.push(w); else ok = false; });
                } else ok = false;
            });
            if (ok) return moveConst(mul(...f), mul(...g));
        }
        /* 値を入れて分ける：R(x,y) R(x0,y0) = R(x,y0) R(x0,y) */
        for (const a of [0, 1, 2, -1]) for (const b of [0, 1, 2, -1]) {
            try {
                const k = subs(subs(R, "x", N(a)), "y", N(b));
                if (isZero(k) || !isFinite(ev(k, CONST))) continue;
                const f = tidy(subs(R, "y", N(b))), g = tidy(div(subs(R, "x", N(a)), k));
                if (near(mul(f, g), R)) return moveConst(f, g);
            } catch (e) { /* その値では0で割ることになるので、次の値を試す */ }
        }
        return null;
    }

    /* g の数の係数は f のほうへ */
    function moveConst(f, g) {
        const c = C.coefOf(g);
        return c.one ? [f, g] : [mul({ t: "n", v: c }, f), mul({ t: "n", v: c.inv() }, g)];
    }

    /* y' + P y = Q */
    function asLinear(R) {
        const a = tidy(diff(R, "y"));
        if (has(a, "y")) return null;
        const q = tidy(expand(sub(R, mul(a, y))));
        return has(q, "y") ? (isZero(diff(q, "y")) ? [neg(a), subs(q, "y", ZERO)] : null) : [neg(a), q];
    }

    /* y' + P y = Q yⁿ */
    function asBernoulli(R) {
        for (const form of [expand(R), expand(together(R)), R]) {
            const by = new Map();
            let ok = true;
            (form.t === "+" ? form.a : [form]).forEach(q => {
                let e = ZERO;
                const rest = [];
                (q.t === "*" ? q.a : [q]).forEach(z => {
                    if (same(z, y)) e = add(e, ONE);
                    else if (z.t === "^" && same(z.b, y) && z.e.t === "n") e = add(e, z.e);
                    else if (has(z, "y")) ok = false;
                    else rest.push(z);
                });
                if (!ok) return;
                const id = key(e);
                by.set(id, [e, add(by.has(id) ? by.get(id)[1] : ZERO, mul(...rest))]);
            });
            if (!ok) continue;
            const list = [...by.values()].filter(z => !isN(z[1], 0));
            if (list.length !== 2) continue;
            const one = list.find(z => isN(z[0], 1)), other = list.find(z => !isN(z[0], 1));
            if (!one || !other || isN(other[0], 0)) continue;
            return [tidy(neg(one[1])), tidy(other[1]), other[0].v];
        }
        return null;
    }

    /* dy/dx = H(y/x) */
    function asHomogeneous(R) {
        const u = S("u");
        let H;
        try { H = tidy(subs(R, "x", ONE)); } catch (e) { return null; }
        H = subs(H, "y", u);
        return near(subs(H, "u", div(y, x)), R) ? H : null;
    }

    /* dy/dx = H(kx + y) */
    function asShift(R) {
        const a = diff(R, "x"), b = diff(R, "y");
        if (isN(a, 0) || isN(b, 0)) return null;
        let k = tidy(div(a, b));
        if (k.t !== "n") {
            /* 数値で一定なら、その値を分数にする */
            const v = [0.4, 0.9, 1.7].map((t, i) => ev(k, { ...CONST, x: t, y: 0.6 + i * 0.35 }));
            if (!v.every(z => isFinite(z) && Math.abs(z - v[0]) < 1e-9)) return null;
            for (let d = 1; d <= 12; d++) if (Math.abs(v[0] * d - Math.round(v[0] * d)) < 1e-9) { k = N(Math.round(v[0] * d), d); break; }
            if (k.t !== "n") return null;
        }
        const u = S("u");
        const H = tidy(subs(subs(R, "x", ZERO), "y", u));
        return near(subs(H, "u", add(mul(k, x), y)), R) ? [k, H] : null;
    }

    /* =========================
       一階：解く
    ========================= */

    /* 定数の解（g(y) = 0 になる y） */
    function constants(g, v = "y") {
        const top = numDen(g)[0], out = [];
        (top.t === "*" ? top.a : [top]).forEach(q => {
            /* √y や (y−1)^(2/3) のような形も、中身が0になる所を見る */
            const b = q.t === "^" && q.e.t === "n" && q.e.v.sign > 0 ? q.b : q;
            const p = C.ratPoly(poly(b, v));
            if (p && p.length > 1) C.rationalRoots(p)[0].forEach(([r]) => { if (!out.some(z => z.v.eq(r))) out.push({ t: "n", v: r }); });
        });
        return out;
    }

    /* 分離したあとの積分から、y を求めるところまで。
       lead は「∫1/g dv = ∫f dx」の左辺に使う変数 */
    function integrateBoth(steps, f, g, v, shown) {
        let inv = simp(pow(g, N(-1)));
        let G = integrate(inv, v);
        if (!G) {
            /* 分母をはらって1つの分数にしてから、もう一度 */
            const inv2 = tidy(pow(factorOut(together(g)), N(-1)));
            G = integrate(inv2, v);
            if (G) inv = inv2;
        }
        steps.push({ t: "変数を分ける", h: [`${isN(inv, 1) ? "" : h(inv, 1) + " "}d${shown} = ${isN(f, 1) ? "" : h(f, 1) + " "}d${ind}`] });
        const F = integrate(f, "x");
        if (!G || !F) {
            steps.push({ t: "両辺を積分する", h: [`${int(inv, shown)} = ${int(f, ind)} + <i>C</i>`] });
            stop(`${!G ? "左辺" : "右辺"}の積分が、このツールで扱える関数の範囲では求められませんでした`);
        }
        const Gt = tidy(G), Ft = tidy(F);
        steps.push({ t: "両辺を積分する", h: [`${int(inv, shown)} = ${int(f, ind)}`, `${h(Gt)} = ${plusC(Ft)}`] });
        const r = solveFor(Gt, Ft, v);
        return r;
    }

    const SOLVE = {
        direct(R) {
            const steps = [];
            steps.push({ t: "両辺を積分する", h: [`${DY()} = ${h(R)}`, `${dep} = ${int(R, ind)}`] });
            const F = flat(mustInt(R, "x", "右辺の積分"));
            steps[0].h.push(`${dep} = ${h(add(F, Cc))}`);
            return { steps, y: add(F, Cc), C: sub(y, F) };
        },

        separable(R, info) {
            const [f, g] = info;
            const steps = [{ t: "x の式と y の式の積に分ける", h: [`${DY()} = ${isN(g, 1) ? h(f) : isN(f, 1) ? h(g) : h(f, 1) + " · " + h(g, 1)}`] }];
            const r = integrateBoth(steps, f, g, "y", dep);
            pushSolve(steps, r);
            const extra = constants(g).filter(k => !coveredByC(r, k));
            return { ...r, steps, extra };
        },

        linear(R, info, quiet) {
            const [Pp, Q] = info;
            const steps = quiet || [{ t: "標準の形にする", h: [`${Y1()} + <i>P</i>(${ind}) ${dep} = <i>Q</i>(${ind})　の形`, `<i>P</i>(${ind}) = ${h(Pp)}，　<i>Q</i>(${ind}) = ${h(Q)}`] }];
            const I = mustInt(Pp, "x", "積分因子を求める積分");
            const m = tidy(exp(noAbs(I)));
            steps.push({ t: "積分因子を求める", h: [`<i>μ</i> = <i>e</i><sup>∫<i>P</i>d${ind}</sup> = ${isN(I, 0) ? "1" : `<i>e</i><sup>${h(I)}</sup>`}${I.t === "f" || C.key(noAbs(I)).includes("ln(") ? ` = ${h(m)}` : ""}`] });
            const mq = tidy(mul(m, Q));
            steps.push({ t: "両辺に積分因子を掛ける", h: [`(${h(mul(m, y))})′ = ${h(mq)}`] });
            const J = integrate(mq, "x");
            if (!J) {
                steps.push({ t: "両辺を積分する", h: [`${h(mul(m, y))} = ${int(mq, ind)} + <i>C</i>`] });
                const e = new Stop("最後の積分が、このツールで扱える関数の範囲では求められませんでした。答えは積分の形のままです");
                e.partial = { steps, html: `${dep} = ${isN(pow(m, N(-1)), 1) ? "" : h(pow(m, N(-1)), 1)}(${int(mq, ind)} + <i>C</i>)` };
                throw e;
            }
            const Jt = tidy(J);
            steps.push({ t: "両辺を積分する", h: [`${h(mul(m, y))} = ${isN(mq, 0) ? "<i>C</i>" : `${int(mq, ind)} = ${plusC(Jt)}`}`] });
            const part = tidy(div(Jt, m));
            return { steps, y: add(part, div(Cc, m)), C: sub(mul(m, y), Jt) };
        },

        bernoulli(R, info) {
            const [Pp, Q, n] = info;
            const u = S("u"), k = N(1).v.sub(n), kn = { t: "n", v: k };
            const steps = [{ t: "標準の形にする", h: [`${Y1()} + <i>P</i>(${ind}) ${dep} = <i>Q</i>(${ind}) ${dep}<sup><i>n</i></sup>　の形（<i>n</i> = ${h({ t: "n", v: n })}）`, `<i>P</i>(${ind}) = ${h(Pp)}，　<i>Q</i>(${ind}) = ${h(Q)}`] }];
            const P2 = tidy(mul(kn, Pp)), Q2 = tidy(mul(kn, Q));
            steps.push({ t: "置き換えて一階線形にする", h: [`<i>u</i> = ${dep}<sup>1−<i>n</i></sup> = ${h(pow(y, kn))}　と置く`, `<i>u</i>′ = ${h(mul(kn, pow(y, neg({ t: "n", v: n })), y1))}　なので`, `<i>u</i>′ ${plusTerm(P2, "<i>u</i>")} = ${h(Q2)}`] });
            const old = opt; const oldDep = dep;
            opt = { ...opt, name: { ...opt.name, y: "<i>u</i>" } }; dep = "<i>u</i>";
            let r;
            try { r = SOLVE.linear(null, [P2, Q2], []); } finally { opt = old; dep = oldDep; }
            steps.push(...r.steps);
            const U = tidy(r.y);
            steps.push({ t: "u を求める", h: [`<i>u</i> = ${h(U)}`] });
            const inv = k.inv(), even = k.n % 2n === 0n;
            const Y = pow(k.eq(new C.Rat(-1)) ? U : U, { t: "n", v: inv });
            steps.push({ t: "y に戻す", h: [`${h(pow(y, kn))} = <i>u</i>　より`, `${dep} = ${even ? "± " : ""}${h(Y)}`] });
            const sq = k.n === 2n && k.d === 1n ? [pow(y, N(2)), expand(U)] : null;
            void u;
            const extra = n.sign > 0 ? [ZERO] : [];
            return { steps, y: Y, pm: even, sq, C: subs(r.C, "y", pow(y, kn)), extra };
        },

        homogeneous(R, H) {
            const u = S("u"), ux = mul(u, x);
            const steps = [{ t: "y/x の式にする", h: [`<i>u</i> = <span class="fr"><span>${dep}</span><span>${ind}</span></span>　（${dep} = <i>u</i>${ind}）と置くと　${DY()} = ${h(H)}`] }];
            const g = simp(sub(H, u));
            steps.push({ t: "u の微分方程式にする", h: [`${dep} = <i>u</i>${ind} を微分して　${Y1()} = <i>u</i> + ${ind}<i>u</i>′`, `${ind}<i>u</i>′ = ${H.t === "+" || H.t === "n" ? h(H) : h(H)} − <i>u</i> = ${h(g)}`] });
            void ux;
            if (isZero(g)) { steps.push({ t: "解く", h: ["<i>u</i>′ = 0　なので　<i>u</i> = <i>C</i>"] }); return { steps, y: mul(Cc, x), C: div(y, x) }; }
            const r = integrateBoth(steps, pow(x, N(-1)), g, "u", "<i>u</i>");
            const back = a => subs(a, "u", div(y, x));
            const out = { steps, C: back(r.C) };
            pushSolve(steps, r, "<i>u</i>");
            if (r.y && r.sq) {
                const sq = tidy(expand(mul(pow(x, N(2)), r.sq[1])));
                out.sq = [pow(y, N(2)), sq]; out.y = sqrt(sq); out.pm = true;
                steps.push({ t: "u = y/x を戻す", h: [`${h(out.sq[0])} = ${h(sq)}`] });
            } else if (r.y && !r.center) {
                out.y = tidy(mul(x, r.y)); out.pm = r.pm;
                steps.push({ t: "u = y/x を戻す", h: [`${dep} = <i>u</i>${ind} = ${r.pm ? "± " : ""}${h(out.y)}`] });
            } else {
                const rel = r.rel || [r.center ? pow(sub(u, r.center), N(2)) : u, r.y];
                out.rel = [tidy(back(rel[0])), rel[1]];
                steps.push({ t: "u = y/x を戻す", h: [`${h(out.rel[0])} = ${h(out.rel[1])}`] });
                /* (…)=C·x^p の形なら、x のべきを左辺に集めて分母をはらう */
                const E1 = tidy(div(rel[1], Cc));
                if (rel[1].t !== "+" && !has(E1, "C")) {
                    const left = C.split(factorOut(together(div(out.rel[0], E1))))[1];
                    if (C.sizeOf(left) <= C.sizeOf(out.rel[0]) + C.sizeOf(E1)) {
                        out.rel = [left, Cc]; out.C = left;
                        steps[steps.length - 1].h.push(`${h(left)} = <i>C</i>`);
                    }
                }
            }
            out.extra = [];
            const lines = constants(g, "u").filter(k => !coveredByC(r, k, "u"));
            if (lines.length) out.extraLines = lines.map(k => mul(k, x));
            return out;
        },

        exact(R, info) {
            const { M, Nn, mu } = info;
            const steps = [];
            const My = tidy(diff(M, "y")), Nx = tidy(diff(Nn, "x"));
            if (mu) {
                steps.push({ t: "積分因子を見つける", h: [`(${h(info.M0)}) d${ind} + (${h(info.N0)}) d${dep} = 0　は、そのままでは完全微分形ではない`, `<i>μ</i> = ${h(mu)}　を両辺に掛けると、完全微分形になる`] });
            }
            steps.push({ t: "完全微分形かを確かめる", h: [`<i>M</i> = ${h(M)}，　<i>N</i> = ${h(Nn)}　（<i>M</i> d${ind} + <i>N</i> d${dep} = 0）`,
                `<span class="fr"><span>∂<i>M</i></span><span>∂${dep}</span></span> = ${h(My)}，　<span class="fr"><span>∂<i>N</i></span><span>∂${ind}</span></span> = ${h(Nx)}　→ 等しいので完全微分形`] });
            const A = expand(mustInt(M, "x", "M の積分"));
            const Ay = tidy(diff(A, "y"));
            const phi1 = tidy(sub(Nn, Ay));
            if (has(phi1, "x") && !isZero(diff(phi1, "x"))) stop("ポテンシャル関数を求められませんでした");
            const phiD = has(phi1, "x") ? tidy(subs(phi1, "x", ONE)) : phi1;
            steps.push({ t: "M を x で積分する", h: [`<i>Φ</i> = ${int(M, ind)} + <i>φ</i>(${dep}) = ${isN(A, 0) ? "" : h(A) + " + "}<i>φ</i>(${dep})`] });
            const phi = mustInt(phiD, "y", "φ の積分");
            steps.push({ t: "∂Φ/∂y = N から φ(y) を決める", h: [`${isN(Ay, 0) ? "" : h(Ay) + " + "}<i>φ</i>′(${dep}) = ${h(Nn)}`, `<i>φ</i>′(${dep}) = ${h(phiD)}　→　<i>φ</i>(${dep}) = ${h(phi)}`] });
            let Phi = expand(add(A, phi));
            if (Phi.t === "*") Phi = C.split(Phi)[1];
            steps.push({ t: "Φ = C が一般解", h: [`${h(Phi)} = <i>C</i>`] });
            const out = { steps, rel: [Phi, Cc], C: Phi };
            /* y の1次式なら、y について解いておく */
            const l = C.linear(Phi, "y");
            if (l) { out.y = tidy(div(sub(Cc, l[1]), l[0])); }
            return out;
        },

        shift(R, info) {
            const [k, H] = info, u = S("u");
            const U = add(mul(k, x), y);
            const steps = [{ t: "まとまりを u と置く", h: [`<i>u</i> = ${h(U)}　と置くと　${DY()} = ${h(H)}`] }];
            const g = simp(add(H, k));
            steps.push({ t: "u の微分方程式にする", h: [`<i>u</i>′ = ${h(add(k, y1))} = ${h(g)}`] });
            const r = integrateBoth(steps, ONE, g, "u", "<i>u</i>");
            pushSolve(steps, r, "<i>u</i>");
            const back = a => subs(a, "u", U);
            const out = { steps, C: back(r.C) };
            if (r.y && !r.pm) {
                out.y = add(r.y, neg(mul(k, x)));
                steps.push({ t: "u を戻す", h: [`${dep} = <i>u</i> ${C.coefOf(k).sign > 0 ? "−" : "+"} ${h(mul({ t: "n", v: C.coefOf(k).sign < 0 ? k.v.neg() : k.v }, x))} = ${h(out.y)}`] });
            } else {
                const rel = r.rel || r.sq;
                if (!rel) stop("u を元に戻せませんでした");
                out.rel = [back(rel[0]), rel[1]];
                steps.push({ t: "u を戻す", h: [`${h(out.rel[0])} = ${h(out.rel[1])}`] });
            }
            out.extraLines = constants(g, "u").filter(z => !coveredByC(r, z, "u")).map(z => sub(z, mul(k, x)));
            void u;
            return out;
        }
    };

    const plusTerm = (c, v) => {
        const m = C.coefOf(c).sign < 0 && c.t !== "+";
        const a = m ? neg(c) : c;
        return `${m ? "−" : "+"} ${isN(a, 1) ? "" : h(a, 1)}${v}`;
    };

    function pushSolve(steps, r, shown = dep) {
        const list = (r.lines || []).slice();
        if (r.sq) list.push(`${h(r.sq[0])} = ${h(r.sq[1])}`);
        if (r.center) list.push(`${shown} = ${isN(r.center, 0) ? "" : h(r.center)} ± ${h(r.arm)}`);
        else if (r.y) list.push(`${shown} = ${r.pm ? "± " : ""}${h(r.y)}`);
        const uniq = list.filter((s, i) => list.indexOf(s) === i);
        if (uniq.length) steps.push({ t: `${shown.replace(/<[^>]+>/g, "")} について解く`, h: uniq });
    }

    /* 定数の解 v = k が、一般解の C に値を入れたものになっているか */
    function coveredByC(r, k, v = "y") {
        if (!r.y || r.center) return false;
        for (const c of [0, 1e9]) {
            const e = [0.5, 0.9, 1.3].map(t => ev(r.y, { ...CONST, x: t, C: c }));
            if (e.every(z => isFinite(z) && Math.abs(z - k.v.num()) < 1e-5)) return c === 0;
        }
        void v;
        return false;
    }

    /* M dx + N dy = 0 が完全微分形か（積分因子も探す） */
    function asExact(R, MN) {
        const cand = [];
        if (MN) cand.push(MN);
        else {
            const [n, d] = numDen(R);
            cand.push([neg(n), d]);
        }
        for (const [M0, N0] of cand) {
            const M = tidy(M0), Nn = tidy(N0);
            const d = sub(diff(M, "y"), diff(Nn, "x"));
            if (isZero(d)) return { exact: true, M, Nn };
            /* 積分因子 μ(x)、μ(y) */
            const a = tidy(factorOut(div(factorOut(expand(d)), factorOut(Nn))));
            const b = tidy(factorOut(div(factorOut(expand(neg(d))), factorOut(M))));
            for (const [q, v] of [[a, "x"], [b, "y"]]) {
                const o = v === "x" ? "y" : "x";
                if (has(q, o)) continue;
                const I = integrate(q, v);
                if (!I) continue;
                const mu = tidy(exp(noAbs(I)));
                const M1 = tidy(expand(mul(mu, M))), N1 = tidy(expand(mul(mu, Nn)));
                if (isZero(sub(diff(M1, "y"), diff(N1, "x")))) return { exact: false, M: M1, Nn: N1, mu, M0: M, N0: Nn };
            }
        }
        return null;
    }

    function clairaut(F) {
        const c = tidy(diff(F, "y"));
        if (!free(c, "y", "y'")) return null;
        const p = S("p");
        const G = tidy(expand(subs(div(neg(subs(F, "y", ZERO)), c), "y'", p)));
        const f = tidy(expand(sub(G, mul(x, p))));
        if (has(f, "x") || !has(f, "p")) return null;
        const steps = [{ t: "クレロー型の形にする", h: [`${dep} = ${ind}<i>p</i> + <i>f</i>(<i>p</i>)　（<i>p</i> = ${Y1()}）`, `<i>f</i>(<i>p</i>) = ${h(f)}`] }];
        const f1 = tidy(diff(f, "p"));
        steps.push({ t: "両辺を x で微分する", h: [`<i>p</i> = <i>p</i> + ${ind}<i>p</i>′ + <i>f</i>′(<i>p</i>)<i>p</i>′`, `<i>p</i>′ (${ind} + ${f1.t === "+" || C.coefOf(f1).sign < 0 ? "(" + h(f1) + ")" : h(f1)}) = 0`] });
        const Y = add(mul(Cc, x), subs(f, "p", Cc));
        steps.push({ t: "一般解：p′ = 0 のとき", h: [`<i>p</i> = <i>C</i>（定数）なので　${dep} = ${h(Y)}`] });
        /* 特異解：x + f'(p) = 0 を p について解いて代入する */
        let sing = null;
        const terms = f1.t === "+" ? f1.a : [f1];
        const w = terms.filter(q => has(q, "p"));
        const lines = [`${ind} = ${h(neg(f1))}`];
        if (w.length === 1) {
            const fs = w[0].t === "*" ? w[0].a : [w[0]];
            const k = mul(...fs.filter(q => !has(q, "p"))), g = fs.filter(q => has(q, "p"));
            if (g.length === 1) {
                const rhs = tidy(div(sub(neg(x), add(...terms.filter(q => !has(q, "p")))), k));
                const r = isolate(g[0], rhs, "p");
                if (r && !r.center) {
                    sing = { y: tidy(expand(add(mul(x, r.y), subs(f, "p", r.y)))), pm: !!r.pm };
                    lines.push(`<i>p</i> = ${r.pm ? "± " : ""}${h(r.y)}　を元の式に代入して`);
                    lines.push(`${dep} = ${r.pm ? "± " : ""}${h(sing.y)}`);
                }
            }
        }
        if (!sing) lines.push(`${dep} = ${h(tidy(sub(f, mul(S("p"), f1))))}　（<i>p</i> を媒介変数とする曲線）`);
        steps.push({ t: `特異解：${opt.name && opt.name.x ? opt.name.x.replace(/<[^>]+>/g, "") : "x"} + f′(p) = 0 のとき`, h: lines });
        return { steps, y: Y, singular: sing, singularHtml: sing ? "" : lines.join("<br>") };
    }

    /* =========================
       二階
    ========================= */

    /* 特性方程式 aλ²+bλ+c=0 を解いて、基本解と説明を返す */
    function roots2(a, b, c, letter) {
        const D = tidy(expand(sub(pow(b, N(2)), mul(N(4), a, c))));
        const s = D.t === "n" ? D.v.sign : D.t === "+" ? null : C.coefOf(D).sign;
        if (s === null) stop("係数に文字が入っていて、判別式の正負が決まりません。数を入れてください");
        const lines = [`判別式　<i>D</i> = ${h(b, 1).replace(/^([^(].*)$/, m => /^\d+$/.test(m) || /^<i>.<\/i>$/.test(m) ? m : m)}<sup>2</sup> − 4·${h(a, 1)}·${h(c, 1)} = ${h(D)}${s > 0 ? "　＞ 0" : s < 0 ? "　＜ 0" : ""}`];
        const two = mul(N(2), a);
        if (s === 0) {
            const r = tidy(div(neg(b), two));
            lines.push(`${letter} = ${h(r)}（重解）`);
            return { kind: "double", r, lines };
        }
        if (s > 0) {
            const q = sqrt(D);
            const r = [tidy(expand(div(add(neg(b), q), two))), tidy(expand(div(sub(neg(b), q), two)))];
            /* 大きい順 */
            const v = r.map(z => ev(z, CONST));
            if (v[0] < v[1]) r.reverse();
            lines.push(`${letter} = ${h(r[0])}，　${letter} = ${h(r[1])}`);
            return { kind: "real", r, lines };
        }
        const al = tidy(div(neg(b), two)), be = tidy(div(sqrt(neg(D)), two));
        lines.push(`${letter} = ${isN(al, 0) ? "" : h(al) + " "}± ${isN(be, 1) ? "" : h(be)}<i>i</i>`);
        return { kind: "complex", al, be, lines };
    }

    function basisOf(r) {
        if (r.kind === "double") return [exp(mul(r.r, x)), mul(x, exp(mul(r.r, x)))];
        if (r.kind === "real") return r.r.map(z => exp(mul(z, x)));
        const e = exp(mul(r.al, x));
        return [mul(e, fn("cos", mul(r.be, x))), mul(e, fn("sin", mul(r.be, x)))];
    }

    const generalHom = b => tidy(add(mul(C1, b[0]), mul(C2, b[1])));

    function second(info, force) {
        const { a, b, c, f } = info;
        const steps = [];

        /* y'' = f(x) */
        if (isN(b, 0) && isN(c, 0) && free(a, "x") && force !== "variation") {
            const g = tidy(div(f, a));
            const I1 = mustInt(g, "x", "1回目の積分");
            const I2 = mustInt(I1, "x", "2回目の積分");
            steps.push({ t: "1回積分する", h: [`${h(y2)} = ${h(g)}`, `${Y1()} = ${isN(I1, 0) ? "" : h(I1) + " + "}<i>C</i><sub>1</sub>`] });
            steps.push({ t: "もう1回積分する", h: [`${dep} = ${h(add(expand(I2), mul(C1, x), C2))}`] });
            return { type: "second_direct", steps, y: add(expand(I2), mul(C1, x), C2) };
        }

        const constant = free(a, "x") && free(b, "x") && free(c, "x");
        let basis, type;

        if (constant) {
            type = isN(f, 0) ? "second_hom" : force === "variation" ? "variation" : "second_nonhom";
            const L = "<i>λ</i>";
            const ch = add(mul(a, pow(S("λ"), N(2))), mul(b, S("λ")), c);
            const r = roots2(a, b, c, L);
            steps.push({ t: isN(f, 0) ? "特性方程式を立てる" : "右辺を 0 にした式（斉次）を解く：特性方程式", h: [`${C.html(ch, { ...opt, main: "λ" })} = 0`] });
            steps.push({ t: "特性方程式を解く", h: r.lines });
            basis = basisOf(r);
            const yh = generalHom(basis);
            const why = { real: "異なる2つの実数解なので", double: "重解なので", complex: "虚数解 α ± βi なので" }[r.kind];
            steps.push({ t: isN(f, 0) ? "一般解" : "斉次の一般解", h: [`${why}　${dep}${isN(f, 0) ? "" : "<sub>h</sub>"} = ${h(yh)}`] });
            if (isN(f, 0)) return { type, steps, y: yh };

            if (force !== "variation") {
                const p = undetermined(a, b, c, f);
                if (p) {
                    steps.push(...p.steps);
                    const Y = add(yh, p.y);
                    steps.push({ t: "2つを足す", h: [`${dep} = ${dep}<sub>h</sub> + ${dep}<sub>p</sub> = ${h(Y)}`] });
                    return { type, steps, y: Y, yp: p.y };
                }
                type = "variation";
            }
        } else {
            /* オイラー型：x²y'' + r1 x y' + r2 y = … */
            const r1 = tidy(factorOut(div(mul(x, b), a))), r2 = tidy(factorOut(div(mul(pow(x, N(2)), c), a)));
            if (free(r1, "x") && free(r2, "x")) {
                type = "euler";
                const B = tidy(sub(r1, ONE)), M = "<i>m</i>";
                const lines = [];
                const k = tidy(div(a, pow(x, N(2))));
                if (!isN(k, 1)) lines.push(`両辺を割って　${h(add(mul(pow(x, N(2)), y2), mul(r1, x, y1), mul(r2, y)))} = ${h(tidy(expand(div(f, k))))}`);
                lines.push(`${dep} = ${ind}<sup><i>m</i></sup>　と置く（${ind} ＞ 0 とする）`);
                lines.push(`<i>m</i>(<i>m</i> − 1) ${isN(r1, 0) ? "" : plusTerm(r1, "<i>m</i>")} ${isN(r2, 0) ? "" : (C.coefOf(r2).sign < 0 ? "− " + h(neg(r2)) : "+ " + h(r2))} = 0　→　${C.html(add(pow(S("m"), N(2)), mul(B, S("m")), r2), { ...opt, main: "m" })} = 0`);
                steps.push({ t: "y = xᵐ と置いて、m の方程式にする", h: lines });
                const r = roots2(ONE, B, r2, M);
                steps.push({ t: "m を求める", h: r.lines });
                const lx = fn("ln", x);
                basis = r.kind === "double" ? [pow(x, r.r), mul(pow(x, r.r), lx)]
                    : r.kind === "real" ? r.r.map(z => pow(x, z))
                        : [mul(pow(x, r.al), fn("cos", mul(r.be, lx))), mul(pow(x, r.al), fn("sin", mul(r.be, lx)))];
                const yh = generalHom(basis);
                steps.push({ t: isN(f, 0) ? "一般解" : "斉次の一般解", h: [`${dep}${isN(f, 0) ? "" : "<sub>h</sub>"} = ${h(yh)}`] });
                if (isN(f, 0)) return { type, steps, y: yh };
            } else if (isN(c, 0)) return reduceOrder(info);
            else stop("係数に x が入った二階の方程式は、オイラー型（x²y″ + axy′ + by = f(x)）と、y を含まない形だけに対応しています");
        }

        /* 定数変化法 */
        const [p, q] = basis;
        const g = tidy(factorOut(div(f, a)));
        const W = tidy(sub(mul(p, diff(q, "x")), mul(diff(p, "x"), q)));
        const u1i = tidy(factorOut(neg(div(mul(q, g), W)))), u2i = tidy(factorOut(div(mul(p, g), W)));
        steps.push({ t: "定数変化法：特殊解を u₁y₁ + u₂y₂ と置く", h: [`${dep}<sub>1</sub> = ${h(p)}，　${dep}<sub>2</sub> = ${h(q)}`, isN(a, 1) ? "" : `${h(y2)} の係数を1にした右辺　<i>g</i> = ${h(g)}`, `ロンスキアン　<i>W</i> = ${dep}<sub>1</sub>${dep}<sub>2</sub>′ − ${dep}<sub>1</sub>′${dep}<sub>2</sub> = ${h(W)}`].filter(Boolean) });
        const u1 = mustInt(u1i, "x", "定数変化法の積分"), u2 = mustInt(u2i, "x", "定数変化法の積分");
        steps.push({ t: "u₁, u₂ を積分で求める", h: [`<i>u</i><sub>1</sub> = −∫ <span class="fr"><span>${dep}<sub>2</sub><i>g</i></span><span><i>W</i></span></span> d${ind} = ${int(u1i, ind)} = ${h(u1)}`, `<i>u</i><sub>2</sub> = ∫ <span class="fr"><span>${dep}<sub>1</sub><i>g</i></span><span><i>W</i></span></span> d${ind} = ${int(u2i, ind)} = ${h(u2)}`] });
        let yp = tidy(C.trig(expand(add(mul(u1, p), mul(u2, q)))));
        const first = yp;
        yp = flat(dropHom(yp, basis));
        const lines = [`${dep}<sub>p</sub> = <i>u</i><sub>1</sub>${dep}<sub>1</sub> + <i>u</i><sub>2</sub>${dep}<sub>2</sub> = ${h(first)}`];
        if (!same(first, yp)) lines.push(`斉次の解と同じ形の項は <i>C</i><sub>1</sub>, <i>C</i><sub>2</sub> にまとめられるので　${dep}<sub>p</sub> = ${h(yp)}`);
        steps.push({ t: "特殊解", h: lines });
        const Y = add(generalHom(basis), yp);
        steps.push({ t: "2つを足す", h: [`${dep} = ${dep}<sub>h</sub> + ${dep}<sub>p</sub> = ${h(Y)}`] });
        return { type, steps, y: Y, yp };
    }

    /* 特殊解に混じった、斉次の解の定数倍を取り除く */
    function dropHom(yp, basis) {
        const e = expand(yp);
        if (e.t !== "+") return yp;
        const ids = basis.map(b => key(C.split(expand(b))[1]));
        const kept = e.a.filter(q => !ids.includes(key(C.split(q)[1])));
        return kept.length === e.a.length || !kept.length ? yp : tidy(add(...kept));
    }

    /* y を含まない二階：p = y' と置く */
    function reduceOrder(info) {
        const G = add(mul(info.a, y1), mul(info.b, y), neg(info.f));     // y → p、y' → p'
        return reduceWith(G);
    }

    function reduceWith(G) {
        const oldOpt = opt, oldDep = dep;
        const steps = [{ t: "p = y′ と置いて一階にする", h: [`<i>p</i> = ${Y1()}　と置くと　${h(y2)} = <i>p</i>′`] }];
        opt = { ...opt, name: { ...opt.name, y: "<i>p</i>" } }; dep = "<i>p</i>";
        let r;
        try {
            steps[0].h.push(`${h(G)} = 0　<small>（<i>p</i> についての一階の方程式）</small>`);
            r = first(G, null, null);
        } finally { opt = oldOpt; dep = oldDep; }
        if (!r.y || r.pm) stop("p = y′ について解いたあとの形が複雑で、もう一度積分できませんでした");
        steps.push(...r.steps);
        const Pp = subs(r.y, "C", C1);
        const shown = tidy(expand(Pp));
        steps.push({ t: "p = y′ を積分する", h: [`${Y1()} = ${h(shown)}`] });
        const I = mustInt(shown, "x", "最後の積分");
        /* C1 の係数だけが定数倍ずれている（−C1/2 など）なら、C1 と置き直す */
        const co = tidy(diff(I, "C1")), [k, rest] = C.split(co);
        let Y = I;
        if (!has(co, "C1") && !k.one) { Y = add(expand(sub(I, mul(C1, co))), mul(C1, rest)); }
        steps[steps.length - 1].h.push(`${dep} = ${h(add(Y, C2))}${same(Y, I) ? "" : "　<small>（<i>C</i><sub>1</sub> は置き直した定数）</small>"}`);
        return { type: "reduce", steps, y: add(Y, C2) };
    }

    /* 未定係数法。右辺が（多項式）×e^(αx)×（cos βx, sin βx）の和のとき */
    function undetermined(a, b, c, f) {
        if (![a, b, c].every(q => q.t === "n")) return null;
        const [ar, br, cr] = [a.v, b.v, c.v], R0 = new C.Rat(0);
        /* sin² などは2倍角の式に直す */
        let g = expand(map(f, q => q.t === "^" && q.b.t === "f" && (q.b.f === "sin" || q.b.f === "cos") && isN(q.e, 2)
            ? mul(N(1, 2), q.b.f === "sin" ? sub(ONE, fn("cos", mul(N(2), q.b.x))) : add(ONE, fn("cos", mul(N(2), q.b.x)))) : q));
        const groups = new Map();
        for (const q of g.t === "+" ? g.a : [g]) {
            let k = 0, al = R0, be = R0, tr = null;
            const co = [];
            for (const z of q.t === "*" ? q.a : [q]) {
                if (!has(z, "x")) { co.push(z); continue; }
                const [bs, e] = z.t === "^" ? [z.b, z.e] : [z, ONE];
                if (same(bs, x) && e.t === "n" && e.v.int && e.v.sign > 0) { k += Number(e.v.n); continue; }
                if (same(bs, E)) {
                    const l = C.linear(e, "x");
                    if (!l || l[0].t !== "n") return null;
                    al = al.add(l[0].v); co.push(exp(l[1])); continue;
                }
                if (z.t === "f" && (z.f === "sin" || z.f === "cos") && !tr) {
                    const l = C.linear(z.x, "x");
                    if (!l || l[0].t !== "n") return null;
                    if (!isN(l[1], 0)) return null;
                    be = l[0].v; tr = z.f; continue;
                }
                return null;
            }
            if (k > 8) return null;
            const id = al + "|" + be;
            if (!groups.has(id)) groups.set(id, { al, be, m: 0, rhs: new Map() });
            const G = groups.get(id);
            G.m = Math.max(G.m, k);
            const w = k + (tr === "sin" ? "s" : "c");
            G.rhs.set(w, add(G.rhs.get(w) || ZERO, mul(...co)));
        }

        const steps = [], parts = [];
        const letters = ["A", "B", "D", "F", "G", "H", "J", "K", "L", "M", "N", "P", "Q", "R", "T", "U", "V", "W"];
        let used = 0;
        const trialAll = [], valueAll = [];
        for (const { al, be, m, rhs } of groups.values()) {
            /* 特性方程式の解と重なる回数 */
            const real = be.zero;
            const p0 = ar.mul(al.mul(al).sub(be.mul(be))).add(br.mul(al)).add(cr);
            const p1 = ar.mul(al).mul(C.rat(2)).add(br);
            let s = 0;
            if (p0.zero && be.mul(p1).zero && (real || p1.zero)) s = real && p1.zero ? 2 : 1;
            const kinds = real ? ["c"] : ["c", "s"];
            const cols = [];
            for (let i = m; i >= 0; i--) kinds.forEach(z => cols.push([i, z]));
            /* L[x^(i+s) e^(αx) cos/sin βx] を、同じ形の係数の表にする */
            const D = vec => {
                const out = new Map();
                const put = (id, v) => { const w = (out.get(id) || R0).add(v); if (w.zero) out.delete(id); else out.set(id, w); };
                vec.forEach((v, id) => {
                    const i = parseInt(id, 10), z = id.slice(-1);
                    if (i) put((i - 1) + z, v.mul(C.rat(i)));
                    put(i + z, v.mul(al));
                    if (z === "c") put(i + "s", v.mul(be).neg()); else put(i + "c", v.mul(be));
                });
                return out;
            };
            const rows = [];
            for (let i = 0; i <= m; i++) kinds.forEach(z => rows.push(i + z));
            const images = cols.map(([i, z]) => {
                const v0 = new Map([[(i + s) + z, new C.Rat(1)]]), v1 = D(v0), v2 = D(v1);
                const out = new Map();
                [[v0, cr], [v1, br], [v2, ar]].forEach(([v, k]) => v.forEach((w, id) => out.set(id, (out.get(id) || R0).add(w.mul(k)))));
                return out;
            });
            const A = rows.map(id => images.map(v => v.get(id) || R0));
            /* 右辺は文字を含むことがあるので、単位ベクトルごとに解いて足す */
            const units = rows.map((_, i) => C.solveLinear(A, rows.map((__, j) => new C.Rat(i === j ? 1 : 0))));
            if (units.some(u => !u)) return null;
            const val = cols.map((_, j) => tidy(add(...rows.map((id, i) => mul(rhs.get(id) || ZERO, { t: "n", v: units[i][j] })))));

            const e = exp(mul({ t: "n", v: al }, x));
            const tr = z => real ? ONE : fn(z === "c" ? "cos" : "sin", mul({ t: "n", v: be }, x));
            const names = cols.map(() => letters[used++] || "Z" + used);
            /* 見せるための形：x^s (A x + B) e^(αx) … */
            const one = kinds.map(z => {
                const ps = cols.map(([i, w], j) => w === z ? [names[j], i] : null).filter(Boolean);
                const inner = ps.map(([nm, i]) => `<i>${nm}</i>${i ? h(pow(x, N(i))) : ""}`).join(" + ");
                const wrap = ps.length > 1 && (s || !al.zero || !real) ? `(${inner})` : inner;
                return wrap + (real ? "" : h(tr(z)));
            });
            const xs = s ? h(pow(x, N(s))) : "", es = al.zero ? "" : h(e);
            const body = one.length > 1 && (xs || es) ? `(${one.join(" + ")})` : one.join(" + ");
            trialAll.push(xs && cols.length === 1 ? body + xs + es : xs + body + es);
            valueAll.push(...names.map((nm, j) => `<i>${nm}</i> = ${h(val[j])}`));
            if (s) steps.over = true;
            parts.push(...cols.map(([i, z], j) => mul(val[j], pow(x, N(i + s)), e, tr(z))));
        }
        const yp = flat(tidy(add(...parts)));
        const list = [{ t: "特殊解の形を決める（未定係数法）", h: [`${dep}<sub>p</sub> = ${trialAll.join(" + ")}${steps.over ? `　<small>（斉次の解と重なるので ${ind} を掛ける）</small>` : ""}`] },
            { t: "元の式に代入して係数を比べる", h: [valueAll.join("，　"), `${dep}<sub>p</sub> = ${h(yp)}`] }];
        if (!same(g, f) && has(f, "x") && /\^\(2\)/.test(key(f)) && /sin|cos/.test(key(f))) list[0].h.unshift(`右辺を倍角の公式で直すと　${h(tidy(g))}`);
        return { steps: list, y: yp };
    }

    /* =========================
       一階のまとめ
    ========================= */

    const ORDER = ["direct", "separable", "linear", "bernoulli", "homogeneous", "exact", "shift", "factor"];

    function classify(R, eqn) {
        const out = [];
        const t = (id, f) => { try { const v = f(); if (v) out.push([id, v]); } catch (e) { if (!(e instanceof Stop)) { /* その型ではない */ } } };
        if (!has(R, "y")) out.push(["direct", true]);
        else {
            t("separable", () => separate(R));
            t("linear", () => asLinear(R));
            if (!out.some(z => z[0] === "linear")) t("bernoulli", () => asBernoulli(R));
            if (has(R, "x")) {
                t("homogeneous", () => asHomogeneous(R));
                let ex = null;
                try { ex = asExact(R, eqn && eqn.MN); } catch (e) { ex = null; }
                if (ex && (ex.exact || !out.length)) out.push([ex.exact ? "exact" : "factor", ex]);
                t("shift", () => asShift(R));
            }
        }
        let order = ORDER;
        /* dx, dy の形で入力されて完全微分形なら、それを最初に使う */
        if (eqn && eqn.MN && out.some(z => z[0] === "exact") && !(free(eqn.MN[0], "y") && free(eqn.MN[1], "x"))) order = ["exact", ...ORDER];
        out.sort((p, q) => order.indexOf(p[0]) - order.indexOf(q[0]));
        return out;
    }

    function first(F, eqn, force) {
        const a = diff(F, "y'");
        if (has(a, "y'")) {
            const c = clairaut(F);
            if (c) return { type: "clairaut", types: ["clairaut"], ...c };
            stop("y′ の2乗などを含む式は、クレロー型（y = xy′ + f(y′)）だけに対応しています");
        }
        if (isN(a, 0)) stop("y′ がありません");
        let R = neg(div(subs(F, "y'", ZERO), a));
        R = tidy(R);
        const alt = tidy(factorOut(together(R)));
        if (C.sizeOf(alt) < C.sizeOf(R)) R = alt;
        const list = classify(R, eqn);
        if (!list.length) stop("対応している型に当てはまりませんでした。初等関数では解けない方程式かもしれません");
        const types = list.map(z => z[0]);
        const tryList = force && types.includes(force) ? list.filter(z => z[0] === force) : list;
        let error = null;
        for (const [id, info] of tryList) {
            try {
                const r = SOLVE[id === "factor" ? "exact" : id](R, info);
                const out = absorb({ type: id, types, R, ...r });
                if (!verifyFirst(out, R)) { error = error || new Stop("答えを確かめられなかったので、表示をやめました"); continue; }
                return out;
            } catch (e) {
                if (!(e instanceof Stop) && !/0で割る|大きすぎ/.test(e.message)) throw e;
                e.type = id; e.types = types; e.R = R;
                if (!error || (e.partial && !error.partial)) error = e;
            }
        }
        if (!error.types) { error.types = types; error.type = types[0]; error.R = R; }
        throw error;
    }

    /* −2C のように数の付いた C を、あらためて C と置く */
    function absorb(s) {
        const found = new Set();
        const look = a => {
            if (a.t === "*" && a.a.some(q => same(q, Cc))) found.add(C.coefOf(a).toString());
            else if (same(a, Cc)) found.add("1");
            else if (a.t === "f") look(a.x);
            else if (a.t === "^") { look(a.b); look(a.e); }
            else if (a.a) a.a.forEach(look);
        };
        if (!s.y || s.center) return s;
        look(s.y);
        if (found.size !== 1 || found.has("1")) return s;
        const k = C.coefOf((function get(a) {
            if (a.t === "*" && a.a.some(q => same(q, Cc))) return a;
            for (const q of a.t === "f" ? [a.x] : a.t === "^" ? [a.b, a.e] : a.a || []) { const r = get(q); if (r) return r; }
            return null;
        })(s.y));
        const w = mul({ t: "n", v: k.inv() }, Cc);
        const Y = tidy(subs(s.y, "C", w));
        const steps = s.steps.slice();
        steps.push({ t: "定数を整える", h: [`${h(mul({ t: "n", v: k }, Cc))} をあらためて <i>C</i> と置くと　${dep} = ${s.pm ? "± " : ""}${h(Y)}`] });
        return { ...s, y: Y, steps, sq: s.sq ? [s.sq[0], tidy(subs(s.sq[1], "C", w))] : s.sq, C: s.C && mul({ t: "n", v: k }, s.C) };
    }

    /* =========================
       確かめる
    ========================= */

    const CONST = {};
    [..."abcfghijklmnopqrstuvwzABDEFGHIJKLMNOPQRSTUVWXYZ".replace("e", ""), ..."χψλωαβγδθμνρστφ"].forEach((c, i) => { CONST[c] = 0.58 + ((i * 37) % 97) / 71; });
    const XS = [0.31, 0.62, 0.97, 1.36, 1.83, 2.41, 0.13, 3.2, -0.45, -1.2, 0.0137, -0.0129, 0.0011, -0.0013];  /* 小さい値は、e^(100x) のような項に隠れるちがいを見つけるため */

    /* まず x>0 で確かめ、x<0 では成り立たない（√x² などの）ときは、x>0 の解と断って出す */
    function verifyFirst(s, R) {
        if (check1(s, R, XS)) return true;
        if (check1(s, R, XS.filter(t => t > 0))) { s.note = `${ind} ＞ 0 の範囲での解です。`; return true; }
        return false;
    }

    function check1(s, R, XS) {
        if (s.y) {
            const d = diff(s.y, "x");
            let ok = 0;
            for (const c of [0.7, -0.6, 1.9, 5.3, -4.1]) for (const t of XS) {
                for (const sg of s.pm && !s.center ? [1, -1] : [1]) {
                    const env = { ...CONST, x: t, C: c };
                    const v = sg * ev(s.y, env), w = sg * ev(d, env), r = ev(R, { ...env, y: v });
                    if (![v, w, r].every(isFinite)) continue;
                    if (Math.abs(w - r) > 1e-6 * Math.max(1, Math.abs(w), Math.abs(r))) {
                        /* √ の枝が合わない場合だけは、C の式で確かめ直す */
                        if (s.C && checkC(s.C, R, XS)) return true;
                        return false;
                    }
                    ok++;
                }
            }
            if (ok >= 3) return true;
        }
        return s.C ? checkC(s.C, R, XS) : false;
    }

    /* C = Φ(x,y) が、解に沿って変わらない（Φx + Φy·R = 0）か */
    function checkC(Phi, R, XS) {
        const a = diff(Phi, "x"), b = diff(Phi, "y");
        let ok = 0;
        for (const t of XS) for (const v of [0.41, 1.17, 2.3, -0.7]) {
            const env = { ...CONST, x: t, y: v };
            const p = ev(a, env), q = ev(b, env) * ev(R, env);
            if (!isFinite(p) || !isFinite(q)) continue;
            if (Math.abs(p + q) > 1e-6 * Math.max(1, Math.abs(p), Math.abs(q))) return false;
            ok++;
        }
        return ok >= 3;
    }

    function verifySecond(F, Y) {
        const d1 = diff(Y, "x"), d2 = diff(d1, "x");
        let ok = 0;
        for (const [c1, c2] of [[0.7, -0.4], [-1.3, 0.9], [2.1, 1.6]]) for (const t of XS) {
            const env = { ...CONST, x: t, C1: c1, C2: c2 };
            const v = ev(Y, env), w = ev(d1, env), z = ev(d2, env);
            if (![v, w, z].every(isFinite)) continue;
            const r = ev(F, { ...env, y: v, "y'": w, "y''": z });
            if (!isFinite(r)) continue;
            if (Math.abs(r) > 1e-6 * Math.max(1, Math.abs(v), Math.abs(w), Math.abs(z)) * Math.max(1, t * t)) return false;
            ok++;
        }
        return ok >= 4;
    }

    /* =========================
       初期条件
    ========================= */

    function applyInitial(sol, list, order, R) {
        if (!list.length) return null;
        const steps = [];
        if (order === 1) {
            const [c] = list;
            if (c.order !== 0) stop("一階の方程式の初期条件は「y(0)=1」の形で入れてください");
            let v = null;
            if (sol.C) { try { v = tidy(subs(subs(sol.C, "x", c.at), "y", c.val)); } catch (e) { v = null; } }
            const okC = v && isFinite(ev(v, CONST));
            if (!okC) {
                const k = (sol.extra || []).find(z => near(z, c.val));
                if (k) return { steps: [{ t: "初期条件に合う解", h: [`${dep} = ${h(k)}　（定数の解）`] }], y: k };
                stop("この初期条件に合う定数 C を決められませんでした");
            }
            steps.push({ t: "初期条件から C を決める", h: [`${ind} = ${h(c.at)}，　${dep} = ${h(c.val)}　を代入して　<i>C</i> = ${h(v)}`] });
            const out = { steps, C: v };
            const put = a => tidyValue(subs(a, "C", v));
            if (sol.y) {
                let Y = put(sol.y);
                const target = ev(c.val, CONST), at = { ...CONST, x: ev(c.at, CONST) };
                const now = ev(Y, at);
                if (sol.pm && sol.center) { if (Math.abs(now - target) > 1e-7) Y = tidy(sub(mul(N(2), sol.center), Y)); }
                else if (sol.pm && Math.abs(now + target) < 1e-7 && Math.abs(target) > 1e-9) Y = neg(Y);
                if (Math.abs(ev(Y, at) - target) < 1e-7) out.y = Y;
            }
            if (!out.y && sol.rel) out.rel = [sol.rel[0], put(sol.rel[1])];
            if (!out.y && !out.rel) stop("この初期条件に合う解を、式の形で書けませんでした");
            steps.push({ t: "初期条件を満たす解", h: [out.y ? `${dep} = ${h(out.y)}` : `${h(out.rel[0])} = ${h(out.rel[1])}`] });
            void R;
            return out;
        }
        /* 二階：C1, C2 の連立方程式（どちらについても1次） */
        if (list.length !== 2) stop("二階の方程式には、初期条件を2つ入れてください（例：y(0)=1, y'(0)=0）");
        const eqs = list.map(c => {
            if (c.order > 1) stop("初期条件に使えるのは y と y′ までです");
            const e = c.order ? diff(sol.y, "x") : sol.y;
            const v = tidyValue(expand(subs(e, "x", c.at)));
            const p = tidyValue(diff(v, "C1")), q = tidyValue(diff(v, "C2"));
            const k = tidyValue(subs(subs(v, "C1", ZERO), "C2", ZERO));
            return { p, q, r: tidyValue(sub(c.val, k)), shown: `${h(add(mul(p, C1), mul(q, C2), k))} = ${h(c.val)}` };
        });
        const [a, b] = eqs;
        const D = tidyValue(expand(sub(mul(a.p, b.q), mul(a.q, b.p))));
        if (isZero(D) || !isFinite(ev(D, CONST))) stop("この条件では、C₁ と C₂ が1つに決まりません");
        const c1 = tidyValue(div(expand(sub(mul(a.r, b.q), mul(a.q, b.r))), D));
        const c2 = tidyValue(div(expand(sub(mul(a.p, b.r), mul(a.r, b.p))), D));
        steps.push({ t: "初期条件を代入する", h: eqs.map(z => z.shown) });
        steps.push({ t: "C₁ と C₂ を求める", h: [`<i>C</i><sub>1</sub> = ${h(c1)}，　<i>C</i><sub>2</sub> = ${h(c2)}`] });
        const Y = tidyValue(expand(subs(subs(sol.y, "C1", c1), "C2", c2)));
        steps.push({ t: "初期条件を満たす解", h: [`${dep} = ${h(Y)}`] });
        return { steps, y: Y };
    }

    const tidyValue = a => { const t = tidy(a); return t; };

    /* =========================
       入口
    ========================= */

    function solve(text, options = {}) {
        let eqn;
        try { eqn = readEquation(text); } catch (e) { return { error: e.message, bad: true, types: [] }; }
        opt = { name: eqn.name };
        ind = eqn.name.x || "<i>x</i>"; dep = eqn.name.y || "<i>y</i>";
        const { F } = eqn;
        const order = has(F, "y''") ? 2 : has(F, "y'") ? 1 : 0;
        if (!order) stop("y′ がありません。「y' = x y」のように入れてください");
        const shown = eqn.MN
            ? `(${h(eqn.MN[0])}) d${ind} + (${h(eqn.MN[1])}) d${dep} = 0`
            : `${C.html(eqn.lhs, { ...opt, eq: true })} = ${C.html(eqn.rhs, { ...opt, eq: true })}`;
        const result = { equation: shown, order, F, opt, ind, dep };

        try {
            let sol;
            if (order === 1) {
                sol = first(F, eqn, options.type);
                result.types = sol.types || [sol.type];
                if (sol.type === "clairaut") {
                    /* 一般解・特異解を代入して確かめる */
                    const test = Y => [0.4, 1.1, 1.9, -0.6, -1.7].map(t => { const env = { ...CONST, x: t, C: 0.8 }; return ev(F, { ...env, y: ev(Y, env), "y'": ev(diff(Y, "x"), env) }); }).filter(isFinite);
                    const g = test(sol.y);
                    if (g.length < 3 || g.some(v => Math.abs(v) > 1e-7)) stop("答えを確かめられなかったので、表示をやめました");
                    if (sol.singular) {
                        const s1 = test(sol.singular.y);
                        if (!s1.length || s1.some(v => Math.abs(v) > 1e-7)) sol.singular = null;
                    }
                }
            } else {
                const a = tidy(diff(F, "y''")), b = tidy(diff(F, "y'")), c = tidy(diff(F, "y"));
                const lin = [a, b, c].every(q => free(q, "y", "y'", "y''"));
                if (lin) {
                    const f = tidy(neg(subs(subs(subs(F, "y''", ZERO), "y'", ZERO), "y", ZERO)));
                    sol = second({ a, b, c, f }, options.type);
                } else if (isN(c, 0) || isZero(c)) {
                    sol = reduceWith(subs(subs(subs(F, "y", ZERO), "y'", y), "y''", y1));
                } else stop("y や y′ の積や2乗を含む二階の方程式には対応していません");
                if (!verifySecond(F, sol.y)) stop("答えを確かめられなかったので、表示をやめました");
                result.types = sol.type === "second_nonhom" || (sol.type === "variation" && lin && [a, b, c].every(q => q.t === "n") && undeterminedOK(a, b, c, tidy(neg(subs(subs(subs(F, "y''", ZERO), "y'", ZERO), "y", ZERO)))))
                    ? ["second_nonhom", "variation"] : [sol.type];
            }
            Object.assign(result, sol);
            result.answer = answerHtml(sol);
            result.ok = true;
            const ic = readInitial(options.initial, eqn);
            if (ic.length && sol.type !== "clairaut") {
                try {
                    result.initial = applyInitial(sol, ic, order, sol.R);
                    result.ic = ic;
                } catch (e) { if (!(e instanceof Stop) && !/0で割る/.test(e.message)) throw e; result.initialError = e.message; }
            } else if (ic.length) result.initialError = "クレロー型では、初期条件からの計算に対応していません";
        } catch (e) {
            if (!(e instanceof Stop) && !/0で割る|大きすぎ/.test(e.message)) throw e;
            result.error = /0で割る/.test(e.message) ? "この形の方程式には対応していません" : e.message;
            result.types = e.types || result.types || [];
            result.type = e.type || result.type;
            if (order === 1) {
                /* 解けなくても、y′ = R(x, y) の形になればグラフは描ける */
                try {
                    const a = diff(F, "y'");
                    result.R = e.R || (free(a, "y'") ? tidy(mul(neg(subs(F, "y'", ZERO)), pow(a, N(-1)))) : undefined);
                    result.ic = readInitial(options.initial, eqn);
                } catch (e2) { /* グラフなしで表示する */ }
            }
            if (e.partial) { result.steps = e.partial.steps; result.answer = e.partial.html; result.partial = true; }
        }
        return result;
    }

    function undeterminedOK(a, b, c, f) { try { return !!undetermined(a, b, c, f); } catch (e) { return false; } }

    function answerHtml(s) {
        const out = [];
        if (s.center) out.push(`${dep} = ${h(s.center)} ± ${h(s.arm)}`);
        else if (s.sq && s.y) { out.push(`${h(s.sq[0])} = ${h(s.sq[1])}`); if (C.sizeOf(s.y) < 40) out.push(`<small>（${dep} = ± ${h(s.y)}）</small>`); }
        else if (s.y && !(s.rel && s.type === "exact" && C.sizeOf(s.y) > 30)) out.push(`${dep} = ${s.pm ? "± " : ""}${h(s.y)}`);
        else if (s.rel) out.push(`${h(s.rel[0])} = ${h(s.rel[1])}`);
        if (s.singular) out.push(`<small>特異解　</small>${dep} = ${s.singular.pm ? "± " : ""}${h(s.singular.y)}`);
        else if (s.singularHtml) out.push(`<small>特異解　</small>${s.singularHtml}`);
        const ex = [...(s.extra || []), ...(s.extraLines || [])];
        if (ex.length) out.push(`<small>このほかに　${ex.map(k => `${dep} = ${h(k)}`).join("，　")}　も解</small>`);
        return out.join("<br>");
    }

    return { solve, TYPE, readEquation, C };
});
