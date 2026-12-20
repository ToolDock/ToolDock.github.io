"""筆文字で半紙に書いた画像を canvas に描く（書き初め・今年の漢字で使う）"""

HEAD = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Yuji+Boku&family=Yuji+Syuku&display=swap" rel="stylesheet">'''

CSS = '''.canvas-wrap{ text-align:center; margin:14px 0 0; }
.canvas-wrap canvas{ max-width:100%; height:auto; box-shadow:0 4px 18px rgba(0,0,0,.18); background:#f7f3ea; }
.save-row{ display:flex; flex-wrap:wrap; gap:8px; justify-content:center; margin:10px 0 0; }
'''

# 紙の質感（ムラと繊維）を作り、縦書きの文字を筆文字で置く
JS = r'''
    function paper(ctx, W, H, seed) {
        let s = seed || 7; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
        ctx.fillStyle = "#f8f5ec"; ctx.fillRect(0, 0, W, H);
        for (let i = 0; i < 2200; i++) {           /* 紙のムラ */
            ctx.fillStyle = `rgba(${150 + r() * 60},${140 + r() * 50},${110 + r() * 40},${r() * 0.05})`;
            ctx.beginPath(); ctx.arc(r() * W, r() * H, 1 + r() * 18, 0, 7); ctx.fill();
        }
        ctx.strokeStyle = "rgba(120,100,70,.08)"; ctx.lineWidth = 1;   /* 繊維 */
        for (let i = 0; i < 260; i++) { const x = r() * W, y = r() * H; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + r() * 30 - 15, y + r() * 30 - 15, x + r() * 60 - 30, y + r() * 60 - 30); ctx.stroke(); }
    }
    /* 縦書き：x の位置に、上から y0〜y1 の間に文字を並べる。size は1文字の大きさの上限 */
    function vtext(ctx, text, x, y0, y1, size, font, color) {
        const chars = [...text];
        if (!chars.length) return;
        const fs = Math.min(size, (y1 - y0) / chars.length);
        ctx.save();
        ctx.font = `${fs}px "${font}"`; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = color || "#111";
        const gap = (y1 - y0) / chars.length;
        chars.forEach((ch, i) => {
            const y = y0 + gap * (i + 0.5);
            const rot = "ー〜-―…（）()「」".includes(ch);
            ctx.save(); ctx.translate(x, y); if (rot) ctx.rotate(Math.PI / 2);
            ctx.shadowColor = "rgba(0,0,0,.35)"; ctx.shadowBlur = fs * 0.04;   /* にじみ */
            ctx.fillText(ch, 0, 0);
            ctx.restore();
        });
        ctx.restore();
        return fs;
    }
    function stamp(ctx, ch, x, y, size) {   /* 赤い落款 */
        ctx.save();
        ctx.fillStyle = "rgba(192,38,45,.88)"; ctx.fillRect(x, y, size, size);
        ctx.fillStyle = "#f8f5ec"; ctx.font = `${size * 0.72}px "Yuji Syuku"`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.fillText(ch, x + size / 2, y + size / 2 + size * 0.03);
        ctx.restore();
    }
    async function loadFonts(text) {
        try {
            await Promise.all([document.fonts.load(`100px "Yuji Boku"`, text), document.fonts.load(`100px "Yuji Syuku"`, text)]);
        } catch (e) {}
    }
    function saveCanvas(canvas, name) {
        canvas.toBlob((blob) => {
            if (window.TDSave) TDSave.save([{ blob, name }]);
            else { const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; a.click(); }
        }, "image/png");
    }
'''
