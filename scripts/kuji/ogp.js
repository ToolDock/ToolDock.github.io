// ogp/draft-kuji.png（SNSで出る画像）を、会場の写真で作る。scripts/ogp/generate.js で作り直すと白い絵に戻るので使わない
//   node scripts/kuji/ogp.js [Shippori Mincho B1 の 800.css があるフォルダ]
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), R = path.resolve(__dirname, "../..");
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1200, height: 630 } }), F = process.argv[2], tmp = path.join(require("os").tmpdir(), "kuji-ogp.html");
  const img = "data:image/webp;base64," + fs.readFileSync(path.join(R, "draft-kuji/img/wide.webp")).toString("base64");
  fs.writeFileSync(tmp, `<!doctype html><meta charset="utf-8">${F ? `<link rel="stylesheet" href="file://${path.resolve(F)}/800.css">` : '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@800&display=swap">'}
<style>body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;font-family:"Shippori Mincho B1",serif;font-weight:800;color:#fff}body{background:#1a0503}img{position:absolute;left:75px;top:-22px;width:1600px}i{position:absolute;inset:0;background:linear-gradient(90deg,#1a0503 0,#1a0503 7%,#1a0503c8 36%,#1a050300 62%)}h1{position:absolute;left:64px;top:170px;margin:0;font-size:70px;line-height:1.35;letter-spacing:.06em}p{position:absolute;left:68px;top:408px;margin:0;font-size:31px;letter-spacing:.08em}small{position:absolute;left:68px;bottom:48px;font-size:25px;letter-spacing:.06em;opacity:.85}</style>
<img src="${img}"><i></i><h1>ドラフト抽選<br>シミュレーター</h1><p>封筒を引いて、交渉権確定をねらう</p><small>tooldock.github.io</small>`);
  await p.goto("file://" + tmp); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400); await p.screenshot({ path: path.join(R, "ogp/draft-kuji.png") }); await b.close();
})();
