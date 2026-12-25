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
  var cid = {"2026": 54109, "2025": 54049, "2024": 53993, "2023": 53938, "2021": 53776, "2020": 53663}, top = "https://1point02.jp/", page = "https://1point02.jp/op/gnav/column/bs/column.aspx?cid=";
  function link() {   // その年のUZRが載っているページ
    var s = $("uzr-y"), y = s.options[s.selectedIndex].getAttribute("data-y"), a = $("uzr-l");
    a.href = cid[y] ? page + cid[y] : top;
    a.textContent = (cid[y] ? y + "年の" : "") + "UZRを1.02（DELTA社）で見る";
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
  $("uzr-y").addEventListener("change", function () { $("uzr-v").value = ""; link(); draw(); });   // UZRは年ごとの値なので消す
  btns.forEach(function (b) { b.addEventListener("click", function () { $("uzr-v").value = b.dataset.v; draw(); }); });
  link();
  draw();
})();
