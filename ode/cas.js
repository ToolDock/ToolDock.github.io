/* 小さな数式処理（微分方程式ツール /ode/ 用）

   - 数はすべて分数（BigInt）で持つので、丸め誤差が出ない
   - 式は組み立てた時点で整理される（同類項をまとめる・同じ底のべきをまとめる）
   - 積分は、求めた答えを微分して元に戻るかを数値で確かめ、合わないものは「できない」と返す

   ブラウザでは window.CAS、Node では module.exports として使う（scripts/test_ode.js でテストする） */

(function (root, make) {
    if (typeof module === "object" && module.exports) module.exports = make();
    else root.CAS = make();
})(typeof self !== "undefined" ? self : this, function () {
    "use strict";

    /* =========================
       分数
    ========================= */

    const abs = a => a < 0n ? -a : a;
    const gcd = (a, b) => { a = abs(a); b = abs(b); while (b) [a, b] = [b, a % b]; return a || 1n; };

    class Rat {
        constructor(n, d = 1n) {
            n = BigInt(n); d = BigInt(d);
            if (d === 0n) throw new Error("0で割ることはできません");
            if (d < 0n) { n = -n; d = -d; }
            const g = gcd(n, d);
            this.n = n / g; this.d = d / g;
        }
        add(o) { return new Rat(this.n * o.d + o.n * this.d, this.d * o.d); }
        sub(o) { return new Rat(this.n * o.d - o.n * this.d, this.d * o.d); }
        mul(o) { return new Rat(this.n * o.n, this.d * o.d); }
        div(o) { return new Rat(this.n * o.d, this.d * o.n); }
        neg() { return new Rat(-this.n, this.d); }
        inv() { return new Rat(this.d, this.n); }
        get zero() { return this.n === 0n; }
        get one() { return this.n === 1n && this.d === 1n; }
        get int() { return this.d === 1n; }
        get sign() { return this.n > 0n ? 1 : this.n < 0n ? -1 : 0; }
        eq(o) { return this.n === o.n && this.d === o.d; }
        cmp(o) { const x = this.n * o.d - o.n * this.d; return x > 0n ? 1 : x < 0n ? -1 : 0; }
        num() { return Number(this.n) / Number(this.d); }
        pow(k) {
            k = BigInt(k);
            if (abs(k) > 400n) throw new Error("指数が大きすぎます");
            return k >= 0n ? new Rat(this.n ** k, this.d ** k) : new Rat(this.d ** -k, this.n ** -k);
        }
        toString() { return this.d === 1n ? String(this.n) : `${this.n}/${this.d}`; }
    }

    const Z = new Rat(0), O = new Rat(1), HALF = new Rat(1, 2);
    const rat = (n, d) => n instanceof Rat ? n : new Rat(n, d === undefined ? 1 : d);

    /* 小数の文字列を、そのままの値の分数にする */
    function decimal(text) {
        const [i, f = ""] = text.split(".");
        return new Rat(BigInt(i + f || "0"), 10n ** BigInt(f.length));
    }

    /* =========================
       式

       数 {t:"n",v} ／ 文字 {t:"s",s} ／ 和 {t:"+",a:[…]} ／ 積 {t:"*",a:[…]}
       べき {t:"^",b,e} ／ 関数 {t:"f",f,x}
       指数関数は、文字 e のべきとして持つ
    ========================= */

    const N = (n, d) => ({ t: "n", v: rat(n, d) });
    const S = s => ({ t: "s", s });
    const ZERO = N(0), ONE = N(1), E = S("e"), PI = S("π");

    const isN = (a, v) => a.t === "n" && (v === undefined || a.v.eq(rat(v)));

    /* 同じ式かどうかを比べるための文字列 */
    function key(a) {
        if (a.k) return a.k;
        let k;
        if (a.t === "n") k = a.v.toString();
        else if (a.t === "s") k = a.s;
        else if (a.t === "f") k = `${a.f}(${key(a.x)})`;
        else if (a.t === "^") k = `(${key(a.b)})^(${key(a.e)})`;
        else k = "(" + a.a.map(key).join(a.t) + ")";
        Object.defineProperty(a, "k", { value: k, enumerable: false });
        return k;
    }

    const same = (a, b) => key(a) === key(b);

    function has(a, s) {
        if (a.t === "s") return a.s === s;
        if (a.t === "f") return has(a.x, s);
        if (a.t === "^") return has(a.b, s) || has(a.e, s);
        return a.a ? a.a.some(q => has(q, s)) : false;
    }

    function symbols(a, out = new Set()) {
        if (a.t === "s") out.add(a.s);
        else if (a.t === "f") symbols(a.x, out);
        else if (a.t === "^") { symbols(a.b, out); symbols(a.e, out); }
        else if (a.a) a.a.forEach(q => symbols(q, out));
        return out;
    }

    const sizeOf = a => a.t === "f" ? 1 + sizeOf(a.x) : a.t === "^" ? 1 + sizeOf(a.b) + sizeOf(a.e)
        : a.a ? a.a.reduce((n, q) => n + sizeOf(q), 1) : a.t === "n" && !a.v.int ? 2 : 1;

    /* 項を「係数」と「残り」に分ける */
    function split(a) {
        if (a.t === "n") return [a.v, ONE];
        if (a.t === "*" && a.a[0].t === "n") {
            const rest = a.a.slice(1);
            return [a.a[0].v, rest.length === 1 ? rest[0] : { t: "*", a: rest }];
        }
        return [O, a];
    }

    const coefOf = a => split(a)[0];

    function add(...list) {
        const map = new Map();
        const put = (a, c) => {
            if (a.t === "+") { a.a.forEach(q => put(q, c)); return; }
            const [k, rest] = split(a);
            const w = c.mul(k);
            if (rest.t === "+") { rest.a.forEach(q => put(q, w)); return; }   // 2(x+1) は 2x+2 にして足す
            const id = key(rest);
            const old = map.get(id);
            map.set(id, [old ? old[0].add(w) : w, rest]);
        };
        list.flat().forEach(a => put(a, O));
        const out = [];
        [...map.keys()].sort().forEach(id => {
            const [c, rest] = map.get(id);
            if (!c.zero) out.push(c.one ? rest : isN(rest, 1) ? { t: "n", v: c } : withCoef(c, rest));
        });
        if (!out.length) return ZERO;
        return out.length === 1 ? out[0] : { t: "+", a: out };
    }

    const withCoef = (c, rest) => ({ t: "*", a: [{ t: "n", v: c }, ...(rest.t === "*" ? rest.a : [rest])] });

    /* 和の中の共通の数をくくり出す：2x+4 → [2, x+2]。先頭の係数が正になるようにする */
    function content(a) {
        if (a.t !== "+") return [O, a];
        let n = 0n, d = 1n;
        a.a.forEach(q => {
            const c = coefOf(q);
            n = n === 0n ? abs(c.n) : gcd(n, c.n);
            d = d / gcd(d, c.d) * c.d;
        });
        let c = new Rat(n, d);
        let lead = a.a[0];
        a.a.forEach(q => { if (weight(q) > weight(lead)) lead = q; });
        if (coefOf(lead).sign < 0) c = c.neg();
        if (c.one) return [O, a];
        return [c, { t: "+", a: a.a.map(q => scale(q, c.inv())) }];
    }

    /* 和の全部の項の符号を変える（積にはしない） */
    const flip = a => ({ t: "+", a: a.a.map(q => scale(q, new Rat(-1))) });

    /* 和の中で「主役」になる項を決めるための重さ（次数の高い項、同じなら関数を含む項） */
    function weight(a) {
        if (a.t === "n") return -1;
        let w = 0;
        (a.t === "*" ? a.a : [a]).forEach(q => {
            const [b, e] = q.t === "^" ? [q.b, q.e] : [q, ONE];
            if (b.t === "s" && b.s !== "e" && b.s !== "π") w += e.t === "n" ? e.v.num() : 1;
            else if (b.t !== "n") w += 0.5;
        });
        return w;
    }

    function scale(a, c) {
        const [k, rest] = split(a);
        const w = k.mul(c);
        if (w.zero) return ZERO;
        if (isN(rest, 1)) return { t: "n", v: w };
        return w.one ? rest : withCoef(w, rest);
    }

    function mul(...list) {
        let c = O;
        const map = new Map();
        const roots = [];                                   // √2 のような数のべき
        const put = a => {
            if (a.t === "*") { a.a.forEach(put); return; }
            if (a.t === "n") { c = c.mul(a.v); return; }
            let b = a, e = ONE;
            if (a.t === "^") { b = a.b; e = a.e; }
            if (b.t === "n") { roots.push([b, e]); return; }
            if (b.t === "+" && e.t === "n" && e.v.int) {
                const [k, inner] = content(b);
                if (!k.one) { c = c.mul(k.pow(e.v.n)); b = inner; }
            }
            const id = key(b);
            const old = map.get(id);
            map.set(id, [b, old ? add(old[1], e) : e]);
        };
        list.flat().forEach(put);
        if (c.zero) return ZERO;

        /* 数のべき：同じ指数どうしは底をまとめる（√2×√3=√6） */
        const byExp = new Map();
        roots.forEach(([b, e]) => {
            const id = key(e), old = byExp.get(id);
            byExp.set(id, [old ? old[0].mul(b.v) : b.v, e]);
        });
        const extra = [];
        const sameBase = new Map();
        byExp.forEach(([b, e]) => {
            const id = b.toString(), old = sameBase.get(id);
            sameBase.set(id, [b, old ? add(old[1], e) : e]);
        });
        sameBase.forEach(([b, e]) => {
            const r = pow({ t: "n", v: b }, e);
            (r.t === "*" ? r.a : [r]).forEach(q => { if (q.t === "n") c = c.mul(q.v); else extra.push(q); });
        });

        let again = false;
        const out = [];
        map.forEach(([b, e]) => {
            const r = pow(b, e);
            if (isN(r, 1)) return;
            if (r.t === "n") { c = c.mul(r.v); return; }
            if (r.t === "*" || (r.t === "^" && !same(r.b, b)) || (r.t !== "^" && !same(r, b))) again = true;
            out.push(r);
        });
        if (again) return mul({ t: "n", v: c }, ...out, ...extra);
        out.push(...extra);
        if (c.zero) return ZERO;
        out.sort((p, q) => key(p) < key(q) ? -1 : 1);
        if (!out.length) return { t: "n", v: c };
        if (!c.one) out.unshift({ t: "n", v: c });
        return out.length === 1 ? out[0] : { t: "*", a: out };
    }

    /* 数の累乗根を簡単にする（√8 → 2√2） */
    function numRoot(b, e) {
        const k = e.d;                                       // k乗根
        const v = b.pow(e.n);
        if (v.zero) return ZERO;
        const neg = v.sign < 0;
        if (neg && k % 2n === 0n) return { t: "^", b: { t: "n", v: b }, e: { t: "n", v: e } };
        if (k > 12n) return { t: "^", b: { t: "n", v: b }, e: { t: "n", v: e } };
        const pull = m => {                                  // m = out^k × inside
            let out = 1n, inside = 1n;
            for (let p = 2n; p * p <= m && p < 5000n; p++) {
                let c = 0n;
                while (m % p === 0n) { m /= p; c++; }
                out *= p ** (c / k); inside *= p ** (c % k);
            }
            const r = BigInt(Math.round(Math.pow(Number(m), 1 / Number(k))));
            if (r > 1n && r ** k === m) { out *= r; m = 1n; }
            return [out, inside * m];
        };
        /* 分母に根号を残さない：√(1/2) = √2/2 */
        const [o1, i1] = pull(abs(v.n) * v.d ** (k - 1n));
        const c = new Rat(neg ? -o1 : o1, v.d);
        if (i1 === 1n) return { t: "n", v: c };
        const root = { t: "^", b: N(i1), e: { t: "n", v: new Rat(1n, k) } };
        return c.one ? root : { t: "*", a: [{ t: "n", v: c }, root] };
    }

    function pow(b, e) {
        if (typeof e === "number") e = N(e);
        if (isN(e, 0)) return ONE;
        if (isN(e, 1)) return b;
        if (isN(b, 1)) return ONE;
        if (b.t === "n" && e.t === "n") {
            if (b.v.zero) { if (e.v.sign > 0) return ZERO; throw new Error("0で割ることはできません"); }
            return e.v.int ? { t: "n", v: b.v.pow(e.v.n) } : numRoot(b.v, e.v);
        }
        if (isN(b, 0)) return ZERO;
        if (b.t === "^") return pow(b.b, mul(b.e, e));      // (u^a)^c = u^(ac)（u>0 として扱う）
        if (b.t === "*" && (e.t === "n" || !b.a.some(q => q.t === "n" && q.v.sign < 0))) {
            if (e.t === "n" && !e.v.int && b.a[0].t === "n" && b.a[0].v.sign < 0) {
                return b.a.length > 1 && !b.a[0].v.eq(rat(-1))
                    ? mul(pow({ t: "n", v: b.a[0].v.neg() }, e), pow(mul(N(-1), ...b.a.slice(1)), e))
                    : { t: "^", b, e };
            }
            return mul(...b.a.map(q => pow(q, e)));
        }
        if (b.t === "s" && b.s === "e") {
            /* e^(2 ln u + v) = u² e^v */
            const terms = e.t === "+" ? e.a : [e];
            const rest = [], out = [];
            terms.forEach(q => {
                const fs = q.t === "*" ? q.a : [q];
                const i = fs.findIndex(z => z.t === "f" && z.f === "ln");
                if (i >= 0) out.push(pow(fs[i].x, mul(...fs.filter((_, j) => j !== i))));
                else rest.push(q);
            });
            if (out.length) return mul(...out, pow(E, add(...rest)));
        }
        if (b.t === "+" && e.t === "n" && e.v.int) {
            const [k, inner] = content(b);
            if (!k.one) return mul({ t: "n", v: k.pow(e.v.n) }, { t: "^", b: inner, e });
        } else if (b.t === "+" && e.t === "n") {
            const [k, inner] = content(b);
            const p = k.sign < 0 ? k.neg() : k;
            if (!p.one) return mul(numRoot(p, e.v), { t: "^", b: k.sign < 0 ? flip(inner) : inner, e });
        }
        return { t: "^", b, e };
    }

    const neg = a => mul(N(-1), a);
    const sub = (a, b) => add(a, neg(b));
    const div = (a, b) => mul(a, pow(b, N(-1)));
    const sqrt = a => pow(a, { t: "n", v: HALF });
    const exp = a => pow(E, a);

    /* いつも正になる式か（e^x、x²+1 など） */
    function positive(a) {
        if (a.t === "n") return a.v.sign > 0;
        if (a.t === "s") return a.s === "e" || a.s === "π";
        if (a.t === "^") return positive(a.b) || (a.e.t === "n" && a.e.v.int && a.e.v.n % 2n === 0n && a.b.t === "n");
        if (a.t === "*") return a.a.every(positive);
        if (a.t === "+") {
            const square = q => q.t === "^" && q.e.t === "n" && q.e.v.int && q.e.v.n % 2n === 0n;
            const ok = q => positive(q) || square(q) || (q.t === "*" && q.a.every(z => positive(z) || square(z)));
            return a.a.every(ok) && a.a.some(positive);
        }
        return a.t === "f" && a.f === "cosh";
    }

    /* π の分数倍の三角関数 */
    function specialSin(q) {                                // sin(qπ)
        let r = q.sub(new Rat(2n * floor(q.div(rat(2)))));
        let sg = 1;
        if (r.cmp(O) >= 0) { r = r.sub(O); sg = -1; }
        if (r.cmp(HALF) > 0) r = O.sub(r);
        const table = { "0": ZERO, "1/6": N(1, 2), "1/4": mul(N(1, 2), sqrt(N(2))), "1/3": mul(N(1, 2), sqrt(N(3))), "1/2": ONE };
        const v = table[r.toString()];
        return v ? (sg < 0 ? neg(v) : v) : null;
    }
    const floor = r => r.n >= 0n ? r.n / r.d : -((-r.n + r.d - 1n) / r.d);

    const piPart = x => {                                   // x = qπ なら q
        if (isN(x, 0)) return Z;
        const [c, rest] = split(x);
        return rest.t === "s" && rest.s === "π" ? c : null;
    };

    /* 引数の符号が負かどうか（sin(-u) = -sin u に使う） */
    function isNeg(a) {
        return a.t === "+" ? content(a)[0].sign < 0 : coefOf(a).sign < 0;
    }

    function fn(f, x) {
        if (f === "sqrt") return sqrt(x);
        if (f === "exp") return exp(x);
        if (x.t === "*") x = add(x);                        // −1·(a−b) は b−a にそろえる
        const opposite = q => q.t === "+" ? flip(q) : neg(q);
        if (f === "sec") return pow(fn("cos", x), N(-1));
        if (f === "csc") return pow(fn("sin", x), N(-1));
        if (f === "cot") return mul(fn("cos", x), pow(fn("sin", x), N(-1)));
        if (f === "log") f = "ln";
        if (["sin", "cos", "tan"].includes(f)) {
            const q = piPart(x);
            if (q) {
                const s = specialSin(q), c = specialSin(q.add(HALF));
                if (f === "sin" && s) return s;
                if (f === "cos" && c) return c;
                if (f === "tan" && s && c && !isN(c, 0)) return div(s, c);
            }
        }
        if (["sin", "tan", "atan", "asin", "sinh", "tanh"].includes(f)) {
            if (isN(x, 0)) return ZERO;
            if (isNeg(x)) return neg(fn(f, opposite(x)));
        }
        if (["cos", "cosh"].includes(f)) {
            if (isN(x, 0)) return ONE;
            if (isNeg(x)) return fn(f, opposite(x));
        }
        if (f === "atan" && isN(x, 1)) return mul(N(1, 4), PI);
        if (f === "asin" && isN(x, 1)) return mul(N(1, 2), PI);
        if (f === "lna" && positive(x)) f = "ln";
        if (f === "ln" || f === "lna") {                    // lna は ln|x|
            if (isN(x, 1)) return ZERO;
            if (x.t === "s" && x.s === "e") return ONE;
            if (x.t === "n") {
                if (x.v.sign < 0 && f === "lna") return fn("ln", neg(x));
                if (x.v.sign > 0 && f === "lna") return fn("ln", x);
                if (x.v.sign > 0 && x.v.n === 1n) return neg(fn("ln", { t: "n", v: x.v.inv() }));
            }
            if (x.t === "^") {
                if (x.b.t === "s" && x.b.s === "e") return x.e;
                if (x.e.t === "n") return mul(x.e, fn(f, x.b));
            }
        }
        if (f === "abs" && x.t === "n") return { t: "n", v: x.v.sign < 0 ? x.v.neg() : x.v };
        return { t: "f", f, x };
    }

    /* 式の中の文字を、別の式に置き換える */
    function subs(a, s, r) {
        if (a.t === "n") return a;
        if (a.t === "s") return a.s === s ? r : a;
        if (!has(a, s)) return a;
        if (a.t === "f") return fn(a.f, subs(a.x, s, r));
        if (a.t === "^") return pow(subs(a.b, s, r), subs(a.e, s, r));
        return (a.t === "+" ? add : mul)(...a.a.map(q => subs(q, s, r)));
    }

    /* 部分式そのものを、別の式に置き換える（置換積分で使う） */
    function replace(a, target, r) {
        if (same(a, target)) return r;
        if (a.t === "f") return fn(a.f, replace(a.x, target, r));
        if (a.t === "^") {
            /* e^(2x) の中の e^x、x^4 の中の x^2 も置き換える */
            if (target.t === "^" && same(a.b, target.b)) {
                const q = div(a.e, target.e);
                if (q.t === "n") return pow(r, q);
            }
            return pow(replace(a.b, target, r), replace(a.e, target, r));
        }
        if (a.a) return (a.t === "+" ? add : mul)(...a.a.map(q => replace(q, target, r)));
        return a;
    }

    /* 関数の中身を作り替える */
    function map(a, f) {
        if (a.t === "f") return f(fn(a.f, map(a.x, f)));
        if (a.t === "^") return f(pow(map(a.b, f), map(a.e, f)));
        if (a.a) return f((a.t === "+" ? add : mul)(...a.a.map(q => map(q, f))));
        return f(a);
    }

    /* =========================
       数値にする
    ========================= */

    function ev(a, env) {
        switch (a.t) {
            case "n": return a.v.num();
            case "s":
                if (a.s === "e" && !("e" in env)) return Math.E;
                if (a.s === "π") return Math.PI;
                return a.s in env ? env[a.s] : NaN;
            case "+": return a.a.reduce((s, q) => s + ev(q, env), 0);
            case "*": return a.a.reduce((s, q) => s * ev(q, env), 1);
            case "^": {
                const b = ev(a.b, env), e = ev(a.e, env);
                if (b < 0 && a.e.t === "n" && a.e.v.d % 2n === 1n && !a.e.v.int) {
                    const r = Math.pow(-b, e);
                    return a.e.v.n % 2n === 0n ? r : -r;
                }
                return Math.pow(b, e);
            }
            default: {
                const x = ev(a.x, env);
                switch (a.f) {
                    case "ln": return Math.log(x);
                    case "lna": return Math.log(Math.abs(x));
                    default: return Math[a.f](x);
                }
            }
        }
    }

    /* =========================
       微分
    ========================= */

    function diff(a, s) {
        if (!has(a, s)) return ZERO;
        if (a.t === "s") return ONE;
        if (a.t === "+") return add(...a.a.map(q => diff(q, s)));
        if (a.t === "*") {
            return add(...a.a.map((q, i) => has(q, s) ? mul(diff(q, s), ...a.a.filter((_, j) => j !== i)) : ZERO));
        }
        if (a.t === "^") {
            if (!has(a.e, s)) return mul(a.e, pow(a.b, sub(a.e, ONE)), diff(a.b, s));
            if (!has(a.b, s)) return mul(a, fn("ln", a.b), diff(a.e, s));
            return mul(a, add(mul(diff(a.e, s), fn("ln", a.b)), mul(a.e, diff(a.b, s), pow(a.b, N(-1)))));
        }
        const x = a.x, d = diff(x, s);
        const outer = {
            sin: () => fn("cos", x), cos: () => neg(fn("sin", x)), tan: () => pow(fn("cos", x), N(-2)),
            ln: () => pow(x, N(-1)), lna: () => pow(x, N(-1)),
            asin: () => pow(sub(ONE, pow(x, N(2))), N(-1, 2)), acos: () => neg(pow(sub(ONE, pow(x, N(2))), N(-1, 2))),
            atan: () => pow(add(ONE, pow(x, N(2))), N(-1)),
            sinh: () => fn("cosh", x), cosh: () => fn("sinh", x), tanh: () => pow(fn("cosh", x), N(-2)),
            abs: () => div(fn("abs", x), x)
        }[a.f];
        if (!outer) throw new Error(a.f + " は微分できません");
        return mul(outer(), d);
    }

    /* =========================
       展開・くくり出し
    ========================= */

    function expand(a) {
        if (a.t === "f") return fn(a.f, expand(a.x));
        if (a.t === "+") return add(...a.a.map(expand));
        if (a.t === "^") {
            const b = expand(a.b), e = expand(a.e);
            if (b.t === "+" && e.t === "n" && e.v.int && e.v.n > 1n && e.v.n <= 8n) {
                let r = b;
                for (let i = 1n; i < e.v.n; i++) r = distribute([r, b]);
                return r;
            }
            return pow(b, e);
        }
        if (a.t === "*") return distribute(a.a.map(expand));
        return a;
    }

    function distribute(list) {
        let terms = [ONE];
        for (const q of list) {
            const parts = q.t === "+" ? q.a : [q];
            const next = [];
            for (const p of terms) for (const r of parts) next.push(mul(p, r));
            if (next.length > 600) return mul(...list);
            terms = next;
        }
        const r = add(...terms);
        return r;
    }

    /* 積を、底と指数の組に分ける */
    function factors(a) {
        const out = new Map();
        let c = O;
        (a.t === "*" ? a.a : [a]).forEach(q => {
            if (q.t === "n") { c = c.mul(q.v); return; }
            const [b, e] = q.t === "^" ? [q.b, q.e] : [q, ONE];
            out.set(key(b), [b, e]);
        });
        return [c, out];
    }

    /* 和の共通因数をくくり出す：x²+xy → x(x+y)。中の式にも順に行う */
    function factorOut(a) {
        if (a.t === "f") return fn(a.f, factorOut(a.x));
        if (a.t === "^") return pow(factorOut(a.b), a.e.t === "n" ? a.e : factorOut(a.e));
        if (a.t === "*") return mul(...a.a.map(factorOut));
        if (a.t !== "+") return a;
        const terms = a.a.map(q => factorOut(q));
        const sum = add(...terms);
        if (sum.t !== "+") return sum;
        const maps = sum.a.map(q => factors(q)[1]);
        const common = [];
        const seen = new Set();
        maps.forEach(m => m.forEach(([b], id) => {
            if (seen.has(id)) return;
            seen.add(id);
            /* 指数が数のものは最小の指数、e の指数は同じ式のときだけ */
            const es = maps.map(z => z.has(id) ? z.get(id)[1] : ZERO);
            if (es.every(e => e.t === "n")) {
                let min = es[0].v;
                es.forEach(e => { if (e.v.cmp(min) < 0) min = e.v; });
                if (!min.zero) common.push(pow(b, { t: "n", v: min }));
            } else if (es.every(e => same(e, es[0]))) common.push(pow(b, es[0]));
        }));
        const [c] = content(sum);
        if (!common.length) return c.one ? sum : mul({ t: "n", v: c }, content(sum)[1]);
        const g = mul(...common);
        const inner = add(...sum.a.map(q => div(q, g)));
        return mul(g, inner);
    }

    /* sin²+cos² = 1 を使ってまとめる */
    function trig(a) {
        return map(a, q => {
            if (q.t !== "+") return q;
            let terms = q.a.slice(), changed = true, any = false;
            while (changed) {
                changed = false;
                for (let i = 0; i < terms.length && !changed; i++) {
                    const [c, m] = factors(terms[i]);
                    for (const [b, e] of m.values()) {
                        if (b.t !== "f" || b.f !== "sin" || e.t !== "n" || !e.v.int || e.v.n < 2n) continue;
                        const partner = mul(terms[i], pow(b, N(-2)), pow(fn("cos", b.x), N(2)));
                        const j = terms.findIndex((z, n) => n !== i && same(z, partner));
                        if (j >= 0) {
                            const merged = mul(terms[i], pow(b, N(-2)));
                            terms = add(...terms.filter((_, n) => n !== i && n !== j), merged);
                            terms = terms.t === "+" ? terms.a.slice() : [terms];
                            changed = any = true;
                            break;
                        }
                    }
                    void c;
                }
            }
            return any ? add(...terms) : q;
        });
    }

    /* いくつかの形を試して、いちばん短いものを選ぶ */
    function tidy(a) {
        const list = [a];
        const tryPush = f => { try { list.push(f()); } catch (e) { /* その形にできなければ飛ばす */ } };
        tryPush(() => expand(a));
        tryPush(() => trig(expand(a)));
        tryPush(() => factorOut(expand(a)));
        if (key(a).includes("tan(")) tryPush(() => expand(map(a, q => q.t === "f" && q.f === "tan" ? div(fn("sin", q.x), fn("cos", q.x)) : q)));
        return list.reduce((p, q) => sizeOf(q) < sizeOf(p) ? q : p);
    }

    /* 0 と等しいか。まず式で、だめなら数値で確かめる */
    function isZero(a) {
        if (isN(a, 0)) return true;
        if (a.t === "n") return false;
        try { if (isN(trig(expand(a)), 0)) return true; } catch (e) { /* 数値で確かめる */ }
        return near(a, ZERO);
    }

    /* 2つの式が等しいかを、いくつかの値を入れて確かめる */
    const PROBE = [0.37, 0.83, 1.31, 1.77, 2.29, 0.59, 1.09, 2.63, 0.21, 3.07];

    function near(a, b, need = 4) {
        const names = [...new Set([...symbols(a), ...symbols(b)])].filter(s => s !== "e" && s !== "π");
        let ok = 0;
        for (let t = 0; t < 14 + names.length * 3; t++) {
            const env = {};
            names.forEach((s, i) => { env[s] = PROBE[(t * 3 + i * 7 + (t * i)) % PROBE.length] + t * 0.013 + i * 0.047; });
            /* e^(100x) のような大きな項があると、ほかの項のちがいが隠れる。文字を1つずつ小さくして確かめる */
            if (t >= 14) env[names[Math.floor((t - 14) / 3)]] = [0.0131, 0.0017, 0.00023][(t - 14) % 3];
            const p = ev(a, env), q = ev(b, env);
            if (!isFinite(p) || !isFinite(q)) continue;
            const w = Math.max(1e-9, Math.abs(p), Math.abs(q));
            if (Math.abs(p - q) > 1e-7 * Math.max(1, w)) return false;
            ok++;
        }
        return ok >= need;
    }

    /* =========================
       多項式（文字 s について、係数は s を含まない式）
    ========================= */

    /* a が s の多項式なら [c0, c1, …]、違えば null */
    function poly(a, s) {
        const x = expand(a);
        const out = [];
        for (const q of x.t === "+" ? x.a : [x]) {
            let d = 0;
            const rest = [];
            for (const z of q.t === "*" ? q.a : [q]) {
                if (z.t === "s" && z.s === s) d += 1;
                else if (z.t === "^" && z.b.t === "s" && z.b.s === s && z.e.t === "n" && z.e.v.int && z.e.v.n > 0n && z.e.v.n < 40n) d += Number(z.e.v.n);
                else if (has(z, s)) return null;
                else rest.push(z);
            }
            while (out.length <= d) out.push(ZERO);
            out[d] = add(out[d], mul(...rest));
        }
        while (out.length && isN(out[out.length - 1], 0)) out.pop();
        return out;
    }

    const fromPoly = (p, s) => add(...p.map((c, i) => mul(c, pow(S(s), N(i)))));
    const ratPoly = p => p && p.every(c => c.t === "n") ? p.map(c => c.v) : null;

    /* 分数係数の多項式の計算 */
    const P = {
        trim(p) { p = p.slice(); while (p.length && p[p.length - 1].zero) p.pop(); return p; },
        val(p, x) { return p.reduceRight((s, c) => s.mul(x).add(c), Z); },
        divmod(a, b) {
            a = a.slice();
            const q = [];
            while (a.length >= b.length) {
                const c = a[a.length - 1].div(b[b.length - 1]);
                const k = a.length - b.length;
                q[k] = c;
                b.forEach((v, i) => { a[i + k] = a[i + k].sub(c.mul(v)); });
                a.pop();
                while (a.length && a[a.length - 1].zero) a.pop();
            }
            for (let i = 0; i < q.length; i++) q[i] = q[i] || Z;
            return [q, a];
        },
        mul(a, b) {
            const r = Array.from({ length: a.length + b.length - 1 }, () => Z);
            a.forEach((x, i) => b.forEach((y, j) => { r[i + j] = r[i + j].add(x.mul(y)); }));
            return r;
        }
    };

    /* 有理数の根をすべて見つけて割る。[[根, 重複度]…] と、残り */
    function rationalRoots(p) {
        const roots = [];
        p = P.trim(p);
        const found = r => {
            let m = 0;
            while (p.length > 1 && P.val(p, r).zero) { p = P.divmod(p, [r.neg(), O])[0]; m++; }
            if (m) roots.push([r, m]);
        };
        found(Z);
        for (let guard = 0; guard < 20 && p.length > 1; guard++) {
            let l = 1n;
            p.forEach(c => { l = l / gcd(l, c.d) * c.d; });
            const c0 = abs(p[0].n * l / p[0].d), cn = abs(p[p.length - 1].n * l / p[p.length - 1].d);
            if (c0 > 1000000n || cn > 100000n) break;
            const ds = n => { const o = []; for (let i = 1n; i * i <= n; i++) if (n % i === 0n) { o.push(i); if (i * i !== n) o.push(n / i); } return o; };
            let hit = false;
            for (const a of ds(c0)) {
                for (const b of ds(cn)) {
                    for (const r of [new Rat(a, b), new Rat(-a, b)]) {
                        if (!hit && P.val(p, r).zero) { found(r); hit = true; }
                    }
                }
            }
            if (!hit) break;
        }
        return [roots, p];
    }

    /* 連立一次方程式（分数）。行列 A x = b の解。解けなければ null */
    function solveLinear(A, b) {
        const m = A.map((r, i) => [...r, b[i]]);
        const n = A[0].length;
        let row = 0;
        const where = [];
        for (let c = 0; c < n; c++) {
            const p = m.findIndex((r, i) => i >= row && !r[c].zero);
            if (p < 0) return null;
            [m[row], m[p]] = [m[p], m[row]];
            const k = m[row][c];
            m[row] = m[row].map(v => v.div(k));
            m.forEach((r, i) => {
                if (i === row || r[c].zero) return;
                const f = r[c];
                m[i] = r.map((v, j) => v.sub(f.mul(m[row][j])));
            });
            where.push(row++);
        }
        if (m.slice(row).some(r => !r[n].zero)) return null;
        return where.map(i => m[i][n]);
    }

    /* =========================
       積分
    ========================= */

    let depth = 0;

    /* ∫ a ds。できなければ null */
    function integrate(a, s) {
        if (depth === 0) budget = 4000;
        depth++;
        try {
            const r = integ(a, s);
            if (r === null || depth > 1) return r;
            return near(diff(r, s), a, 3) ? r : null;       // 微分して元に戻るかを確かめる
        } catch (e) {
            return null;
        } finally { depth--; }
    }

    let budget = 0;

    /* a = p s + q（p, q は s を含まない）なら [p, q] */
    function linear(a, s) {
        const p = poly(a, s);
        return p && p.length === 2 ? [p[1], p[0]] : null;
    }

    function integ(a, s) {
        if (budget-- < 0 || depth > 9) return null;
        const x = S(s);
        if (!has(a, s)) return mul(a, x);

        if (a.t === "+") {
            const out = [];
            for (const q of a.a) { const r = integ(q, s); if (!r) { return integWhole(a, s); } out.push(r); }
            return add(...out);
        }

        if (a.t === "*") {
            const free = a.a.filter(q => !has(q, s));
            if (free.length) {
                const r = integ(mul(...a.a.filter(q => has(q, s))), s);
                return r && mul(...free, r);
            }
        }

        const r = table(a, s) || parts(a, s) || rational(a, s) || trigPowers(a, s) || radical(a, s) || substitute(a, s);
        if (r) return r;
        return integWhole(a, s);
    }

    /* 展開してからやり直す */
    function integWhole(a, s) {
        const e = expand(a);
        if (!same(e, a) && e.t === "+") {
            const out = [];
            for (const q of e.a) { const r = integ(q, s); if (!r) return null; out.push(r); }
            return add(...out);
        }
        if (a.t === "+") return rational(a, s) || substitute(a, s);
        return null;
    }

    function table(a, s) {
        const [b, e] = a.t === "^" ? [a.b, a.e] : [a, ONE];

        if (!has(e, s)) {
            const l = b.t === "s" || b.t === "+" ? linear(b, s) : null;
            if (l) {                                          // (ps+q)^n
                if (isN(e, -1)) return div(fn("lna", b), l[0]);
                const n = add(e, ONE);
                return div(pow(b, n), mul(n, l[0]));
            }
        } else if (!has(b, s)) {                              // k^(ps+q)
            const l = linear(e, s);
            if (l) return div(a, mul(l[0], fn("ln", b)));
        }

        /* 1/(1±cos u)、1/(1±sin u) */
        if (isN(e, -1) && b.t === "+" && b.a.length === 2) {
            const one = b.a.find(q => isN(q, 1)), w = b.a.find(q => q !== one);
            const [k, g] = w ? split(w) : [null, null];
            const lg = g && g.t === "f" && (g.f === "cos" || g.f === "sin") ? linear(g.x, s) : null;
            if (one && lg && k.n * k.n === 1n && k.int) {
                const half = mul(N(1, 2), g.x);
                if (g.f === "cos") return div(k.sign > 0 ? fn("tan", half) : neg(div(fn("cos", half), fn("sin", half))), lg[0]);
                return div(add(fn("tan", g.x), mul(N(k.sign > 0 ? -1 : 1), pow(fn("cos", g.x), N(-1)))), lg[0]);
            }
        }

        const f = b.t === "f" ? b : null;
        if (!f) return null;
        const l = linear(f.x, s);
        if (!l) return null;
        const [p] = l, u = f.x, by = r => div(r, p);

        if (isN(e, 1)) {
            switch (f.f) {
                case "sin": return by(neg(fn("cos", u)));
                case "cos": return by(fn("sin", u));
                case "tan": return by(neg(fn("lna", fn("cos", u))));
                case "sinh": return by(fn("cosh", u));
                case "cosh": return by(fn("sinh", u));
                case "ln": case "lna": return by(sub(mul(u, f), u));
                case "atan": return by(sub(mul(u, f), mul(N(1, 2), fn("ln", add(ONE, pow(u, N(2)))))));
                case "asin": return by(add(mul(u, f), sqrt(sub(ONE, pow(u, N(2))))));
            }
        }
        if (isN(e, -2) && f.f === "cos") return by(fn("tan", u));
        if (isN(e, -2) && f.f === "sin") return by(neg(div(fn("cos", u), fn("sin", u))));
        if (isN(e, 2) && f.f === "tan") return by(sub(fn("tan", u), u));
        if (isN(e, -1) && f.f === "cos") return by(fn("lna", div(add(ONE, fn("sin", u)), fn("cos", u))));
        if (isN(e, -1) && f.f === "sin") return by(fn("lna", div(sub(ONE, fn("cos", u)), fn("sin", u))));
        return null;
    }

    /* 部分積分：（多項式）×（指数・三角関数）、（べき）×（対数）、指数×三角 */
    function parts(a, s) {
        if (a.t !== "*" && !(a.t === "^" && a.b.t === "f" && a.b.f === "ln") && !(a.t === "f")) return null;
        const list = a.t === "*" ? a.a : [a];
        const isExp = q => q.t === "^" && !has(q.b, s) && linear(q.e, s);
        const isSC = q => q.t === "f" && ["sin", "cos", "sinh", "cosh"].includes(q.f) && linear(q.x, s);
        const ex = list.filter(isExp), sc = list.filter(isSC);
        const rest = list.filter(q => !isExp(q) && !isSC(q));

        /* e^(px)·sin(qx) */
        if (ex.length === 1 && sc.length === 1 && !rest.length && ["sin", "cos"].includes(sc[0].f)) {
            const p = mul(linear(ex[0].e, s)[0], fn("ln", ex[0].b)), q = linear(sc[0].x, s)[0], u = sc[0].x;
            const d = add(pow(p, N(2)), pow(q, N(2)));
            const inner = sc[0].f === "sin"
                ? sub(mul(p, fn("sin", u)), mul(q, fn("cos", u)))
                : add(mul(p, fn("cos", u)), mul(q, fn("sin", u)));
            return div(mul(ex[0], inner), d);
        }

        /* 多項式 × 指数や三角 */
        if (rest.length && ex.length + sc.length >= 1 && ex.length <= 1 && sc.length <= 1) {
            const pl = poly(mul(...rest), s);
            if (pl && pl.length > 1) {
                const g = mul(...ex, ...sc);
                const G = integ(g, s);
                if (G) {
                    const dp = diff(mul(...rest), s);
                    const r = integ(expand(mul(dp, G)), s);
                    return r && sub(mul(...rest, G), r);
                }
            }
            return null;
        }

        /* s^n × (ln s)^m、多項式 × atan など */
        const lg = list.filter(q => has(q, s) && ((q.t === "f" && ["ln", "lna", "atan", "asin"].includes(q.f)) ||
            (q.t === "^" && q.b.t === "f" && ["ln", "lna"].includes(q.b.f) && q.e.t === "n" && q.e.v.int && q.e.v.n > 0n)));
        if (lg.length === 1 && a.t === "*") {
            const other = mul(...list.filter(q => q !== lg[0]));
            const alone = other.t === "^" ? other : { b: other, e: ONE };
            const powerLike = poly(other, s) || (alone.b.t === "s" && alone.e.t === "n" && !isN(alone.e, -1));
            if (!powerLike) return null;
            const G = integ(other, s);
            if (!G) return null;
            const r = integ(expand(mul(G, diff(lg[0], s))), s);
            return r && sub(mul(lg[0], G), r);
        }
        if (a.t === "^" && a.e.t === "n" && a.e.v.int && a.e.v.n > 1n && a.e.v.n < 6n && linear(a.b.x, s)) {
            const r = integ(expand(mul(S(s), diff(a, s))), s);
            return r && sub(mul(S(s), a), r);
        }
        return null;
    }

    /* 有理式：割り算 → 部分分数 */
    function rational(a, s) {
        const list = a.t === "*" ? a.a : [a];
        const top = [], bottom = [];
        for (const q of list) {
            if (q.t === "^" && q.e.t === "n" && q.e.v.int && q.e.v.sign < 0) bottom.push(pow(q.b, neg(q.e)));
            else top.push(q);
        }
        if (!bottom.length) return null;
        const den = poly(mul(...bottom), s), numer = poly(mul(...top), s);
        if (!den || !numer || den.length < 2) return null;

        const dr = ratPoly(den), nr = ratPoly(numer);
        if (!dr || !nr) return symbolicQuadratic(numer, den, s);

        const [q, r] = P.divmod(nr, dr);
        const whole = q.length ? integ(fromPoly(q.map(v => ({ t: "n", v })), s), s) : ZERO;
        if (!r.length) return whole;

        const [roots, left] = rationalRoots(dr);
        /* 残りは、2次式1つ（の1乗）までに対応する */
        if (left.length > 3) {
            /* s^4+… のように s² だけの式なら置換にまかせる */
            return null;
        }
        const lead = left[left.length - 1] || O;
        const basis = [];
        const D = dr;
        roots.forEach(([root, m]) => { for (let k = 1; k <= m; k++) basis.push({ root, k }); });
        if (left.length === 3) basis.push({ quad: true, k: 0 }, { quad: true, k: 1 });
        const cols = basis.map(z => {
            if (z.quad) {
                const rest = P.divmod(D, left)[0];
                return z.k ? P.mul(rest, [Z, O]) : rest;
            }
            let v = D;
            for (let i = 0; i < z.k; i++) v = P.divmod(v, [z.root.neg(), O])[0];
            return v;
        });
        const size = D.length - 1;
        const A = Array.from({ length: size }, (_, i) => cols.map(c => c[i] || Z));
        const co = solveLinear(A, Array.from({ length: size }, (_, i) => r[i] || Z));
        if (!co) return null;
        void lead;

        const out = [whole];
        let qa = Z, qb = Z;
        basis.forEach((z, i) => {
            if (co[i].zero) return;
            const c = { t: "n", v: co[i] };
            if (z.quad) { if (z.k) qb = co[i]; else qa = co[i]; return; }
            const b = add(S(s), { t: "n", v: z.root.neg() });
            out.push(z.k === 1 ? mul(c, fn("lna", b)) : div(mul(c, pow(b, N(1 - z.k))), N(1 - z.k)));
        });
        if (!qa.zero || !qb.zero) {
            const t = overQuadratic({ t: "n", v: qa }, { t: "n", v: qb }, left.map(v => ({ t: "n", v })), s);
            if (!t) return null;
            out.push(t);
        }
        return add(...out);
    }

    /* ∫ (p + q s)/(c0 + c1 s + c2 s²) ds */
    function overQuadratic(p, q, c, s) {
        const Q = fromPoly(c, s);
        const D = sub(mul(N(4), c[0], c[2]), pow(c[1], N(2)));      // 4ac − b²
        const k = div(q, mul(N(2), c[2]));
        const rest = sub(p, mul(k, c[1]));
        const out = [];
        if (!isN(q, 0)) out.push(mul(k, fn(D.t === "n" && D.v.sign > 0 ? "ln" : "lna", Q)));
        if (!isN(rest, 0)) {
            const d = add(mul(N(2), c[2], S(s)), c[1]);
            if (D.t !== "n" || D.v.sign > 0) {
                const r = sqrt(D);
                out.push(mul(rest, N(2), pow(r, N(-1)), fn("atan", expand(div(d, r)))));
            } else if (D.v.sign < 0) {
                const r = sqrt(neg(D));
                out.push(mul(rest, pow(r, N(-1)), fn("lna", div(sub(d, r), add(d, r)))));
            } else out.push(div(mul(N(-2), rest), d));
        }
        return add(...out);
    }

    /* 係数に文字が入った 1/(a² + s²) など。文字は正の数として扱う */
    function symbolicQuadratic(numer, den, s) {
        if (den.length === 2 && numer.length === 1) return div(mul(numer[0], fn("lna", fromPoly(den, s))), den[1]);
        /* s を1つくくれる：1/(s(k − r s)) → (ln|s| − ln|k − r s|)/k */
        if (den.length === 3 && numer.length === 1 && isN(den[0], 0)) {
            const l = add(den[1], mul(den[2], S(s)));
            return div(mul(numer[0], sub(fn("lna", S(s)), fn("lna", l))), den[1]);
        }
        if (den.length !== 3 || numer.length > 2 || !isN(den[1], 0)) return null;
        const signOf = c => coefOf(c).sign;
        if (den[0].t === "+" || den[2].t === "+") return null;
        if (signOf(den[0]) !== signOf(den[2])) {
            /* a² − b² s² の形 */
            const f = signOf(den[2]) < 0 ? 1 : -1;
            const p = sqrt(f > 0 ? den[0] : neg(den[0])), q = sqrt(f > 0 ? neg(den[2]) : den[2]);
            if (numer.length === 2) return null;
            return mul(N(f), numer[0], pow(mul(N(2), p, q), N(-1)), fn("lna", div(add(p, mul(q, S(s))), sub(p, mul(q, S(s))))));
        }
        return overQuadratic(numer[0], numer[1] || ZERO, den, s);
    }

    /* sin と cos の積・べき */
    function trigPowers(a, s) {
        if (!/sin|cos|tan/.test(key(a))) return null;
        const list = a.t === "*" ? a.a : [a];
        /* tan は sin/cos に直す */
        if (list.some(q => (q.t === "f" && q.f === "tan") || (q.t === "^" && q.b.t === "f" && q.b.f === "tan"))) {
            const w = map(a, q => q.t === "f" && q.f === "tan" ? div(fn("sin", q.x), fn("cos", q.x)) : q);
            return same(w, a) ? null : integ(w, s);
        }
        let u = null, m = 0, n = 0;
        const other = [];
        for (const q of list) {
            const [b, e] = q.t === "^" ? [q.b, q.e] : [q, ONE];
            if (b.t === "f" && (b.f === "sin" || b.f === "cos") && e.t === "n" && e.v.int && linear(b.x, s)) {
                if (u && !same(u, b.x)) return halfAngle(a, u, b.x, s) || productToSum(list, s);
                u = b.x;
                if (b.f === "sin") m = Number(e.v.n); else n = Number(e.v.n);
            } else other.push(q);
        }
        if (!u) return null;
        const p = linear(u, s)[0], si = fn("sin", u), co = fn("cos", u);

        if (other.length) {
            /* e^x sin²x、x cos²x など：2倍角に直してから */
            if (m >= 0 && n >= 0 && m + n >= 2) {
                const w = lower(m, n, u);
                return integ(expand(mul(...other, w)), s);
            }
            return null;
        }
        if (m < 0 && n < 0) {
            /* 1/(sin cos) など：分子に sin²+cos² を掛ける */
            return m + n < -8 ? null : integ(add(mul(a, pow(si, N(2))), mul(a, pow(co, N(2)))), s);
        }
        if (m % 2 !== 0 && m > 0) {                           // sin が奇数：t = cos
            const t = S("τ");
            const r = integ(expand(neg(mul(pow(sub(ONE, pow(t, N(2))), N((m - 1) / 2)), pow(t, N(n))))), "τ");
            return r && div(subs(r, "τ", co), p);
        }
        if (n % 2 !== 0 && n > 0) {                           // cos が奇数：t = sin
            const t = S("τ");
            const r = integ(expand(mul(pow(sub(ONE, pow(t, N(2))), N((n - 1) / 2)), pow(t, N(m)))), "τ");
            return r && div(subs(r, "τ", si), p);
        }
        if (m >= 0 && n >= 0) return m + n < 2 ? null : integ(expand(lower(m, n, u)), s);
        if (m > 0 && n < 0) return integ(expand(mul(pow(si, N(m - 2)), sub(ONE, pow(co, N(2))), pow(co, N(n)))), s);
        if (n > 0 && m < 0) return integ(expand(mul(pow(co, N(n - 2)), sub(ONE, pow(si, N(2))), pow(si, N(m)))), s);
        return null;
    }

    /* sin 2x / cos x のように、角度が2倍違うものが混ざっているとき：小さいほうの角にそろえる */
    function halfAngle(a, u, v, s) {
        const r = div(u, v);
        const [big, small] = isN(r, 2) ? [u, v] : isN(r, 1) || !isN(div(v, u), 2) ? [null, null] : [v, u];
        if (!big) return null;
        const si = fn("sin", small), co = fn("cos", small);
        const w = map(a, q => q.t === "f" && same(q.x, big)
            ? q.f === "sin" ? mul(N(2), si, co) : q.f === "cos" ? sub(mul(N(2), pow(co, N(2))), ONE) : q : q);
        return same(w, a) || has(w, "τ") ? null : integ(expand(w), s);
    }

    /* sin^m cos^n を2倍角の式に直す */
    function lower(m, n, u) {
        const c2 = fn("cos", mul(N(2), u));
        const out = [];
        while (m >= 2) { out.push(mul(N(1, 2), sub(ONE, c2))); m -= 2; }
        while (n >= 2) { out.push(mul(N(1, 2), add(ONE, c2))); n -= 2; }
        if (m && n) out.push(mul(N(1, 2), fn("sin", mul(N(2), u))));
        else { if (m) out.push(fn("sin", u)); if (n) out.push(fn("cos", u)); }
        return mul(...out);
    }

    /* sin(ax)cos(bx) → 和の形 */
    function productToSum(list, s) {
        const sc = list.filter(q => q.t === "f" && (q.f === "sin" || q.f === "cos") && linear(q.x, s));
        if (sc.length < 2) return null;
        const [p, q] = sc, rest = list.filter(z => z !== p && z !== q);
        const plus = add(p.x, q.x), minus = sub(p.x, q.x), h = N(1, 2);
        const w = p.f === "sin" && q.f === "sin" ? mul(h, sub(fn("cos", minus), fn("cos", plus)))
            : p.f === "cos" && q.f === "cos" ? mul(h, add(fn("cos", minus), fn("cos", plus)))
                : mul(h, add(fn("sin", plus), p.f === "sin" ? fn("sin", minus) : neg(fn("sin", minus))));
        return integ(expand(mul(...rest, w)), s);
    }

    /* √(a² − s²)、√(s² ± a) の形 */
    function radical(a, s) {
        if (a.t !== "^" || a.e.t !== "n" || a.e.v.d !== 2n) return null;
        const c = poly(a.b, s);
        const r = c && c.length === 3 ? ratPoly(c) : null;
        if (!r) return null;
        const [c0, c1, c2] = r;
        const x = S(s), shift = c1.div(c2.mul(rat(2)));       // 平方完成：c2 (s+h)² + k
        const u = add(x, { t: "n", v: shift });
        const k = c0.sub(c2.mul(shift).mul(shift));
        const root = sqrt({ t: "n", v: c2.sign < 0 ? c2.neg() : c2 });
        if (a.e.v.n === -1n) {
            if (c2.sign < 0 && k.sign > 0) return div(fn("asin", mul(u, sqrt({ t: "n", v: c2.neg().div(k) }))), root);
            if (c2.sign > 0) return div(fn("lna", add(u, sqrt(expand(div(a.b, { t: "n", v: c2 }))))), root);
        }
        if (a.e.v.n === 1n) {
            const half = mul(N(1, 2), u, a);
            const rest = integ(pow(a.b, N(-1, 2)), s);
            return rest && add(half, mul(N(1, 2), { t: "n", v: k }, rest));
        }
        return null;
    }

    /* 置換積分：式の中の部分を u と置いて、全体が u だけで書けるか試す */
    function substitute(a, s) {
        const seen = new Map();
        const collect = q => {
            if (!has(q, s) || (q.t === "s")) return;
            if (!seen.has(key(q))) seen.set(key(q), q);
            if (q.t === "f") collect(q.x);
            else if (q.t === "^") { collect(q.b); collect(q.e); }
            else q.a.forEach(collect);
        };
        (a.t === "*" || a.t === "+" ? a.a : [a]).forEach(q => collect(q));
        if (a.t === "^") { collect(a.b); collect(a.e); }
        /* x·√(x²+1) の x² や、e^x、ln x など */
        const list = [...seen.values()].sort((p, q) => sizeOf(q) - sizeOf(p));
        [2, 3, 4].forEach(k => { if (key(a).includes(`(${s})^(`)) list.push(pow(S(s), N(k))); });
        const v = "υ" + depth;
        for (const u of list) {
            if (same(u, a)) continue;
            const d = diff(u, s);
            if (isN(d, 0)) continue;
            let w;
            try {
                w = replace(factorOut(div(a, d)), u, S(v));
                if (has(w, s)) w = replace(expand(div(a, d)), u, S(v));
                /* s² + 1 を u と置いたときに残る s² も、u − 1 に直す */
                if (has(w, s) && u.t === "+") {
                    const p = poly(u, s);
                    if (p && p.length >= 2 && p.slice(1, -1).every(c => isN(c, 0))) {
                        const k = p.length - 1;
                        w = replace(w, pow(S(s), N(k)), div(sub(S(v), p[0]), p[k]));
                    }
                }
                /* ln s を u と置いたときに残る s は e^u */
                if (has(w, s) && u.t === "f" && u.f === "ln" && same(u.x, S(s))) w = subs(w, s, exp(S(v)));
            } catch (e) { continue; }
            if (has(w, s) || sizeOf(w) > sizeOf(a) + 14) continue;
            const r = integrate(w, v);
            if (r) return subs(r, v, u);
        }
        return null;
    }

    /* =========================
       入力を読む
    ========================= */

    const FUNCS = ["arcsin", "arctan", "arccos", "sinh", "cosh", "tanh", "asin", "acos", "atan", "sqrt", "sin", "cos", "tan", "sec", "csc", "cot", "exp", "log", "ln", "abs"];
    const ALIAS = { arcsin: "asin", arccos: "acos", arctan: "atan" };
    const SUP = { "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁻": "-", "ⁿ": "n", "ˣ": "x" };

    function normalize(text) {
        /* 上付きの数字は、全角・半角をそろえる（NFKC）と普通の数字になってしまうので、先に ^( ) にする */
        return text.replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹⁻ⁿˣ]+/g, m => "^(" + [...m].map(c => SUP[c]).join("") + ")")
            .normalize("NFKC")
            .replace(/[−–—ー‐]/g, "-").replace(/[×·・⋅∙]/g, "*").replace(/÷/g, "/")
            .replace(/[′’‘´`]/g, "'").replace(/[″”“"]/g, "''").replace(/√/g, "sqrt").replace(/pi(?![a-z])/g, "π")
            .replace(/[{[]/g, "(").replace(/[}\]]/g, ")").replace(/\*\*/g, "^");
    }

    /* names：文字として許すものの判定（未知の文字ならエラーにする） */
    function parse(text, names = () => true) {
        const src = normalize(text);
        const tk = [];
        let space = false;                                   // 直前に空白があったか
        for (let i = 0; i < src.length;) {
            const c = src[i];
            if (/\s/.test(c)) { i++; space = true; continue; }
            const from = tk.length;
            const wide = space;
            space = false;
            i = read(i, c);
            if (tk[from]) tk[from].sp = wide;
        }

        function read(i, c) {
            const num = /^(\d+\.?\d*|\.\d+)/.exec(src.slice(i));
            if (num) { tk.push({ k: "n", v: decimal(num[1]) }); return i + num[1].length; }
            if (/[a-zA-Zπα-ωΑ-Ω]/.test(c)) {
                const f = FUNCS.find(z => src.slice(i, i + z.length).toLowerCase() === z);
                if (f) { tk.push({ k: "f", v: ALIAS[f] || f }); return i + f.length; }
                const prime = /^'+/.exec(src.slice(i + 1));
                const s = c + (prime ? prime[0] : "");
                if (!names(s)) throw new Error(`「${s}」は使えない文字です`);
                tk.push({ k: "s", v: s }); return i + s.length;
            }
            if ("+-*/^()|,".includes(c)) { tk.push({ k: c }); return i + 1; }
            throw new Error(`「${c}」は使えない記号です`);
        }
        if (!tk.length) throw new Error("式が入っていません");

        let p = 0, bars = 0;
        const peek = () => tk[p] ? tk[p].k : "";

        function sum() {
            let r = null;
            for (;;) {
                let sg = 1, seen = r === null;
                while (peek() === "+" || peek() === "-") { if (peek() === "-") sg = -sg; p++; seen = true; }
                if (!seen) return r;
                const t = term();
                r = r === null ? (sg < 0 ? neg(t) : t) : (sg < 0 ? sub(r, t) : add(r, t));
                if (peek() !== "+" && peek() !== "-") return r;
            }
        }
        const starts = () => ["n", "s", "f", "("].includes(peek()) || (peek() === "|" && bars === 0);
        function term() {
            let r = factor();
            for (;;) {
                if (peek() === "*") { p++; r = mul(r, factor()); }
                else if (peek() === "/") { p++; r = div(r, factor()); }
                else if (starts()) r = mul(r, factor());
                else return r;
            }
        }
        function factor() {
            if (peek() === "-") { p++; return neg(factor()); }
            if (peek() === "+") { p++; return factor(); }
            const b = atom();
            if (peek() === "^") { p++; return pow(b, factor()); }
            return b;
        }
        /* sin 2x、ln x のように、かっこを省いた引数 */
        function argument() {
            if (peek() === "(") return atom();
            const list = [];
            if (peek() === "-") { p++; list.push(N(-1)); }
            const plain = () => {
                const b = atom();
                if (peek() === "^") { p++; return pow(b, factor()); }
                return b;
            };
            list.push(plain());
            /* sin 2x は sin(2x)、sin x y や sin x e^x の後ろは引数に入れない */
            while (["n", "s"].includes(peek()) && tk[p].v !== "e" && (!tk[p].sp || tk[p - 1].k === "n")) list.push(plain());
            return mul(...list);
        }
        function atom() {
            const t = tk[p++];
            if (!t) throw new Error("式が途中で終わっています");
            if (t.k === "n") return { t: "n", v: t.v };
            if (t.k === "s") return S(t.v);
            if (t.k === "(") {
                const old = bars; bars = 0;
                const r = sum();
                bars = old;
                if (peek() !== ")") throw new Error("閉じかっこ「)」が足りません");
                p++;
                return r;
            }
            if (t.k === "|") {
                bars++;
                const r = sum();
                bars--;
                if (peek() !== "|") throw new Error("絶対値の「|」が閉じていません");
                p++;
                return fn("abs", r);
            }
            if (t.k === "f") {
                /* sin^2 x、sin²x */
                let e = null;
                if (peek() === "^") { p++; e = factor0(); }
                const x = argument();
                const r = t.v === "ln" && x.t === "f" && x.f === "abs" ? fn("lna", x.x) : fn(t.v, x);
                return e ? pow(r, e) : r;
            }
            throw new Error(`「${t.k}」の位置が正しくありません`);
        }
        function factor0() { if (peek() === "-") { p++; return neg(atom()); } return atom(); }

        const r = sum();
        if (p < tk.length) throw new Error(tk[p].k === ")" ? "かっこの数が合っていません" : `「${tk[p].v || tk[p].k}」の位置が正しくありません`);
        return r;
    }

    /* =========================
       HTML にする
    ========================= */

    const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
    const frac = (n, d) => `<span class="fr"><span>${n}</span><span>${d}</span></span>`;

    /* 並べる順：定数（C など）→ x の次数の高い順 → そのほか */
    function rank(a, main) {
        const [, m] = factors(a);
        let c = 9, d = 0, other = 0;
        const names = [...m.values()].map(z => z[0]);
        if (names.length === 1 && names[0].t === "s" && /^C/.test(names[0].s)) return [names[0].s === "C1" ? 10 : 11, 0, ""];   // C だけの項は最後
        m.forEach(([b, e]) => {
            if (b.t === "s" && /^C/.test(b.s)) c = b.s === "C" ? 0 : Number(b.s.slice(1));
            else if (b.t === "s" && b.s === main && e.t === "n") d += e.v.num();
            else if (b.t === "s" && b.s !== "e" && b.s !== "π") other += 0.01;
            else if (b.t !== "n") other += b.s === "e" ? 20 : 10;
        });
        return [c, -other - d, key(a)];
    }

    function order(list, main) {
        const r = list.map(a => [rank(a, main), a]);
        r.sort((p, q) => { for (let i = 0; i < 3; i++) if (p[0][i] !== q[0][i]) return p[0][i] < q[0][i] ? -1 : 1; return 0; });
        const out = r.map(z => z[1]);
        /* 先頭がマイナスになるときは、プラスの項があれば前に出す */
        if (coefOf(out[0]).sign < 0) {
            const i = out.findIndex(a => coefOf(a).sign > 0);
            if (i > 0) out.unshift(...out.splice(i, 1));
        }
        return out;
    }

    /* opt.main：主な文字（既定は x） ／ opt.name：文字の表示名（{x:"t"} など） */
    function html(a, opt = {}) {
        const main = opt.main || "x";
        const label = s => {
            if (opt.name && opt.name[s]) return opt.name[s];
            if (/^C\d$/.test(s)) return `<i>C</i><sub>${s[1]}</sub>`;
            const base = s.replace(/'+$/, ""), primes = s.length - base.length;
            const shown = opt.name && opt.name[base] ? opt.name[base] : `<i>${esc(base)}</i>`;
            return s === "e" ? "<i>e</i>" : s === "π" ? "π" : shown + (primes ? "′".repeat(primes) : "");
        };

        /* p：まわりの結びつきの強さ（0 和の中 ／ 1 積の中 ／ 2 べきの底） */
        function go(q, p) {
            if (q.t === "n") {
                const v = q.v;
                const s = v.int ? String(abs(v.n)) : frac(abs(v.n), v.d);
                const r = v.sign < 0 ? "−" + s : s;
                return (v.sign < 0 && p > 0) || (!v.int && p > 1) ? `(${r})` : r;
            }
            if (q.t === "s") return label(q.s);
            if (q.t === "f") {
                if (q.f === "abs") return `|${go(q.x, 0)}|`;
                if (q.f === "lna") return q.x.t === "+" || q.x.t === "s" || q.x.t === "f" || q.x.t === "*" ? `ln|${go(q.x, 0)}|` : `ln|${go(q.x, 0)}|`;
                const name = { asin: "arcsin", atan: "arctan", acos: "arccos" }[q.f] || q.f;
                const simple = q.x.t === "s" || (q.x.t === "*" && q.x.a.every(z => z.t === "s" || (z.t === "n" && z.v.int && z.v.sign > 0)));
                const s = simple ? `${name}&#8201;${go(q.x, 0)}` : `${name}(${go(q.x, 0)})`;
                return p > 1 ? `(${s})` : s;
            }
            if (q.t === "+") {
                let list = order(q.a, main);
                if (opt.eq) {
                    /* 方程式は、y″・y′・y の順に書く（導関数のない側はそのまま） */
                    const d = z => symbols(z).has("y''") ? 0 : symbols(z).has("y'") ? 1 : symbols(z).has("y") ? 2 : 3;
                    if (list.some(z => d(z) < 2)) list = list.map((z, i) => [d(z), i, z]).sort((m, n) => m[0] - n[0] || m[1] - n[1]).map(z => z[2]);
                }
                const s = list.map((z, i) => {
                    const m = coefOf(z).sign < 0;
                    return (i ? (m ? " − " : " + ") : m ? "−" : "") + go(m ? neg(z) : z, 0);
                }).join("");
                return p > 0 ? `(${s})` : s;
            }
            if (q.t === "^") {
                if (q.e.t === "n" && q.e.v.sign < 0) return go({ t: "*", a: [q] }, p);
                if (q.e.t === "n" && q.e.v.d === 2n && q.e.v.n === 1n) return `<span class="rt">√<span>${go(q.b, 0)}</span></span>`;
                if (q.b.t === "f" && q.e.t === "n" && q.e.v.int && q.e.v.sign > 0 && !["abs", "lna"].includes(q.b.f)) {
                    const inner = go(q.b, 0), cut = /^[a-z]+/.exec(inner)[0];
                    return q.b.f === "ln" ? `(${inner})<sup>${q.e.v}</sup>` : `${cut}<sup>${q.e.v}</sup>${inner.slice(cut.length)}`;
                }
                return `${go(q.b, 2)}<sup>${go(q.e, 0)}</sup>`;
            }
            /* 積：マイナス乗は分母に回す */
            const up = [], down = [];
            let c = O;
            q.a.forEach(z => {
                if (z.t === "n") c = c.mul(z.v);
                else if (z.t === "^" && z.e.t === "n" && z.e.v.sign < 0) down.push(pow(z.b, { t: "n", v: z.e.v.neg() }));
                else if (z.t === "^" && z.b.t === "s" && z.b.s === "e" && opt.under && coefOf(z.e).sign < 0) down.push(pow(z.b, neg(z.e)));
                else up.push(z);
            });
            let m = c.sign < 0;
            if (m) {
                for (const list of [down, up]) {
                    const i = list.findIndex(z => z.t === "+" && z.a.some(t => coefOf(t).sign < 0));
                    if (m && i >= 0) { list[i] = flip(list[i]); m = false; }
                }
            }
            /* √a·√b は √(ab) と書く */
            const isRoot = z => z.t === "^" && z.e.t === "n" && z.e.v.n === 1n && z.e.v.d === 2n;
            for (const list of [up, down]) {
                const rs = list.filter(isRoot);
                if (rs.length > 1) {
                    const rest = list.filter(z => !isRoot(z));
                    list.length = 0;
                    list.push(...rest, { t: "^", b: mul(...rs.map(z => z.b)), e: { t: "n", v: HALF } });
                }
            }
            const w = z => { const b = z.t === "^" ? z.b : z; return b.t === "n" ? 0 : b.t === "s" ? (/^C/.test(b.s) ? 1 : b.s === "e" ? 5 : b.s === main ? 3 : /^[yupψ]'*$/.test(b.s) ? 3.5 : 2) : z.t === "^" && b.t === "+" && z.e.t === "n" && !z.e.v.int ? 4 : b.t === "+" ? 4.5 : 6; };
            const line = (list, k) => {
                const s = list.slice().sort((p1, p2) => w(p1) - w(p2) || (key(p1) < key(p2) ? -1 : 1));
                const one = s.length === 1 && k === 1n;
                const body = s.map((z, i) => {
                    const h = go(z, one ? 0 : 1);
                    return (i && /[a-z)]$/.test(s[i - 1].t === "f" ? "a" : "") ? "&#8201;" : "") + h;
                }).join("");
                return (k !== 1n || !s.length ? String(k) : "") + body;
            };
            const s = (m ? "−" : "") + (down.length || !c.int ? frac(line(up, abs(c.n)), line(down, c.d)) : line(up, abs(c.n)));
            return (m && p > 0) || p > 1 ? `(${s})` : s;
        }
        return go(a, opt.wrap || 0);
    }

    /* 確かめ用の、1行の文字列 */
    function text(a) {
        if (a.t === "n") return a.v.toString();
        if (a.t === "s") return a.s;
        if (a.t === "f") return `${a.f}(${text(a.x)})`;
        if (a.t === "^") return `(${text(a.b)})^(${text(a.e)})`;
        return "(" + a.a.map(text).join(a.t === "+" ? " + " : "*") + ")";
    }

    return {
        Rat, rat, N, S, ZERO, ONE, E, PI, key, same, has, symbols, sizeOf, split, coefOf, add, sub, mul, div, neg, pow, sqrt, exp, fn, isN,
        subs, replace, map, ev, diff, expand, factorOut, factors, content, trig, tidy, isZero, near, poly, ratPoly, rationalRoots, solveLinear, linear,
        integrate, parse, normalize, html, text
    };
});
