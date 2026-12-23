/* 文字化けツールの確かめ：サイトの文章をわざと化けさせて、元に戻るかを見る
   node scripts/test_mojibake.js [化け方の名前の一部] */
const fs = require("fs");
const M = require("../mojibake/core.js");
global.window = {}; require("../js/tool-data.js");
const S = [...window.TOOLS.flatMap(t => [t.title, t.desc, t.seoDesc]), "こんにちは", "文字化け", "お世話になっております。", "東京都渋谷区神南1-2-3", "請求書の件", "2026年12月23日（水）", "ありがとうございます！"].filter(Boolean);
const enc = new TextEncoder();
const cp = b => M.read(b, "windows-1252");
const MAKE = {
    "SJISで開いたUTF-8": s => M.read(enc.encode(s), "shift_jis"),
    "1252で開いたUTF-8": s => cp(enc.encode(s)),
    "同・見えない字が消えた": s => cp(enc.encode(s)).replace(/[\x80-\x9F\xAD]/g, "").replace(/\xA0/g, " "),
    "GBKで開いたUTF-8": s => M.read(enc.encode(s), "gbk"),
    "SJISで開いたEUC": s => M.STYLES.find(x => x.id === "kana").make(s),
    "1252で開いたSJIS": s => cp(M.write(s, "shift_jis")),
    "GBKで開いたSJIS": s => M.STYLES.find(x => x.id === "gbk2").make(s),
    "JIS": s => M.STYLES.find(x => x.id === "jis").make(s),
    "%表記": s => encodeURIComponent(s),
    "2回化け": s => cp(enc.encode(cp(enc.encode(s))))
};
const only = process.argv[2];
for (const k in MAKE) {
    if (only && !k.includes(only)) continue;
    let ok = 0, chars = 0, same = 0, exact = 0; const ng = [];
    S.forEach(s => {
        const r = M.restore(MAKE[k](s)).list[0], a = [...s], b = r ? [...r.text] : [];
        chars += a.length; let n = 0; if (a.length === b.length) n = a.filter((c, i) => c === b[i]).length;
        same += n; if (r && r.text === s) exact++; else if (ng.length < 2) ng.push(s.slice(0, 26) + " → " + (r ? r.text.slice(0, 26) + "［" + r.label + "］" : "なし"));
        ok++;
    });
    console.log(`${k}：完全に一致 ${exact}/${ok}　文字の一致 ${(same / chars * 100).toFixed(1)}%${ng.length ? "　例：" + ng.join(" ／ ") : ""}`);
}
