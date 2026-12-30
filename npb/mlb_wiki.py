"""メジャーリーグを経験した選手の年度別成績を、ウィキペディア日本語版から取る（年に1回、12月に動かす）。

    python3 npb/mlb_wiki.py              # 取り直す（混んでいると 429 で待たされ、数分かかる）
    python3 npb/mlb_wiki.py --cache f.json   # 取ってある本文を使う（{ページ名: 本文}）

- npb/data/mlb_seasons.json：メジャーの年度別（選手ページの「メジャーリーグでの成績」に使う）
- npb/data/mlb_career.json：日米それぞれの通算（日米通算ランキング /nichibei/ と選手ページに使う）
- 年度別の合計がページの「MLB：○年」の行と合わないときは画面に出す。書き間違いなら FIX に正しい数字を書く
  （打席＝打数＋四球＋死球＋犠打＋犠飛 や、出塁率と照らすと、どの年が違うか分かる）
- 新しくメジャーへ行った選手は PAGES にページ名を足し、mlb_career.json の mlb_active も直す
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
UA = "ToolDock/1.0 (https://tooldock.github.io/; career totals)"
PAGES = """イチロー 松井秀喜 松井稼頭央 井口資仁 城島健司 福留孝介 岩村明憲 青木宣親 川﨑宗則 西岡剛_(内野手) 田口壮 新庄剛志 中村紀洋
田中賢介 秋山翔吾 筒香嘉智 鈴木誠也 吉田正尚 大谷翔平 村上宗隆 岡本和真 加藤豪将
野茂英雄 黒田博樹 ダルビッシュ有 田中将大 岩隈久志 松坂大輔 前田健太 菊池雄星 大家友和 伊良部秀輝 長谷川滋利 吉井理人 石井一久
佐々木主浩 上原浩治 藤川球児 斎藤隆_(野球) 岡島秀樹 五十嵐亮太 高津臣吾 木田優夫 田澤純一 和田毅 川上憲伸 井川慶 薮田安彦 福盛和男
小林雅英 大塚晶文 平野佳寿 牧田和久 山口俊 有原航平 澤村拓一 千賀滉大 藤浪晋太郎 山本由伸 今永昇太 松井裕樹 上沢直之 佐々木朗希
菅野智之 小笠原慎之介 今井達也 村上雅則 マック鈴木 建山義紀 髙橋尚成 藪恵壹 多田野数人 桑田真澄 野村貴仁 柏田貴史 村田透 高橋建""".split()

# (選手, 年, 項目): 正しい数字
FIX = {("イチロー", 2004, "h"): 262, ("福留孝介", 2009, "pa"): 603, ("鈴木誠也", 2024, "hbp"): 6, ("鈴木誠也", 2025, "hbp"): 1,
       ("大谷翔平", 2025, "so"): 187, ("青木宣親", 2012, "so"): 55, ("川﨑宗則", 2014, "hbp"): 3}

BAT = "g pa ab r h d2 d3 hr tb rbi sb cs sh sf bb ibb hbp so gdp".split()
PIT = "g gs cg sho nbb w l sv hld pct bf ip ha hr bb ibb hbp so wp bk ra er".split()
SHOW = {"bat": "g pa ab r h d2 d3 hr rbi sb cs sh sf bb hbp so".split(), "pit": "g gs cg w l sv hld outs ha hr bb hbp so ra er".split()}
TEAMS = set("""ブレーブス マーリンズ メッツ フィリーズ ナショナルズ カブス レッズ ブルワーズ パイレーツ カージナルス ダイヤモンドバックス ロッキーズ
ドジャース パドレス ジャイアンツ オリオールズ レッドソックス ヤンキース レイズ ブルージェイズ ホワイトソックス ガーディアンズ タイガース
ロイヤルズ ツインズ アストロズ エンゼルス アスレチックス マリナーズ レンジャーズ""".split())
ABBR = {"NYM": "メッツ", "NYY": "ヤンキース", "PHI": "フィリーズ", "SF": "ジャイアンツ", "LAD": "ドジャース", "SD": "パドレス", "CHC": "カブス",
        "CWS": "ホワイトソックス", "BOS": "レッドソックス", "BAL": "オリオールズ", "TEX": "レンジャーズ", "SEA": "マリナーズ", "KC": "ロイヤルズ"}
OLD = {"ガーディアンズ": (2022, "インディアンス"), "レイズ": (2008, "デビルレイズ"), "ナショナルズ": (2005, "エクスポズ")}

num = lambda x: int(re.sub(r"\D", "", x) or 0)
name_of = lambda page: re.sub(r"[ _]\(.*", "", page)


def outs(ip):
    a, _, b = ip.partition(".")
    return num(a) * 3 + int(b or 0)


def fetch():
    got = {}
    for i in range(0, len(PAGES), 40):
        cont = {}
        while True:
            q = dict(action="query", prop="revisions", rvprop="content", rvslots="main", redirects=1, format="json",
                     formatversion=2, titles="|".join(PAGES[i:i + 40]), **cont)
            for _ in range(30):
                try:
                    r = urllib.request.Request("https://ja.wikipedia.org/w/api.php", data=urllib.parse.urlencode(q).encode(),
                                               headers={"User-Agent": UA})
                    d = json.load(urllib.request.urlopen(r, timeout=60))
                    break
                except urllib.error.HTTPError as e:
                    if e.code != 429:
                        raise
                    time.sleep(int(e.headers.get("retry-after") or 20) + 3)
            else:
                sys.exit("ウィキペディアが混んでいて取れない。時間を置いてもう一度")
            for p in d["query"]["pages"]:
                if p.get("missing"):
                    print("ページが無い", p["title"])
                elif "revisions" in p:
                    got[p["title"]] = p["revisions"][0]["slots"]["main"]["content"]
            cont = d.get("continue")
            if not cont:
                break
            time.sleep(3)
    return got


def clean(x):
    return re.sub(r"\{\{(?!(?i:mlby|npby|by|fby))[^{}]*\}\}|<ref.*?</ref>|<[^>]+>|'''", "", x).strip().strip("|").strip()


def cells(row):
    """表の1行 → [(文字, rowspan, colspan)]"""
    out = []
    for line in re.split(r"\n(?=[|!])", row):
        if not line or line[0] not in "|!":
            continue
        for c in re.split(r"\|\||!!", line[1:]):
            m = re.match(r"^((?:[^\[\]{}|]|\{\{[^{}]*\}\})*)\|(?!\|)(.*)$", c, re.S)
            rs = cs = 1
            if m and "=" in m[1]:
                c = m[2]
                a, b = (re.search(k + r'="?(\d+)', m[1]) for k in ("rowspan", "colspan"))
                rs, cs = int(a[1]) if a else 1, int(b[1]) if b else 1
            out.append((clean(c), rs, cs))
    return out


def team(text, year):
    m = re.search(r"\[\[([^|\]]+)", text)
    t = re.sub(r"\s*\(.*?\)", "", m[1]).split("・")[-1] if m else ABBR.get(text, "")
    if t not in TEAMS:
        return None
    return OLD[t][1] if t in OLD and year < OLD[t][0] else t


def parse(name, w):
    seasons, career = {}, {"npb": {}, "mlb": {}}
    for m in re.finditer(r"\n=+ *(?:年度別)?(打撃|投手)成績[^\n]*=+\n(.*?\n\|\})", w, re.S):
        t = "bat" if m[1] == "打撃" else "pit"
        if t in seasons:
            continue
        keys = BAT if t == "bat" else PIT
        yy = tt = None
        yl = tl = 0
        S, tot = {}, {}
        for r in re.split(r"\n\|-[^\n]*", m[2])[1:]:
            c = cells("\n" + r.strip())
            if not c:
                continue
            if "計" in c[0][0]:                # 「'08計」：球団の列だけがまたがっていることがある
                tl -= c[0][2] == 1
                continue
            lg = re.search(r"\b(NPB|MLB)\b", c[0][0])
            if c[0][2] > 1:
                if lg and len(c) > len(keys):
                    tot[lg[1].lower()] = [x[0] for x in c[1:]]
                continue
            i = 0
            if yl <= 0:
                yy, yl, i = c[0][0], c[0][1], 1
            if tl <= 0:
                if len(c) <= i:
                    continue
                tt, tl = c[i][0], c[i][1]
                i += 1
            yl, tl = yl - 1, tl - 1
            v = [x[0] for x in c[i:]]
            y = re.search(r"(?i:mlby|npby|by2?|fby)\|(\d{4})|\b((?:19|20)\d\d)\b", yy)
            if not y or len(v) < len(keys):
                continue
            y = int(y[1] or y[2])
            tm = team(tt, y)
            if not tm:
                continue
            d = S.setdefault(y, {"y": y, "teams": []})
            if tm not in d["teams"]:
                d["teams"].append(tm)
            for a, x in zip(keys, v):
                if a != "pct":
                    a, x = ("outs", outs(x)) if a == "ip" else (a, num(x))
                    d[a] = d.get(a, 0) + x
        if not S:
            continue
        for (n, y, a), x in FIX.items():
            if n == name and y in S and a in S[y] and t == "bat":
                S[y][a] = x
        rows = [S[y] for y in sorted(S)]
        for a, x in zip(keys, tot.get("mlb", [])):
            a, x = ("outs", outs(x)) if a == "ip" else (a, num(x) if a != "pct" else 0)
            if a in SHOW[t] and x != sum(d[a] for d in rows):
                print(f"合わない {name} {t} {a}: 通算の行{x} 年度別の合計{sum(d[a] for d in rows)}")
        seasons[t] = [{k: d[k] for k in ["y", "teams"] + SHOW[t]} for d in rows]
        for lg, v in tot.items():
            d = {a: (x if a == "ip" else num(x)) for a, x in zip(keys, v)}
            career[lg][t] = {a: d[a] for a in ("g ab h hr rbi sb" if t == "bat" else "g w sv hld so ip er").split()}
    return seasons, career


def dump(path, head, players):
    body = ",\n".join(json.dumps(k, ensure_ascii=False) + ":" + json.dumps(v, ensure_ascii=False, separators=(",", ":")) for k, v in players.items())
    path.write_text("{" + head + '"players":{\n' + body + "\n}}\n", encoding="utf-8")


def main():
    text = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if sys.argv[1:2] == ["--cache"] else fetch()
    old = json.loads((DATA / "mlb_career.json").read_text(encoding="utf-8"))
    seasons, career = {}, {}
    for page in PAGES:
        w = text.get(page.replace("_", " "))
        name = name_of(page)
        if not w:
            print("本文が無い", name)
            continue
        s, c = parse(name, w)
        s = {t: L for t, L in s.items() if t == "bat" or name not in ("イチロー", "青木宣親")}   # 野手の1試合だけの登板は載せない
        if not s:
            print("年度別が読めない", name)
            continue
        seasons[name] = s
        career[name] = {lg: {t: v for t, v in c[lg].items() if t in s} for lg in c}
    year = max(d["y"] for v in seasons.values() for L in v.values() for d in L)
    dump(DATA / "mlb_seasons.json", '"_説明":"メジャーでの年度別成績。npb/mlb_wiki.py がウィキペディア日本語版から作る",\n', seasons)
    dump(DATA / "mlb_career.json", f'"_説明":"日米それぞれの通算。npb/mlb_wiki.py が作る。mlb_active（メジャー所属の現役）は手で直す",\n"year":{year},\n"mlb_active":'
         + json.dumps(old["mlb_active"], ensure_ascii=False) + ",\n", career)
    print(f"{len(seasons)}人・{year}年まで")
    ch = {k for k in old["players"] if career.get(k) != old["players"][k]}
    print("前と数字が変わった選手:", "・".join(sorted(ch)) or "なし")


if __name__ == "__main__":
    main()
