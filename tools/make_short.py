"""Render one Salah Kaprah English short from a JSON spec.

Usage: python3 -I tools/make_short.py spec.json out.mp4

Spec format:
{
  "theme": "cream" | "mint" | "sky" | "peach",
  "scenes": [
    {"chip": "STOP",
     "voice": [["id", "Stop bilang"], ["en", "I'm agree."]],
     "blocks": [["Stop bilang", "Bold", 84, "muted"], ["I'm agree", "ExtraBold", 136, "red"], ["", "Bold", 30, "ink"]]}
  ]
}
voice: list of [lang, text]; lang "id" (Indonesian) or "en" (English).
blocks: [text, weight (Bold|ExtraBold), size px, color (ink|red|green|muted)]; empty text = spacer.
Needs: kokoro-onnx, soundfile, pillow, ffmpeg, and model files in ~/models (see tools/setup.sh).
"""
import os, sys, json, subprocess, tempfile, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from kokoro_onnx import Kokoro

W, H, FPS = 1080, 1920, 30
THEMES = {
    "cream": (246, 241, 231), "mint": (232, 243, 236),
    "sky": (231, 240, 248), "peach": (250, 236, 226),
}
COL = {"ink": (29, 29, 27), "red": (206, 64, 44), "green": (39, 128, 84), "muted": (110, 104, 96)}
CHIP = (255, 205, 77)
FONT_DIR = "/usr/share/fonts/opentype/inter/"
MODELS = os.path.expanduser("~/models")
VOICE = os.environ.get("SKE_VOICE", "af_heart")


def font(w, s):
    return ImageFont.truetype(FONT_DIR + f"Inter-{w}.otf", s)


def main(spec_path, out_path):
    spec = json.load(open(spec_path))
    bg = THEMES.get(spec.get("theme", "cream"), THEMES["cream"])
    scenes = spec["scenes"]
    k = Kokoro(f"{MODELS}/kokoro-v1.0.int8.onnx", f"{MODELS}/voices-v1.0.bin")
    tmp = tempfile.mkdtemp()
    parts, files, sr = [], [], 24000
    for i, sc in enumerate(scenes):
        ph = " ".join(k.tokenizer.phonemize(t, "en-us" if l == "en" else "id") for l, t in sc["voice"])
        s, sr = k.create(ph, voice=VOICE, speed=1.05, is_phonemes=True)
        pad = np.zeros(int(sr * (0.35 if i < len(scenes) - 1 else 1.2)), np.float32)
        s = np.concatenate([s.astype(np.float32), pad])
        nf = int(np.ceil(len(s) / sr * FPS))
        n = int(round(nf * sr / FPS))
        s = np.concatenate([s, np.zeros(max(0, n - len(s)), np.float32)])[:n]
        parts.append(s)
        dur = nf / FPS

        im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        cf = font("ExtraBold", 44); tw = d.textlength(sc["chip"], font=cf)
        d.rounded_rectangle((90, 300, 90 + tw + 60, 384), 42, fill=CHIP)
        d.text((120, 342), sc["chip"], font=cf, fill=COL["ink"], anchor="lm")
        y = 470
        for text, w, size, c in sc["blocks"]:
            f = font(w, size)
            if text:
                # shrink to fit the width if needed
                while d.textlength(text, font=f) > W - 180 and size > 40:
                    size -= 4; f = font(w, size)
                d.text((90, y), text, font=f, fill=COL[c], anchor="la")
            y += int(size * 1.22)
        for j in range(len(scenes)):
            cx = 90 + j * 40
            d.ellipse((cx, 1460, cx + 18, 1478), fill=COL["ink"] if j <= i else (214, 207, 194))
        png = f"{tmp}/s{i}.png"; im.save(png)
        part_tmp, part = f"{tmp}/s{i}.tmp.mp4", f"{tmp}/s{i}.mp4"
        hexbg = "0x%02X%02X%02X" % bg
        vf = f"format=yuv420p,loop=-1:1,trim=duration={dur:.4f},fade=t=in:st=0:d=0.2:color={hexbg}"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", png, "-vf", vf,
                        "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                        "-r", str(FPS), part_tmp], check=True)
        os.replace(part_tmp, part); files.append(part)

    sf.write(f"{tmp}/voice.wav", np.concatenate(parts), sr)
    with open(f"{tmp}/list.txt", "w") as fh:
        fh.writelines(f"file '{f}'\n" for f in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
                    "-c", "copy", f"{tmp}/video.mp4"], check=True)
    out_tmp = out_path + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/video.mp4", "-i", f"{tmp}/voice.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    out_tmp], check=True)
    os.replace(out_tmp, out_path)
    print(out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
