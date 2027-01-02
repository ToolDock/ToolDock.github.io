cd "$(dirname "$0")"
v/bin/python sc.py spr fr/spr.png 420 570 40; v/bin/python sc.py inside fr/inside.png 600 900 40
v/bin/python sc.py take fr/t 600 900 22
v/bin/python sc.py seqw fr/w 600 900 22
v/bin/python sc.py seql fr/l 600 900 22
v/bin/python sc.py box fr/box.png 600 900 48
