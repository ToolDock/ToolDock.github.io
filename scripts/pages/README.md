# ページの作成スクリプト

いくつかのツールのページ（`<id>/index.html`）は、ここのスクリプトから作っています。
ページを直すときは、HTMLを直接書き換えずに、ここのスクリプトを直して作り直してください
（HTMLだけ直すと、次にスクリプトを動かしたときに元に戻ります）。

    python3 scripts/pages/p_otoshi.py      # リポジトリの一番上で動かす
    python3 scripts/static_html.py         # OGP・パンくず・関連ツールを書き込む
    python3 scripts/season_links.py        # 年末年始・宝くじのページの「あわせて使いたい」

- `mkpage.py`：ページの入れ物（head・広告・共通のCSS）。各スクリプトが `make()` を使う
- `p_loto.py`：ロト7・ロト6・ナンバーズ・ビンゴ5の4ページ（`loto_meta.json` も書く）

| スクリプト | ページ |
|---|---|
| p_ehou.py | /ehou/ |
| p_gacha.py | /gacha/ |
| p_hatsuyume.py | /hatsuyume/ |
| p_huffman.py | /huffman/ |
| p_kaki.py | /kakizome/ |
| p_kaomoji.py・kaomoji_moods.py | /kaomoji/ と /kaomoji-okoru/ など気持ち別の8ページ（一覧のデータは scripts/kaomoji/collect.py が作る） |
| p_kanji.py | /kotoshi-kanji/ |
| p_klist.py | （直接は動かさない。p_tokunou.py が中身を読み込んで使う） |
| p_loto.py | /loto7/ /loto6/ /numbers/ /bingo5/ |
| p_lz.py | /lz/ |
| p_mosaic.py | /mosaic/ |
| p_mylife.py | /mylife/ |
| p_choshi.py | /mylife-choshi/ |
| p_hon.py | /mylife-hon/ |
| p_mvp.py | /mylife-mvp/ |
| p_nenga.py | /nenga-kuji/ |
| p_nobi.py | /mylife-nobi/ |
| p_nokori.py | /nokori/ |
| p_kuji.py | /draft-kuji/（画像は scripts/kuji/ で作る） |
| p_byo.py | /10byo/（ぴったり10秒チャレンジ） |
| p_sekigae.py | /sekigae/（席替えメーカー） |
| p_baken.py | /baken-tensu/（馬券の点数計算と馬券の画像） |
| p_odds.py | /odds/ |
| p_otoshi.py | /otoshidama/ |
| p_tanabata.py | /eikan-tanabata/ |
| p_tokunou.py | /kintoku-list/（特殊能力一覧。データは tokuno.json） |
| p_tsukai.py | /tsukaikiri/ |
| p_yaku.py | /yakudoshi/ |

ここに無いページ（初期のツールなど）は、HTMLを直接書き換えて作っています。
