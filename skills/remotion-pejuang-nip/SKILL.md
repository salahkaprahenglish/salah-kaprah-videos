---
name: remotion-pejuang-nip
description: Make and polish Pejuang NIP videos (YouTube Shorts / Reels / TikTok and long YouTube videos about CPNS) with the channel's Remotion template in salahkaprahenglish/salah-kaprah-videos — spec format, the Si Pejuang NIP clay mascot + backgrounds, story-episode recipes, Remotion animation best practices, and the render/QA checklist. Use whenever writing a spec in specs/, rendering with tools/render_video.py, editing remotion/src, adding new characters/backgrounds, or when asked to raise video quality.
---

# Remotion for Pejuang NIP

The channel's videos are rendered by `python3 -I tools/render_video.py specs/X.json shorts/X.mp4`:
edge-tts narration (Ardi) with word timings → scene timing → Remotion (`remotion/src/Video.tsx`,
`Pejuang.tsx`, `theme.ts`) → ffmpeg mux. Read the docstrings of `tools/render_video.py` and
`tools/make_short.py` first; this skill adds the craft on top.

## 1. Spec cheat-sheet (one JSON per video)

Top level: `theme` (cream | mint | sky | peach | lilac), `series` (tag top-left), `music: true`,
`voice_mode: "id_edge"`, optional `format: "landscape"` (long video) and `thumbnail`.

Per scene:
| field | what it does |
|---|---|
| `chip` | yellow label (short, CAPS) |
| `voice` | `[["id", "kalimat santai, angka ditulis dengan kata"]]` — drives scene length + karaoke captions |
| `blocks` | `[text, Bold/ExtraBold, size, ink/red/green/muted/alert, {"count": true}?]` |
| `icon` | Twemoji sticker (assets/emoji/index.json) — data scenes |
| `table` / `bars` | comparisons of numbers |
| `character` | Si Pejuang NIP clay: `{"expr": datar, kaget, mikir, semangat, panik, senang, sedih, kesal, tunjuk}` (replaces icon) |
| `with` | second clay character beside him: `{"who": "mertua", "expr": "tanya" or "skeptis"}` |
| `bubble` | speech bubble from someone else: `{"text": "Kapan jadi PNS?", "from": "Mertua"}` |
| `bg` | clay scene behind: ruang_tamu, kamar_kos, teras, jalan_kampung, warkop, ruang_ujian, kantor, taman (text moves onto a white card) |

## 2. Story episode recipe (seri SI PEJUANG NIP #N, 22–27 s, 5 scenes)

1. **Konflik** (frame 0 readable, ≤ 8 words on screen): `bg` + `character` (kaget/panik) + `bubble`/`with`.
2. **Mikir**: one verified fact with `count` + small source line (muted, ~40 px).
3. **Usaha**: semangat, short checklist.
4. **Twist**: panik/sedih + second fact (still sourced).
5. **Payoff + CTA**: tunjuk/senang, "Ikuti Si Pejuang sampai dapat NIP", promise the next episode concretely.

Rules: comedy is about the applicant's struggle — never mock an instansi/ASN, never "bocoran",
never promise kelulusan; every number from a regulation or major outlet; jadwal after pendaftaran
"bisa berubah". Change `bg` when the story moves; change `expr` every scene; never the same
expression twice in a row.

## 3. Remotion craft (why things are built the way they are)

- Everything is a function of `useCurrentFrame()` — no CSS transitions/animations, no `Math.random()`
  (use the seeded `rnd(i)`), no timers. Renders must be deterministic.
- Motion: `spring({frame: f - at, fps, config: {damping: 10–12, stiffness: 120–150}})` for pops,
  `interpolate(..., clamp)` for fades/slides. Always clamp.
- Timeline: each scene is a `<Sequence from dur>`; inside it the frame restarts at 0. Element
  timings come from narration word timings (`at` in frames) so text appears when Ardi says it.
- Assets: put files under `assets/` and load with `staticFile()` + Remotion `<Img>` (waits for load;
  plain `<img>` can render blank frames).
- Quality levers that are cheap here: camera punch/shake on count-up landings, subtle Ken Burns on
  `bg` (already on), squash-and-stretch on the mascot while talking (on), sound effects aligned to
  pops (on), a whoosh on scene change (on). Next ideas worth adding: `@remotion/transitions`
  (slide/wipe between scenes), parallax (character and bg move at different speeds), light
  vignette on night scenes, a second mouth state per expression for real lip-flap.
- Keep text short; the card must stay inside the 1080×1920 safe area (top 300 px holds the series tag,
  bottom ~500 px holds captions and platform UI).

## 4. New characters / backgrounds (free, via Gemini "Nano Banana")

- Character expression: attach the reference image, prompt "Same character … keep EVERYTHING identical
  … FULL BODY head to shoes … perfectly flat solid pure green #00FF00 background, no floor, no shadow …
  Expression and pose: …". One image per message, never a grid.
- Key it: `python3 -I tools/key_pejuang.py assets/<who> expr=path.jpg …` (crops every expression with the
  same box so switching does not jump). Add `<who>`'s aspect ratio to `AR` in `Pejuang.tsx`.
- Background: "3D clay animation style environment … Scene: … Empty, NO people, NO text, NO logos …
  vertical 9:16 … center open floor". Save as `assets/bg/<name>.jpg` 1080×1920 (ImageOps.fit, q86).
- Reject images with wrong card text ("Nip"), extra heads/limbs, changed outfit, or real logos.

## 5. Render & QA checklist (do not schedule before all pass)

1. Render **one video at a time** (parallel renders on 2 CPUs cause broken frames).
   `render_video.py` auto-detects and patches single broken frames ("fixing N glitched frame(s)").
2. `ffprobe` duration: Short 22–27 s, long 6–12 min; file < 100 MB.
3. Look at frame 0 + one frame per scene after its animation (contact sheet) with Read:
   no clipped/overlapping text, card not covering the face, numbers match the source, series tag right.
4. Long video: frames at every chapter start; chapter timestamps from the scene `from` values.
5. Re-render to a new name (`-v2`) once pushed (raw.githubusercontent cache).
