/* 麻雀 何切る練習（/nanikiru/）の計算
 *
 * 牌は 0〜33 の番号で表す。0〜8 萬子1〜9、9〜17 筒子1〜9、18〜26 索子1〜9、27〜33 東南西北白發中。
 * 手牌は「牌ごとの枚数」34要素の配列（counts）で持つ。
 *
 * シャンテン数（聴牌まであと何枚）は、一般形・七対子・国士無双のうち小さいもの。
 * 一般形は 8 − 2×面子 − 塔子 − 雀頭（面子＋塔子は4まで）。色ごとに分けて調べ、結果をためておく（速くするため）。
 */
"use strict";

(function (root) {
    const YAOCHU = [0, 8, 9, 17, 18, 26, 27, 28, 29, 30, 31, 32, 33];
    const cache = new Map();

    /* 1色（数牌9種、または字牌7種）で作れる（面子, 塔子, 雀頭）の組み合わせ */
    function groupOptions(c, honor) {
        const key = (honor ? "z" : "s") + c.join("");
        if (cache.has(key)) return cache.get(key);
        const seen = new Set();
        const out = [];
        const a = c.slice();
        const n = a.length;
        (function dfs(i, m, t, p) {
            while (i < n && a[i] === 0) i++;
            if (i >= n) {
                const k = m * 100 + t * 10 + p;
                if (!seen.has(k)) { seen.add(k); out.push([m, t, p]); }
                return;
            }
            if (a[i] >= 3) { a[i] -= 3; dfs(i, m + 1, t, p); a[i] += 3; }
            if (!honor && i <= n - 3 && a[i + 1] && a[i + 2]) {
                a[i]--; a[i + 1]--; a[i + 2]--; dfs(i, m + 1, t, p); a[i]++; a[i + 1]++; a[i + 2]++;
            }
            if (a[i] >= 2) {
                a[i] -= 2;
                if (p === 0) dfs(i, m, t, 1);
                dfs(i, m, t + 1, p);
                a[i] += 2;
            }
            if (!honor && i <= n - 2 && a[i + 1]) { a[i]--; a[i + 1]--; dfs(i, m, t + 1, p); a[i]++; a[i + 1]++; }
            if (!honor && i <= n - 3 && a[i + 2]) { a[i]--; a[i + 2]--; dfs(i, m, t + 1, p); a[i]++; a[i + 2]++; }
            a[i]--; dfs(i, m, t, p); a[i]++;     /* この1枚は使わない（孤立牌） */
        })(0, 0, 0, 0);
        cache.set(key, out);
        return out;
    }

    function normalShanten(counts) {
        let combos = [[0, 0, 0]];
        const groups = [[counts.slice(0, 9), false], [counts.slice(9, 18), false], [counts.slice(18, 27), false], [counts.slice(27, 34), true]];
        for (const [g, honor] of groups) {
            const opts = groupOptions(g, honor);
            const next = new Map();
            for (const [m1, t1, p1] of combos) {
                for (const [m2, t2, p2] of opts) {
                    if (p1 + p2 > 1) continue;
                    const m = m1 + m2, t = t1 + t2, p = p1 + p2;
                    const k = m * 1000 + Math.min(t, 8) * 10 + p;
                    if (!next.has(k)) next.set(k, [m, Math.min(t, 8), p]);
                }
            }
            combos = [...next.values()];
        }
        let best = 8;
        for (const [m, t, p] of combos) {
            const mm = Math.min(m, 4);
            const s = 8 - 2 * mm - Math.min(t, 4 - mm) - p;
            if (s < best) best = s;
        }
        return best;
    }

    function chiitoiShanten(counts) {
        let pairs = 0, kinds = 0;
        for (const x of counts) { if (x >= 1) kinds++; if (x >= 2) pairs++; }
        return 6 - pairs + Math.max(0, 7 - kinds);
    }

    function kokushiShanten(counts) {
        let kinds = 0, pair = 0;
        for (const i of YAOCHU) { if (counts[i] >= 1) kinds++; if (counts[i] >= 2) pair = 1; }
        return 13 - kinds - pair;
    }

    /* 手牌のシャンテン数（−1 は和了の形） */
    function shanten(counts) {
        return Math.min(normalShanten(counts), chiitoiShanten(counts), kokushiShanten(counts));
    }

    /* 13枚の手で、引くとシャンテン数が進む牌と、その残り枚数（見えている自分の手牌だけを引く） */
    function ukeire(counts13) {
        const base = shanten(counts13);
        const tiles = [];
        let total = 0;
        for (let i = 0; i < 34; i++) {
            if (counts13[i] >= 4) continue;
            counts13[i]++;
            const s = shanten(counts13);
            counts13[i]--;
            if (s < base) { const left = 4 - counts13[i]; tiles.push([i, left]); total += left; }
        }
        return { shanten: base, tiles, total };
    }

    /* 14枚の手で、切る牌ごとの「切ったあとのシャンテン数」と受け入れ。よい順に並べる */
    function analyze(counts14) {
        const res = [];
        for (let i = 0; i < 34; i++) {
            if (!counts14[i]) continue;
            counts14[i]--;
            const u = ukeire(counts14);
            counts14[i]++;
            res.push({ tile: i, shanten: u.shanten, tiles: u.tiles, total: u.total });
        }
        res.sort((a, b) => a.shanten - b.shanten || b.total - a.total || a.tile - b.tile);
        return res;
    }

    root.Nanikiru = { shanten, normalShanten, chiitoiShanten, kokushiShanten, ukeire, analyze, YAOCHU };
})(typeof window !== "undefined" ? window : globalThis);
