"""Render one Salah Kaprah English short from a JSON spec (animated version).

Usage: python3 -I tools/make_short.py spec.json out.mp4

Spec format:
{
  "theme": "cream" | "mint" | "sky" | "peach",
  "series": "SALAH KAPRAH #09"   (small tag top-left; series names: SALAH KAPRAH, KAMUS JAKSEL),
  "scenes": [
    {"chip": "JANGAN!",
     "voice": [["id", "Jangan pernah bilang"], ["en", "I'm agree"], ["id", "ke bule!"]],
     "blocks": [["Jangan pernah bilang", "Bold", 80, "ink"], ["I'm agree", "ExtraBold", 150, "red"], ["", "Bold", 24, "ink"]]}
  ]
}
voice: list of [lang, text]; lang "id" (Indonesian) or "en" (English).
icon (per scene, optional): sticker name from assets/emoji/index.json (Twemoji, CC-BY 4.0: put
  "Ikon: Twemoji (CC-BY 4.0)" in the description), e.g. "uang", "kalender", "kaget", "kalkulator";
  floats above the chip; "icon_size" px to override.
count (block option): 5th item {"count": true} makes the number in that line roll up from 0 with
  ticks and a ding, e.g. ["Rp5.904.680", "ExtraBold", 130, "alert", {"count": true}]. Use it in
  scene 2+ (the hook in scene 1 must be readable at frame 0).
Automatic: soft drifting background shapes, top progress bar on shorts, big hook line in scene 1
  gently pulses.
table (per scene, optional): {"rows": [["Instansi", "Tukin"], ["Kemenkum", "Rp4,6 jt"]], "highlight": [1]}
  rounded table under the blocks; row 0 = dark header, highlighted rows yellow, rows pop in one by one.
bars (per scene, optional): {"items": [["Kemenkumham", 54, "54/kursi", true], ["Kejaksaan", 8, "8/kursi"]]}
  animated horizontal bar chart under the blocks (4th item true = red highlight).
format (top level, optional): "landscape" renders 1920x1080 (long YouTube video, many scenes,
  progress bar instead of dots). Default is the 1080x1920 short.
music (top level, optional): true adds a soft synthesised background loop (use for text-only
  videos: voice lists may be empty, then each scene lasts long enough to read its text).
voice_mode (top level, default "en_only"): only the English segments are spoken, in a natural
  English voice; Indonesian lines are written on screen only. Use "mixed" to speak both.
  "id_edge": only the "id" segments are spoken, by a native Indonesian neural voice (edge-tts,
  default id-ID-ArdiNeural, rate +12%, pitch +4Hz; override with edge_voice / edge_rate / edge_pitch).
  Needs `pip install edge-tts` and network access to speech.platform.bing.com. Write numbers in
  words in the voice text (screen keeps the exact figures).
blocks: [text, weight (Bold|ExtraBold), size px, color (ink|red|green|muted|alert)]; empty text = spacer.
  "alert" is the same red with NO icon: use it for hook words that are not mistakes.
  An ExtraBold red block gets a red X icon (wrong); an ExtraBold green block gets a green check (right),
  at most one icon of each kind per scene.

Animation: in scene 1 everything is on screen from frame 0 (the hook must be readable at once);
in later scenes the blocks pop in one after another while the narration runs. Each scene zooms in
slowly. Small sound effects (pop, ding, buzz, whoosh) sit under the voice.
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
COL = {"ink": (29, 29, 27), "red": (206, 64, 44), "alert": (206, 64, 44), "green": (39, 128, 84), "muted": (110, 104, 96)}
CHIP = (255, 205, 77)
FONT_DIR = "/usr/share/fonts/opentype/inter/"
MODELS = os.path.expanduser("~/models")
VOICE = os.environ.get("SKE_VOICE", "af_heart")
SR = 24000
ICON = 76


def font(w, s):
    return ImageFont.truetype(FONT_DIR + f"Inter-{w}.otf", s)


# ---------- sound effects (synthesised, no external files) ----------
def _env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / attack, 1.0) * np.exp(-t / decay)


def sfx_pop():
    n = int(SR * 0.09); t = np.arange(n) / SR
    f = 900 - 500 * t / t[-1]
    return 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.025)


def sfx_ding():
    n = int(SR * 0.6); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 1318.5 * t) + 0.5 * np.sin(2 * np.pi * 1975.5 * t)
    return 0.22 * s * _env(n, 0.003, 0.18)


def sfx_buzz():
    n = int(SR * 0.22); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 140 * t)) * 0.6 + np.sin(2 * np.pi * 210 * t) * 0.4
    return 0.16 * s * _env(n, 0.003, 0.09)


def sfx_whoosh():
    n = int(SR * 0.28); rng = np.random.default_rng(7)
    noise = rng.standard_normal(n); out = np.zeros(n); a = 0.0
    for i in range(n):  # sweeping one-pole low-pass
        a += (0.02 + 0.25 * i / n) * (noise[i] - a); out[i] = a
    t = np.arange(n) / n
    return 0.25 * out * np.sin(np.pi * t) ** 2


def music_bed(n):
    """Soft synthesised loop (pad chords + light kick/hat, 92 bpm) for videos without narration."""
    t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    beat = 60 / 92; bar = beat * 4
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 196.0, 261.63), (196.0, 246.94, 293.66)]
    for b in range(int(n / SR / bar) + 1):
        i0 = int(b * bar * SR); i1 = min(n, int((b + 1) * bar * SR))
        if i0 >= n:
            break
        tt = t[i0:i1] - t[i0]; env = np.minimum(tt / 0.4, 1) * np.minimum((bar - tt) / 0.4, 1)
        for f in chords[b % 4]:
            out[i0:i1] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt))
    kick = (np.sin(2 * np.pi * np.cumsum(np.linspace(110, 45, int(SR * 0.18))) / SR) * _env(int(SR * 0.18), 0.002, 0.06)).astype(np.float32)
    rng = np.random.default_rng(3); hat = (rng.standard_normal(int(SR * 0.04)) * _env(int(SR * 0.04), 0.001, 0.008)).astype(np.float32)
    k = 0
    while k * beat < n / SR:
        if k % 2 == 0:
            mix(out, 0.32 * kick, k * beat)
        mix(out, 0.05 * hat, k * beat + beat / 2)
        k += 1
    return out


def tts_edge(text, voice, rate, pitch):
    """Indonesian narration via Microsoft Edge neural voices (needs speech.platform.bing.com allowed)."""
    d = tempfile.mkdtemp(); mp3 = f"{d}/v.mp3"; wav = f"{d}/v.wav"
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    env = dict(os.environ); ca = "/root/.ccr/ca-bundle.crt"
    if os.path.exists(ca):
        env["SSL_CERT_FILE"] = ca
    cmd = ["edge-tts", "--voice", voice, f"--rate={rate}", f"--pitch={pitch}", "--text", text, "--write-media", mp3]
    if proxy:
        cmd += ["--proxy", proxy]
    for _ in range(3):
        if subprocess.run(cmd, env=env, capture_output=True).returncode == 0 and os.path.getsize(mp3) > 1000:
            break
    else:
        raise RuntimeError("edge-tts failed: " + text[:40])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", str(SR), wav], check=True)
    a, _ = sf.read(wav, dtype="float32")
    return a


def mix(track, clip, at):
    i = int(at * SR)
    if i >= len(track):
        return
    j = min(len(track), i + len(clip))
    track[i:j] += clip[: j - i]


# ---------- drawing ----------
def ease_back(x):
    x = min(max(x, 0.0), 1.0); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def make_icon(kind):
    s = ICON; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=COL["red"] if kind == "x" else COL["green"])
    w = max(6, s // 9); m = s * 0.3
    if kind == "x":
        d.line((m, m, s - m, s - m), fill="white", width=w)
        d.line((m, s - m, s - m, m), fill="white", width=w)
    else:
        d.line((s * 0.27, s * 0.52, s * 0.44, s * 0.68), fill="white", width=w)
        d.line((s * 0.43, s * 0.69, s * 0.74, s * 0.33), fill="white", width=w)
    return im


EMOJI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "emoji")
_emoji_cache = {}


def emoji_img(name, size):
    """Twemoji sticker by name (see assets/emoji/index.json), cached per size."""
    key = (name, size)
    if key not in _emoji_cache:
        path = os.path.join(EMOJI_DIR, f"{name}.png")
        if not os.path.exists(path):
            raise ValueError(f"unknown icon '{name}', see assets/emoji/index.json")
        _emoji_cache[key] = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
    return _emoji_cache[key]


def count_text(text, frac):
    """Return text with its main number scaled by frac (0..1), keeping Indonesian formatting
    (thousands '.', decimals ',') and the prefix/suffix. 'Rp5.904.680' -> 'Rp2.952.340' at 0.5."""
    import re
    m = re.search(r"\d[\d.]*(,\d+)?", text)
    if not m:
        return text
    num = m.group(0); dec = len(m.group(1)) - 1 if m.group(1) else 0
    val = float(num.replace(".", "").replace(",", ".")) * frac
    if dec:
        out = f"{val:,.{dec}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    else:
        out = f"{int(round(val)):,}".replace(",", ".")
    return text[:m.start()] + out + text[m.end():]


def blob_layer(bg, seed):
    """Soft drifting circles in a slightly darker/lighter tint of the background (pre-rendered)."""
    from PIL import ImageFilter
    rng = np.random.default_rng(seed); out = []
    for k in range(3):
        r = int(rng.uniform(0.22, 0.34) * min(W, H))
        tint = tuple(max(0, min(255, c + (-10 if k % 2 == 0 else 9))) for c in bg)
        sz = r * 2 + 160
        mask = Image.new("L", (sz, sz), 0)
        ImageDraw.Draw(mask).ellipse((80, 80, 80 + 2 * r, 80 + 2 * r), fill=200)
        im = Image.new("RGBA", (sz, sz), tint + (0,))
        im.putalpha(mask.filter(ImageFilter.GaussianBlur(45)))
        out.append(dict(img=im, x=rng.uniform(0.1, 0.9) * W, y=rng.uniform(0.15, 0.85) * H,
                        ax=rng.uniform(40, 90), ay=rng.uniform(40, 90), sp=rng.uniform(0.15, 0.3), ph=rng.uniform(0, 6.28)))
    return out


def sfx_tick():
    n = int(SR * 0.025); t = np.arange(n) / SR
    return 0.12 * np.sin(2 * np.pi * 2200 * t) * _env(n, 0.001, 0.006)


def sprite(text, f, color):
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = probe.textbbox((0, 0), text, font=f, anchor="la")
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), text, font=f, fill=color, anchor="la")
    return im, t


def layout(scene):
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    rows = []
    opts = [b[4] if len(b) > 4 and isinstance(b[4], dict) else {} for b in scene["blocks"]]
    for text, w, size, c, *_ in scene["blocks"]:
        f = font(w, size)
        # leave room for an icon next to coloured key lines
        limit = W - 200 - (ICON + 20 if (w == "ExtraBold" and c in ("red", "green")) else 0)
        while text and probe.textlength(text, font=f) > limit and size > 40:
            size -= 4; f = font(w, size)
        rows.append((text, w, f, size, c, scene["blocks"][len(rows)][2]))
    # lines that share a style (e.g. quiz options A/B) shrink together, so they stay the same size
    for key in {(r[1], r[5]) for r in rows if r[0]}:
        group = [i for i, r in enumerate(rows) if r[0] and (r[1], r[5]) == key]
        m = min(rows[i][3] for i in group)
        for i in group:
            t, w, _, _, c, o = rows[i]
            rows[i] = (t, w, font(w, m), m, c, o)
    rows = [r[:5] for r in rows]
    extra = table_els(scene.get("table")) + bar_els(scene.get("bars"))
    chip_h, gap = 90, 46
    isz = int(scene.get("icon_size", 230 if H > W else 170)) if scene.get("icon") else 0
    total = (isz + 24 if isz else 0) + chip_h + gap + sum(int(r[3] * 1.2) for r in rows) + sum(e["h"] + e["gap"] for e in extra)
    y = max(490, (H - total) // 2 - 120) if H > W else max(140, (H - total) // 2 - 20)
    icon_el = []
    if isz:
        icon_el = [dict(img=emoji_img(scene["icon"], isz), cx=W / 2, cy=y + isz / 2, kind="icon")]
        y += isz + 24
    cf = font("ExtraBold", 46); tw = probe.textlength(scene["chip"], font=cf)
    chip = Image.new("RGBA", (int(tw + 64), chip_h), (0, 0, 0, 0)); cd = ImageDraw.Draw(chip)
    cd.rounded_rectangle((0, 0, int(tw + 63), chip_h - 1), 45, fill=CHIP)
    cd.text(((tw + 64) / 2, chip_h / 2), scene["chip"], font=cf, fill=COL["ink"], anchor="mm")
    els = icon_el + [dict(img=chip, cx=W / 2, cy=y + chip_h / 2, kind="chip")]
    y += chip_h + gap
    used = set()
    for (text, w, f, size, c), op in zip(rows, opts):
        if text:
            img, top = sprite(text, f, COL[c])
            kind = "text"
            if op.get("count"):  # number rolls up from 0; re-rendered per frame
                els.append(dict(img=img, cx=W / 2, cy=y + top + img.height / 2 - 4, kind="count",
                                text=text, font=f, color=COL[c], top=top))
                y += int(size * 1.2)
                continue
            if w == "ExtraBold" and c in ("red", "green"):
                k = "x" if c == "red" else "check"
                if k not in used:
                    used.add(k); kind = k
            # shift text left when an icon sits to its right, so the pair stays centred
            cx = W / 2 - ((ICON + 20) / 2 if kind in ("x", "check") else 0)
            els.append(dict(img=img, cx=cx, cy=y + top + img.height / 2 - 4, kind=kind))
        y += int(size * 1.2)
    if extra:
        y += 34
    for e in extra:
        e["cx"] = W / 2; e["cy"] = y + e["h"] / 2
        y += e["h"] + e["gap"]
        els.append(e)
    return els


def _fit(text, w, size, maxw):
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1))); f = font(w, size)
    while probe.textlength(text, font=f) > maxw and size > 24:
        size -= 2; f = font(w, size)
    return f


def table_els(tb):
    """scene["table"] = {"rows": [[header...], [cells...], ...], "highlight": [row idx], "size": px}.
    Row 0 is the header. Each row pops in on its own (one after another)."""
    if not tb:
        return []
    rows = tb["rows"]; hl = set(tb.get("highlight", []))
    size = tb.get("size", 50 if H > W else 54)
    tw = W - 140 if H > W else min(1500, W - 300)
    n = len(rows[0]); first = tw * (0.5 if n > 2 else 0.56); other = (tw - first) / max(1, n - 1)
    rh = int(size * 1.85); out = []
    for i, r in enumerate(rows):
        im = Image.new("RGBA", (int(tw), rh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if i == 0:
            fill, tc, wt = COL["ink"], (255, 255, 255), "ExtraBold"
        elif i in hl:
            fill, tc, wt = CHIP, COL["ink"], "ExtraBold"
        else:
            fill, tc, wt = (255, 255, 255) if i % 2 else (250, 248, 243), COL["ink"], "Bold"
        d.rounded_rectangle((0, 3, tw - 1, rh - 4), 18, fill=fill)
        x = 28
        for j, cell in enumerate(r):
            cw = first if j == 0 else other
            f = _fit(str(cell), wt, size, cw - 40)
            if j == 0:
                d.text((x, rh / 2), str(cell), font=f, fill=tc, anchor="lm")
            else:
                d.text((first + other * j - 28, rh / 2), str(cell), font=f, fill=tc, anchor="rm")
        out.append(dict(img=im, kind="text", h=rh, gap=6))
    return out


def bar_els(bars):
    """scene["bars"] = {"items": [[label, value, value_text, highlight?], ...], "size": px}.
    Horizontal bars that grow from the left, longest = biggest value."""
    if not bars:
        return []
    items = bars["items"]; size = bars.get("size", 50 if H > W else 52)
    tw = W - 160 if H > W else min(1500, W - 300)
    vmax = max(float(it[1]) for it in items) or 1.0
    out = []
    for it in items:
        label, val, vt = it[0], float(it[1]), str(it[2]); hlt = len(it) > 3 and it[3]
        lf = _fit(label, "Bold", size, tw); vf = font("ExtraBold", int(size * 1.1))
        lab, _ = sprite(label, lf, COL["ink"]); vs, _ = sprite(vt, vf, COL["alert"] if hlt else COL["ink"])
        bh = int(size * 1.25); vw = vs.width + 24
        full = max(30, int((tw - vw) * val / vmax))
        h = lab.height + 8 + bh
        out.append(dict(img=lab, kind="bar", h=h, gap=26, tw=tw, bh=bh, full=full, vs=vs,
                        color=COL["alert"] if hlt else COL["ink"]))
    return out


def render_scene(scene, idx, n_scenes, dur, bg, out_path, sfx_track, t0, series=""):
    els = layout(scene)
    nframes = int(round(dur * FPS))
    n_content = sum(1 for e in els if e["kind"] != "chip")
    if idx == 0:
        times = [0.0] * len(els)
    else:
        step = min(0.45, dur * 0.55 / max(1, n_content))
        times, k = [], 0
        for e in els:
            if e["kind"] == "chip":
                times.append(0.0)
            else:
                times.append(0.12 + k * step); k += 1
    icons = {"x": make_icon("x"), "check": make_icon("check")}
    blobs = blob_layer(bg, 11 + idx) if scene.get("_blobs", True) else []
    for e, ta in zip(els, times):  # rolling numbers tick while they count
        if e["kind"] == "count":
            for k in range(14):
                mix(sfx_track, sfx_tick(), t0 + ta + 0.1 + k * 0.06)
            mix(sfx_track, sfx_ding(), t0 + ta + 0.1 + 0.9)
    if idx > 0:
        mix(sfx_track, sfx_whoosh(), t0)
    for e, ta in zip(els, times):
        if e["kind"] == "x":
            mix(sfx_track, sfx_buzz(), t0 + ta + 0.15)
        elif e["kind"] == "check":
            mix(sfx_track, sfx_ding(), t0 + ta + 0.15)
        elif e["kind"] in ("text", "bar") and idx > 0:
            mix(sfx_track, sfx_pop(), t0 + ta)
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                             "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), out_path + ".tmp.mp4"],
                            stdin=subprocess.PIPE)
    for fi in range(nframes):
        t = fi / FPS
        frame = Image.new("RGB", (W, H), bg)
        tt = t0 + t
        for b in blobs:
            bx = b["x"] + b["ax"] * np.sin(b["sp"] * tt * 2 + b["ph"]); by_ = b["y"] + b["ay"] * np.cos(b["sp"] * tt * 1.6 + b["ph"])
            frame.paste(b["img"], (int(bx - b["img"].width / 2), int(by_ - b["img"].height / 2)), b["img"])
        for e, ta in zip(els, times):
            p = 1.0 if (idx == 0 and e["kind"] != "count") else (t - ta) / 0.25
            if p < 0:
                continue
            img = e["img"]
            if e["kind"] == "count":
                g = min(1.0, max(0.0, (t - ta - 0.1) / 0.9)); g = 1 - (1 - g) ** 3
                img, _ = sprite(count_text(e["text"], g), e["font"], e["color"])
            if e["kind"] == "icon":  # gentle float + wobble, bounce in on later scenes
                bob = 10 * np.sin(2 * np.pi * 0.7 * t)
                img = img.rotate(4 * np.sin(2 * np.pi * 0.5 * t), resample=Image.BICUBIC)
                if p < 1:
                    s_ = 0.3 + 0.7 * ease_back(p)
                    img = img.resize((max(1, int(img.width * s_)), max(1, int(img.height * s_))), Image.BILINEAR)
                frame.paste(img, (int(e["cx"] - img.width / 2), int(e["cy"] - img.height / 2 + bob)), img)
                continue
            if idx == 0 and e["kind"] in ("text", "x") and e["img"].height > 110 and p >= 1:
                # hook: the big line breathes so the first frame is not static
                s_ = 1 + 0.035 * np.sin(2 * np.pi * 1.4 * t)
                img = img.resize((int(img.width * s_), int(img.height * s_)), Image.BILINEAR)
            if p < 1:
                s = 0.6 + 0.4 * ease_back(p)
                img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
                a = img.getchannel("A").point(lambda v, m=min(1.0, p * 2): int(v * m)); img.putalpha(a)
            if e["kind"] == "bar":  # label left-aligned, bar grows from the left, value at its tip
                left = int(e["cx"] - e["tw"] / 2); top = int(e["cy"] - e["h"] / 2)
                frame.paste(img, (left, top), img)
                g = 1.0 if idx == 0 else min(1.0, max(0.0, (t - ta - 0.1) / 0.7))
                g = 1 - (1 - g) ** 3
                by = top + e["img"].height + 8; bw = max(1, int(e["full"] * g))
                ImageDraw.Draw(frame).rounded_rectangle((left, by, left + bw, by + e["bh"]), e["bh"] // 2, fill=e["color"])
                if g > 0.6:
                    vs = e["vs"]; frame.paste(vs, (left + bw + 18, by + e["bh"] // 2 - vs.height // 2), vs)
                continue
            x = int(e["cx"] - img.width / 2); y = int(e["cy"] - img.height / 2)
            frame.paste(img, (x, y), img)
            if e["kind"] in ("x", "check"):
                pi = 1.0 if idx == 0 else (t - ta - 0.15) / 0.25
                if pi > 0:
                    si = ease_back(pi) if pi < 1 else 1.0
                    ic = icons[e["kind"]]
                    if si != 1.0:
                        ic = ic.resize((max(1, int(ICON * si)), max(1, int(ICON * si))), Image.BILINEAR)
                    ix = int(e["cx"] + e["img"].width / 2 + 20 + ICON / 2 - ic.width / 2)
                    iy = int(e["cy"] - ic.height / 2)
                    frame.paste(ic, (ix, iy), ic)
        d = ImageDraw.Draw(frame)
        if W > H:  # landscape (long video): thin progress bar at the bottom instead of dots
            d.rectangle((0, H - 10, W, H), fill=(214, 207, 194))
            d.rectangle((0, H - 10, int(W * (idx + t / max(dur, 0.1)) / n_scenes), H), fill=COL["ink"])
        else:
            # thin progress bar on top (shows the end is near) + scene dots
            d.rectangle((0, 0, W, 12), fill=(214, 207, 194))
            d.rectangle((0, 0, int(W * (idx + t / max(dur, 0.1)) / n_scenes), 12), fill=COL["alert"])
            x0 = W / 2 - (n_scenes * 40 - 22) / 2
            for j in range(n_scenes):
                cx = x0 + j * 40
                d.ellipse((cx, 1500, cx + 18, 1518), fill=COL["ink"] if j <= idx else (214, 207, 194))
        z = 1.0 + 0.045 * (t / max(dur, 0.1))  # slow zoom-in
        if z > 1.0005:
            cw, ch = W / z, H / z
            frame = frame.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))).resize((W, H), Image.BILINEAR)
        if series:  # small series tag, top-left, not zoomed so it stays put
            d = ImageDraw.Draw(frame); sf_ = font("ExtraBold", 38)
            tw = d.textlength(series, font=sf_)
            ty = 400 if H > W else 50
            d.rounded_rectangle((70, ty, 70 + tw + 44, ty + 64), 32, fill=COL["ink"])
            d.text((70 + 22, ty + 32), series, font=sf_, fill=(255, 255, 255), anchor="lm")
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed")
    os.replace(out_path + ".tmp.mp4", out_path)


def main(spec_path, out_path):
    global W, H
    spec = json.load(open(spec_path))
    if spec.get("format") == "landscape":  # 16:9 long video for YouTube
        W, H = 1920, 1080
    bg = THEMES.get(spec.get("theme", "cream"), THEMES["cream"])
    scenes = spec["scenes"]
    k = Kokoro(f"{MODELS}/kokoro-v1.0.int8.onnx", f"{MODELS}/voices-v1.0.bin")
    tmp = tempfile.mkdtemp()
    voices, durs = [], []
    mode = spec.get("voice_mode", "en_only")
    for i, sc in enumerate(scenes):
        segs = [(l, t) for l, t in sc["voice"] if mode != "en_only" or l == "en"]
        if mode == "id_edge":
            segs = [(l, t) for l, t in sc["voice"] if l == "id"]
        if mode == "id_edge" and segs:
            s = tts_edge(" ".join(t for _, t in segs), spec.get("edge_voice", "id-ID-ArdiNeural"),
                         spec.get("edge_rate", "+12%"), spec.get("edge_pitch", "+4Hz"))
        elif segs:
            ph = " ".join(k.tokenizer.phonemize(t, "en-us" if l == "en" else "id") for l, t in segs)
            s, sr = k.create(ph, voice=VOICE, speed=1.05 if mode == "en_only" else 1.12, is_phonemes=True)
        else:
            s = np.zeros(0, np.float32)
        # with Indonesian shown only as text, give viewers time to read the screen
        chars = sum(len(b[0]) for b in sc["blocks"])
        min_len = (1.3 + 0.04 * chars) if mode == "en_only" else 0.0
        if len(s) < min_len * SR:
            s = np.concatenate([s.astype(np.float32), np.zeros(int(min_len * SR) - len(s), np.float32)])
        lead = np.zeros(int(SR * (0.0 if i == 0 else 0.12)), np.float32)
        pad = np.zeros(int(SR * (0.25 if i < len(scenes) - 1 else 0.9)), np.float32)
        s = np.concatenate([lead, s.astype(np.float32), pad])
        nf = int(np.ceil(len(s) / SR * FPS)); n = int(round(nf * SR / FPS))
        s = np.concatenate([s, np.zeros(max(0, n - len(s)), np.float32)])[:n]
        voices.append(s); durs.append(nf / FPS)
    voice = np.concatenate(voices)
    sfx = np.zeros(len(voice) + SR, np.float32)
    files, t0 = [], 0.0
    for i, sc in enumerate(scenes):
        part = f"{tmp}/s{i}.mp4"
        render_scene(sc, i, len(scenes), durs[i], bg, part, sfx, t0, spec.get("series", ""))
        files.append(part); t0 += durs[i]
    audio = voice + 0.55 * sfx[: len(voice)]
    if spec.get("music"):  # optional background loop, mainly for text-only videos
        bed = music_bed(len(voice)); fade = min(len(bed), int(SR * 0.8))
        bed[-fade:] *= np.linspace(1, 0, fade)
        audio = audio + float(spec.get("music_gain", 0.35 if mode == "id_edge" else 0.8)) * bed
    peak = float(np.max(np.abs(audio))) or 1.0
    if peak > 0.98:
        audio = audio * (0.98 / peak)
    sf.write(f"{tmp}/audio.wav", audio, SR)
    with open(f"{tmp}/list.txt", "w") as fh:
        fh.writelines(f"file '{f}'\n" for f in files)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
                    "-c", "copy", f"{tmp}/video.mp4"], check=True)
    out_tmp = out_path + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/video.mp4", "-i", f"{tmp}/audio.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    out_tmp], check=True)
    os.replace(out_tmp, out_path)
    print(out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
