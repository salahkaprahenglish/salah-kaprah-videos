"""Render a Pejuang NIP video with the Remotion template (remotion/), from the same JSON spec as make_short.py.

Usage: python3 -I tools/render_video.py spec.json out.mp4

What it does:
1. Narration per scene with the Indonesian neural voice (edge-tts, default id-ID-ArdiNeural +12% +4Hz),
   including the time of every spoken word (for karaoke captions and for syncing the text).
2. Works out scene lengths and when each element appears (a line pops in when Ardi says one of its
   words; otherwise lines are staggered), and builds one audio track: voice + sound effects + music bed.
3. Renders the visuals with Remotion (remotion/src/Video.tsx) and muxes the audio.

Spec: same fields as make_short.py (theme, series, format "landscape", scenes[chip, icon, voice,
blocks, table, bars], block option {"count": true}). Extra: "captions": false to hide karaoke captions,
"theme" can also be "lilac".
Mascot (optional, per scene): "character": {"expr": "kaget|senang|sedih|kesal|mikir|semangat|panik|datar",
"pose": "map|semangat|pusing|tunjuk"} draws Si Pejuang NIP (replaces the icon; mouth moves with the narration);
"bubble": {"text": "Kapan jadi PNS?", "from": "Mertua"} adds a speech bubble from another person.
"bg": "ruang_tamu" puts a clay scene behind (assets/bg: ruang_tamu, kamar_kos, teras, jalan_kampung, warkop,
ruang_ujian, kantor, taman); text then sits on a white card. "with": {"who": "mertua", "expr": "tanya|skeptis"}
adds a second character next to Si Pejuang. The voice text should use words for numbers (screen keeps exact figures).
Needs: node + `npm install` in remotion/ (tools/setup.sh does it), edge-tts, network access to
speech.platform.bing.com, Chromium (Playwright's is used if present).
"""
import asyncio, glob, json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import make_short as ms  # noqa: E402  (sound effects, music bed, sample rate)

SR = ms.SR
FPS = 30


def tts_words(text, voice, rate, pitch):
    """Narration audio (float32 @ SR) + word timings [(start_s, end_s, word)]."""
    import edge_tts
    ca = "/root/.ccr/ca-bundle.crt"
    if os.path.exists(ca):
        os.environ.setdefault("SSL_CERT_FILE", ca)
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")

    async def run():
        c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary", proxy=proxy)
        audio, words = bytearray(), []
        async for ch in c.stream():
            if ch["type"] == "audio":
                audio += ch["data"]
            elif ch["type"] == "WordBoundary":
                words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
        return bytes(audio), words

    for attempt in range(3):
        try:
            mp3, words = asyncio.run(run())
            if len(mp3) > 1000:
                break
        except Exception as e:  # network hiccup: retry
            err = e
    else:
        raise RuntimeError(f"edge-tts failed: {text[:40]} ({err if 'err' in dir() else 'no audio'})")
    d = tempfile.mkdtemp()
    open(f"{d}/v.mp3", "wb").write(mp3)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{d}/v.mp3", "-ac", "1", "-ar", str(SR), f"{d}/v.wav"], check=True)
    a, _ = sf.read(f"{d}/v.wav", dtype="float32")
    return a, words


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def fr(s):
    return int(round(s * FPS))


def main(spec_path, out_path):
    spec = json.load(open(spec_path))
    landscape = spec.get("format") == "landscape"
    width, height = (1920, 1080) if landscape else (1080, 1920)
    voice = spec.get("edge_voice", "id-ID-ArdiNeural")
    rate, pitch = spec.get("edge_rate", "+12%"), spec.get("edge_pitch", "+4Hz")
    scenes_out, tracks, t_cursor = [], [], 0.0
    sfx_events = []  # (time_s, kind)
    n = len(spec["scenes"])
    for i, sc in enumerate(spec["scenes"]):
        text = " ".join(t for l, t in sc.get("voice", []) if l == "id").strip()
        if text:
            a, words = tts_words(text, voice, rate, pitch)
        else:
            a, words = np.zeros(0, np.float32), []
        lead = 0.0 if i == 0 else 0.15
        chars = sum(len(b[0]) for b in sc["blocks"])
        if sc.get("table"):
            chars += sum(len(" ".join(r)) for r in sc["table"]["rows"])
        min_len = 1.3 + 0.03 * chars
        body = max(len(a) / SR, min_len if not text else 0)
        if any(len(b) > 4 and isinstance(b[4], dict) and b[4].get("count") for b in sc["blocks"]):
            body = max(body, 1.6)  # leave room for the count-up to land
        pad = 0.35 if i < n - 1 else 1.1
        dur_f = max(fr(lead + body + pad), 20)
        start_s = t_cursor
        tracks.append((start_s + lead, a))
        words_f = [{"s": fr(lead + s), "e": fr(lead + e), "w": w} for s, e, w in words]
        dur_s = dur_f / FPS

        # --- when does each element appear (seconds from scene start)?
        blocks = []
        n_el = sum(1 for b in sc["blocks"] if b[0]) + (len(sc["table"]["rows"]) if sc.get("table") else 0) + (len(sc["bars"]["items"]) if sc.get("bars") else 0)
        step = min(0.45, (len(a) / SR if text else dur_s) * 0.55 / max(1, n_el))
        prev, k, ptr = 0.0, 0, 0
        nw = [norm(w) for _, _, w in words]

        def place(tokens):
            nonlocal prev, k, ptr
            stag = 0.15 + k * step
            sync = None
            for j in range(ptr, len(nw)):
                if nw[j] and nw[j] in tokens:
                    sync = lead + words[j][0] - 0.08; ptr = j + 1
                    break
            # follow the narration, but never leave the screen empty: sync only if it is close to the stagger
            t = sync if (sync is not None and sync < dur_s - 0.8 and sync <= stag + 0.9) else stag
            if k == 0:
                t = min(t, 0.35)
            t = max(t, prev + (0.22 if k else 0.12))
            prev = t; k += 1
            return t

        for b in sc["blocks"]:
            text_b, weight, size, color = b[0], b[1], b[2], b[3]
            opt = b[4] if len(b) > 4 and isinstance(b[4], dict) else {}
            if not text_b:
                blocks.append({"text": "", "weight": weight, "size": size, "color": color, "at": 0})
                continue
            toks = {norm(w) for w in text_b.split() if len(norm(w)) >= 3 and not norm(w).isdigit()}
            t = 0.0 if i == 0 else place(toks)
            blocks.append({"text": text_b, "weight": weight, "size": size, "color": color, "count": bool(opt.get("count")), "at": fr(t)})
            if i > 0:
                if opt.get("count"):
                    for q in range(12):
                        sfx_events.append((start_s + t + (3 + q * 2.4) / FPS, "tick"))
                    sfx_events.append((start_s + t + 32 / FPS, "ding"))
                elif weight == "ExtraBold" and color == "red":
                    sfx_events.append((start_s + t + 8 / FPS, "buzz"))
                elif weight == "ExtraBold" and color == "green":
                    sfx_events.append((start_s + t + 8 / FPS, "ding"))
                else:
                    sfx_events.append((start_s + t, "pop"))
        out = {"from": fr(start_s), "dur": dur_f, "chip": sc["chip"], "iconAt": 2, "blocks": blocks, "words": words_f}
        if sc.get("icon"):
            if not os.path.exists(os.path.join(ROOT, "assets", "emoji", sc["icon"] + ".png")):
                raise ValueError(f"unknown icon {sc['icon']} (see assets/emoji/index.json)")
            out["icon"] = sc["icon"]
            if sc.get("icon_size"):
                out["iconSize"] = sc["icon_size"]
        if sc.get("character"):
            out["character"] = sc["character"]  # mascot "Si Pejuang NIP" (remotion/src/Pejuang.tsx)
        for k in ("bg", "with"):
            if sc.get(k):
                out[k] = sc[k]  # bg: assets/bg/<name>.jpg; with: second clay character, e.g. {"who": "mertua", "expr": "tanya"}
        if sc.get("bubble"):
            bb = sc["bubble"] if isinstance(sc["bubble"], dict) else {"text": sc["bubble"]}
            out["bubble"] = {"text": bb["text"], "from": bb.get("from", ""), "at": 0 if i == 0 else 4}
        if sc.get("table"):
            nb = sum(1 for b in sc["blocks"] if b[0])
            tb = sc["table"]; t0 = 0.0 if i == 0 else 0.3 + 0.3 * nb
            ats = [fr(t0 + r * 0.16) for r in range(len(tb["rows"]))]
            out["table"] = {"rows": tb["rows"], "highlight": tb.get("highlight", []), "size": max(tb.get("size", 46), 40 if not landscape else 42), "at": ats}
            if i > 0:
                sfx_events += [(start_s + a_ / FPS, "pop") for a_ in ats]
            prev = t0 + len(tb["rows"]) * 0.16
        if sc.get("bars"):
            nb = sum(1 for b in sc["blocks"] if b[0])
            bb = sc["bars"]; t0 = 0.0 if i == 0 else 0.3 + 0.3 * nb
            ats = [fr(t0 + r * 0.25) for r in range(len(bb["items"]))]
            out["bars"] = {"items": bb["items"], "size": max(bb.get("size", 46), 44 if not landscape else 44), "at": ats}
            if i > 0:
                sfx_events += [(start_s + a_ / FPS, "pop") for a_ in ats]
        if i > 0:
            sfx_events.append((start_s, "whoosh"))
        scenes_out.append(out)
        t_cursor += dur_f / FPS
    total_f = fr(t_cursor)

    # --- audio: voice + sfx + music
    L = int(total_f / FPS * SR) + SR
    voice_tr = np.zeros(L, np.float32); sfx_tr = np.zeros(L, np.float32)
    for at, a in tracks:
        ms.mix(voice_tr, a.astype(np.float32), at)
    gen = {"pop": ms.sfx_pop, "ding": ms.sfx_ding, "buzz": ms.sfx_buzz, "whoosh": ms.sfx_whoosh, "tick": ms.sfx_tick}
    for at, kind in sfx_events:
        ms.mix(sfx_tr, gen[kind]().astype(np.float32), at)
    audio = voice_tr + 0.5 * sfx_tr
    if spec.get("music", True):
        bed = ms.music_bed(L); fade = int(SR * 0.8); bed[-fade:] *= np.linspace(1, 0, fade)
        audio += float(spec.get("music_gain", 0.32)) * bed
    audio = audio[: int(total_f / FPS * SR)]
    peak = float(np.max(np.abs(audio))) or 1.0
    if peak > 0.98:
        audio *= 0.98 / peak
    tmp = tempfile.mkdtemp()
    sf.write(f"{tmp}/audio.wav", audio, SR)

    props = {"scenes": scenes_out, "total": total_f, "width": width, "height": height, "fps": FPS,
             "theme": spec.get("theme", "cream"), "series": spec.get("series", ""), "captions": spec.get("captions", True)}
    json.dump(props, open(f"{tmp}/props.json", "w"), ensure_ascii=False)

    chrome = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux64/chrome"))
    cmd = ["npx", "remotion", "render", "src/index.ts", "Video", f"{tmp}/video.mp4", f"--props={tmp}/props.json",
           f"--public-dir={os.path.join(ROOT, 'assets')}", "--log=error", f"--concurrency={os.cpu_count() or 4}"]
    if chrome:
        cmd.append(f"--browser-executable={chrome[-1]}")
    subprocess.run(cmd, cwd=os.path.join(ROOT, "remotion"), check=True)
    fix_glitches(f"{tmp}/video.mp4", width, height)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/video.mp4", "-i", f"{tmp}/audio.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", out_path + ".tmp.mp4"], check=True)  # re-encode: keeps long videos < 100 MB (GitHub limit)
    os.replace(out_path + ".tmp.mp4", out_path)
    print(out_path)


def fix_glitches(path, width, height):
    """Chromium sometimes hands Remotion a broken frame (tiled copies of the layout, or a half-drawn
    frame), mostly under CPU load. Find single frames that differ strongly from both neighbours while
    the neighbours match each other, and replace them with the previous frame (in place)."""
    sw, sh = (48, 85) if height > width else (96, 54)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", f"scale={sw}:{sh},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, sh, sw).astype(np.float32)
    bad = set()
    for i in range(1, len(a) - 1):
        p_, n_ = np.abs(a[i] - a[i - 1]).mean(), np.abs(a[i] - a[i + 1]).mean()
        pn = np.abs(a[i - 1] - a[i + 1]).mean()
        if min(p_, n_) > 6 and pn < min(p_, n_) / 3:
            bad.add(i)
    if not bad:
        return
    print(f"fixing {len(bad)} glitched frame(s): {sorted(bad)}")
    sz = width * height * 3
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = path + ".fix.mp4"
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    prev, i = None, 0
    while True:
        fr_ = dec.stdout.read(sz)
        if len(fr_) < sz:
            break
        if i in bad and prev is not None:
            fr_ = prev
        enc.stdin.write(fr_); prev = fr_; i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    os.replace(out, path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
