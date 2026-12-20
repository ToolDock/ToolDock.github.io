"""新しいツールページの入れ物を作る（OGP・パンくず・関連ツールは static_html.py があとで書き込む）"""
from pathlib import Path

BASE_CSS = '''body{ margin:0; padding:20px; font-family:"Noto Sans JP","Hiragino Kaku Gothic ProN","Hiragino Sans",Meiryo,sans-serif; background:var(--bg); color:var(--ink); line-height:1.7; }
.container{ max-width:900px; margin:0 auto; background:var(--surface); --pad:28px; padding:var(--pad); border:1px solid var(--line); }
.container + .container{ margin-top:16px; }
[hidden]{ display:none !important; }
.f label, .f .label{ display:block; font-size:.88rem; font-weight:700; margin-bottom:4px; }
.f input[type="number"], .f input[type="text"], .f select, .f textarea{ font:inherit; font-size:16px; padding:7px 9px; border:1px solid var(--line-input); border-radius:var(--r-ctl); background:#fff; box-sizing:border-box; }
.btn{ padding:10px 22px; border:0; border-radius:var(--r-ctl); background:var(--c); color:#fff; font:inherit; font-weight:700; cursor:pointer; }
.btn.sub{ background:#fff; color:var(--ink); border:1px solid var(--line-input); }
.quick{ display:flex; flex-wrap:wrap; gap:6px; margin-top:6px; }
.quick button{ padding:4px 10px; border:1px solid var(--line-input); border-radius:99px; background:#fff; font:inherit; font-size:.85rem; cursor:pointer; }
.result{ margin:18px 0 0; padding:16px; border:2px solid var(--c); background:color-mix(in srgb, var(--c) 5%, #fff); }
.big{ font-size:1.6rem; font-weight:800; margin:2px 0 6px; line-height:1.4; }
.stats{ display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:8px; margin:10px 0; }
.stat{ background:#fff; border:1px solid var(--line); padding:8px 10px; }
.stat .k{ display:block; font-size:.8rem; font-weight:700; color:#5c6470; }
.stat .v{ display:block; font-size:1.25rem; font-weight:800; }
.note{ font-size:.85rem; color:#5c6470; }
.table-scroll{ overflow-x:auto; }
.tool-article table, table.plain{ width:100%; border-collapse:collapse; font-size:.92rem; margin:8px 0 14px; }
.tool-article th, .tool-article td, table.plain th, table.plain td{ border:1px solid var(--line); padding:6px 9px; text-align:left; vertical-align:top; }
.tool-article th, table.plain th{ background:var(--surface-2, #f4f4f2); }
td.num{ text-align:right; white-space:nowrap; }
@media (max-width:600px){ body{ padding:12px; } .container{ --pad:16px; } .big{ font-size:1.3rem; } }
'''


def make(tid, title, desc, css, body, article, script, head_extra="", pre_script=""):
    import re as _re
    article = _re.sub(r'(?<!<div class="table-scroll">)(<table>.*?</table>)', r'<div class="table-scroll">\1</div>', article, flags=_re.S)
    html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>{title} - ToolDock</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://tooldock.github.io/{tid}/">

<!-- OGP: scripts/static_ogp.py が書く（SNSはJavaScriptを動かさないため）。手で書き換えない -->
<!-- /OGP -->
<script> const CURRENT_TOOL = "{tid}"; </script>
<script src="/js/tool-data.js"></script>
<script src="/js/head.js"></script>
<script src="/js/analytics.js"></script>

<!-- Google AdSense -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8349615939902537" crossorigin="anonymous"></script>

{head_extra}
<style>
{BASE_CSS}{css}
</style>
</head>

<body>
<!-- BREADCRUMB: scripts/static_html.py が書く。手で書き換えない -->
<!-- /BREADCRUMB -->

<div class="container">
{body}
</div>

<article class="tool-article">
{article}
</article>
{pre_script}
<script>
"use strict";
{script}
</script>

<div id="related-tools"><!-- RELATED: scripts/static_related.py が書く。手で書き換えない -->
<!-- /RELATED --></div>
<script src="/js/related.js"></script>

</body>
</html>
'''
    Path(tid).mkdir(exist_ok=True)
    Path(tid, "index.html").write_text(html, encoding="utf-8")
    print("wrote", tid)
