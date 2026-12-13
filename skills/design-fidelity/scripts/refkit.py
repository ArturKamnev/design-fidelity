#!/usr/bin/env python3
"""refkit: measure a reference image and compare it with a screenshot of your build.

Run:  python scripts/refkit.py <command> ...     (Pillow required, numpy optional)
Coordinates are FRACTIONS (0..1) of the image size, so one line works on a reference
and on a screenshot of a different pixel size.

Commands
  palette IMG [--k 8]                          dominant colours + saturated accents
  sample IMG x1 y1 x2 y2 [--n 9] [--radius R] [--vs SHOT]
                                               colour stops along a line; --vs: same line on SHOT + delta
  crop IMG x0 y0 x1 y1 [--scale 3] [-o OUT]    zoomed region for close inspection
  grid IMG [-o OUT]                            10% measuring grid
  compare REF SHOT [--region x0 y0 x1 y1] [--shot-region a b c d | --ref-only] [-o OUT]
                                               reference | result | 50% overlay, gridded, with palettes
  diff REF SHOT [--region ...] [--cells 4] [-o OUT]
                                               heat map of differences + score per grid cell
  contrast IMG x0 y0 x1 y1 [--min 4.5]  |  contrast --fg HEX --bg HEX
                                               WCAG contrast of text in a screenshot region (worst background)
  shot URL|FILE [--size 1440x900] [--wait 3000] [--scale 1] [-o OUT]
                                               fresh headless screenshot (Chrome/Edge/Chromium or Playwright)

Images go to ./refkit-out/ unless -o is given.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OUT_DIR = Path.cwd() / "refkit-out"


def _pil():
    try:
        from PIL import Image, ImageDraw
        return Image, ImageDraw
    except ImportError:
        sys.exit("refkit needs Pillow:  python -m pip install pillow   (numpy optional)")


def hexc(rgb) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb[:3])


def lum(rgb) -> float:
    """WCAG relative luminance."""
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def out_path(name: str, given: str | None) -> Path:
    if given:
        p = Path(given)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUT_DIR / name


def _box(img, box):
    """Fractional box -> pixel box, validated."""
    x0, y0, x1, y1 = box
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        sys.exit("Regions are fractions: 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1")
    b = (int(x0 * img.width), int(y0 * img.height), int(x1 * img.width), int(y1 * img.height))
    if b[0] == b[2] or b[1] == b[3]:
        sys.exit("Region is empty at this image size")
    return b


# ------------------------------------------------------------------ palette
def _sat(rgb):
    mx, mn = max(rgb), min(rgb)
    return 0 if mx == 0 else (mx - mn) / mx


def _clusters(img, n=24):
    """k-means++ on a thumbnail (numpy); Pillow median cut without numpy."""
    Image, _ = _pil()
    small = img.convert("RGB")
    small.thumbnail((200, 200))
    try:
        import numpy as np
        px = np.asarray(small, dtype=np.float32).reshape(-1, 3)
        rng = np.random.default_rng(7)
        cent = [px[rng.integers(len(px))]]
        for _ in range(n - 1):  # k-means++ keeps small saturated accents (glows, CTAs)
            d = np.min(((px[:, None, :] - np.array(cent)[None]) ** 2).sum(-1), axis=1)
            cent.append(px[rng.choice(len(px), p=d / d.sum())] if d.sum() else px[0])
        cent = np.array(cent)
        for _ in range(12):
            lab = np.argmin(((px[:, None, :] - cent[None]) ** 2).sum(-1), axis=1)
            for j in range(n):
                sel = px[lab == j]
                if len(sel):
                    cent[j] = sel.mean(0)
        counts = np.bincount(lab, minlength=n)
        raw = [(tuple(int(v) for v in cent[j]), int(counts[j])) for j in np.argsort(-counts) if counts[j]]
        total = len(px)
    except ImportError:
        q = small.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()
        raw = [((pal[i * 3], pal[i * 3 + 1], pal[i * 3 + 2]), c) for c, i in sorted(q.getcolors(), reverse=True)]
        total = small.width * small.height
    merged = []
    for rgb, c in raw:
        c = c / total
        for m in merged:
            if sum((a - b) ** 2 for a, b in zip(m[0], rgb)) < 16 ** 2:
                m[1] += c
                break
        else:
            merged.append([rgb, c])
    return merged


def palette(img, k=8):
    return [(tuple(rgb), s) for rgb, s in sorted(_clusters(img), key=lambda m: -m[1])[:k]]


def accents(img, k=4):
    cand = [m for m in _clusters(img, 32) if _sat(m[0]) > 0.35 and max(m[0]) > 60 and m[1] > 0.002]
    return [(tuple(rgb), s) for rgb, s in sorted(cand, key=lambda m: -_sat(m[0]) * m[1] ** 0.5)[:k]]


def cmd_palette(a):
    Image, _ = _pil()
    img = Image.open(a.img)
    print(f"{a.img}  {img.width}x{img.height}")
    for rgb, share in palette(img, a.k):
        print(f"  {hexc(rgb)}  {share * 100:5.1f}%  L={lum(rgb):.2f}")
    acc = accents(img)
    if acc:
        print("  accents: " + "  ".join(f"{hexc(c)} {s * 100:.1f}%" for c, s in acc))
    return 0


# ------------------------------------------------------------------ sample
def _avg_at(img, tx, ty, Image, radius):
    w, h = img.size
    r = max(2, min(w, h) // 200) if radius is None else radius
    x, y = int(tx * (w - 1)), int(ty * (h - 1))
    box = img.crop((max(0, x - r), max(0, y - r), min(w, x + r + 1), min(h, y + r + 1)))
    return (x, y), box.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))


def cmd_sample(a):
    """Colour stops along a line. Draw lines ACROSS edges, glows and transitions: that is where
    falloff and depth differ, and a whole-frame palette never shows it."""
    Image, _ = _pil()
    img = Image.open(a.img).convert("RGB")
    vs = Image.open(a.vs).convert("RGB") if a.vs else None
    if a.n < 2 or (a.radius is not None and a.radius < 0) or not all(0 <= c <= 1 for c in (a.x1, a.y1, a.x2, a.y2)):
        sys.exit("Expected --n >= 2, --radius >= 0 and coordinates in [0,1]")
    total = worst = 0
    for i in range(a.n):
        t = i / (a.n - 1)
        tx, ty = a.x1 + (a.x2 - a.x1) * t, a.y1 + (a.y2 - a.y1) * t
        (x, y), c = _avg_at(img, tx, ty, Image, a.radius)
        line = f"  {t * 100:5.1f}%  ({x},{y})  {hexc(c)}  L={lum(c):.3f}"
        if vs is not None:
            _, c2 = _avg_at(vs, tx, ty, Image, a.radius)
            d = sum(abs(p - q) for p, q in zip(c, c2))
            total += d
            worst = max(worst, d)
            line += f"   result {hexc(c2)}  L={lum(c2):.3f}  d={d}{'  <--' if d > 30 else ''}"
        print(line)
    if vs is not None:
        print(f"  mean d={total / a.n:.0f}  worst d={worst}   (d = |dR|+|dG|+|dB|, 0..765; "
              "compare the SHAPE of the falloff, not just the numbers)")
    return 0


# ------------------------------------------------------------------ crop / grid
def cmd_crop(a):
    Image, _ = _pil()
    img = Image.open(a.img).convert("RGB")
    box = _box(img, (a.x0, a.y0, a.x1, a.y1))
    part = img.crop(box)
    part = part.resize((part.width * a.scale, part.height * a.scale), Image.Resampling.LANCZOS)
    o = out_path(f"crop-{Path(a.img).stem}-{box[0]}-{box[1]}.png", a.o)
    part.save(o)
    print(f"{o}  region px {box}")
    return 0


def draw_grid(img):
    _, ImageDraw = _pil()
    img = img.convert("RGB")
    d = ImageDraw.Draw(img)
    w, h = img.size
    for i in range(1, 10):
        x, y = w * i // 10, h * i // 10
        col = (255, 0, 80) if i == 5 else (0, 220, 255)
        d.line([(x, 0), (x, h)], fill=col, width=1)
        d.line([(0, y), (w, y)], fill=col, width=1)
        d.text((x + 2, 2), f"{i * 10}", fill=col)
        d.text((2, y + 2), f"{i * 10}", fill=col)
    return img


def cmd_grid(a):
    Image, _ = _pil()
    o = out_path(f"grid-{Path(a.img).stem}.png", a.o)
    draw_grid(Image.open(a.img)).save(o)
    print(o)
    return 0


# ------------------------------------------------------------------ compare / diff
def _pair(a):
    Image, _ = _pil()
    ref = Image.open(a.ref).convert("RGB")
    shot = Image.open(a.shot).convert("RGB")
    if a.region:
        ref = ref.crop(_box(ref, a.region))
    sreg = a.shot_region or (None if getattr(a, "ref_only", False) else a.region)
    if sreg:
        shot = shot.crop(_box(shot, sreg))
    return ref, shot


def cmd_compare(a):
    Image, ImageDraw = _pil()
    ref, shot = _pair(a)
    width = 900
    ref_s = ref.resize((width, round(ref.height * width / ref.width)), Image.Resampling.LANCZOS)
    shot_s = shot.resize((width, round(shot.height * width / shot.width)), Image.Resampling.LANCZOS)
    hgt = max(ref_s.height, shot_s.height)
    canvas = Image.new("RGB", (width * 3 + 20, hgt), (128, 128, 128))
    canvas.paste(draw_grid(ref_s), (0, 0))
    canvas.paste(draw_grid(shot_s), (width + 10, 0))
    common = min(ref_s.height, shot_s.height)
    canvas.paste(Image.blend(ref_s.crop((0, 0, width, common)), shot_s.crop((0, 0, width, common)), 0.5),
                 (width * 2 + 20, 0))
    d = ImageDraw.Draw(canvas)
    for x, label in ((4, "REFERENCE"), (width + 14, "RESULT"), (width * 2 + 24, "OVERLAY 50%")):
        d.rectangle([x - 2, hgt - 18, x + 90, hgt - 2], fill=(0, 0, 0))
        d.text((x, hgt - 16), label, fill=(255, 255, 255))
    o = out_path(f"compare-{Path(a.shot).stem}.png", a.o)
    canvas.save(o)
    print(o)
    ar, asr = ref.width / ref.height, shot.width / shot.height
    print(f"aspect  ref {ar:.3f}   result {asr:.3f}{'   <-- crops differ: align before judging' if abs(ar - asr) > .02 else ''}")
    for name, im in (("ref", ref), ("result", shot)):
        print(f"palette {name}: " + "  ".join(f"{hexc(c)} {s * 100:.0f}%" for c, s in palette(im, 6)))
    return 0


def cmd_diff(a):
    """Per-pixel difference after scaling the result onto the reference frame.
    Score = mean |dR|+|dG|+|dB| (0..765) overall and per cell; the heat map shows WHERE."""
    Image, ImageDraw = _pil()
    ref, shot = _pair(a)
    shot = shot.resize(ref.size, Image.Resampling.LANCZOS)
    try:
        import numpy as np
        r = np.asarray(ref, dtype=np.int16)
        s = np.asarray(shot, dtype=np.int16)
        dist = np.abs(r - s).sum(-1)
        heat = Image.fromarray(np.clip(dist * 255 // 180, 0, 255).astype("uint8"), "L")

        def score(x0, y0, x1, y1):
            return float(dist[y0:y1, x0:x1].mean())
    except ImportError:
        from PIL import ImageChops
        dl = ImageChops.difference(ref, shot).convert("L")
        heat = dl.point(lambda v: min(255, v * 4))

        def score(x0, y0, x1, y1):
            part = dl.crop((x0, y0, x1, y1)).resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
            return part * 3.0
    w, h = ref.size
    total = score(0, 0, w, h)
    n = max(1, a.cells)
    vis = Image.merge("RGB", (heat, Image.new("L", heat.size, 0), Image.new("L", heat.size, 0)))
    vis = Image.blend(ref.convert("L").convert("RGB"), vis, 0.7)
    d = ImageDraw.Draw(vis)
    rows = []
    for j in range(n):
        row = []
        for i in range(n):
            x0, y0, x1, y1 = w * i // n, h * j // n, w * (i + 1) // n, h * (j + 1) // n
            v = score(x0, y0, x1, y1)
            row.append(v)
            d.rectangle([x0, y0, x1 - 1, y1 - 1], outline=(0, 220, 255))
            d.text((x0 + 4, y0 + 4), f"{v:.0f}", fill=(255, 255, 255))
        rows.append(row)
    o = out_path(f"diff-{Path(a.shot).stem}.png", a.o)
    vis.save(o)
    print(o)
    print(f"mean d={total:.1f}  (0 identical; <15 hard to see; >40 obvious)  size {w}x{h}")
    print("cells (row by row, worst marked):")
    worst = max(v for row in rows for v in row)
    for j, row in enumerate(rows):
        print("  " + "  ".join(f"{v:5.1f}{'*' if v == worst else ' '}" for v in row))
    return 0


# ------------------------------------------------------------------ contrast
def _ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _hex(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def cmd_contrast(a):
    """WCAG contrast of text against its background, read from a screenshot region that
    contains the text. Text = the cluster farthest in luminance from the dominant (background)
    cluster. Report the WORST background in the region: text over images or gradients varies."""
    Image, _ = _pil()
    if a.fg and a.bg:
        r = _ratio(_hex(a.fg), _hex(a.bg))
        print(f"{a.fg} on {a.bg}: {r:.2f}:1  {'PASS' if r >= a.min else 'FAIL'} (min {a.min})")
        return 0 if r >= a.min else 1
    if a.img is None or a.y1 is None:
        sys.exit("contrast needs IMG x0 y0 x1 y1, or --fg HEX --bg HEX")
    img = Image.open(a.img).convert("RGB")
    part = img.crop(_box(img, (a.x0, a.y0, a.x1, a.y1)))
    cl = sorted(_clusters(part, 6), key=lambda m: -m[1])
    bgs = [m for m in cl if m[1] >= 0.15] or cl[:1]
    fg = max(cl, key=lambda m: abs(lum(m[0]) - lum(bgs[0][0])))
    worst = min(bgs, key=lambda m: _ratio(fg[0], m[0]))
    r = _ratio(fg[0], worst[0])
    print(f"text ~{hexc(fg[0])} ({fg[1] * 100:.0f}%)  on  bg {hexc(worst[0])} ({worst[1] * 100:.0f}%):  {r:.2f}:1  "
          f"{'PASS' if r >= a.min else 'FAIL'} (min {a.min}; 4.5 body, 3 for >=24px or bold >=18.5px)")
    if len(bgs) > 1:
        print("  other backgrounds: " + "  ".join(f"{hexc(m[0])} {_ratio(fg[0], m[0]):.2f}:1" for m in bgs if m is not worst))
    print("  anti-aliasing lightens thin text: if close to the limit, check the CSS colours with --fg/--bg")
    return 0 if r >= a.min else 1


# ------------------------------------------------------------------ shot
def _browser():
    cands = [os.environ.get("REFKIT_CHROME", ""),
             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
             r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
             "/Applications/Chromium.app/Contents/MacOS/Chromium",
             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        cands.append(shutil.which(name) or "")
    return next((c for c in cands if c and Path(c).exists()), None)


def cmd_shot(a):
    """Fresh screenshot at a fixed viewport. The output file is deleted first, so a failed run
    can never leave a stale capture behind."""
    w, h = (int(v) for v in a.size.lower().split("x"))
    o = out_path(f"shot-{w}x{h}.png", a.o)
    o.unlink(missing_ok=True)
    url = a.url if "://" in a.url else Path(a.url).resolve().as_uri()
    url += ("&" if "?" in url else "?") + f"refkit={int(time.time())}"  # defeat caches
    exe = _browser()
    if exe and a.scale == 1:
        prof = tempfile.mkdtemp(prefix="refkit-")
        extra = ["--no-sandbox"] if sys.platform.startswith("linux") else []
        subprocess.run([exe, *extra, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        f"--user-data-dir={prof}", f"--window-size={w},{h}", f"--virtual-time-budget={a.wait}",
                        f"--screenshot={o.resolve()}", url], capture_output=True, timeout=180)
        for _ in range(60):
            if o.exists() and o.stat().st_size > 0:
                time.sleep(0.5)
                break
            time.sleep(0.5)
        shutil.rmtree(prof, ignore_errors=True)
    else:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            sys.exit("No Chrome/Edge/Chromium found and Playwright is not installed. "
                     "Set REFKIT_CHROME, `pip install playwright && playwright install chromium`, "
                     "or capture with your own browser tool.")
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=a.scale)
            pg.goto(url, wait_until="networkidle")
            pg.evaluate("document.fonts && document.fonts.ready")
            pg.wait_for_timeout(a.wait)
            pg.screenshot(path=str(o))
            b.close()
    if not o.exists():
        sys.exit("Screenshot failed")
    print(o)
    return 0


# ------------------------------------------------------------------ main
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("palette"); s.add_argument("img"); s.add_argument("--k", type=int, default=8)
    s = sub.add_parser("sample"); s.add_argument("img")
    for n in ("x1", "y1", "x2", "y2"):
        s.add_argument(n, type=float)
    s.add_argument("--radius", type=int, help="pixel radius; 0 = single pixel (thin lines)")
    s.add_argument("--n", type=int, default=9); s.add_argument("--vs", help="result screenshot, same line")
    s = sub.add_parser("crop"); s.add_argument("img")
    for n in ("x0", "y0", "x1", "y1"):
        s.add_argument(n, type=float)
    s.add_argument("--scale", type=int, default=3); s.add_argument("-o")
    s = sub.add_parser("grid"); s.add_argument("img"); s.add_argument("-o")
    for name in ("compare", "diff"):
        s = sub.add_parser(name); s.add_argument("ref"); s.add_argument("shot"); s.add_argument("-o")
        s.add_argument("--region", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
        g = s.add_mutually_exclusive_group()
        g.add_argument("--shot-region", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"),
                       help="different crop on the result")
        g.add_argument("--ref-only", action="store_true", help="crop only the reference")
        if name == "diff":
            s.add_argument("--cells", type=int, default=4)
    s = sub.add_parser("contrast"); s.add_argument("img", nargs="?")
    for n in ("x0", "y0", "x1", "y1"):
        s.add_argument(n, type=float, nargs="?")
    s.add_argument("--fg"); s.add_argument("--bg"); s.add_argument("--min", type=float, default=4.5)
    s = sub.add_parser("shot"); s.add_argument("url"); s.add_argument("--size", default="1440x900")
    s.add_argument("--wait", type=int, default=3000); s.add_argument("--scale", type=int, default=1)
    s.add_argument("-o")
    a = p.parse_args()
    return globals()[f"cmd_{a.cmd}"](a)


if __name__ == "__main__":
    sys.exit(main())
