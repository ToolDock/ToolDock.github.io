#!/usr/bin/env python3
"""オッズ計算ツール（/odds/）の「もしも」のG1を、日程（odds/schedule.json）に合わせて自動で更新する。

.github/workflows/update-g1.yml が毎日動かす。G1の無い日は、どこにもつながずに終わる。
  - これから2日以内のG1：出走馬と発走時刻を schedule.json に入れる
  - 終わって3日以内のG1：確定オッズ・着順を取り、発表の払戻金と合えば races.json に足す（odds_jra.py・odds_nar.py）
翌日になっても結果を入れられなければ、エラーで終える（GitHubから持ち主にメールが届く）。

使い方: python3 scripts/g1_auto.py [今日の日付 2027-02-21]
"""
import datetime, json, re, subprocess, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import odds_jra, odds_nar  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PLAN, DONE, DATA = ROOT / "odds/schedule.json", ROOT / "odds/races.json", ROOT / "js/tool-data.js"
JRA = {"札幌", "函館", "福島", "新潟", "東京", "中山", "中京", "京都", "阪神", "小倉"}
JST = datetime.timezone(datetime.timedelta(hours=9))
strip = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()
norm = lambda s: re.sub(r"[\s・]", "", unicodedata.normalize("NFKC", s))
key = lambda r: norm(r.get("key") or r["name"][:-4])   # 名前の末尾の西暦を除いたもの。公式の名前と違うレースは schedule.json の key


def dump(path, rows):
    path.write_text("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in rows) + "\n]\n")


def jra_cname(r):
    """オッズの 開催選択 → レース選択 とたどって、そのG1の単勝オッズのページを探す"""
    d = r["date"].replace("-", "")
    top = odds_jra.page("pw15oli00/6D")
    for c, label in re.findall(r"'(pw15orl[^']+)'[^>]*>(.*?)</a>", top, re.S):
        if c.split("/")[0].endswith(d) and r["place"] in strip(label):
            rows = [x for x in re.findall(r"<tr>.*?</tr>", odds_jra.page(c), re.S) if re.search(r"icon_grade_s_j?g1\.", x)]
            hit = [x for x in rows if re.sub(r"[A-Z]+$", "", key(r)) in norm(strip(x))] or (rows if len(rows) == 1 else [])
            m = hit and re.search(r"'(pw151o[^']+)'", hit[0])
            if m:
                return m[1]
    return None


def nar_race(r, monthly):
    y, m, _ = r["date"].split("-")
    kind = f"?type=monthly&k_year={y}&k_month={int(m)}" if monthly else "?type=daily"
    urls = [f"https://www.keiba.go.jp/KeibaWeb/DataDownload/{k}DataDownload{kind}" for k in ("Race", "Odds")]
    T, d = odds_nar.tables(urls[0]), r["date"].replace("-", "")
    race = next((x for x in T["racelist"] if x["競馬場"] == r["place"] and x["競走年月日"] == d and x["競走種類名称"] == "重賞" and key(r) in norm(x["レース名"])), None)
    return race, T, urls


def entries(r, morning):
    if r["place"] in JRA:
        c = jra_cname(r)
        if not c:
            return False
        s = odds_jra.page(c)
        names = {int(a): b for a, b in re.findall(r'<td class="num">(\d+)</td>\s*<td class="horse">.*?>([^<>]+)</a>', s, re.S)}
        t = re.search(r"発走時刻：\s*(\d+)時(\d+)分", strip(s))
    elif not morning:
        return False   # 地方競馬の月次ファイルは1日1回までなので、朝の回だけ使う
    else:
        race, T, _ = nar_race(r, True)
        if not race:
            return False
        names = {int(x["馬番"]): x["馬名"] for x in T["horselist"] if x["馬番"] and all(x[k] == race[k] for k in ("競馬場", "競走年月日", "レース番号"))}
        t = re.match(r"(\d{1,2})(\d\d)$", race["発走時刻"])
    if len(names) < 5 or sorted(names) != list(range(1, len(names) + 1)):
        return False
    r["h"] = [names[i] for i in sorted(names)]
    if t:
        r["time"] = f"{int(t[1])}:{t[2]}"
    return True


def result(r, today):
    if r["place"] in JRA:
        c = jra_cname(r)
        if not c:
            sys.exit("JRAのオッズのページが見つからない")
        odds_jra.main(r["id"], c, r["name"])
    else:
        race, _, urls = nar_race(r, r["date"] != today)
        if not race:
            sys.exit("地方競馬の配布ファイルにレースが見つからない")
        odds_nar.main(r["id"], r["date"].replace("-", ""), r["place"], race["レース番号"], r["name"], *urls)


def main(today=None):
    now = datetime.datetime.now(JST)
    morning = bool(today) or now.hour < 12
    real = not today
    today = today or now.date().isoformat()
    day = datetime.date.fromisoformat(today)
    plan = json.loads(PLAN.read_text())
    have = {x["name"] for x in json.loads(DONE.read_text())}
    late, added, changed = [], [], False   # 終わったG1の取り直しと、そのエラーは朝の回だけ
    for r in plan:
        gap = (datetime.date.fromisoformat(r["date"]) - day).days
        if r["name"] in have or not -3 <= gap <= 2:
            continue
        if gap >= 0 and not r.get("h"):
            try:
                ok = entries(r, morning)
            except Exception as e:
                ok = False
                print("::warning::", r["name"], "出走馬：", repr(e))
            print(r["name"], "出走馬", len(r["h"]) if ok else "まだ出ていない")
            changed |= ok
        if gap < 0 and not morning:
            continue
        if gap == 0 and real and r.get("time") and now < datetime.datetime.strptime(f"{today} {r['time']}", "%Y-%m-%d %H:%M").replace(tzinfo=JST) + datetime.timedelta(minutes=20):
            continue   # まだ発走していない
        if gap <= 0:
            try:
                result(r, today)
                added.append(r)
            except (SystemExit, Exception) as e:
                print(f"::{'warning' if gap == 0 else 'error'}::{r['name']} の結果を入れられなかった：{e!r}")
                if gap < 0:
                    late.append(r["name"])
    if changed:
        dump(PLAN, plan)
    if added:
        s = DATA.read_text()
        mark = "オッズ計算ツール：「もしも」の過去のG1に"
        s = re.sub(r'  \{ date: "[^"]*", id: "odds", kind: "update", text: "' + mark + r'[^\n]*\n', "", s)   # 前の回の行と入れ替える（一覧がG1で埋まらないように）
        line = f'  {{ date: "{today}", id: "odds", kind: "update", text: "{mark}{"・".join(r["name"] for r in added)}を追加。確定オッズで、賭けた馬が来ていたらいくらになったか分かります" }},\n'
        DATA.write_text(s.replace("window.UPDATES = [\n", "window.UPDATES = [\n" + line, 1))
    if changed or added:
        for c in ("scripts/pages/p_odds.py", "scripts/build_index.py", "scripts/static_html.py"):
            subprocess.run([sys.executable, "-B", str(ROOT / c)], check=True, cwd=ROOT)
    print("変更：", "結果 " + "・".join(r["name"] for r in added) if added else "", "出走馬" if changed else "", "" if added or changed else "なし")
    if late:
        sys.exit(1)


if __name__ == "__main__":
    main(*sys.argv[1:2])
