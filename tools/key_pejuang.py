"""Turn Gemini green-screen renders of Si Pejuang NIP into transparent PNGs for the Remotion template.

Usage: python3 -I tools/key_pejuang.py out_dir expr=path.jpg [expr=path.jpg ...]
Keys out the green background (incl. lighter floor + shadow), removes green spill on edges,
crops every image with the SAME box (union of all characters) so switching expressions does
not make the character jump, and scales to 1400 px high.
"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

def key(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.maximum(r, b)
    green = g - m                      # how much greener than the other channels
    alpha = np.clip(1.0 - (green - 25) / 45.0, 0, 1)   # >70 = fully background, <25 = fully subject
    # despill: pull green down to the max of r/b on semi-transparent / edge pixels
    spill = np.clip(green, 0, None)
    g2 = np.where(spill > 0, np.minimum(g, m + 8), g)
    rgb = np.stack([r, g2, b], -1)
    al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    im = Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).convert("RGBA")
    im.putalpha(al)
    # drop tiny islands (noise): keep alpha only where a 25px neighbourhood is mostly subject
    return im

def main():
    out = sys.argv[1]; pairs = [p.split("=", 1) for p in sys.argv[2:]]
    ims = {e: key(p) for e, p in pairs}
    boxes = [im.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox() for im in ims.values()]
    x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes); x1 = max(b[2] for b in boxes); y1 = max(b[3] for b in boxes)
    pad = 20; box = (max(0, x0 - pad), max(0, y0 - pad), x1 + pad, y1 + pad)
    os.makedirs(out, exist_ok=True)
    for e, im in ims.items():
        c = im.crop(box); s = 1400 / c.height
        c = c.resize((round(c.width * s), 1400), Image.LANCZOS)
        c.save(os.path.join(out, f"{e}.png"), optimize=True)
        print(e, c.size)
    print("box", box)

if __name__ == "__main__":
    main()
