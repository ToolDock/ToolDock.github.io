#!/usr/bin/env python3
"""地方競馬（NAR）のレースを、オッズ計算ツールの「もしも」に足す。

公式のデータ配布（https://www.keiba.go.jp/ のデータダウンロード）だけを使う。ページそのものの自動取得は、公式が控えるよう求めている。
取得は当日ファイルが2分に1回まで、月次ファイルが1日1回まで。

使い方: python3 scripts/odds_nar.py <id> <日付 20261229> <競馬場 大井> <レース番号 9> <短い名前 東京大賞典2026> [race.zip odds.zip]
  当日のレースはそのまま動かす。過ぎた日のレースは、月別開催日程のページから落とした月次の2つのzipを渡す（オッズは2026年3月以降）。
書くもの: odds/<id>.json（馬連〜三連単のオッズ）と odds/races.json（馬名・単勝・着順）。
そのあと python3 scripts/pages/p_odds.py でページを作り直す。
"""
import csv, io, json, sys, urllib.request, zipfile
from itertools import combinations, permutations
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "odds"
URL = "https://www.keiba.go.jp/KeibaWeb/DataDownload/%sDataDownload?type=daily"


CACHE = {}


def tables(src):
    """zip の中のCSVを {種類: 行} で返す（月次のオッズは10日ごとに分かれているので、つなげる）"""
    if src not in CACHE:
        CACHE[src] = Path(src).read_bytes() if not src.startswith("http") else urllib.request.urlopen(
            urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read()
    z, out = zipfile.ZipFile(io.BytesIO(CACHE[src])), {}
    for n in z.namelist():
        out.setdefault(n.rsplit("_", 1)[-1][:-4], []).extend(csv.DictReader(io.StringIO(z.read(n).decode("utf-8-sig"))))
    return out


def main(rid, day, place, no, name, race=URL % "Race", odds=URL % "Odds"):
    me = lambda r: r["競馬場"] == place and r["競走年月日"] == day and r["レース番号"] == no
    R = tables(race)
    horses = sorted((r for r in R["horselist"] if me(r)), key=lambda r: int(r["馬番"]))
    pay = next((r for r in R["payback"] if me(r)), None)
    if not horses or not pay or not pay["単勝払戻金（円）"]:
        sys.exit("まだ払戻金が出ていない（またはレースが見つからない）")
    od = [r for r in tables(odds)["odds"] if me(r)]
    num = lambda s: float(s) if s.replace(".", "", 1).isdigit() else 0
    got = {}
    for r in od:
        k = tuple(int(r[f"番号{i}"]) for i in (1, 2, 3) if r[f"番号{i}"])
        got.setdefault(r["賭式"].translate(str.maketrans("３", "3")), {})[k] = [num(r["オッズ"]), num(r["オッズ（最大）"])]
    n = max(int(h["馬番"]) for h in horses)
    H = range(1, n + 1)
    out = {"n": n}
    for key, label, it in (("uren", "馬複", combinations(H, 2)), ("wide", "ワイド", combinations(H, 2)), ("utan", "馬単", permutations(H, 2)),
                           ("fuku3", "3連複", combinations(H, 3)), ("tan3", "3連単", permutations(H, 3))):
        G = {(k if key in ("utan", "tan3") else tuple(sorted(k))): v for k, v in got[label].items()}
        L = [G.get(k, [0, 0]) for k in it]
        out[key] = L if key == "wide" else [v[0] for v in L]
        print(key, len(L), "組、オッズ無し", sum(not v[0] for v in L))
    # 発表された払戻金と合うか
    F = lambda *k: tuple(int(pay[x]) for x in k)
    chk = [("馬複", F("馬複組番1", "馬複組番2"), pay["馬複払戻金（円）"]), ("馬単", F("馬単組番1", "馬単組番2"), pay["馬単払戻金（円）"]),
           ("3連複", F(*(f"３連複組番馬番{i}" for i in (1, 2, 3))), pay["３連複払戻金（円）"]),
           ("3連単", F(*(f"３連単組番馬番{i}" for i in (1, 2, 3))), pay["３連単払戻金（円）"]), ("単勝", F("単勝組番"), pay["単勝払戻金（円）"])]
    for label, k, yen in chk:
        o = got[label].get(k, [0])[0]
        print(label, k, f"{o}倍 払戻{yen}円", "OK" if round(o * 100) == int(yen) else "★合わない（中間オッズかもしれない。時間をおいてもう一度）")
        if round(o * 100) != int(yen):
            sys.exit(1)
    wide = {}
    for i in (1, 2, 3):
        a, b, y = pay[f"ワイド組番{i}馬番1"], pay[f"ワイド組番{i}馬番2"], pay[f"ワイド払戻金{i}（円）"]
        if y:
            wide[",".join(str(x - 1) for x in sorted((int(a), int(b))))] = int(y) / 100
    by = {int(h["馬番"]): h for h in horses}
    h = []
    for i in H:
        r = by.get(i)
        t = got["単勝"].get((i,), [0])[0]
        h.append([r["馬名"] if r else "", t, int(r["着順"]) if r and r["着順"].isdigit() else 0])
    top = sorted(x[2] for x in h if x[2])[:3]
    if top != [1, 2, 3]:
        sys.exit(f"同着か着順なし {top}：手で確かめる")
    entry = {"id": rid, "name": name, "date": f"{day[:4]}-{day[4:6]}-{day[6:]}", "h": h, "wide": wide}
    P = OUT / "races.json"
    L = json.loads(P.read_text())
    L = sorted([entry] + [x for x in L if x["id"] != rid], key=lambda x: x.get("date", ""), reverse=True)
    P.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in L) + "\n]\n")
    (OUT / f"{rid}.json").write_text(json.dumps(out, separators=(",", ":")).replace(".0,", ",").replace(".0]", "]") + "\n")
    print("wrote", rid, len(h), "頭", [x[0] for x in sorted(h, key=lambda x: x[2] or 99)[:3]])


if __name__ == "__main__":
    main(*sys.argv[1:8])
