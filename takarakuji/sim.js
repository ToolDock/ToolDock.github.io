/* 宝くじシミュレーターの本体。/takarakuji/ と /nenmatsu-jumbo/・/valentine-jumbo/ で使う */
"use strict";

/* ======================================================
   宝くじのデータ
   ジャンボ：unit は1ユニットの枚数、units はユニットの数、per は1ユニットあたりの本数
     kind: first（1等）/ zenko（1等の前後賞）/ last1（下1桁。10枚に1枚必ず当たる）
   数字選択式：total は組み合わせの数、per はそのうち当たる組み合わせの数
   ====================================================== */

const LOTTERIES = [
    {
        id: "nenmatsu", group: "ジャンボ宝くじ", type: "jumbo",
        name: "年末ジャンボ宝くじ", note: "2026年・第1134回の当せん金と本数",
        price: 300, unit: 20000000, units: 23,
        tiers: [
            ["1等", 700000000, 1, "first"],
            ["1等の前後賞", 150000000, 2, "zenko"],
            ["1等の組違い賞", 100000, 199],
            ["2等", 100000000, 1],
            ["3等", 10000000, 2],
            ["4等", 1000000, 60],
            ["5等", 10000, 60000],
            ["6等", 3000, 200000],
            ["7等", 300, 2000000, "last1"]
        ]
    },
    {
        id: "nenmatsu-mini", group: "ジャンボ宝くじ", type: "jumbo",
        name: "年末ジャンボミニ", note: "2026年・第1135回の当せん金と本数",
        price: 300, unit: 10000000, units: 15,
        tiers: [
            ["1等", 30000000, 10, "first"],
            ["1等の前後賞", 10000000, 20, "zenko"],
            ["2等", 1000000, 10],
            ["3等", 30000, 3000],
            ["4等", 10000, 30000],
            ["5等", 3000, 100000],
            ["6等", 300, 1000000, "last1"]
        ]
    },
    {
        /* 去年の年末ジャンボ。宝くじシミュレーター（/takarakuji/）でだけ出す（年末ジャンボのページは今年の回だけ） */
        id: "nenmatsu-2025", group: "過去の回", type: "jumbo", past: true,
        name: "年末ジャンボ宝くじ（2025年）", note: "2025年・第1082回の当せん金と本数",
        price: 300, unit: 20000000, units: 23,
        tiers: [
            ["1等", 700000000, 1, "first"],
            ["1等の前後賞", 150000000, 2, "zenko"],
            ["1等の組違い賞", 100000, 199],
            ["2等", 100000000, 1],
            ["3等", 10000000, 4],
            ["4等", 1000000, 40],
            ["5等", 10000, 60000],
            ["6等", 3000, 200000],
            ["7等", 300, 2000000, "last1"]
        ]
    },
    {
        /* 2026年・第1092回（宝くじ公式サイト 2026/02/05 の発表、11ユニットの場合）。2027年の発表が出たら差し替える */
        id: "valentine", group: "ジャンボ宝くじ", type: "jumbo",
        name: "バレンタインジャンボ宝くじ", note: "2026年・第1092回の当せん金と本数",
        price: 300, unit: 10000000, units: 11,
        tiers: [
            ["1等", 200000000, 1, "first"],
            ["1等の前後賞", 50000000, 2, "zenko"],
            ["1等の組違い賞", 100000, 99],
            ["2等", 100000000, 1],
            ["3等", 1000000, 10],
            ["4等", 50000, 7000],
            ["5等", 10000, 10000],
            ["6等", 3000, 100000],
            ["7等", 300, 1000000, "last1"]
        ]
    },
    {
        id: "valentine-mini", group: "ジャンボ宝くじ", type: "jumbo",
        name: "バレンタインジャンボミニ", note: "2026年・第1093回の当せん金と本数",
        price: 300, unit: 10000000, units: 5,
        tiers: [
            ["1等", 20000000, 10, "first"],
            ["1等の前後賞", 5000000, 20, "zenko"],
            ["2等", 1000000, 40],
            ["3等", 50000, 6000],
            ["4等", 10000, 10000],
            ["5等", 3000, 100000],
            ["6等", 300, 1000000, "last1"]
        ]
    },
    {
        id: "halloween", group: "ジャンボ宝くじ", type: "jumbo",
        name: "ハロウィンジャンボ宝くじ", note: "2026年・第1126回の当せん金と本数",
        price: 300, unit: 10000000, units: 12,
        tiers: [
            ["1等", 200000000, 1, "first"],
            ["1等の前後賞", 100000000, 2, "zenko"],
            ["1等の組違い賞", 100000, 99],
            ["2等", 100000000, 2],
            ["3等", 1000000, 10],
            ["4等", 10000, 20000],
            ["5等", 3000, 100000],
            ["6等", 300, 1000000, "last1"]
        ]
    },
    {
        id: "halloween-mini", group: "ジャンボ宝くじ", type: "jumbo",
        name: "ハロウィンジャンボミニ", note: "2026年・第1127回の当せん金と本数",
        price: 300, unit: 10000000, units: 5,
        tiers: [
            ["1等", 20000000, 10, "first"],
            ["1等の前後賞", 10000000, 20, "zenko"],
            ["2等", 1000000, 20],
            ["3等", 10000, 40000],
            ["4等", 3000, 100000],
            ["5等", 300, 1000000, "last1"]
        ]
    },
    {
        id: "summer", group: "ジャンボ宝くじ", type: "jumbo",
        name: "サマージャンボ宝くじ", note: "2026年・第1115回の当せん金と本数",
        price: 300, unit: 10000000, units: 20,
        tiers: [
            ["1等", 500000000, 1, "first"],
            ["1等の前後賞", 100000000, 2, "zenko"],
            ["1等の組違い賞", 100000, 99],
            ["2等", 1000000, 10],
            ["3等", 10000, 10000],
            ["4等", 3000, 100000],
            ["5等", 300, 1000000, "last1"]
        ]
    },
    {
        id: "dream", group: "ジャンボ宝くじ", type: "jumbo",
        name: "ドリームジャンボ宝くじ", note: "2026年・第1106回の当せん金と本数",
        price: 300, unit: 10000000, units: 12,
        tiers: [
            ["1等", 300000000, 1, "first"],
            ["1等の前後賞", 100000000, 2, "zenko"],
            ["1等の組違い賞", 100000, 99],
            ["2等", 100000000, 1],
            ["3等", 1000000, 40],
            ["4等", 50000, 1000],
            ["5等", 10000, 20000],
            ["6等", 3000, 100000],
            ["7等", 300, 1000000, "last1"]
        ]
    },
    {
        id: "loto7", group: "数字選択式", type: "pick",
        name: "ロト7", note: "1〜37から7個。当せん金は理論値",
        price: 300, total: 10295472,
        tiers: [
            ["1等", 700000000, 1],
            ["2等", 6077700, 14],
            ["3等", 500000, 196],
            ["4等", 6500, 9135],
            ["5等", 1400, 142100],
            ["6等", 1000, 242550]
        ]
    },
    {
        id: "loto6", group: "数字選択式", type: "pick",
        name: "ロト6", note: "1〜43から6個。当せん金は理論値",
        price: 200, total: 6096454,
        tiers: [
            ["1等", 200000000, 1],
            ["2等", 10000000, 6],
            ["3等", 300000, 216],
            ["4等", 6800, 9990],
            ["5等", 1000, 155400]
        ]
    },
    {
        id: "miniloto", group: "数字選択式", type: "pick",
        name: "ミニロト", note: "1〜31から5個。当せん金は理論値",
        price: 200, total: 169911,
        tiers: [
            ["1等", 10000000, 1],
            ["2等", 150000, 5],
            ["3等", 10000, 125],
            ["4等", 1000, 3250]
        ]
    },
    {
        id: "bingo5", group: "数字選択式", type: "pick",
        name: "ビンゴ5", note: "8マスに数字が出てそろったライン数で当せん。当せん金は理論値",
        price: 200, total: 390625,
        tiers: [
            ["1等（8ライン）", 5556200, 1],
            ["2等（6ライン）", 300000, 16],
            ["3等（5ライン）", 45000, 48],
            ["4等（4ライン）", 18200, 192],
            ["5等（3ライン）", 2500, 1248],
            ["6等（2ライン）", 700, 6656],
            ["7等（1ライン）", 200, 56832]
        ]
    },
    {
        id: "numbers4-st", group: "数字選択式", type: "pick",
        name: "ナンバーズ4（ストレート）", note: "4桁の数字を並びどおりに当てる。当せん金は理論値",
        price: 200, total: 10000,
        tiers: [["ストレート", 900000, 1]]
    },
    {
        id: "numbers4-box", group: "数字選択式", type: "pick",
        name: "ナンバーズ4（ボックス・4つとも違う数字）", note: "並びは問わない。4つとも違う数字（24通り）のとき。当せん金は理論値",
        price: 200, total: 10000,
        tiers: [["ボックス", 37500, 24]]
    },
    {
        id: "numbers3-st", group: "数字選択式", type: "pick",
        name: "ナンバーズ3（ストレート）", note: "3桁の数字を並びどおりに当てる。当せん金は理論値",
        price: 200, total: 1000,
        tiers: [["ストレート", 90000, 1]]
    },
    {
        id: "numbers3-box", group: "数字選択式", type: "pick",
        name: "ナンバーズ3（ボックス・3つとも違う数字）", note: "並びは問わない。3つとも違う数字（6通り）のとき。当せん金は理論値",
        price: 200, total: 1000,
        tiers: [["ボックス", 15000, 6]]
    }
];

/* ページごとに出す宝くじを選ぶ。window.TK_ONLY（id の並び）があればそれだけをその順に、
   無ければ全部（past の回は最後にまとめる） */
(() => {
    const all = LOTTERIES.slice();
    LOTTERIES.length = 0;
    const pick = Array.isArray(window.TK_ONLY)
        ? window.TK_ONLY.map((id) => all.find((l) => l.id === id)).filter(Boolean)
        : all.filter((l) => !l.past).concat(all.filter((l) => l.past));
    pick.forEach((l) => LOTTERIES.push(l));
})();

const CUSTOM_ID = "custom";
const STORE = "td-takarakuji";
const RUNS = 10000;
const MAX = 10000000;      // ロト・ナンバーズなど、本数に決まりがないくじの上限（1,000万口）

/* 等級ごとの確率に直したもの。ジャンボは、全部の枚数 all と、全部の当せん本数 win も持つ */
function tiersOf(lot) {
    if (lot.id === CUSTOM_ID) return lot.tiers;
    const all = lot.type === "jumbo" ? lot.unit : lot.total;
    return lot.tiers.map(([name, prize, per, kind]) => ({
        name, prize, p: per / all, kind: kind || "",
        all: lot.units ? lot.unit * lot.units : 0,
        win: lot.units ? per * lot.units : 0
    }));
}

/* 買える数の上限。ジャンボは発行枚数（全部） */
function maxOf(lot) {
    return lot.units ? lot.unit * lot.units : MAX;
}

/* ======================================================
   数字の書き方
   ====================================================== */

const comma = (n) => Math.round(n).toLocaleString("ja-JP");

/* 7億円 / 1億5,000万円 / 3万6,300円 / 300円 */
function yen(n) {
    const sign = n < 0 ? "−" : "";
    let v = Math.round(Math.abs(n));
    if (v < 10000) return sign + comma(v) + "円";
    let s = "";
    if (v >= 1e8) {
        s += comma(Math.floor(v / 1e8)) + "億";
        v %= 1e8;
    }
    if (v >= 1e4) {
        s += comma(Math.floor(v / 1e4)) + "万";
        v %= 1e4;
    }
    if (v) s += comma(v);
    return sign + s + "円";
}

/* 収支は「＋」を付ける */
const signedYen = (n) => (n > 0 ? "＋" : "") + yen(n);

/* 2,000万分の1 / 6.9分の1 */
function odds(p) {
    if (!(p > 0)) return "―";
    const x = 1 / p;
    if (x < 100) return (Math.round(x * 10) / 10).toString() + "分の1";
    return bigNum(x) + "分の1";
}

function bigNum(x) {
    x = Math.round(x);
    if (x >= 1e8 && x % 1e4 === 0) return comma(Math.floor(x / 1e8)) + "億" + (x % 1e8 ? comma((x % 1e8) / 1e4) + "万" : "");
    if (x >= 1e4 && x % 1e4 === 0) return comma(x / 1e4) + "万";
    return comma(x);
}

/* 確率を％で。小さいものは桁を足して、0%に見えないようにする */
function pct(p) {
    if (p >= 0.9995) return "100%";
    if (p <= 0) return "0%";
    const v = p * 100;
    if (v >= 10) return v.toFixed(1).replace(/\.0$/, "") + "%";
    if (v >= 0.1) return v.toFixed(2).replace(/\.?0+$/, "") + "%";
    const digits = Math.min(10, 1 - Math.floor(Math.log10(v)));
    return v.toFixed(digits).replace(/\.?0+$/, "") + "%";
}

function rateText(r) {
    return (Math.round(r * 1000) / 10).toFixed(1) + "%";
}

/* ======================================================
   乱数
   ====================================================== */

function uniform() {
    const a = new Uint32Array(1);
    crypto.getRandomValues(a);
    return (a[0] + 0.5) / 4294967296;
}

/* 速さが要る1万回のほうは Math.random を使う */
let rand = Math.random;

function gauss() {
    const u = rand() || 1e-12;
    const v = rand();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
}

/* n 枚のうち確率 p で当たる枚数。
   当たりが少ないときは「次に当たるまでの枚数」を飛ばしながら数え、多いときは正規分布で近づける */
function binom(n, p) {
    if (n <= 0 || p <= 0) return 0;
    if (p >= 1) return n;
    if (p > 0.5) return n - binom(n, 1 - p);
    const mean = n * p;
    if (mean < 40) {
        const lq = Math.log1p(-p);
        let pos = 0;
        let k = 0;
        for (;;) {
            pos += Math.floor(Math.log(rand() || 1e-300) / lq) + 1;
            if (pos > n) return k;
            k++;
        }
    }
    const k = Math.round(mean + Math.sqrt(mean * (1 - p)) * gauss());
    return Math.max(0, Math.min(n, k));
}

/* 全部で all 枚、そのうち当たりが win 枚あるくじから n 枚買ったときの、当たった枚数。
   当たりが少なければ1枚ずつ（i 枚目の当たりが手元にある確率は、残りの買う枚数 ÷ 残りの枚数）、
   多ければ正規分布で近づける。全部買えば、当たりは全部手元にある */
function hyper(all, win, n) {
    if (n >= all) return win;
    if (win <= 2000) {
        let k = 0;
        for (let i = 0; i < win; i++) {
            if (rand() * (all - i) < n - k) k++;
        }
        return k;
    }
    const p = win / all;
    const mean = n * p;
    if (mean < 40) return binom(n, p);
    const sd = Math.sqrt(mean * (1 - p) * (all - n) / (all - 1));
    return Math.max(0, Math.min(win, n, Math.round(mean + sd * gauss())));
}

/* 1回分の抽せん。等級ごとの当たった数を返す */
function drawOnce(lot, tiers, n, renban) {
    const hits = tiers.map(() => 0);

    if (lot.type === "jumbo") {
        const first = tiers.findIndex((t) => t.kind === "first");
        tiers.forEach((t, i) => {
            if (t.kind === "last1") {
                /* 10枚ごとに1枚は必ず当たる。端数の分だけ運 */
                hits[i] = Math.floor(n / 10) + binom(n % 10, 0.1);
            } else if (t.kind === "zenko" && renban && first >= 0) {
                hits[i] = -1;       // 1等が決まってから
            } else if (t.kind === "first" && renban) {
                hits[i] = -2;       // 前後賞といっしょに決める
            } else {
                hits[i] = t.all ? hyper(t.all, t.win, n) : binom(n, t.p);
            }
        });
        const z = hits.indexOf(-1);
        if (z >= 0) {
            /* 連番：1等が当たれば前後賞も手元にある（下1桁が0か9なら片方だけで、もう片方は隣の10枚）。
               1等が隣の10枚にあって、前後賞だけ当たることもある。期待値はバラと同じで、全部買えば全部当たる */
            const t = tiers[first];
            const q = Math.min(1, n / t.all);
            let k1 = 0;
            let kz = 0;
            let left = n;
            for (let i = 0; i < t.win; i++) {
                const edge = rand() < 0.2;
                if (rand() * (t.all - i) < left) {
                    k1++;
                    left--;
                    kz += edge ? 1 + (rand() < q ? 1 : 0) : 2;
                } else if (edge && rand() < q) {
                    kz++;
                }
            }
            hits[first] = k1;
            hits[z] = kz;
        } else if (first >= 0 && hits[first] === -2) {
            hits[first] = hyper(tiers[first].all, tiers[first].win, n);
        }
        return hits;
    }

    /* 数字選択式：1口が当たるのは1つの等級だけ */
    let rest = n;
    let pRest = 1;
    tiers.forEach((t, i) => {
        if (rest <= 0 || pRest <= 0) return;
        const k = binom(rest, Math.min(1, t.p / pRest));
        hits[i] = k;
        rest -= k;
        pRest -= t.p;
    });
    return hits;
}

/* n 枚で、その等級が1つ以上当たる確率 */
function atLeastOne(t, n) {
    if (t.kind === "last1") return n >= 10 ? 1 : -Math.expm1(n * Math.log1p(-0.1));
    if (t.all) {
        /* 全部で all 枚の中から買う：外れだけを n 枚引く確率を、当たりの1枚ずつについて掛ける */
        if (n > t.all - t.win) return 1;
        if (t.win <= 100000) {
            let lg = 0;
            for (let i = 0; i < t.win; i++) lg += Math.log1p(-n / (t.all - i));
            return -Math.expm1(lg);
        }
    }
    return -Math.expm1(n * Math.log1p(-Math.min(t.p, 1 - 1e-15)));
}

/* ======================================================
   画面
   ====================================================== */

const $ = (id) => document.getElementById(id);
const sel = $("lottery");
const countEl = $("count");

let custom = {
    id: CUSTOM_ID, type: "pick", name: "自分で入力", note: "当せん金と確率を自分で入力",
    price: 300,
    tiers: tiersOf(LOTTERIES[0]).map((t) => ({ name: t.name, prize: t.prize, p: t.p, kind: "" }))
};

function current() {
    return sel.value === CUSTOM_ID ? custom : LOTTERIES.find((l) => l.id === sel.value) || LOTTERIES[0];
}

function unitWord(lot) {
    return lot.type === "jumbo" || lot.id === CUSTOM_ID ? "枚" : "口";
}

function buildSelect() {
    const groups = {};
    for (const l of LOTTERIES) {
        if (!groups[l.group]) {
            groups[l.group] = document.createElement("optgroup");
            groups[l.group].label = l.group;
            sel.appendChild(groups[l.group]);
        }
        groups[l.group].appendChild(new Option(l.name, l.id));
    }
    /* 「自分で入力」は宝くじシミュレーターだけ（年末ジャンボのページなど、宝くじを決めたページには出さない） */
    if (!Array.isArray(window.TK_ONLY)) {
        const og = document.createElement("optgroup");
        og.label = "そのほか";
        og.appendChild(new Option("自分で入力", CUSTOM_ID));
        sel.appendChild(og);
    }

    const src = $("copySource");
    for (const l of LOTTERIES) src.appendChild(new Option(l.name, l.id));
}

function count() {
    const v = Math.floor(Number(countEl.value));
    return Math.max(1, Math.min(maxOf(current()), Number.isFinite(v) ? v : 1));
}

function theoryRate(lot) {
    return tiersOf(lot).reduce((s, t) => s + t.prize * t.p, 0) / lot.price;
}

function syncForm() {
    const lot = current();
    const word = unitWord(lot);
    $("countUnit").textContent = word;
    $("cost").textContent = "＝ " + yen(count() * lot.price);
    const limit = $("countLimit");
    const max = maxOf(lot);
    countEl.max = max;
    const over = Number(countEl.value) > max;
    const whole = lot.units ? "全部で" : "";
    limit.textContent = over
        ? `${whole}${bigNum(max)}${word}より多くは買えません。${bigNum(max)}${word}（${yen(max * lot.price)}）で計算します。`
        : lot.units
            ? `1〜${bigNum(max)}${word}（発行枚数の全部。${lot.units}ユニット・${yen(max * lot.price)}）まで買えます。`
            : `1〜${bigNum(max)}${word}（${yen(max * lot.price)}）まで買えます。`;
    limit.classList.toggle("over", over);
    $("lotteryMeta").textContent = `${lot.note}・1${word} ${comma(lot.price)}円`;

    const jumbo = lot.type === "jumbo";
    $("howLabel").hidden = !jumbo;
    $("howBox").hidden = !jumbo;
    const renban = document.querySelector('input[name="how"]:checked').value === "renban";
    $("howNote").textContent = renban
        ? "10枚続きの番号。1等が当たると前後賞もいっしょに当たります。"
        : "番号が続かない10枚。前後賞は1等と別々に当たるかどうかが決まります。";

    $("tiersEdit").hidden = lot.id !== CUSTOM_ID;

    const quick = $("quick");
    quick.innerHTML = "";
    const steps = jumbo ? [10, 30, 100, 300, 1000, 10000, 100000, 1000000, lot.unit, max] : [1, 5, 10, 100, 1000, 10000, 100000, 1000000, max];
    for (const s of steps) {
        const b = document.createElement("button");
        b.type = "button";
        const head = s === max ? (jumbo ? "全部 " : "最大 ") : jumbo && s === lot.unit ? "1ユニット " : "";
        b.textContent = `${head}${bigNum(s)}${word}（${yen(s * lot.price)}）`;
        b.addEventListener("click", () => {
            countEl.value = s;
            syncForm();
            run();
        });
        quick.appendChild(b);
    }

    $("theory").textContent = `理論上の回収率 ${rateText(theoryRate(lot))}`;
}

/* ---------- 自分で入力 ---------- */

function renderEdit() {
    const body = $("editRows");
    body.innerHTML = "";
    custom.tiers.forEach((t, i) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td><input type="text" class="name" aria-label="等級"></td>
            <td><input type="number" class="prize" min="0" step="1" aria-label="当せん金"></td>
            <td><input type="number" class="odds" min="1" step="any" aria-label="確率（◯分の1）"></td>
            <td><button type="button" class="row-del" aria-label="この等級を消す">消す</button></td>`;
        const [nm, pz, od] = tr.querySelectorAll("input");
        nm.value = t.name;
        pz.value = t.prize;
        od.value = t.p > 0 ? +(1 / t.p).toPrecision(10) : "";
        nm.addEventListener("input", () => { t.name = nm.value; saveCustom(); });
        pz.addEventListener("input", () => { t.prize = Math.max(0, Number(pz.value) || 0); saveCustom(); syncForm(); });
        od.addEventListener("input", () => {
            const x = Number(od.value);
            t.p = x >= 1 ? 1 / x : 0;
            saveCustom();
            syncForm();
        });
        tr.querySelector(".row-del").addEventListener("click", () => {
            custom.tiers.splice(i, 1);
            saveCustom();
            renderEdit();
            syncForm();
        });
        body.appendChild(tr);
    });
    $("customPrice").value = custom.price;
}

function saveCustom() {
    try {
        localStorage.setItem(STORE, JSON.stringify({ price: custom.price, tiers: custom.tiers }));
    } catch (e) { /* 何もしない */ }
}

function loadCustom() {
    try {
        const s = JSON.parse(localStorage.getItem(STORE) || "null");
        if (s && Array.isArray(s.tiers)) {
            custom.price = Math.max(1, Number(s.price) || 300);
            custom.tiers = s.tiers.map((t) => ({ name: String(t.name || ""), prize: Number(t.prize) || 0, p: Number(t.p) || 0, kind: "" }));
        }
    } catch (e) { /* 何もしない */ }
}

$("addRow").addEventListener("click", () => {
    custom.tiers.push({ name: `${custom.tiers.length + 1}等`, prize: 1000, p: 0.01, kind: "" });
    saveCustom();
    renderEdit();
    syncForm();
});

$("customPrice").addEventListener("input", () => {
    custom.price = Math.max(1, Math.floor(Number($("customPrice").value)) || 1);
    saveCustom();
    syncForm();
});

/* ほかの宝くじの数字を読み込む。自分で入力は等級ごとに別々の確率で扱うので、
   前後賞は1等と同じ確率の2倍、下1桁の等級は10分の1にする */
$("copyFrom").addEventListener("click", () => {
    const lot = LOTTERIES.find((l) => l.id === $("copySource").value);
    if (!lot) return;
    custom.price = lot.price;
    custom.tiers = tiersOf(lot).map((t) => ({ name: t.name, prize: t.prize, p: t.p, kind: "" }));
    saveCustom();
    renderEdit();
    syncForm();
});

/* ---------- 抽せん ---------- */

let shareBox = null;
let shareText = "", shareCard = null;

function run() {
    const lot = current();
    const tiers = tiersOf(lot).filter((t) => t.p > 0);
    if (!tiers.length) return;

    const n = count();
    countEl.value = n;
    const word = unitWord(lot);
    const renban = lot.type === "jumbo" && document.querySelector('input[name="how"]:checked').value === "renban";
    const cost = n * lot.price;

    /* 1回分は暗号の乱数で */
    rand = uniform;
    const hits = drawOnce(lot, tiers, n, renban);
    rand = Math.random;

    const win = hits.reduce((s, k, i) => s + k * tiers[i].prize, 0);
    const net = win - cost;
    const how = lot.type === "jumbo" ? (renban ? "連番で" : "バラで") : "";

    $("resultTitle").textContent = `${lot.name}を${how}${comma(n)}${word}買った結果`;
    $("sCost").textContent = yen(cost);
    $("sWin").textContent = yen(win);
    const netEl = $("sNet");
    netEl.textContent = signedYen(net);
    netEl.className = "v " + (net > 0 ? "plus" : net < 0 ? "minus" : "");
    $("sRate").textContent = rateText(win / cost);

    const rows = $("tierRows");
    rows.innerHTML = "";
    let none = 1;
    tiers.forEach((t, i) => {
        const tr = document.createElement("tr");
        if (hits[i] > 0) tr.className = "hit";
        const one = atLeastOne(t, n);
        if (t.kind !== "zenko") none *= 1 - one;
        const cells = [t.name, yen(t.prize), t.kind === "last1" ? "10分の1" : odds(t.p), comma(hits[i]) + word, yen(hits[i] * t.prize), pct(one)];
        for (const c of cells) {
            const td = document.createElement("td");
            td.textContent = c;
            tr.appendChild(td);
        }
        rows.appendChild(tr);
    });
    $("totalHits").textContent = comma(hits.reduce((s, k) => s + k, 0)) + word;
    $("totalWin").textContent = yen(win);
    $("anyHit").textContent = pct(1 - none);

    const notes = [];
    if (lot.type === "jumbo") notes.push("下1桁の等級は10枚ごとに1枚必ず当たります。");
    notes.push("「1つ以上当たる確率」は、" + comma(n) + word + "買ったときにその等級が1つ以上当たる確率です。");
    $("tierNote").textContent = notes.join("");

    runMany(lot, tiers, n, renban, cost);

    $("result").hidden = false;

    /* 結果の数字の下に、小さくページのURLを入れる（スクリーンショットで共有されたとき、どこのサイトか分かるように） */
    const stats = document.querySelector("#result .stats");
    if (stats && !document.getElementById("tkUrl")) {
        const u = document.createElement("p");
        u.id = "tkUrl";
        u.style.cssText = "margin:6px 0 0;text-align:right;font-size:12px;letter-spacing:.02em";
        u.textContent = "tooldock.github.io" + location.pathname;
        stats.insertAdjacentElement("afterend", u);
    }

    /* 共有の文章 */
    const won = tiers.map((t, i) => (hits[i] > 0 ? `${t.name}×${comma(hits[i])}` : "")).filter(Boolean);
    const kind = lot.type === "jumbo" ? "ticket" : lot.id.startsWith("numbers") ? "reels" : lot.id === "bingo5" ? "bingo" : lot.id === CUSTOM_ID ? "ticket" : "balls";
    const top = tiers.findIndex((t, i) => hits[i] > 0);
    shareCard = {
        art: kind, id: lot.id, name: lot.id === CUSTOM_ID ? "オリジナル宝くじ" : lot.name, how, n, word, win, cost, net,
        wins: won.length ? `${won.slice(0, 3).join("、")}${won.length > 3 ? " ほか" : ""}` : "",
        lines: top < 0 ? 0 : Number((tiers[top].name.match(/(\d)ライン/) || [])[1]) || 0
    };
    shareText = `🎫 ${lot.name}を${how}${comma(n)}${word}（${yen(cost)}）買ってみた結果\n`
        + `当せん：${won.length ? won.join("、") : "なし"}\n`
        + `当せん金 ${yen(win)}／収支 ${signedYen(net)}（回収率 ${rateText(win / cost)}）\n`
        + (lot.id.startsWith("nenmatsu") ? "#年末ジャンボ #年末ジャンボシミュレーター"
            : lot.id.startsWith("valentine") ? "#バレンタインジャンボ #宝くじシミュレーター" : "#宝くじシミュレーター");
    if (window.TDShare) {
        /* 結果の数字のすぐ下に出す（表の下だと、スマホでは見つけてもらえない） */
        if (!shareBox) shareBox = TDShare.attach($("tkUrl") || $("tierNote"), () => shareText, { image: () => shareCard });
        shareBox.update();
    }
}

/* 同じ買い方を1万回くり返す */
function runMany(lot, tiers, n, renban, cost) {
    const rates = new Float64Array(RUNS);
    let plus = 0;
    let sum = 0;
    let best = -Infinity;
    let firstRuns = 0;
    const firstIdx = 0;

    for (let r = 0; r < RUNS; r++) {
        const h = drawOnce(lot, tiers, n, renban);
        let w = 0;
        for (let i = 0; i < h.length; i++) w += h[i] * tiers[i].prize;
        rates[r] = w / cost;
        sum += w;
        if (w > cost) plus++;
        if (w > best) best = w;
        if (h[firstIdx] > 0) firstRuns++;
    }

    const sorted = Array.from(rates).sort((a, b) => a - b);
    const median = sorted[Math.floor(RUNS / 2)] * cost - cost;
    const word = unitWord(lot);

    $("manyTitle").textContent = `同じ買い方を${comma(RUNS)}回くり返したら`;
    $("manyLead").textContent = `${comma(n)}${word}（${yen(cost)}）を${comma(RUNS)}回買ったことにして数えました。`
        + `${tiers[firstIdx].name}が当たったのは${comma(firstRuns)}回です。`;

    const plusEl = $("mPlus");
    plusEl.textContent = pct(plus / RUNS);
    const medEl = $("mMedian");
    medEl.textContent = signedYen(median);
    medEl.className = "v " + (median > 0 ? "plus" : median < 0 ? "minus" : "");
    $("mMean").textContent = rateText(sum / RUNS / cost);
    const bestNet = best - cost;
    const bestEl = $("mBest");
    bestEl.textContent = signedYen(bestNet);
    bestEl.className = "v " + (bestNet > 0 ? "plus" : bestNet < 0 ? "minus" : "");

    /* 回収率の分かれ方 */
    const bins = [
        [0, 0.2, "回収率 0〜20%"],
        [0.2, 0.4, "20〜40%"],
        [0.4, 0.6, "40〜60%"],
        [0.6, 0.8, "60〜80%"],
        [0.8, 1, "80〜100%"],
        [1, 2, "100〜200%（黒字）"],
        [2, 10, "200〜1000%（黒字）"],
        [10, Infinity, "1000%以上（黒字）"]
    ];
    const dist = $("dist");
    dist.innerHTML = "";
    for (const [lo, hi, label] of bins) {
        let c = 0;
        for (const v of sorted) {
            /* 黒字は「当せん金が買った金額より多い」。ちょうど100%は「80〜100%」に入れる */
            if (lo === 1 ? v > 1 && v < hi : hi === 1 ? v >= lo && v <= 1 : v >= lo && v < hi) c++;
        }
        const li = document.createElement("li");
        if (lo >= 1) li.className = "gain";
        const share = c / RUNS;
        li.innerHTML = `<span></span><span class="bar"><i></i></span><span class="pct"></span>`;
        li.children[0].textContent = label;
        li.querySelector("i").style.width = (share * 100).toFixed(2) + "%";
        li.children[2].textContent = pct(share);
        dist.appendChild(li);
    }

    $("manyNote").textContent = `「収支の真ん中」は、${comma(RUNS)}回を収支の順に並べたときのちょうど真ん中の回の収支です。`
        + `理論上の回収率は${rateText(theoryRate(lot))}です。`;
}

/* ---------- はじめ ---------- */

buildSelect();
loadCustom();
renderEdit();

sel.addEventListener("change", () => {
    syncForm();
    if (!$("result").hidden) run();
});
countEl.addEventListener("input", syncForm);
countEl.addEventListener("keydown", (e) => { if (e.key === "Enter") run(); });
document.querySelectorAll('input[name="how"]').forEach((r) => r.addEventListener("change", () => {
    syncForm();
    if (!$("result").hidden) run();
}));
$("draw").addEventListener("click", run);

/* 収録している宝くじの表 */
(() => {
    const body = document.querySelector("#guideTable tbody");
    if (!body) return;
    for (const l of LOTTERIES) {
        const t = tiersOf(l)[0];
        const tr = document.createElement("tr");
        const issued = l.units ? `${bigNum(l.unit * l.units)}枚（${l.units}ユニット）` : "決まりなし";
        const cells = [l.name, yen(t.prize), odds(t.p), yen(l.price), issued, rateText(theoryRate(l))];
        cells.forEach((c, i) => {
            const td = document.createElement("td");
            td.textContent = c;
            if (i) td.className = "num";
            tr.appendChild(td);
        });
        body.appendChild(tr);
    }
})();

syncForm();
