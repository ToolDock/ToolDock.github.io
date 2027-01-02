# ドラフト抽選シミュレーターの画像を撮る手順（Blender の bpy 4.5 が要る。全部で12分ほど）
# 先に node hanko.js で当たりの文字（t_win.png）を作り、scene.py を sc.py として同じ場所に置く
cd "$(dirname "$0")"; mkdir -p fr4
v/bin/python sc.py wide fr4/wide.png 1280 720 28                          # ページの上の写真
v/bin/python sc.py hole fr4/hole.png 600 1170 24                          # 穴からのぞいた所（封筒なし）
v/bin/python sc.py fly fr4/f 600 1170 16 4,5,6,7,8,9,10,11                # 箱に近づく。f04 が最初の場面
v/bin/python sc.py take fr4/t 600 1170 16                                 # 封筒から紙を出す
v/bin/python sc.py seqw fr4/w 600 1170 16; v/bin/python sc.py seql fr4/l 600 1170 16   # 紙を開く（当たり・白紙）
# 封筒だけの画像 spr・sprb は前のものを使う（v/bin/python sc.py spr fr4/spr.png 420 520 40 で撮り、余白を切る）
# node webp.js で draft-kuji/img/ へ入れる
