#!/usr/bin/env python3
"""JRA公式のオッズのページから、馬連・ワイド・馬単・三連複・三連単の確定オッズを取り、odds/arima-<年>.json に書く。

使い方: python3 scripts/odds_arima.py 2026 'pw151ouS306202605081120261227Z/76'
2つめは、そのレースの「単勝・複勝オッズ」のページの CNAME（www.jra.go.jp のオッズ → 開催 → レースのリンクにある）。
並びは馬番の小さい順（馬単・三連単は1着→2着→3着の順）。オッズが無い組は 0。
"""
import json, re, sys, urllib.parse, urllib.request
from itertools import combinations, permutations
from pathlib import Path


def page(cname):
    req = urllib.request.Request("https://www.jra.go.jp/JRADB/accessO.html",
                                 data=urllib.parse.urlencode({"cname": cname}).encode(), headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("cp932", "ignore")


def num(s):
    s = re.sub(r"<[^>]+>|&nbsp;|[,\s]", "", s)
    return float(s) if re.fullmatch(r"\d+(\.\d+)?", s) else 0


def rows(t):
    return [(int(a), b) for a, b in re.findall(r'<th scope="row">\s*(\d+)\s*</th>\s*<td[^>]*>(.*?)</td>', t, re.S)]


def main(year, cname):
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
    p = Path(__file__).resolve().parent.parent / f"odds/arima-{year}.json"
    p.write_text(json.dumps(out, separators=(",", ":")).replace(".0,", ",").replace(".0]", "]") + "\n")
    print("wrote", p, p.stat().st_size)


if __name__ == "__main__":
    main(*sys.argv[1:3])
