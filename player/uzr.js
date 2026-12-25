// 選手ページの「守備を入れたWARを計算する」（npb/build_players.py が書き出す）。
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  if (!$("uzr")) return;
  var btns = Array.prototype.slice.call(document.querySelectorAll(".uzr-b button"));
  function num(s) {   // 全角の数字・いろいろなマイナス記号・「+」も受け付ける
    s = s.normalize("NFKC").replace(/[−‐-―ー]/g, "-").replace(/\s/g, "");
    return /^[+-]?(\d+\.?\d*|\.\d+)$/.test(s) ? parseFloat(s) : null;
  }
  var cid = {"2026": {"捕": 54118, "一": 54117, "二": 54115, "三": 54114, "遊": 54113, "左": 54112, "中": 54111, "右": 54110}, "2025": {"捕": 54051, "一": 54052, "二": 54053, "三": 54054, "遊": 54055, "左": 54056, "中": 54057, "右": 54058}, "2024": {"捕": 54003, "一": 54002, "二": 54001, "三": 54000, "遊": 53998, "左": 53997, "中": 53996, "右": 53995}, "2023": {"捕": 53940, "一": 53941, "二": 53942, "三": 53943, "遊": 53944, "左": 53945, "中": 53946, "右": 53947}, "2022": {"捕": 53880, "一": 53879, "二": 53882, "三": 53883, "遊": 53884, "左": 53885, "中": 53886, "右": 53887}, "2021": {"捕": 53779, "一": 53781, "二": 53780, "三": 53783, "遊": 53777, "左": 53778, "中": 53784, "右": 53782}, "2020": {"捕": 53669, "一": 53670, "二": 53673, "三": 53664, "遊": 53671, "左": 53668, "中": 53674, "右": 53672}}, name = {"捕": "捕手", "一": "一塁手", "二": "二塁手", "三": "三塁手", "遊": "遊撃手", "左": "左翼手", "中": "中堅手", "右": "右翼手"}, page = "https://1point02.jp/op/gnav/column/bs/column.aspx?cid=", list = "https://1point02.jp/op/gnav/column/bs/column_archive.aspx?type=tag&word=1.02+FIELDING+AWARDS";
  function links() {   // その年・守備位置のUZRが載っている記事
    var s = $("uzr-y"), o = s.options[s.selectedIndex], c = cid[o.getAttribute("data-y")], p = o.getAttribute("data-p"), box = $("uzr-l"), rest = false;
    box.textContent = "";
    function add(url, text) {
      var a = document.createElement("a");
      a.href = url; a.target = "_blank"; a.rel = "noopener"; a.textContent = text;
      if (box.firstChild) box.appendChild(document.createTextNode("・"));
      box.appendChild(a);
    }
    if (!c) { add(list, "守備の記事の一覧"); return; }
    (p === "外" ? "左中右" : p).split("").forEach(function (k) { if (c[k]) add(page + c[k], name[k]); else rest = true; });
    if (rest) add(page + c["発"], "受賞者の発表");
  }
  function draw() {
    var d = $("uzr-y").value.split(",").map(Number), raw = $("uzr-v").value, v = num(raw);
    $("uzr-a").textContent = d[1].toFixed(1);
    btns.forEach(function (b) { b.setAttribute("aria-pressed", v !== null && Number(b.dataset.v) === v ? "true" : "false"); });
    if (v === null || Math.abs(v) > 60) {
      $("uzr-w").textContent = "―";
      $("uzr-t").textContent = raw.trim() ? "UZRは -60〜60 の数字で入れてください。" : "";
      return;
    }
    var w = d[1] + v / d[0];
    w = Math.round(w * 10) / 10;
    $("uzr-w").textContent = (w === 0 ? 0 : w).toFixed(1);
    $("uzr-t").textContent = d[1].toFixed(1) + (v < 0 ? " − " : " ＋ ") + Math.abs(v) + " ÷ " + d[0].toFixed(2) + " ＝ " + (w === 0 ? 0 : w).toFixed(1);
  }
  $("uzr-v").addEventListener("input", draw);
  $("uzr-y").addEventListener("change", function () { $("uzr-v").value = ""; links(); draw(); });   // UZRは年ごとの値なので消す
  btns.forEach(function (b) { b.addEventListener("click", function () { $("uzr-v").value = b.dataset.v; draw(); }); });
  draw();
})();
