cd "$(dirname "$0")"
v/bin/python sc.py seqw fr/w 600 1170 20
v/bin/python sc.py seql fr/l 600 1170 20
v/bin/python sc.py take fr/t 600 1170 20
v/bin/python sc.py spr fr/spr.png 420 520 40
mkdir -p fr2
v/bin/python sc.py hole fr2/hole.png 600 1170 24
v/bin/python sc.py fly fr2/f 600 1170 16
# 箱・近づく場面・穴の画像と、ぼかした封筒 sprb を webp にする： node webp.js
# ページでは f04 を box、f05〜f11 を f00〜f06 として使う（f00〜f03 はふたが反射で白く見えるので使わない）
# ページの上の横長の写真（wide.webp）： v/bin/python sc.py wide fr2/wide.png 1280 720 28
