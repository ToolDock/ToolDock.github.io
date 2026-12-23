/* 文字化けの再現と復元（/mojibake/ 用）
   文字コードの表は、ブラウザの TextDecoder から作る（外部のライブラリは使わない） */
(function (root, make) {
    if (typeof module === "object" && module.exports) module.exports = make();
    else root.MOJI = make();
})(typeof self !== "undefined" ? self : this, function () {
    "use strict";

    /* =========================
       文字コードの表
    ========================= */

    const dec = {}, decoder = (name, fatal) => dec[name + !!fatal] || (dec[name + !!fatal] = new TextDecoder(name, { fatal: !!fatal, ignoreBOM: true }));
    const enc = new TextEncoder();
    const maps = {};

    /* 文字 → バイト列。2バイトの組み合わせを全部読ませて、逆引きの表にする */
    function table(name) {
        if (maps[name]) return maps[name];
        const m = new Map(), d = decoder(name, true);
        const put = bytes => { try { const s = d.decode(new Uint8Array(bytes)); if ([...s].length === 1 && !m.has(s)) m.set(s, bytes); } catch (e) { /* 表にない組み合わせ */ } };
        for (let a = 0; a < 256; a++) put([a]);
        if (!/^windows|^mac/.test(name)) for (let a = 0x81; a < 0xFF; a++) for (let b = 0x40; b < 0xFF; b++) put([a, b]);
        if (name === "euc-jp") for (let b = 0xA1; b < 0xE0; b++) put([0x8E, b]);
        return maps[name] = m;
    }

    const read = (bytes, name) => decoder(name).decode(bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes));

    /* 文字列をその文字コードのバイト列にする。表にない文字は「?」 */
    function write(text, name) {
        if (name === "utf-8") return [...enc.encode(text)];
        const m = table(name), out = [];
        for (const ch of text) out.push(...(m.get(ch) || [0x3F]));
        return out;
    }

    /* JIS（ISO-2022-JP）を、エスケープ記号が消えた形にする。こ → $B$3(B */
    function jis7(text) {
        let out = "", two = false;
        for (const ch of text) {
            const b = table("euc-jp").get(ch);
            if (b && b.length === 2 && b[0] !== 0x8E) { if (!two) { out += "$B"; two = true; } out += String.fromCharCode(b[0] - 128, b[1] - 128); }
            else { if (two) { out += "(B"; two = false; } out += ch; }
        }
        return out + (two ? "(B" : "");
    }

    /* =========================
       文字化けを作る
    ========================= */

    const MARKS = Array.from({ length: 0x36F - 0x300 }, (_, i) => String.fromCharCode(0x300 + i));

    /* 目に見えない制御文字を除く（端末によっては□で出てしまうため） */
    const seen = s => s.replace(/[\x80-\x9F\xAD]/g, "");

    /* rate：化ける割合（0〜1）。rnd：0以上1未満の乱数 */
    const STYLES = [
        { id: "sjis", name: "定番", how: "UTF-8の文章を、Shift_JISとして開いたとき。Excelやメモ帳でよく見る形", make: t => read(enc.encode(t), "shift_jis") },
        { id: "part", name: "一部だけ化ける", how: "ところどころ化けて、なんとなく読める形", part: true, make: (t, rate, rnd) => partly(t, rate, rnd) },
        { id: "latin", name: "海外サイト風", how: "UTF-8の文章を、欧米の文字コード（Windows-1252）で開いたとき", make: t => seen(read(enc.encode(t), "windows-1252")) },
        { id: "sj1252", name: "記号まじり", how: "Shift_JISの文章を、欧米の文字コードで開いたとき。昔の海外製ソフトで見た形", make: t => seen(read(write(t, "shift_jis"), "windows-1252")) },
        { id: "kana", name: "半角カナ風", how: "EUC-JPの文章を、Shift_JISとして開いたとき。昔のホームページで見た形", make: t => read(write(t, "euc-jp"), "shift_jis") },
        { id: "gbk", name: "中国語風", how: "UTF-8の文章を、中国語の文字コード（GBK）で開いたとき", make: t => read(enc.encode(t), "gbk") },
        { id: "gbk2", name: "漢字だらけ", how: "Shift_JISの文章を、中国語の文字コードで開いたとき。中国語版のパソコンで日本のゲームを動かすと見る形", make: t => read(write(t, "shift_jis"), "gbk") },
        { id: "korean", name: "ハングル風", how: "UTF-8の文章を、韓国語の文字コード（EUC-KR）で開いたとき", make: t => read(enc.encode(t), "euc-kr") },
        { id: "jis", name: "昔のメール風", how: "JISコードのメールから、切り替えの記号が消えたとき", make: jis7 },
        { id: "box", name: "ひし形の?だらけ", how: "Shift_JISの文章を、UTF-8として開いたとき。元の文字は失われる", make: t => read(write(t, "shift_jis"), "utf-8") },
        { id: "zalgo", name: "ホラー風（重なり文字）", how: "文字化けではなく、文字の上下に記号を重ねた飾り", part: true, make: (t, rate, rnd) => [...t].map(ch => /\s/.test(ch) ? ch : ch + Array.from({ length: Math.round(1 + rate * 14 * rnd()) }, () => MARKS[Math.floor(rnd() * MARKS.length)]).join("")).join("") }
    ];

    /* 続けて2〜4文字ずつ化けさせる（1文字ずつだと、文字化けらしく見えない） */
    function partly(text, rate, rnd) {
        const a = [...text];
        let out = "", i = 0;
        while (i < a.length) {
            const n = Math.min(a.length - i, 1 + Math.floor(rnd() * 3)), s = a.slice(i, i + n).join("");
            out += rnd() < rate && !/^\s+$/.test(s) ? read(enc.encode(s), "shift_jis") : s;
            i += n;
        }
        return out;
    }

    /* =========================
       日本語らしさ
    ========================= */

    /* 文章によく出る順。欠けた文字を推測するときに、上のものを選ぶ */
    const KANA = "いうんのたるにとてしはながをでかもれこらすりくっまさきあおけじえだつどよごせそやろょみめちわびばぎふへほゆねむげぐずべぶぼざぜゃゅひぞぬづぱぴぷぺぽーンスルトイリクラシアドロッレタフジマムュコテグカブプデサキョウオメパニズパャチバエナソツミビハベガポダゲボネゴザモノワケヒゼホピギセユヤヌヘゾ、。「」・（）！？〜";
    const level1 = ch => { const b = table("shift_jis").get(ch); return !!b && b.length === 2 && ((b[0] >= 0x88 && b[0] <= 0x97) || (b[0] === 0x98 && b[1] <= 0x72)); };
    const COMMON = "日一国人年大十二本中長出三時行見月分後前生五間上東四今金九入学高円子外八六下来気小七山話女北午百書先名川千水半男西電校語土木聞食車何南万毎白天母火右読友左休父雨会同事自社発者地業方新場員立開手力問代明動京目通言理体田主題意不作用度強公持野以思家世多正安院心界教文元重近考画海売知道集別物使品計死特私始朝運終台広住真有口少町料工建空急止送切転研足究楽起着店病質待試族銀早映親験英医仕去味写字答夜音注帰古歌買悪図週室歩風紙黒花春赤青館屋色走秋夏習駅洋旅服夕借曜飲肉貸堂鳥飯勉冬昼茶弟牛魚兄犬妹姉漢化変換復元表示設定確認最全部対応選択情報入力保存画面必要方法説明可能場合使用利用番号種類";

    /* 小さいほど、よく出る文字 */
    function rank(ch) {
        let i = KANA.indexOf(ch); if (i >= 0) return i;
        i = COMMON.indexOf(ch); if (i >= 0) return 200 + i;
        if (level1(ch)) return 2000;
        const c = ch.codePointAt(0);
        if (c >= 0x20 && c < 0x7F) return 1500;
        if (c >= 0xFF01 && c <= 0xFF5E) return 2500;
        if (table("shift_jis").has(ch)) return 5000;
        return 9000;
    }

    /* 日本語の文章らしさ。1文字あたりの点（高いほど、読める日本語） */
    function score(text) {
        let s = 0, n = 0;
        for (const ch of text) {
            const c = ch.codePointAt(0);
            if (ch === "\n" || ch === "\r" || ch === " " || ch === "　" || ch === "\t") continue;
            n++;
            if (ch === "\uFFFD" || ch === "□") s -= 2.5;
            else if (c < 0x20 || (c >= 0x7F && c < 0xA0)) s -= 4;
            else if (c < 0x7F) s += /[A-Za-z0-9]/.test(ch) ? 0.8 : 0.3;
            else if (c >= 0x3041 && c <= 0x3096) s += 3;
            else if (c >= 0x30A1 && c <= 0x30FC) s += 2.2;
            else if ("、。「」・（）！？〜…『』【】".includes(ch)) s += 2;
            else if (c >= 0xFF61 && c <= 0xFF9F) s -= 2;
            else if (c >= 0xFF01 && c <= 0xFF5E) s += 1;
            else if (c >= 0x4E00 && c <= 0x9FFF) s += COMMON.includes(ch) ? 2.5 : level1(ch) ? 1.2 : -2.5;
            else if (c >= 0x3000 && c <= 0x303F) s += 0.5;
            else if (c >= 0x1F000) s += 1.5;
            else s -= 2;
        }
        return n ? s / n : 0;
    }

    /* =========================
       元に戻す（元がUTF-8のとき）

       読めなかったバイトは「�」や「・」になり、情報が消えている。
       UTF-8は先頭のバイトを見れば何バイトの文字か分かるので、欠けた場所を割り出し、
       「その文字コードで読めなくなる組み合わせ」だけを候補にして、いちばんよく出る文字を当てる。
    ========================= */

    const LOST = new Set(["\uFFFD", "□"]);

    /* 文字列 → [バイト | null（不明）] の並び。使えない文字があれば null を返す */
    function toTokens(text, wrong) {
        const m = table(wrong), out = [];
        let bad = 0;
        for (const ch of text) {
            if (LOST.has(ch)) { out.push(null); continue; }
            if (ch === "€" && wrong === "gbk") { out.push([[0xA2, 0xE3], [0x80]]); continue; }
            const b = m.get(ch);
            if (b) { b.forEach(v => out.push(v)); continue; }
            const c = ch.codePointAt(0);
            if (wrong === "windows-1252" && c < 0x100) { out.push(c); continue; }
            if (wrong === "shift_jis" && c === 0x80) { out.push(c); continue; }
            /* 元から化けていない文字が混ざっているときは、その文字のまま残す */
            out.push(ch); bad++;
        }
        return { list: out, bad };
    }

    const isCont = b => b >= 0x80 && b <= 0xBF;
    const size = b => b < 0x80 ? 1 : b >= 0xC2 && b <= 0xDF ? 2 : b >= 0xE0 && b <= 0xEF ? 3 : b >= 0xF0 && b <= 0xF4 ? 4 : 0;
    const cached = make => { const c = new Map(); return (...k) => { const key = k.join(","); if (!c.has(key)) c.set(key, make(...k)); return c.get(key); }; };
    const single = name => { const d = new TextDecoder(name, { fatal: true, ignoreBOM: true }); return (...b) => { try { const t = d.decode(new Uint8Array(b)); return [...t].length === 1 ? t : null; } catch (e) { return null; } }; };
    const one = { "utf-8": cached(single("utf-8")), "euc-jp": cached(single("euc-jp")) };
    const pairs = { shift_jis: cached(single("shift_jis")), gbk: cached(single("gbk")), "euc-kr": cached(single("euc-kr")), "euc-jp": one["euc-jp"], big5: cached(single("big5")) };
    /* その文字コードで、2バイト文字の1バイト目になるか */
    const isLead = (w, b) => w === "shift_jis" ? (b >= 0x81 && b <= 0x9F) || (b >= 0xE0 && b <= 0xFC) : w === "euc-jp" ? b >= 0xA1 && b <= 0xFE : b >= 0x81 && b <= 0xFE;

    /* 「�」になる組み合わせか。
       span 2：1文字分としてまとめて読めなかった2バイト（ブラウザの読み方） ／ span 1：1バイトだけ読めなかったもの
       next：次のバイト（分からなければ null、文の終わりなら undefined）。web：ブラウザの読み方と分かっているとき */
    function lostOK(w, b, next, span, web) {
        if (!pairs[w]) return true;
        if (span === 2) return isLead(w, b) && (next === null || (next >= 0x80 && !pairs[w](b, next)));
        if (w === "shift_jis" && b === 0x80) return true;         /* ブラウザ以外の多くのソフトでは「�」になる */
        if (!isLead(w, b)) return !pairs[w](b) && !(w === "shift_jis" && b >= 0xA1 && b <= 0xDF);
        if (next === undefined || next === null) return true;
        return (next < 0x80 || !web) && !pairs[w](b, next);
    }

    /* 元の文字コードのしくみ。UTF-8 は先頭のバイトで長さが決まる。EUC-JP は2バイトずつ */
    const FORM = {
        "utf-8": { size, cont: isCont, leads: n => n === 3 ? [0xE3, 0xE4, 0xE5, 0xE6, 0xE7, 0xE8, 0xE9, 0xEF, 0xE2] : n === 2 ? [0xC2, 0xC3] : [0xF0], sizes: [3, 2], conts: Array.from({ length: 64 }, (_, k) => 0x80 + k) },
        "euc-jp": { size: b => b < 0x80 ? 1 : b >= 0xA1 && b <= 0xFE ? 2 : 0, cont: b => b >= 0xA1 && b <= 0xFE, leads: () => Array.from({ length: 84 }, (_, k) => 0xA1 + k), sizes: [2], conts: Array.from({ length: 94 }, (_, k) => 0xA1 + k) }
    };

    function restoreLost(text, wrong, right) {
        const { list, bad } = toTokens(text, wrong);
        if (bad > text.length * 0.5) return null;
        const N = list.length, form = FORM[right], S1 = [form.sizes[0], form.sizes[1]];

        /* 1. 「�」を1バイト・2バイトのどちらと見るか、欠けたバイトがどこにあるかを、つじつまが合うように決める（動的計画法）
              need：いまの文字の、残りのバイト数 */
        const INF = 1e9, best = Array.from({ length: N + 1 }, () => [INF, INF, INF, INF]), from = Array.from({ length: N + 1 }, () => [null, null, null, null]);
        best[0][0] = 0;
        const go = (i, need, j, nn, cost, parts) => { const c = best[i][need] + cost; if (nn >= 0 && c < best[j][nn] - 1e-9) { best[j][nn] = c; from[j][nn] = [i, need, parts]; } };
        /* わかっているバイトを読み進める。[残り, 点, 部品] */
        const run = (need, bytes) => {
            let cost = 0; const parts = [];
            for (const t of bytes) {
                if (need > 0 && form.cont(t)) { need--; parts.push([t, "C", 0]); continue; }
                if (need > 0 && t === 0x20 && wrong === "windows-1252") { need--; cost += 0.5; parts.push([0xA0, "C", 0]); continue; }
                if (need > 0) { cost += 3 + need; need = 0; }
                const n = form.size(t);
                if (n) { parts.push([t, "L" + n, 0]); need = n - 1; } else { parts.push(["□", "S", 0]); cost += 4; }
            }
            return [need, cost, parts];
        };
        for (let i = 0; i < N; i++) for (let need = 3; need >= 0; need--) {
            if (best[i][need] >= INF) continue;
            const t = list[i];
            /* コピーのときに消えやすい、目に見えないバイト（81・8D・8F・90・9D・AD）が、ここで抜けていると見る */
            if (need > 0 && wrong === "windows-1252") go(i, need, i, need - 1, 1.2, [["?", "C", 0]]);
            if (typeof t === "string") { go(i, need, i + 1, 0, need ? 3 : 0, [[t, "S", 0]]); continue; }
            if (t === null) {
                if (need > 0) go(i, need, i + 1, need - 1, 0.7, [[null, "C", 1]]);
                if (need > 1) go(i, need, i + 1, need - 2, 0.6, [[null, "C", 2], [null, "C", 0]]);
                S1.forEach((L, k) => {
                    if (!L) return;
                    if (need === 1) go(i, need, i + 1, L - 1, 0.62 + k, [[null, "C", 2], [null, "L" + L, 0]]);
                    if (need === 0) { go(i, need, i + 1, L - 1, 0.8 + k, [[null, "L" + L, 1]]); go(i, need, i + 1, L - 2, 0.75 + k, [[null, "L" + L, 2], [null, "C", 0]]); }
                });
                go(i, need, i + 1, 0, 4 + need, [["□", "S", 0]]);
                continue;
            }
            (Array.isArray(t) ? t : [[t]]).forEach(bytes => { const [nn, cost, parts] = run(need, bytes); go(i, need, i + 1, nn, cost, parts); });
        }
        if (wrong === "windows-1252") for (let need = 3; need > 0; need--) if (best[N][need] < INF) go(N, need, N, need - 1, 1.2, [["?", "C", 0]]);
        let end = 0; for (let k = 1; k < 4; k++) if (best[N][k] + 2 * k < best[N][end] + 2 * end) end = k;
        if (best[N][end] >= INF) return null;
        const parts = [];
        for (let i = N, k = end, guard = 0; (i > 0 || k > 0) && guard < N * 6 + 20; guard++) { const f = from[i][k]; if (!f) break; parts.push(f[2]); [i, k] = f; }
        const flat = parts.reverse().flat();
        const web = flat.some(p => p[0] === null && p[2] === 2);

        /* 2. 1文字ずつにまとめる */
        const groups = [];
        for (let i = 0; i < flat.length;) {
            const [v, kind] = flat[i];
            if (kind === "S") { groups.push({ ch: v, lost: v === "□" }); i++; continue; }
            if (kind === "C") { groups.push({ ch: "□", lost: true }); i++; continue; }
            const n = Number(kind[1]);
            let k = 1; while (k < n && i + k < flat.length && flat[i + k][1] === "C") k++;
            const g = flat.slice(i, i + k); i += k;
            if (k < n) { groups.push({ ch: "□", lost: true }); continue; }
            if (g.every(z => typeof z[0] === "number")) { const c = one[right](...g.map(z => z[0])); groups.push(c ? { ch: c } : { ch: "□", lost: true }); continue; }
            groups.push({ g, n });
        }

        /* 3. 欠けた所を推測する。「�」が2つの文字にまたがるときは、次の文字といっしょに決める */
        let forced = null;
        for (let i = 0; i < groups.length; i++) {
            const G = groups[i]; if (!G.g) { forced = null; continue; }
            const nx = groups[i + 1], last = G.g[G.g.length - 1], shares = last[0] === null && last[2] === 2;
            const next = nx ? (nx.g ? nx.g[0][0] : enc.encode(nx.ch)[0]) : undefined;
            let list = options(G, wrong, right, form, forced, shares ? null : next, web);
            forced = null;
            if (shares && nx && nx.g && list.length) {
                let pick = null;
                list.slice(0, 40).forEach(([r1, c1, b1]) => {
                    options(nx, wrong, right, form, null, null, web).slice(0, 60).forEach(([r2, c2, b2]) => {
                        if (pairs[wrong] && pairs[wrong](b1[b1.length - 1], b2[0])) return;
                        const v = Math.sqrt(r1) + Math.sqrt(r2);
                        if (!pick || v < pick[0]) pick = [v, c1, b2[0]];
                    });
                });
                /* 次の文字の1バイト目と組になりうるものだけを残す */
                if (pick) { forced = pick[2]; list = list.filter(o => !pairs[wrong] || !pairs[wrong](o[2][o[2].length - 1], forced)).sort((p, q) => (q[1] === pick[1]) - (p[1] === pick[1]) || p[0] - q[0]); }
            }
            if (!list.length || list[0][0] >= 5000) groups[i] = { ch: "□", lost: true };
            else {
                /* カタカナの言葉の途中なら、カタカナを先に見る */
                const kata = ch => /[ァ-ー]/.test(ch), hira = ch => /[ぁ-ん]/.test(ch), prev = i ? groups[i - 1].ch : "", after = nx && !nx.g ? nx.ch : "";
                const weight = ([r, ch]) => (kata(ch) ? (kata(prev) ? 0.25 : hira(prev) ? 1.6 : 1) * (kata(after) ? 0.4 : hira(after) ? 1.5 : 1) : hira(ch) ? (kata(prev) && kata(after) ? 3 : 1) : ch === "・" && kata(prev) ? 0.6 : 1) * (r + 1);
                /* 文の終わりは「、」より「。」 */
                if ((!nx || nx.ch === "\n" || nx.ch === "\r") && list.some(u => u[1] === "。")) list.sort((p, q) => (q[1] === "。") - (p[1] === "。"));
                else if (!forced) list.sort((p, q) => weight(p) - weight(q));
                const others = list.filter(u => u[0] < 2600).slice(0, 24).map(u => u[1]);
                groups[i] = { ch: list[0][1], guess: true, sure: others.length < 2, others };
            }
        }
        byWords(groups);
        return { text: groups.map(o => o.ch).join(""), chars: groups };
    }

    const HIDDEN = [0x81, 0x8D, 0x8F, 0x90, 0x9D, 0xAD];
    const optionCache = new Map();

    /* 1文字分のバイト（欠けあり）に当てはまる文字を、よく出る順に並べる。[順位, 文字, バイト列] */
    function options(G, wrong, right, form, lead, next, web) {
        const key = [wrong, right, lead, next === null ? "n" : next, web, G.n, ...G.g.map(z => z[0] + "/" + z[2])].join();
        if (optionCache.has(key)) return optionCache.get(key).slice();
        const known = G.g.map(z => z[0]), orders = [];
        if (known.includes("?")) {
            /* 抜けた場所は決め打ちしない（あ＝E3 81 82 と め＝E3 82 81 のように、前後どちらもありえる） */
            const real = known.filter(b => b !== "?");
            const place = (pre, r, h) => { if (!r.length && !h) { orders.push(pre); return; } if (r.length) place([...pre, r[0]], r.slice(1), h); if (h && pre.length) place([...pre, "?"], r, h - 1); };
            place([], real, known.length - real.length);
        } else orders.push(known);
        const found = new Map();
        orders.forEach(seq => {
            const walk = (k, bytes) => {
                if (k === seq.length) {
                    for (let j = 0; j < bytes.length; j++) {
                        const [v, , span] = G.g[j];
                        if (v !== null || !span) continue;
                        if (!lostOK(wrong, bytes[j], j + 1 < bytes.length ? bytes[j + 1] : next, span, web)) return;
                    }
                    const c = one[right](...bytes);
                    if (c && !found.has(c)) found.set(c, [rank(c), c, bytes]);
                    return;
                }
                const b = seq[k];
                (typeof b === "number" ? [b] : b === "?" ? HIDDEN : k === 0 ? (lead ? [lead] : form.leads(G.n)) : form.conts).forEach(o => walk(k + 1, [...bytes, o]));
            };
            walk(0, []);
        });
        const out = [...found.values()].sort((a, b) => a[0] - b[0]);
        if (optionCache.size > 5000) optionCache.clear();
        optionCache.set(key, out);
        return out.slice();
    }

    /* よく使う言葉に当てはまるように、推測した文字を選び直す（長い言葉を先に見る） */
    const WORDS = ("ありがとうございます ありがとうございました よろしくお願いいたします よろしくお願いします お願いいたします お願いします お世話になっております お疲れ様です いただきます いただき ください くださいませ ございます ございません こんにちは こんばんは おはようございます はじめまして 申し訳ございません 申し訳ありません 文字化け 文字コード 文字列 文字数 " +
        "しました しましょう します しない して した され され る される された されて できます できません できる できない です。 ます。 ました。 ません。 でした でしょう だろう ですが ますが について において によって により による として という といった とともに ところ とても こと。 ことが ことを ことは こと もの ものの ものを ので のは のが のに には では とは への での からの まで までの など などの ため ための ために だけ だけで だけの から かどうか かも しか しかし また または および その他 その それ それぞれ これ この ここ こちら どの どれ どこ どちら どう どうぞ あの あれ あと あとで あなた ある あり あります ありません あれば あって いる いて います いません いう いつ いつも いちばん いろいろ いくつ もう もっと もし もちろん すべて すぐ すでに 少し とき ときに ときは 時に うち うえ ほど ほか ほかの ほう ほうが まず まだ まとめて まとめ まとめる また、 なお なる なり なって なった なら ならば ない なく なければ ながら ます ませ まし わかる わかり 分かる 分かります わけ われ われる われた 行われ 使われ 言われ 思われ くわしい くわし 詳しい 詳しく 変わる 変わり 変わった 替わり 終わる 終わり 終わった 関わる 加わる 合わせ 合わせて 合わせる 問い合わせ お問い合わせ 組み合わせ あわせて 代わり 伝わる 味わう そろう そろえ ころ ところ しろ ひろ いろ だろ 決める 決めて 決めた 決め 求め 求める 始め 始める 始めて はじめ はじめて 初めて 進め 進める 集め 集めた 含め 含めて 認め 改め 止める 止めて 勧め おすすめ お勧め 締め切り 締切 高め 低め 早め まとめた たま たまに みる みて みた みん みんな みな " +
        "逆算 逆算できます 将来 資金 税金 金融 為替 円建て 普通 普通科 基準 選考 内申 内申点 減税 万円 入力 入力する 入力して 入れて 入れる 入れた 入れると 入れ 出力 出力する 選択 選択肢 選んで 選ぶ 選び 設定 画面 保存 画像 表示 変換 復元 確認 確認する ご確認 計算 計算する 金額 価格 合計 番号 名前 氏名 住所 電話 電話番号 会社 会社名 株式会社 有限会社 部署 担当 担当者 請求書 見積書 納品書 領収書 注文 商品 商品名 数量 単価 在庫 売上 売上高 顧客 日付 日時 期間 期限 開始 終了 登録 登録不要 無料 有料 送信 受信 返信 件名 本文 添付 添付ファイル ファイル フォルダ メール データ サイト ページ ツール ソフト アプリ リスト テスト エラー ユーザー パスワード ダウンロード インストール インターネット ブラウザ サーバー システム サービス プログラム コンピュータ パソコン スマホ スマートフォン カメラ ゲーム ルーレット シミュレーター カウント カウンター タイマー メーカー メモ コピー セット チェック クリック ボタン リンク ランキング ランダム スタート ストップ ポイント イベント チーム プロ野球 選手 成績 試合 投手 野手 打者 能力 特殊能力 球団 " +
        "東京 東京都 大阪 大阪府 京都 京都府 北海道 神奈川 神奈川県 埼玉 埼玉県 千葉 千葉県 愛知 愛知県 福岡 福岡県 兵庫 広島 日本 日本語 英語 中国 韓国 世界 国内 全国 地域 学校 大学 高校 中学 小学 生徒 学生 先生 教科 国語 数学 理科 社会 問題 解答 回答 答え 例題 結果 方法 場合 場所 時間 時刻 今日 明日 昨日 今年 来年 去年 毎日 毎年 平日 休日 土日 祝日 月曜 火曜 水曜 木曜 金曜 土曜 日曜 年末 年始 以上 以下 以内 未満 以外 以降 可能 必要 不要 利用 使用 使って 使う 使い 使える 作成 作って 作る 作り 作れ 作れます 公開 更新 追加 削除 変更 修正 対応 対象 条件 種類 内容 情報 説明 解説 記事 一覧 詳細 注意 重要 簡単 完全 自動 手動 機能 操作 実行 処理 開いて 開く 開いた 閉じる 読み 読む 読んで 書き 書く 書いて 見る 見て 見た 聞く 聞いて 話す 話し 行く 行って 行った 来る 来て 帰る 買う 買って 買った 売る 食べ 飲む 飲み 寝る 起き 待つ 待って 持つ 持って 持ち 思う 思い 思って 考え 考える 知る 知って 会う 会って 会議 出る 出て 出た 出す 出して 出し 回す 回して 回数 押す 押して 引く 引いて 足す 足して 増える 減る 上がる 下がる 送る 送って 送り 受け 受ける 受けて 続く 続けて 続き 全部 全体 一部 部分 最大 最小 最高 最低 最後 最初 最新 平均 割合 確率 抽選 順番 順位 罰ゲーム 当たり 当たる 宝くじ 税金 所得 所得税 住民税 控除 給与 給料 年収 手取り 保険 年金 投資 資産 貯金 銀行 口座 振込 支払 支払い 本人 家族 友だち 友達 子ども 子供 大人 男性 女性 自分 相手 皆様 各位 様 御中 " +
        "1つ 2つ 3つ 一つ 二つ 何か 何も 何が 何を 正しい 正しく 新しい 新しく 古い 大きい 大きく 大きな 小さい 小さく 小さな 多い 多く 少ない 高い 高く 低い 長い 短い 早い 速い 遅い 強い 弱い 良い 悪い 難しい 楽しい 嬉しい 美しい 近い 遠い 同じ 違う 違い 別の 次の 前の 後の 上の 下の 中の 間の").split(" ").filter(w => w.length > 1).sort((a, b) => b.length - a.length);

    function byWords(g) {
        if (!g.some(o => o.guess)) return;
        const near = new Uint8Array(g.length);
        g.forEach((o, i) => { if (o.guess) for (let k = Math.max(0, i - 12); k <= Math.min(g.length - 1, i + 12); k++) near[k] = 1; });
        WORDS.forEach(w => {
            const n = w.length;
            for (let i = 0; i + n <= g.length; i++) {
                if (!near[i]) continue;
                let hit = false, k = 0;
                for (; k < n; k++) {
                    const o = g[i + k];
                    if (o.ch === w[k] && (!o.guess || o.fixed)) continue;
                    if (o.guess && !o.fixed && (o.ch === w[k] || o.others.includes(w[k]))) { hit = true; continue; }
                    break;
                }
                if (k < n || !hit) continue;
                for (k = 0; k < n; k++) if (g[i + k].guess) { g[i + k].ch = w[k]; g[i + k].fixed = g[i + k].sure = true; }
            }
        });
    }

    const restoreUtf8 = (text, wrong) => restoreLost(text, wrong, "utf-8");

    /* =========================
       元に戻す（化け方の自動判定）
    ========================= */

    const NAMES = { "utf-8": "UTF-8", "shift_jis": "Shift_JIS", "euc-jp": "EUC-JP", "windows-1252": "Windows-1252（欧米）", gbk: "GBK（中国語）", "euc-kr": "EUC-KR（韓国語）", big5: "Big5（台湾）", macintosh: "Mac Roman（昔のMac）", "iso-2022-jp": "JIS（メール）", "windows-1251": "Windows-1251（ロシア語）" };
    const plain = text => [...text].map(ch => ({ ch, lost: ch === "\uFFFD" }));

    function restore(text) {
        const out = [], add = (chars, label, bonus) => {
            const s = chars.map(c => c.ch).join("").replace(/\uFFFD/g, "□");
            if (!s || s === text) return;
            /* 当てはまる文字がほかにもある、あやふやな推測だけを数える */
            const g = chars.filter(c => c.guess && !c.sure).length, l = chars.filter(c => c.lost).length;
            if (g + l > chars.length * 0.7) return;                 /* ほとんど推測なら、出さない */
            out.push({ text: s, chars, label, score: score(s) - g / chars.length * 0.6 - l / chars.length * 1.5 + (bonus || 0), guessed: g, lost: l });
        };
        const t = text.normalize ? text : String(text);

        /* 記号で書かれているもの（化けたのではなく、変換された形） */
        if (/%[0-9A-Fa-f]{2}/.test(t)) {
            const bytes = []; for (let i = 0; i < t.length; i++) { const m = /^%([0-9A-Fa-f]{2})/.exec(t.slice(i, i + 3)); if (m) { bytes.push(parseInt(m[1], 16)); i += 2; } else bytes.push(...enc.encode(t[i])); }
            ["utf-8", "shift_jis", "euc-jp"].forEach(n => add(plain(read(bytes, n)), `URLの%表記（${NAMES[n]}）`));
        }
        if (/(=[0-9A-F]{2}){2}/.test(t)) {
            const bytes = [], u = t.replace(/=\r?\n/g, ""); for (let i = 0; i < u.length; i++) { const m = /^=([0-9A-F]{2})/.exec(u.slice(i, i + 3)); if (m) { bytes.push(parseInt(m[1], 16)); i += 2; } else bytes.push(...enc.encode(u[i])); }
            ["utf-8", "shift_jis", "iso-2022-jp"].forEach(n => add(plain(read(bytes, n)), `メールの=表記（${NAMES[n]}）`));
        }
        if (/=\?[\w-]+\?[BbQq]\?/.test(t)) {
            try {
                add(plain(t.replace(/\?=\s+=\?/g, "?==?").replace(/=\?([\w-]+)\?([BbQq])\?([^?]*)\?=/g, (all, cs, k, body) => {
                    const bytes = /b/i.test(k) ? Uint8Array.from(atob(body), c => c.charCodeAt(0)) : Uint8Array.from(body.replace(/_/g, " ").replace(/=([0-9A-Fa-f]{2})/g, (a, h) => String.fromCharCode(parseInt(h, 16))), c => c.charCodeAt(0));
                    return new TextDecoder(cs).decode(bytes);
                })), "メールの件名・差出人の表記（MIME）");
            } catch (e) { /* 読めない形 */ }
        }
        if (/&#x?[0-9A-Fa-f]+;/.test(t)) add(plain(t.replace(/&#(x?)([0-9A-Fa-f]+);/g, (a, x, n) => { try { return String.fromCodePoint(parseInt(n, x ? 16 : 10)); } catch (e) { return a; } })), "HTMLの数字表記（&#12371; など）");
        if (/\\u[0-9A-Fa-f]{4}/.test(t)) add(plain(t.replace(/\\u([0-9A-Fa-f]{4})/g, (a, h) => String.fromCharCode(parseInt(h, 16)))), "\\u の表記（JSON・プログラム）");
        if (/\$[B@]|\([BJ]/.test(t)) {
            /* 切り替えの記号（ESC）が消えたJISメール。2文字ずつ読み、「(B」で英数字に戻る（「だ」も $@ なので、置き換えではまちがえる） */
            const u = t.replace(/\x1b/g, "");
            let raw = "", two = false;
            for (let i = 0; i < u.length;) {
                const p = u.slice(i, i + 2);
                if (!two && /^\$[B@]/.test(p)) { raw += "\x1b$B"; two = true; i += 2; }
                else if (two && /^\([BJ]/.test(p)) { raw += "\x1b(B"; two = false; i += 2; }
                else if (two && /^[!-~]{2}$/.test(p)) { raw += p; i += 2; }
                else { if (two) { raw += "\x1b(B"; two = false; } raw += u[i]; i++; }
            }
            add(plain(read(Uint8Array.from(raw, c => c.charCodeAt(0) & 255), "iso-2022-jp")), "JISのメールから、切り替えの記号が消えたもの");
        }

        /* 文字コードの取り違え。[読んだときの文字コード, 本当の文字コード] */
        const u8 = ["shift_jis", "windows-1252", "gbk", "euc-kr", "euc-jp", "big5", "macintosh", "windows-1251"];
        u8.forEach(w => {
            const r = restoreUtf8(t, w);
            if (!r) return;
            add(r.chars, `UTF-8の文章を、${NAMES[w]}として開いたもの`, 0.15);
            /* 2回くり返して化けたもの（Ã£Â… など） */
            if (w === "windows-1252" && /[ÃÂ]/.test(t)) { const r2 = restoreUtf8(r.text, w); if (r2) add(r2.chars, "UTF-8の文章が、2回くり返して化けたもの"); }
        });
        {
            const r = restoreLost(t, "shift_jis", "euc-jp");
            if (r) add(r.chars, `${NAMES["euc-jp"]}の文章を、${NAMES.shift_jis}として開いたもの`);
        }
        [["windows-1252", "shift_jis"], ["windows-1252", "euc-jp"], ["gbk", "shift_jis"], ["gbk", "euc-jp"], ["euc-kr", "shift_jis"], ["euc-kr", "euc-jp"], ["euc-jp", "shift_jis"], ["macintosh", "shift_jis"], ["big5", "shift_jis"], ["windows-1251", "shift_jis"]].forEach(([w, r]) => {
            const { list, bad } = toTokens(t, w);
            if (bad || !list.length) return;
            add(plain(read(list.flatMap(b => b === null ? 0xFF : Array.isArray(b) ? b[0] : b), r)), `${NAMES[r]}の文章を、${NAMES[w]}として開いたもの`);
        });

        const base = score(t), seen = new Set();
        const ok = out.sort((a, b) => b.score - a.score).filter(c => { if (seen.has(c.text)) return false; seen.add(c.text); return true; });
        return { base, list: ok.filter((c, i) => c.score > 0.4 && c.score > base + 0.3 && (i === 0 || c.score > ok[0].score - 1.6)).slice(0, 4), hopeless: (t.match(/\uFFFD/g) || []).length > t.length * 0.45 };
    }

    /* =========================
       ファイル
    ========================= */

    /* バイト列から文字コードを見分ける */
    function detect(bytes) {
        if (bytes[0] === 0xEF && bytes[1] === 0xBB && bytes[2] === 0xBF) return { name: "utf-8", bom: true };
        if (bytes[0] === 0xFF && bytes[1] === 0xFE) return { name: "utf-16le", bom: true };
        if (bytes[0] === 0xFE && bytes[1] === 0xFF) return { name: "utf-16be", bom: true };
        const head = bytes.subarray(0, 400000);
        const ascii = head.every(b => b < 0x80);
        if (ascii) { for (let i = 0; i < head.length - 2; i++) if (head[i] === 0x1B && (head[i + 1] === 0x24 || head[i + 1] === 0x28)) return { name: "iso-2022-jp" }; return { name: "utf-8", ascii: true }; }
        try { new TextDecoder("utf-8", { fatal: true }).decode(bytes); return { name: "utf-8" }; } catch (e) { /* UTF-8ではない */ }
        const rate = n => { const s = read(head, n); return score(s.slice(0, 20000)) - (s.match(/\uFFFD/g) || []).length / s.length * 5; };
        const list = ["shift_jis", "euc-jp", "utf-8"].map(n => [rate(n), n]).sort((a, b) => b[0] - a[0]);
        return { name: list[0][1] };
    }

    /* 1文字のバイト列（表になければ undefined） */
    const encode = (ch, name) => table(name).get(ch);

    return { STYLES, encode, restore, detect, read, write, score, NAMES };
});
