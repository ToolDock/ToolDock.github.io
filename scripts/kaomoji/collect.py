#!/usr/bin/env python3
"""顔文字と絵文字を集めて、気持ち別のデータ（kaomoji/data/*.json）を作る。

使い方: python3 scripts/kaomoji/collect.py <材料のフォルダ>
材料（どれも再配布してよいと決められているもの。ほかのサイトの一覧は写さない）:
  kaomoji.jsonl.gz  npm の kaomoji-dataset（FontVibe、CC BY 4.0。ページに出どころの表示が要る）
  emoticon.tsv・categorized.tsv  google/mozc の src/data/emoticon（BSD-3-Clause）
  ja.json・derived.json  npm の cldr-annotations-full・cldr-annotations-derived-full の ja（Unicode License）
  emoji.json        npm の unicode-emoji-json の data-by-emoji.json（MIT）
  skins.json        npm の emojibase-data の ja/data.json（MIT）
"""
import collections, gzip, json, re, sys, unicodedata
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "kaomoji" / "data"
NG = re.compile("死|殺|チンコ|ﾁﾝｺ|ちんこ|まんこ|ﾏﾝｺ|セックス|ｾｯｸｽ|SEX|FUCK|エッチ|ｴｯﾁ|えっち|うんこ|ウンコ|ｳﾝｺ|ウンチ|ｳﾝﾁ|レイプ|キチガ|ｷﾁｶﾞ|ホモ|ﾎﾓ|ゲイ|レズ|変態|ヘンタイ|ﾍﾝﾀｲ|おっぱい|オッパイ|ｵｯﾊﾟｲ|パイオツ|チョン|射精|ハゲ|ﾊｹﾞ|創価|オウム|在日|池沼|乞食|荒らせ|ブス|ﾌﾞｽ|デブ|ﾃﾞﾌﾞ|ハァハァ|ﾊｧﾊｧ|パンツ|ﾊﾟﾝﾂ|勃|ヤリマン|売春|痴漢|麻薬|覚せい剤|シャブ|自爆|テロ|浣腸|カンチョ|ｶﾝﾁｮ|おなら|ｵﾅﾗ|呪|絞|靠|操你|fuk", re.I)
MOOD = {   # 置き場所 ← データの分類
    "okoru": {"angry", "dissatisfied", "table flip"}, "naku": {"sad", "cry", "hurt"}, "warau": {"happy"}, "yorokobu": {"excited", "dance"},
    "odoroku": {"surprised"}, "ayamaru": {"sorry"}, "tereru": {"shy", "love", "hug"}, "nemui": {"sleepy"}, "aisatsu": {"greeting"}, "ouen": {"sympathy", "friends"},
    "komaru": {"confused", "doubt", "shrug", "facepalm", "indifferent"}, "kowai": {"scared"}, "doya": {"cool", "wink"}, "taberu": {"food"},
    "doubutsu": {"animals", "cat", "bear", "bunny", "pig", "fish", "dog", "bird", "spider"}, "kakureru": {"hiding", "running"}, "tatakau": {"fight", "weapons"},
    "kaku": {"writing"}, "ongaku": {"music"}, "kirakira": {"sparkle", "magic", "cute", "uwu"}}
MOZC = {"SMILE": "warau", "ANGRY": "okoru", "CRY": "naku", "SWEAT": "komaru", "SURPRISE": "odoroku", "DISPLEASURE": "okoru", "OTHER": None}
# 辞書の読みから分ける（上ほど優先）
YOMI = [("okoru", "おこ いか むか ぷん むっ きれ がお ちゃぶだい"), ("naku", "なき なく かなし しくしく うるうる えーん しょぼ がっかり おる おーあーるぜっと"), ("ayamaru", "ごめん すみません おねがい どげざ ぺこ よろしく"),
        ("odoroku", "びっくり がーん えっ おどろ ぎょ"), ("tereru", "てれ ぽっ ちゅ すき らぶ はーと あい もじもじ"), ("nemui", "ねむ ねる おやすみ すや つかれ"), ("ouen", "がんば ふぁいと よしよし なでなで"),
        ("aisatsu", "ばいばい おはよ こんにち やあ のし またね"), ("doubutsu", "ねこ いぬ くま うさぎ どうぶつ さかな とり ぶた"), ("taberu", "たべ おいし かんぱい ぺろ のむ"), ("yorokobu", "ばんざい わーい やった よろこ きたー"),
        ("komaru", "あせ こま はてな ? しーん じと さあ"), ("doya", "きり どや うぃんく ぐっ"), ("kirakira", "きら"), ("warau", "にこ わら へへ えへ")]
# 辞書に無い飾りの記号（絵文字と同じ字は、色の付かない文字として入れる）
KAZARI = [("ハート", "♡♥❤❥❣❦❧ღ۵ও"), ("星", "☆★✩✪✫✬✭✮✯✰✦✧✶✴✵✷✸✹✺⋆✡⍟⁂"), ("きらきら", "✨✧₊⊹˖˚꙳❇✳❈❉❊❋"), ("花", "✿❀❁✾❃✽✻✼❊⚘ꕥ𖤣𖥧❦"), ("音符", "♪♫♬♩♭♮♯𝄞"),
          ("矢印", "→←↑↓⇒⇐⇑⇓↗↘↙↖↔↕⇔➔➜➤➢➣➥➡↩↪⟶⟵⤴⤵"), ("丸と四角", "●○◎◉◯⦿■□▪▫◆◇◈▲△▼▽▶◀◁▷"), ("天気", "☀☁☂☃☾☽⛄❄❅❆☼"), ("動物・手・そのほか", "☜☞☝☟✌☠☢☣☯♨☎✉✂✎✏✐✑✒✔✓✗✘☑☒ꔛ𓆉𓃠𓅿𓆏𓆡𓇼𓈒𓂃"),
          ("かっこ", "「」『』【】〖〗《》〈〉〔〕｛｝［］❨❩❪❫❬❭❮❯❰❱❲❳꧁꧂⎧⎫"), ("線", "─━│┃┄┅┈┉╌╍═║〰～∽⋯…‥"), ("トランプ・マス目", "♠♣♦♤♧♢♚♛♜♝♞♟♔♕♖♗♘♙"), ("丸数字", "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳❶❷❸❹❺❻❼❽❾❿"), ("ローマ数字", "ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪⅫⅰⅱⅲⅳⅴⅵⅶⅷⅸⅹ")]
FACE = re.compile(r"[(（\[{｛<＜|｜┃∥川州꒰ʕ〳⊂∈∩Uﾐミ=≡ᏊᐢლC].{1,}[)）\]}｝>＞|｜┃∥川州꒱ʔ〵⊃∋∩Uﾐミ=≡Ꮛᐢლ]|[ಠಥ눈ᴗωДД皿益﹏▽∇_＿ロ口`｀´]|[oO0]rz|[mｍ][_＿]")
KANA = re.compile(r"[ぁ-んァ-ヶ一-龥ｦ-ﾟーa-zA-Z]{2,}")


def key(s):
    """全角と半角・空白の違いだけのものを同じとみなす"""
    return re.sub(r"[\s\u3000]", "", unicodedata.normalize("NFKC", s)).lower()


def serif(s):
    """顔のほかにセリフや効果音が付いているか"""
    t = re.sub(r"[(（].*?[)）]", " ", s)
    t = re.sub(r"[川州彡益皿口ノヽﾉﾍヘへシｼミﾐつっづゞヾｿソーｰ一二三∑人艸Σεзωд]", " ", t)          # 手や動きに使う字
    t = re.sub(r"(?<![a-zA-Z])(?:[a-zA-Z]|mm|[oO0]rz|OTL|OTZ|[oO]{2}|[zZ]{2,}|[uU]{2}|[dbqp]{2})(?![a-zA-Z])", " ", t)
    return bool(KANA.search(t) or re.search(r"[ぁ-んァ-ヶｦ-ﾝ]{3,}", re.sub(r"[ノヽﾉﾍヘへシｼミﾐつっ]", " ", s)))


OKO = re.compile(r"""[#＃♯💢╬ﾒメ〆益皿凸Ψψ눈ಠ¬︿︹▂`｀‵゛"”]|[òÒ].*[óÓ]|へ|ﾍ|ヘ|＞.*＜|>.*<|≧.*≦|┻|┸|怒|[ぷプﾌ][んンﾟ]|[むムﾑ][っッｯかカｶ]|コラ|ｺﾗ|ゴル|ｺﾞﾙ|フン|ﾌﾝ|チッ|ﾁｯ""")


def mood_of(r):
    c = r["category"]
    for m, S in MOOD.items():
        if c in S:
            return m
    e = set(r.get("emotion") or []) | set(r.get("intent") or []) | set(r.get("subject") or [])
    for m, k in (("okoru", "angry"), ("naku", "sad"), ("ayamaru", "apology"), ("odoroku", "surprised"), ("nemui", "sleepy"), ("tereru", "love"), ("tereru", "shy"), ("komaru", "confused"), ("doubutsu", "animal"), ("taberu", "food"), ("ongaku", "music"), ("warau", "happy")):
        if k in e:
            return m
    return "hoka"


def anger(s):
    """怒りの強さ 1むっ 2ぷんぷん 3怒り 4激怒。5はちゃぶ台返し"""
    if re.search("┻|┸|┴.*┴|┬─|╩", s) and not re.search("┳◇┳|━┳━", s):
        return 5
    if re.search("益|╬.*[皿Д益]|[皿Д益].*╬|ಠ益|凸|[皿益].*[ｼｰっ]?!!|Ψ|◣|❍ʖ", s):
        return 4
    if re.search("皿|[#＃♯💢╬].*[ДдД]|[ДдД].*[#＃♯╬]|[▼■].*[ﾒメ]|[ﾒメ].*[▼■]|◥|▼", s):
        return 3
    if re.search("[#＃♯╬ﾒメ]|[｀`'‵].*[´′＇]|ε´|ω´|д´|Д´|＞.*＜|≧.*≦|>.*<", s):
        return 2
    return 1


def main(src):
    src = Path(src)
    G, drop = {}, collections.Counter()

    def add(text, mood, score, yomi=""):
        text = text.strip().strip("\u3000").strip()
        if not text or "\n" in text or "\t" in text:
            drop["形"] += 1; return
        if NG.search(text) or NG.search(unicodedata.normalize("NFKC", text)):
            drop["言葉"] += 1; return
        if len(text) > 44:
            drop["長すぎ"] += 1; return
        if not FACE.search(text):
            drop["顔でない"] += 1; return
        k = key(text)
        g = G.setdefault(k, {"t": text, "m": mood, "s": 0, "y": set(), "v": collections.Counter()})
        g["s"] += score; g["v"][mood] += score; g["y"].update(yomi.split()); g["m"] = max(g["v"], key=lambda m: (m != "hoka", g["v"][m]))

    for name in ("emoticon.tsv", "categorized.tsv"):
        for l in (src / name).read_text().split("\n")[1:]:
            c = l.split("\t")
            if len(c) < 3 or l.startswith("#"):
                continue
            y, cat = (c[1], c[2]) if name == "emoticon.tsv" else (c[2], c[1])
            m = next((m for m, ks in YOMI if any(q.startswith(k) or k in q for k in ks.split() for q in y.split())), None) or MOZC.get(cat.strip()) or "hoka"
            add(c[0], m, 40, y)
    for l in gzip.open(src / "kaomoji.jsonl.gz", "rt"):
        r = json.loads(l)
        add(r["text"], mood_of(r), 10 * len(r["sources"]) + (3 if r["tier"] == "core" else 0))
    OUT.mkdir(parents=True, exist_ok=True)
    B = collections.defaultdict(list)
    for g in G.values():
        t = g["t"]
        if g["m"] == "okoru" and anger(t) == 1 and not OKO.search(t):
            g["m"] = "komaru"                       # 怒りのしるしが無い顔は「しらける・困る」へ
        if re.search("y[-－]|[)）]y.*[~～oO。]|━・|ﾌﾟﾊ", t) and g["m"] in ("nemui", "tereru", "okoru", "ayamaru"):
            g["m"] = "hoka"                         # たばこ
        if g["m"] in ("tereru", "odoroku") and re.search("[;；ﾟ゜]|´.*｀", t) and not re.search("[♡♥❤*＊〃ω]|//|Σ|!|！|[□ロﾛДOo○]", t):
            g["m"] = "komaru"
        if re.search("m *[(（]?_ ?_[)）]? *m|[mｍ] *[(（][^)）]*[)）] *[mｍ]|[oO0]rz|OTL|OTZ|_ ?[|￣]○", t) and g["m"] in ("hoka", "komaru", "naku", "aisatsu"):
            g["m"] = "naku" if re.search("rz|OT|○", t) else "ayamaru"
        row = [t, 1 if serif(t) else 0]
        if g["m"] == "okoru":
            row.append(anger(t))
        B[g["m"]].append((-(g["s"]), row[1], abs(len(t) - 7), t, row))
    n = {}
    for m, L in B.items():
        L.sort(key=lambda x: x[:4]); n[m] = len(L)
        (OUT / f"{m}.json").write_text(json.dumps([x[4] for x in L], ensure_ascii=False, separators=(",", ":")))
    # 絵文字：[絵文字, 名前, 探す言葉, 分類, 版]。肌の色違いは末尾に付ける
    ann = {**json.loads((src / "derived.json").read_text())["annotationsDerived"]["annotations"], **json.loads((src / "ja.json").read_text())["annotations"]["annotations"]}
    get = lambda e: ann.get(e) or ann.get(e.replace("\ufe0f", "")) or {}
    skins = {x["emoji"].replace("\ufe0f", ""): [y["emoji"] for y in x.get("skins", [])] for x in json.loads((src / "skins.json").read_text()) if x.get("emoji")}
    E, seen, miss = [], set(), []
    for e, v in json.loads((src / "emoji.json").read_text()).items():
        a = get(e); nm = (a.get("tts") or [v["name"]])[0]
        if not a:
            miss.append(e)
        E.append([e, nm, " ".join(a.get("default", [])), v["group"], float(v["emoji_version"]), skins.get(e.replace("\ufe0f", ""), [])]); seen.add(e.replace("\ufe0f", ""))
    # 絵文字ではない記号（♪ ☆ → など）
    K = [[c, (a.get("tts") or [""])[0], " ".join(a.get("default", []))] for c, a in ann.items() if c.replace("\ufe0f", "") not in seen and len(c) == 1 and not "\U0001F1E6" <= c <= "\U0001F3FF" and not unicodedata.category(c).startswith(("M", "C", "Z"))]
    have = {k[0] for k in K}
    for name, chars in KAZARI:
        K += [[c, name, name] for c in chars if c not in have and not have.add(c)]
    # 飾りに使う記号を先に、お金の記号や句読点はあとに
    order = {c: i for i, c in enumerate("".join(ch for _, ch in KAZARI))}
    K.sort(key=lambda k: order.get(k[0], 9999))
    # ひらがなでも探せるように、漢字の読みを足す（yomi.json は janome で作ったもの）
    yomi = json.loads((Path(__file__).parent / "yomi.json").read_text())
    for r in E + K:
        y = [yomi[w] for w in dict.fromkeys(f"{r[1]} {r[2]}".split()) if w in yomi]
        r[2] = " ".join([r[2], *dict.fromkeys(y)]).strip()
    (OUT / "emoji.json").write_text(json.dumps(E, ensure_ascii=False, separators=(",", ":")))
    (OUT / "kigou.json").write_text(json.dumps(K, ensure_ascii=False, separators=(",", ":")))
    print("顔文字", sum(n.values()), dict(sorted(n.items(), key=lambda x: -x[1]))); print("外した", dict(drop)); print("絵文字", len(E), "色違い込み", len(E) + sum(len(x[5]) for x in E), "名前が日本語でない", miss[:20], "記号", len(K))


if __name__ == "__main__":
    main(sys.argv[1])
