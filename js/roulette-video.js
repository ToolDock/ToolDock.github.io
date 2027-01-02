/* ルーレットが回った様子を、動画（MP4）にする。/js/roulette.js が、ボタンを押したときだけ読み込む。

   画面を録画するのではなく、記録しておいた角度（rec.path）から1こまずつ描き直して書き出すので、
   回っていた時間より早くできる。送った先（LINE・iPhone）で再生できるよう、形式は H.264 の MP4 だけにする。
   MP4 を作れないブラウザでは、GIFアニメにする。

   rec = { path: [[秒, 角度], …], paint(ctx, 角度), indexAt(角度), name, color, title, sound, tick }
   ルーレット以外（/draft-kuji/）は rec = { size: [幅, 高さ], total: 秒, draw(ctx, 秒), file } を渡す（音なし）。
   make(rec, 進み具合を受け取る関数) → { blob, name, kind: "video" | "gif" } */

let W = 720, H = 880;
const FPS = 30;
const LEAD = 8, HOLD = 2.2;                 /* 回っているところは最後の8秒だけ使い、結果を2.2秒見せる */
const RATE = 48000;
const FONT = "'Noto Sans JP','Hiragino Sans',sans-serif";

/* 切り出す時間と、t 秒目の角度 */
function timeline(rec) {
    const p = rec.path, end = p[p.length - 1][0], from = Math.max(0, end - LEAD);
    let k = 0;
    const angle = t => {
        const s = Math.min(end, from + t);
        if (p[k][0] > s) k = 0;
        while (k < p.length - 2 && p[k + 1][0] < s) k++;
        const a = p[k], b = p[Math.min(k + 1, p.length - 1)];
        if (b[0] <= a[0]) return b[1];
        return a[1] + (b[1] - a[1]) * Math.max(0, Math.min(1, (s - a[0]) / (b[0] - a[0])));
    };
    return { spin: end - from, total: end - from + HOLD, angle };
}

/* 長い名前は字を小さくし、2行まで。それでも入らなければ … で切る */
function lines(c, text, room) {
    for (let s = 58; s >= 30; s -= 2) {
        c.font = `800 ${s}px ${FONT}`;
        if (c.measureText(text).width <= room) return [[text], s];
        if (s > 40) continue;
        const ch = [...text]; let a = "";
        while (ch.length && c.measureText(a + ch[0]).width <= room) a += ch.shift();
        const b = ch.join("");
        if (c.measureText(b).width <= room) return [[a, b], s];
        if (s === 30) {
            while (ch.length > 1 && c.measureText(ch.join("") + "…").width > room) ch.pop();
            return [[a, ch.join("") + "…"], s];
        }
    }
    return [[text], 30];
}

function drawFrame(c, rec, tl, t) {
    c.setTransform(1, 0, 0, 1, 0, 0);
    if (rec.draw) return rec.draw(c, Math.min(t, tl.total));
    c.fillStyle = "#ffffff"; c.fillRect(0, 0, W, H);

    /* 盤面（400×400で描くものを、640×640に） */
    const S = 1.6, X = 36, Y = 176;
    c.save();
    c.shadowColor = "rgba(15,23,42,0.28)"; c.shadowBlur = 20; c.shadowOffsetX = 5; c.shadowOffsetY = 9;
    c.beginPath(); c.arc(X + 200 * S, Y + 200 * S, 179 * S, 0, Math.PI * 2); c.fillStyle = "#fff"; c.fill();
    c.restore();
    c.save(); c.translate(X, Y); c.scale(S, S);
    rec.paint(c, tl.angle(t));
    c.beginPath(); c.moveTo(372, 200); c.lineTo(404, 185); c.lineTo(404, 215); c.closePath();
    c.fillStyle = "#E8352B"; c.fill();
    c.restore();

    /* 上の帯。回っているあいだは題名、止まったら結果 */
    c.textAlign = "center"; c.textBaseline = "middle";
    const q = t - tl.spin;
    if (q < 0) {
        c.font = `800 46px ${FONT}`; c.fillStyle = "#1c1d1f";
        c.fillText(rec.title, W / 2, 92);
    } else {
        const k = Math.min(1, q / 0.28), z = k < 1 ? 0.7 + 0.3 * (1 + 1.7 * Math.pow(k - 1, 3) + 0.7 * Math.pow(k - 1, 2)) : 1;
        c.save(); c.translate(W / 2, 92); c.scale(z, z);
        const [ls, s] = lines(c, rec.name, 570);
        c.beginPath(); c.roundRect ? c.roundRect(-324, -68, 648, 136, 20) : c.rect(-324, -68, 648, 136);
        c.fillStyle = rec.color; c.fill();
        c.fillStyle = "#1c1d1f";
        c.font = `700 24px ${FONT}`; c.fillText("結果", 0, -44);
        c.font = `800 ${s}px ${FONT}`;
        ls.forEach((x, i) => c.fillText(x, 0, 16 + (i - (ls.length - 1) / 2) * s * 1.12));
        c.restore();
    }
    c.font = `700 22px ${FONT}`; c.fillStyle = "#8a909a"; c.textAlign = "right";
    c.fillText("ToolDock", W - 30, H - 26);
}

/* 項目が変わるたびの「カチッ」と、止まったときの音 */
function sound(rec, tl) {
    const pcm = new Float32Array(Math.ceil(tl.total * RATE));
    const add = (at, sec, f) => {
        const s = Math.round(at * RATE);
        for (let i = 0, n = Math.round(sec * RATE); i < n && s + i < pcm.length; i++) pcm[s + i] += f(i / RATE, i / n);
    };
    let last = rec.indexAt(tl.angle(0));
    for (let t = 0; t < tl.spin; t += 1 / 60) {
        const i = rec.indexAt(tl.angle(t));
        if (i === last) continue;
        last = i;
        const hz = rec.tick ? rec.tick() : 900;
        add(t, 0.014, (x, p) => (x * hz % 1 < 0.5 ? 0.12 : -0.12) * (1 - p));
    }
    let ph = 0;
    add(tl.spin, 0.4, (x, p) => {
        ph += 600 * Math.pow(2, Math.min(1, p / 0.65)) / RATE;
        return (4 * Math.abs(ph % 1 - 0.5) - 1) * 0.32 * Math.pow(0.004, p);
    });
    return pcm.map(v => Math.max(-0.9, Math.min(0.9, v)));
}

const pause = ms => new Promise(r => setTimeout(r, ms));

async function videoConfig(codecs) {
    if (!window.VideoEncoder || !window.VideoFrame) return null;
    for (const codec of codecs) {
        const cfg = { codec, width: W, height: H, bitrate: 2500000, framerate: FPS };
        if (codec.startsWith("avc1")) cfg.avc = { format: "avc" };
        try { if ((await VideoEncoder.isConfigSupported(cfg)).supported) return cfg; } catch (e) { /* 次を試す */ }
    }
    return null;
}
async function audioConfig() {
    if (!window.AudioEncoder || !window.AudioData) return null;
    const cfg = { codec: "mp4a.40.2", sampleRate: RATE, numberOfChannels: 2, bitrate: 128000 };
    try { return (await AudioEncoder.isConfigSupported(cfg)).supported ? cfg : null; } catch (e) { return null; }
}

async function makeVideo(rec, tl, cfg, progress, useSound) {
    const { Muxer, ArrayBufferTarget } = await import("/js/vendor/mp4-muxer.esm.js");
    const ac = useSound ? await audioConfig() : null;
    const target = new ArrayBufferTarget();
    const mux = new Muxer({
        target, fastStart: "in-memory", firstTimestampBehavior: "offset",
        video: { codec: cfg.codec.startsWith("avc1") ? "avc" : "vp9", width: W, height: H, frameRate: FPS },
        ...(ac ? { audio: { codec: "aac", sampleRate: RATE, numberOfChannels: 2 } } : {})
    });
    let bad = null;
    const fail = e => { bad = bad || e; };
    const enc = new VideoEncoder({ output: (c, m) => { try { mux.addVideoChunk(c, m); } catch (e) { fail(e); } }, error: fail });
    let aud = null;
    try {
        enc.configure(cfg);
        if (ac) {
            aud = new AudioEncoder({ output: (c, m) => { try { mux.addAudioChunk(c, m); } catch (e) { fail(e); } }, error: fail });
            aud.configure(ac);
            const pcm = sound(rec, tl), N = 4800;
            for (let i = 0; i < pcm.length; i += N) {
                const part = pcm.subarray(i, i + N), two = new Float32Array(part.length * 2);
                two.set(part); two.set(part, part.length);
                const d = new AudioData({ format: "f32-planar", sampleRate: RATE, numberOfFrames: part.length, numberOfChannels: 2, timestamp: Math.round(i / RATE * 1e6), data: two });
                aud.encode(d); d.close();
            }
        }
        const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
        const c = cv.getContext("2d", { alpha: false }), n = Math.ceil(tl.total * FPS);
        for (let i = 0; i < n; i++) {
            if (bad) throw bad;
            drawFrame(c, rec, tl, i / FPS);
            const f = new VideoFrame(cv, { timestamp: Math.round(i / FPS * 1e6), duration: Math.round(1e6 / FPS) });
            enc.encode(f, { keyFrame: i % 60 === 0 }); f.close();
            if (i % 6 === 0) { progress(i / n); await pause(0); }
            while (enc.encodeQueueSize > 8 && !bad) await pause(4);
        }
        await enc.flush();
        if (aud) await aud.flush();
        if (bad) throw bad;
        mux.finalize();
        return { blob: new Blob([target.buffer], { type: "video/mp4" }), name: (rec.file || "roulette") + ".mp4", kind: "video", sound: !!ac };
    } finally {
        for (const x of [enc, aud]) if (x && x.state !== "closed") x.close();
    }
}

async function makeGif(rec, tl, progress) {
    const g = await import("/js/vendor/gifenc.esm.js");
    const big = document.createElement("canvas"); big.width = W; big.height = H;
    const cv = document.createElement("canvas"); cv.width = W / 2; cv.height = H / 2;
    const b = big.getContext("2d", { alpha: false }), c = cv.getContext("2d", { alpha: false, willReadFrequently: true });
    const shot = t => { drawFrame(b, rec, tl, t); c.drawImage(big, 0, 0, cv.width, cv.height); return c.getImageData(0, 0, cv.width, cv.height).data; };
    /* 色は、回っているところと結果の両方から選ぶ */
    const s1 = shot(0), s2 = shot(tl.total), both = new Uint8ClampedArray(s1.length * 2); both.set(s1); both.set(s2, s1.length);
    const palette = g.quantize(both, 128), gif = g.GIFEncoder(), step = 0.08, n = Math.ceil((tl.spin + 0.32) / step);
    for (let i = 0; i <= n; i++) {
        const last = i === n;
        gif.writeFrame(g.applyPalette(shot(last ? tl.total : i * step), palette), cv.width, cv.height, { palette: i ? undefined : palette, delay: last ? HOLD * 1000 : step * 1000 });
        if (i % 3 === 0) { progress(i / n); await pause(0); }
    }
    gif.finish();
    return { blob: new Blob([gif.bytes()], { type: "image/gif" }), name: (rec.file || "roulette") + ".gif", kind: "gif", sound: false };
}

export async function make(rec, progress, codecs) {
    [W, H] = rec.size || [720, 880];
    const tl = rec.draw ? { spin: rec.total - HOLD, total: rec.total } : timeline(rec);
    if (document.fonts && !rec.draw) await document.fonts.load(`800 40px ${FONT}`, rec.title + rec.name + "結果ToolDock").catch(() => { });
    const cfg = await videoConfig(codecs || ["avc1.640028", "avc1.4d0028", "avc1.42e01f", "avc1.42001f"]);
    if (cfg) {
        try { return await makeVideo(rec, tl, cfg, progress, rec.sound); }
        catch (e) {
            /* 音の書き出しで失敗する端末があるので、音なしでもう一度だけ試す */
            if (rec.sound) try { return await makeVideo(rec, tl, cfg, progress, false); } catch (e2) { /* GIFにする */ }
        }
    }
    return makeGif(rec, tl, progress);
}
