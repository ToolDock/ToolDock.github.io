#!/usr/bin/env python3
"""年末ジャンボ・ミニの当せん番号を、報道の記事から読み取って突き合わせる（全部の等級が2社以上で一致したときだけ書く）。

使い方: python3 scripts/jumbo_fetch.py <年> <記事のURLかファイル> <記事のURLかファイル> [...] [--write]
  --write を付けると nenmatsu-jumbo/results-<年>.json に書く。そのあと python3 scripts/jumbo_results.py。
記事は抽せんの日の 12:55〜13:00 ごろに出る（2025年）。全部の等級とミニを1本の記事に載せるのは、オリコン（www.oricon.co.jp）と
琉球新報（ryukyushimpo.jp）。福井新聞（www.fukuishimbun.co.jp）と新潟日報（www.niigata-nippo.co.jp）は、本体とミニが別の記事。
宝くじ公式サイトの案内先のみずほ銀行は、自動での閲覧を断っているので使わない。
"""
import html, json, re, sys, unicodedata, urllib.request
from pathlib import Path

OKU, MAN = 10**8, 10**4
TIERS = {
    "nenmatsu": [("1等", 7 * OKU), ("1等の前後賞", 15000 * MAN), ("1等の組違い賞", 10 * MAN), ("2等", OKU), ("3等", 1000 * MAN), ("4等", 100 * MAN), ("5等", MAN), ("6等", 3000), ("7等", 300)],
    "mini": [("1等", 3000 * MAN), ("1等の前後賞", 1000 * MAN), ("2等", 100 * MAN), ("3等", 3 * MAN), ("4等", MAN), ("5等", 3000), ("6等", 300)],
}


def text(src):
    b = urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read() if src.startswith("http") else Path(src).read_bytes()
    s = b.decode("cp932" if b"shift_jis" in b[:3000].lower() else "utf-8", "ignore")
    s = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"</(p|div|td|tr|li|h\d|dt|dd)>|<br[^>]*>", "\n", s)
    return unicodedata.normalize("NFKC", html.unescape(re.sub(r"<[^>]+>", "", s)))


def money(s):
    m = re.search(r"(?:(\d+)億)?(?:([\d,]+)万)?([\d,]+)?円", s)
    n = lambda x: int(x.replace(",", "")) if x else 0
    return n(m[1]) * OKU + n(m[2]) * MAN + n(m[3]) if m else None


def wins(s):
    """1つの等級の文字から当たりを読む。組下1ケタ・下nケタ・組と番号"""
    s = re.sub(r"[\d億万,]+円", " ", s)
    out = [({"k1": k} if "組下1ケタ" in s else {"k": k.zfill(2)}) | {"b": b} for k, b in re.findall(r"(\d{1,3})組\s*(\d{6})(?!\d)", s)]
    for n, rest in re.findall(r"(?<!組)下(\d)ケタ((?:(?!下\dケタ).)*)", s, re.S):
        out += [{"b": b} for b in re.findall(r"(?<!\d)\d{%s}(?!\d)" % n, rest)]
    return [w for i, w in enumerate(out) if w not in out[:i]]   # 本文と一覧に同じ番号が2度出る記事がある


def read(src, year):
    raw = text(src)
    if not re.search(rf"{year}[年/-]12[月/-]31", raw):
        raise SystemExit(f"{src}: {year}年12月31日の記事ではない（前の年の記事かもしれない）")
    t = re.sub(r"下(\d|一)(?:けた|桁|ケタ)", lambda m: f"下{1 if m[1] == '一' else m[1]}ケタ", raw)
    got = {}
    # 等級の並びが始まる所（1等・前後賞・2等 が近くに続く所）を、本体・ミニの順に探す
    for m in re.finditer(r"1等[^\n]{0,20}\s*[^\n]{0,40}組\s*[^\n]{0,20}\d{6}", t):
        part = t[m.start():m.start() + 900]
        kind = "nenmatsu" if money(part[:40]) == 7 * OKU else "mini" if money(part[:40]) == 3000 * MAN else None
        if not kind or kind in got:
            continue
        last = TIERS[kind][-1][0]
        cut = [(int(x[1]), x.start()) for x in re.finditer(r"(?<![\d.])(\d)等(?!の|賞金|・)", part)]
        rows, want = {}, 1
        for i, (n, pos) in enumerate(cut):
            if n != want:
                continue
            end = next((q for a, q in cut[i + 1:] if a == n + 1), pos + 60)
            seg = part[pos:end]
            head = seg if n > 1 else re.split(r"1等の前後|前後賞", seg)[0]
            if f"{n}等" == last:
                head = "\n".join(head.split("\n")[:4])
            rows[f"{n}等"] = (money(head), wins(head))
            want += 1
        got[kind] = rows
    res = {}
    for kind, rows in got.items():
        L = []
        for name, prize in TIERS[kind]:
            if name in rows:
                p, w = rows[name]
                if p != prize or not w:
                    raise SystemExit(f"{src}: {kind} {name} が読めない（{p}円 {w}）")
                L.append({"name": name, "prize": prize, "wins": w})
            elif "前後" in name:
                L.append({"name": name, "prize": prize, "zenko": True})
            elif "組違い" in name:
                L.append({"name": name, "prize": prize, "kumichigai": True})
            else:
                raise SystemExit(f"{src}: {kind} {name} が無い")
        res[kind] = L
    return res


def main(year, *args):
    write, srcs = "--write" in args, [a for a in args if a != "--write"]
    all_ = [read(s, year) for s in srcs]
    norm = lambda L: [(x["name"], x["prize"], sorted(json.dumps(w, sort_keys=True) for w in x.get("wins", []))) for x in L]
    out = {}
    for kind in TIERS:
        have = [(s, r[kind]) for s, r in zip(srcs, all_) if kind in r]
        print(f"== {kind}：{len(have)}つの記事")
        if len(have) < 2:
            sys.exit("2つ以上の記事で確かめられない")
        for i, (name, prize, w) in enumerate(norm(have[0][1])):
            same = all(norm(r)[i] == (name, prize, w) for _, r in have)
            print("  ", name, f"{prize:,}円", " / ".join(w) or "（1等から決まる）", "" if same else "★食い違い")
        if any(norm(r) != norm(have[0][1]) for _, r in have):
            sys.exit("食い違いがあるので書かない")
        out[kind] = have[0][1]
    print("全部一致")
    if write:
        p = Path(__file__).resolve().parent.parent / f"nenmatsu-jumbo/results-{year}.json"
        p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
        print("wrote", p)


if __name__ == "__main__":
    main(*sys.argv[1:])
