#!/usr/bin/env python3
"""JRAのレースを、オッズ計算ツールの「もしも」の「過去のG1」に足す。

使い方: python3 scripts/odds_jra.py <id> '<CNAME>' <短い名前>
  例: python3 scripts/odds_jra.py arima-2026 'pw151ouS306202605081120261227Z/76' 有馬記念2026
CNAME は、そのレースの「単勝・複勝オッズ」のページのもの（www.jra.go.jp のオッズ → 開催 → レースのリンクにある）。
オッズのページは数日で消えるので、当日〜翌日のうちに動かす。
書くもの: odds/<id>.json（馬連〜三連単のオッズ）と odds/races.json（馬名・単勝・着順）。発表された払戻金と合わなければ止まる。
並びは馬番の小さい順（馬単・三連単は1着→2着→3着の順）。オッズが無い組は 0。
"""
import json, re, sys, urllib.parse, urllib.request
from itertools import combinations, permutations
from pathlib import Path


def page(cname, to="O"):
    req = urllib.request.Request(f"https://www.jra.go.jp/JRADB/access{to}.html",
                                 data=urllib.parse.urlencode({"cname": cname}).encode(), headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("cp932", "ignore")


def num(s):
    s = re.sub(r"<[^>]+>|&nbsp;|[,\s]", "", s)
    return float(s) if re.fullmatch(r"\d+(\.\d+)?", s) else 0


def rows(t):
    return [(int(a), b) for a, b in re.findall(r'<th scope="row">\s*(\d+)\s*</th>\s*<td[^>]*>(.*?)</td>', t, re.S)]


def main(rid, cname, name):
    top = page(cname)
    link = {k: re.search(r"doAction\('/JRADB/accessO\.html', ?'(%s[^']+)'" % k, top).group(1)
            for k in ("pw154", "pw155", "pw156", "pw157", "pw158")}
    od = {k: {} for k in ("uren", "wide", "utan", "fuku3", "tan3")}
    for key, code in (("uren", "pw154"), ("wide", "pw155"), ("utan", "pw156"), ("fuku3", "pw157")):
        for cap, body in re.findall(r"<caption>\s*([\d-]+)\s*</caption>(.*?)</table>", page(link[code]), re.S):
            head = tuple(map(int, cap.split("-")))
            for n, td in rows(body):
                if n in head:
                    continue
                if key == "wide":
                    m = [num(x) for x in re.findall(r'class="(?:min|max)">(.*?)</span>', td, re.S)]
                    od[key][head + (n,)] = m if len(m) == 2 else [0, 0]
                else:
                    od[key][head + (n,)] = num(td)
    s = page(link["pw158"])
    at = [m.start() for m in re.finditer(r'<table class="basic narrow-xy tan3"', s)]
    for i in at:
        a, b = map(int, re.findall(r'class="num">\s*(\d+)\s*</div>', s[:i])[-2:])
        for n, td in rows(s[i:s.index("</table>", i)]):
            if n not in (a, b):
                od["tan3"][(a, b, n)] = num(td)
    h = max(max(k) for k in od["uren"])
    H = range(1, h + 1)
    out = {"n": h}
    for key, it in (("uren", combinations(H, 2)), ("wide", combinations(H, 2)), ("utan", permutations(H, 2)),
                    ("fuku3", combinations(H, 3)), ("tan3", permutations(H, 3))):
        keys = list(it)
        miss = [k for k in keys if k not in od[key]]
        if miss or len(keys) != len(od[key]):
            sys.exit(f"{key}: {len(miss)}組が読めない {miss[:5]}")
        out[key] = [od[key][k] for k in keys]
        print(key, len(keys), "組、オッズ無し", sum(not (v[0] if key == "wide" else v) for v in out[key]))
    # 馬名・単勝（オッズのページ）と、着順・払戻金（レース結果のページ）
    tan = {int(a): (b, num(c)) for a, b, c in re.findall(
        r'<td class="num">(\d+)</td>\s*<td class="horse">.*?>([^<>]+)</a>.*?</td>\s*<td class="odds_tan">(.*?)</td>', top, re.S)}
    res = page(re.search(r"accessS\.html\?CNAME=(pw01sde[^\"']+)", top).group(1), "S")
    pos = {int(b): int(a) for a, b in re.findall(r'<td class="place">\s*(\d+)\s*</td>.*?<td class="num">\s*(\d+)\s*</td>', res, re.S)}
    horses = [[*tan.get(i, ("", 0)), pos.get(i, 0)] for i in H]
    if sorted(x[2] for x in horses if x[2])[:3] != [1, 2, 3]:
        sys.exit("同着か着順なし：手で確かめる")
    pay = re.findall(r'aria-label="([^、"]+)、([^、"]+)、([\d,]+)円', res)
    wide = {}
    for kind, nums, yen in pay:
        k, yen = tuple(map(int, re.findall(r"\d+", nums))), int(yen.replace(",", ""))
        key = {"単勝": "tan", "馬連": "uren", "ワイド": "wide", "馬単": "utan", "3連複": "fuku3", "3連単": "tan3"}.get(kind)
        if not key:
            continue
        if key == "wide":
            wide[",".join(str(x - 1) for x in sorted(k))] = yen / 100
            lo, hi = od[key][tuple(sorted(k))]
            ok = lo - .11 <= yen / 100 <= hi + .11
        else:
            v = tan[k[0]][1] if key == "tan" else od[key][k if key in ("utan", "tan3") else tuple(sorted(k))]
            ok = round(v * 100) == yen
        print(kind, nums, yen, "OK" if ok else "★合わない")
        if not ok:
            sys.exit(1)
    root = Path(__file__).resolve().parent.parent / "odds"
    (root / f"{rid}.json").write_text(json.dumps(out, separators=(",", ":")).replace(".0,", ",").replace(".0]", "]") + "\n")
    P = root / "races.json"
    L = json.loads(P.read_text())
    old = next((x for x in L if x["id"] == rid), {})
    day = re.search(r"(\d{4})年(\d+)月(\d+)日", re.sub(r"<[^>]+>", "", top))
    entry = {**old, "id": rid, "name": name, "date": "%s-%02d-%02d" % (day[1], int(day[2]), int(day[3])), "h": horses, "wide": wide}
    L = sorted([entry] + [x for x in L if x["id"] != rid], key=lambda x: x.get("date", ""), reverse=True)
    P.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in L) + "\n]\n")
    print("wrote", rid, len(horses), "頭", [x[0] for x in sorted(horses, key=lambda x: x[2] or 99)[:3]])


if __name__ == "__main__":
    main(*sys.argv[1:4])
