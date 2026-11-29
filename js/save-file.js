/* 作ったファイル（PDF・画像）を保存する。/img2pdf/ と /pdf2img/ で使う
 *
 * スマホのアプリ内ブラウザ（Googleアプリ・LINE など）は <a download> で保存できないことがあるので、
 * スマホでは共有シート（navigator.share）を開き、「ファイルに保存」「画像を保存」を選んでもらう。
 * 共有シートが使えなければ、ファイルをそのまま開く（長押しや共有ボタンで保存できる）。
 */
"use strict";

window.TDSave = (function () {
    const mobile = () => /iPhone|iPad|iPod|Android/i.test(navigator.userAgent) ||
        (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

    function canShare(files) {
        try { return mobile() && !!navigator.canShare && navigator.canShare({ files }); } catch (e) { return false; }
    }

    function toFile(blob, name) {
        return new File([blob], name, { type: blob.type || "application/octet-stream" });
    }

    function download(blob, name) {
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url; a.download = name;
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 60000);
    }

    /* list: [{ blob, name }]。押したボタンの中から呼ぶ（共有シートは、押した直後にしか開けない） */
    async function save(list) {
        const files = list.map((x) => toFile(x.blob, x.name));
        if (canShare(files)) {
            try { await navigator.share({ files }); return "shared"; }
            catch (e) { if (e && e.name === "AbortError") return "cancel"; }
        }
        if (mobile() && list.length === 1) {
            /* アプリ内ブラウザ向け：ファイルを開いて、そこから保存してもらう */
            location.href = URL.createObjectURL(list[0].blob);
            return "opened";
        }
        list.forEach((x, i) => setTimeout(() => download(x.blob, x.name), i * 300));
        return "downloaded";
    }

    return { save, canShare: (list) => canShare(list.map((x) => toFile(x.blob, x.name))), mobile };
})();
