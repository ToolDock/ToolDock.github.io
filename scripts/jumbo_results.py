"""年末ジャンボの当せん番号を、nenmatsu-jumbo/results-2026.json から
check.js（照合用）と index.html（当せん番号の表。Google も読める）に書き込む。

抽せんの日にやること：
  1. python3 scripts/jumbo_fetch.py で報道の記事から読み取って results-2026.json に入れる（2社以上で一致したときだけ書く。手で入れるときは書き方は check.js の先頭の説明と同じ）
     例：{"nenmatsu": [{"name": "1等", "prize": 700000000, "wins": [{"k": "07", "b": "103734"}]}, ...], "mini": [...]}
  2. python3 scripts/jumbo_results.py
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "nenmatsu-jumbo"
KINDS = {"nenmatsu": "年末ジャンボ（第1134回）", "mini": "年末ジャンボミニ（第1135回）"}


def yen(n):
    oku, man, r = n // 10**8, n % 10**8 // 10**4, n % 10**4
    s = (f"{oku:,}億" if oku else "") + (f"{man:,}万" if man else "") + (f"{r:,}" if r else "")
    return (s or "0") + "円"


def win_text(w):
    b = str(w["b"])
    if "k" in w:
        kumi = f'{w["k"]}組 '
    elif "k1" in w:
        kumi = f'下1けたが{w["k1"]}の組 '
    else:
        kumi = "各組共通 "
    num = f"{b}番" if len(b) >= 6 else f"下{len(b)}けた {b}番"
    return kumi + num


def table(kind, tiers):
    first = next((t for t in tiers if t["name"] == "1等"), {"wins": []})
    rows = []
    for t in tiers:
        if t.get("zenko"):
            ws = []
            for w in first["wins"]:
                b = int(w["b"])
                for x in (b - 1, b + 1):
                    if 100000 <= x <= 199999:
                        ws.append(win_text({**w, "b": str(x)}))
            ban = "<br>".join(ws) + "<br><small>（1等の前後の番号）</small>"
        elif t.get("kumichigai"):
            ban = "<br>".join(f'各組共通 {w["b"]}番' for w in first["wins"]) + "<br><small>（1等と番号が同じで、組だけ違うもの）</small>"
        else:
            ban = "<br>".join(win_text(w) for w in t["wins"])
        rows.append(f'<tr><td class="num">{t["name"]}</td><td class="num">{yen(t["prize"])}</td><td class="ban">{ban}</td></tr>')
    return (f'    <h3>{KINDS[kind]}の当せん番号</h3>\n'
            f'    <div class="table-scroll"><table class="res-table">\n'
            f'    <thead><tr><th>等級</th><th>当せん金</th><th>当せん番号</th></tr></thead>\n'
            f'    <tbody>\n    ' + "\n    ".join(rows) + '\n    </tbody></table></div>\n')


def main():
    data = json.loads((DIR / "results-2026.json").read_text(encoding="utf-8"))
    js = DIR / "check.js"
    s = js.read_text(encoding="utf-8")
    block = "const JUMBO_RESULTS = " + json.dumps({k: data.get(k) for k in KINDS}, ensure_ascii=False, indent=4) + ";"
    s = re.sub(r"(/\* RESULTS-BEGIN.*?\*/\n).*?(\n/\* RESULTS-END \*/)", lambda m: m.group(1) + block + m.group(2), s, flags=re.S)
    js.write_text(s, encoding="utf-8")

    html = DIR / "index.html"
    t = html.read_text(encoding="utf-8")
    body = "".join(table(k, data[k]) for k in KINDS if data.get(k))
    t = re.sub(r"(<!-- JUMBO-RESULTS.*?-->\n).*?(    <!-- /JUMBO-RESULTS -->)", lambda m: m.group(1) + body + m.group(2), t, flags=re.S)
    before = "<strong>買った券の当せん番号を確かめる（12月31日の抽せん後）</strong>"
    after = "<strong>年末ジャンボ2026の当せん番号が出ました。買った券を確かめる</strong>"
    t = t.replace(before, after) if body else t.replace(after, before)
    html.write_text(t, encoding="utf-8")
    print("書き込み：", ", ".join(k for k in KINDS if data.get(k)) or "（まだ番号なし）")


if __name__ == "__main__":
    main()
