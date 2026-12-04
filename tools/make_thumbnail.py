"""YouTube thumbnail (1280x720 JPG) for a long video, from the spec's "thumbnail" field.

Usage: python3 -I tools/make_thumbnail.py specs/cpns-long-NN-slug.json shorts/cpns-long-NN-slug-thumb.jpg

Spec field: "thumbnail": {"top": "MINIMAL BENAR", "big": "13 SOAL", "icon": "target", "tag": "CPNS 2026"}
Rules (skill thumbnail-design): top = 1-3 words, big = 1 number/word (≤ 9 characters) that the video answers; 0-4 words total,
never a copy of the title (the title tells, the thumbnail shows); the icon must not contradict the
facts (e.g. no calendar sticker showing another date),
same numbers as the video (no clickbait the video does not deliver). Icon names: assets/emoji/index.json.
Upload via Metricool youtube post field videoThumbnailUrl (works only once the channel is verified).
"""
import glob, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(spec_path, out_path):
    spec = json.load(open(spec_path))
    th = spec.get("thumbnail")
    if not th:
        raise SystemExit("spec has no 'thumbnail' field")
    tmp = tempfile.mkdtemp()
    json.dump(th, open(f"{tmp}/props.json", "w"), ensure_ascii=False)
    chrome = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux64/chrome"))
    cmd = ["npx", "remotion", "still", "src/index.ts", "Thumbnail", f"{tmp}/t.png", f"--props={tmp}/props.json",
           f"--public-dir={os.path.join(ROOT, 'assets')}", "--log=error"]
    if chrome:
        cmd.append(f"--browser-executable={chrome[-1]}")
    subprocess.run(cmd, cwd=os.path.join(ROOT, "remotion"), check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{tmp}/t.png", "-q:v", "2", out_path], check=True)
    print(out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
