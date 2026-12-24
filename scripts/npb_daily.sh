#!/usr/bin/env bash
# シーズン中の毎朝、Claude のクラウドの予約実行で動かす（GitHub Actions からは npb.jp に届かないため）。
# 成績を取り直して、プロ野球のページを作り直すところまで。コミット・公開は呼び出した側がする。
#   bash scripts/npb_daily.sh    # 5分ほど。リポジトリの一番上で動かす
# 終わり方：0＝変更あり（git add 済み） / 10＝変更なし / 20＝npb.jp に届かない / ほか＝途中で失敗
# 工程を変えるときは .github/workflows/update-npb.yml と両方直す
set -euo pipefail
cd "$(dirname "$0")/.."
curl -fsS -o /dev/null -m 30 --retry 2 --retry-delay 10 --retry-all-errors https://npb.jp/ || { echo "npb.jp に届かない"; exit 20; }
L=war/league.json; D=npb/data
python3 npb/build_magic.py --out magic
python3 npb/stats_store.py --data $D
python3 npb/build_league.py --data $D --out war
python3 npb/build_players.py --data $D --league $L --out player
python3 npb/build_saber.py --data $D --league $L --out saber
python3 npb/build_hensachi.py --data $D --league $L --out hensachi
python3 npb/roster_wiki.py --data $D
python3 npb/build_stamen_roster.py --data $D --league $L --out stamen/roster.json
python3 npb/build_draft.py --data $D --league $L --out draft
python3 npb/build_geneki.py --data $D --league $L --out geneki-draft
python3 npb/build_pythagorean.py --data $D --out pythagorean
python3 npb/build_milestone.py --data $D --league $L --out milestone
python3 npb/build_kings.py --data $D --out kings
python3 npb/build_standings.py --data $D --out standings
python3 scripts/static_html.py
python3 scripts/build_index.py
P="magic $L saber hensachi stamen/roster.json draft geneki-draft pythagorean milestone kings standings player $D"
# 「最終更新」の時刻だけの違いは、変更なしとみなす
if git diff --quiet -I '最終更新' -- $P && [ -z "$(git status --porcelain --untracked-files=all -- $P | grep '^??' || true)" ]; then
  echo "変更なし"; exit 10
fi
git add $P sitemap.xml sitemap.txt sitemap-tools.xml sitemap-lastmod.json js/tool-data.js index.html category/index.html
echo "変更あり"; git diff --cached --shortstat
