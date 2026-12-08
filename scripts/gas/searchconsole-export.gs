/**
 * Search Console の「全ページ × 全クエリ」を、このスプレッドシートに書き出す。
 * 置き方は scripts/gas/README.md の「Search Console のクエリを書き出す」。
 *
 * - Search Console API（searchAnalytics.query）を、Search Console の持ち主のアカウントで呼ぶ
 * - 期間は直近28日（データが確定している3日前まで）。90日にしたいときは DAYS を 90 に
 * - 件数が多くても、25,000行ずつ全部取る
 * - Google が個人を特定できないように伏せたクエリ（匿名クエリ）は入らないので、
 *   画面の合計より少し少なくなる
 */

const SITE = "https://tooldock.github.io/";   // Search Console のプロパティ（URL プレフィックス）
const DAYS = 28;
const SHEET = "クエリ";

function onOpen() {
  SpreadsheetApp.getUi().createMenu("Search Console")
    .addItem("全ページのクエリを書き出す", "exportQueries")
    .addToUi();
}

function exportQueries() {
  const tz = "Asia/Tokyo";
  const end = new Date(); end.setDate(end.getDate() - 3);
  const start = new Date(end); start.setDate(start.getDate() - (DAYS - 1));
  const f = (d) => Utilities.formatDate(d, tz, "yyyy-MM-dd");
  const url = "https://www.googleapis.com/webmasters/v3/sites/" + encodeURIComponent(SITE) + "/searchAnalytics/query";

  let rows = [];
  for (let startRow = 0; ; startRow += 25000) {
    const res = UrlFetchApp.fetch(url, {
      method: "post",
      contentType: "application/json",
      headers: { Authorization: "Bearer " + ScriptApp.getOAuthToken() },
      payload: JSON.stringify({
        startDate: f(start), endDate: f(end),
        dimensions: ["page", "query"],
        rowLimit: 25000, startRow: startRow
      }),
      muteHttpExceptions: true
    });
    if (res.getResponseCode() !== 200) throw new Error("Search Console API: " + res.getContentText());
    const got = JSON.parse(res.getContentText()).rows || [];
    rows = rows.concat(got);
    if (got.length < 25000) break;
  }

  /* ページごと、表示回数の多い順 */
  rows.sort((a, b) => a.keys[0] < b.keys[0] ? -1 : a.keys[0] > b.keys[0] ? 1 : b.impressions - a.impressions);
  const out = [["ページ", "クエリ", "クリック", "表示回数", "CTR(%)", "平均順位"]].concat(rows.map((r) => [
    r.keys[0].replace(SITE, "/"), r.keys[1], r.clicks, r.impressions,
    Math.round(r.ctr * 1000) / 10, Math.round(r.position * 10) / 10
  ]));

  const ss = SpreadsheetApp.getActive();
  const sh = ss.getSheetByName(SHEET) || ss.insertSheet(SHEET);
  sh.clear();
  sh.getRange(1, 1, out.length, out[0].length).setValues(out);
  sh.setFrozenRows(1);
  sh.getRange("H1").setValue("期間：" + f(start) + " 〜 " + f(end) + "（" + (out.length - 1) + "行）");
}
