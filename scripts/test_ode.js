/* 微分方程式ツール（/ode/）のテスト。  node scripts/test_ode.js [回数]
   いろいろな型の方程式をランダムに作って解き、答えを数値で代入して確かめる（solve.js の中の検算とは別に行う） */
const { solve, C } = require("../ode/solve.js");
const times = Number(process.argv[2]) || 40;
let seed = Number(process.argv[3]) || 1;
const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
const R = (a, b) => a + Math.floor(rnd() * (b - a + 1));
const nz = (a, b) => R(a, b) || 1;
const pick = a => a[R(0, a.length - 1)];
const F = () => pick(["x", "x^2", "e^x", "sin x", "cos x", "1", "x+1", "1/x", "e^(-x)", `${nz(2, 5)}x`, "x e^x", "1/(1+x^2)", "ln x", "sqrt x"]);
const G = () => pick(["y", "y^2", "1+y^2", "y(1-y)", "e^y", "1/y", "y+2", "sqrt y", "e^(-y)", "y^2-4", "y^3", "cos(y)^2", "1/y^2"]);
const P = d => Array.from({ length: d + 1 }, (_, i) => `(${R(-4, 4)})x^${i}`).join("+");
const KIND = {
    変数分離: () => `y' = (${F()})(${G()})`,
    一階線形: () => `y' + (${pick(["1", "2", "-3", "1/x", "2/x", "x", "-1/x", "2x", "cos x", "tan x", "1/2"])})y = ${pick(["x", "e^x", "1", "x^2", "sin x", "x e^(-x)", "e^(2x)", "cos x", "0", "3x+1"])}`,
    ベルヌーイ: () => `y' + (${pick(["1", "-1", "1/x", "2", "-2/x"])})y = (${pick(["1", "x", "x^2", "e^x", "-1", "3"])})y^${pick(["2", "3", "(1/2)", "(-1)", "4"])}`,
    同次形: () => `y' = (${nz(-4, 4)}x + ${R(-4, 4)}y)/(${R(-4, 4)}x + ${nz(-4, 4)}y)`,
    完全微分: () => { const a = nz(-3, 3), b = nz(-3, 3), c = nz(-3, 3), d = nz(-3, 3); return `(${2 * a}x + ${b}y + ${3 * c}x^2 y)dx + (${b}x + ${2 * d}y + ${c}x^3)dy = 0`; },
    二階斉次: () => `${nz(1, 3)}y'' + (${R(-6, 6)})y' + (${R(-6, 9)})y = 0`,
    二階非斉次: () => `${nz(1, 2)}y'' + (${R(-5, 5)})y' + (${R(-5, 9)})y = ${pick([P(1), P(2), "e^x", "e^(-x)", "e^(2x)", "sin x", "cos 2x", "x e^x", "e^x sin x", "x sin x", "e^(-x)+x", "sin^2 x", "3", "x^2 e^(2x)", "e^x cos 2x"])}`,
    オイラー: () => `x^2 y'' + (${R(-5, 5)})x y' + (${R(-5, 6)})y = ${pick(["0", "0", "x", "x^2", "ln x", "1", "x^3", "1/x"])}`,
    クレロー: () => `y = x y' + ${pick(["y'^2", "1/y'", "2y'^2-y'", "y'^3", "-y'^2", "ln(y')", "e^(y')"])}`,
    階数下げ: () => `${pick(["x y'' + 2y' = x", "x y'' - y' = x^2 e^x", "y'' = y'^2", "y'' = 1+y'^2", "y'' + y'/x = 4x", "x y'' = y' ln(y'/x)", "(1+x^2)y'' + 2x y' = 0"])}`
};
let bad = 0, total = 0;
for (const k in KIND) {
    let ok = 0, no = 0;
    const miss = new Map();
    for (let i = 0; i < times; i++) {
        const q = KIND[k]();
        total++;
        let r;
        try { r = solve(q); } catch (e) { bad++; console.log("例外", q, e.stack.split("\n").slice(0, 3).join(" ")); continue; }
        if (!r.ok) { no++; miss.set(q, r.error); if (/確かめられなかった/.test(r.error)) { bad++; console.log("検算×", q); } continue; }
        /* 4次のルンゲ＝クッタ法で進めた値と、答えの式の値を比べる */
        const y = r.y;
        if (y && !r.pm && r.order === 2) {
            const s = C.neg(C.div(C.subs(r.F, "y''", C.ZERO), C.diff(r.F, "y''")));
            const f = (t, a, b) => C.ev(s, { x: t, y: a, "y'": b });
            const at = (e, t) => C.ev(e, { x: t, C1: 0.8, C2: -0.5 });
            const d = C.diff(y, "x");
            let t = 1, a = at(y, t), b = at(d, t);
            const h = 0.002;
            for (let n = 0; n < 200 && isFinite(a); n++) {
                const k1 = [b, f(t, a, b)], k2 = [b + h / 2 * k1[1], f(t + h / 2, a + h / 2 * k1[0], b + h / 2 * k1[1])];
                const k3 = [b + h / 2 * k2[1], f(t + h / 2, a + h / 2 * k2[0], b + h / 2 * k2[1])], k4 = [b + h * k3[1], f(t + h, a + h * k3[0], b + h * k3[1])];
                a += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]); b += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]); t += h;
            }
            const w = at(y, t);
            if (isFinite(a) && isFinite(w) && Math.abs(a - w) > 1e-5 * Math.max(1, Math.abs(w)) && Math.abs(w) < 1e6) { bad++; console.log("数値解と違う", q, a, w); }
        }
        if (/NaN|undefined|Infinity/.test(r.answer + JSON.stringify(r.steps))) { bad++; console.log("表示がおかしい", q); }
        ok++;
    }
    console.log(`${k}：${ok}/${times} 解けた` + (no ? `　解けない例：${[...miss].slice(0, 3).map(z => z[0] + "［" + z[1].slice(0, 24) + "］").join(" ／ ")}` : ""));
}
console.log(`全部で${total}問、問題${bad}件`);
process.exit(bad ? 1 : 0);

/* 大きな指数の項があると、ほかの項のちがいが数値の比べ方に隠れてしまう。型を取りちがえないか */
[["y' + 100y = e^(100x)", "linear"], ["y' + y = e^(50x)", "linear"], ["y'' + y = e^(300x)", "second_nonhom"]].forEach(([q, type]) => {
    const r = solve(q);
    if (r.type !== type || !r.ok) { console.log(`NG ${q} → ${r.type} ${r.error || ""}`); process.exitCode = 1; }
});
