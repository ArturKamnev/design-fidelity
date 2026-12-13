#!/usr/bin/env python3
"""refkit: measure a reference image and compare it with a screenshot of your build.

Run:  python scripts/refkit.py <command> ...     (Pillow required, numpy strongly recommended)

Regions and points: four numbers. All <= 1 -> fractions of the image; otherwise pixels.
Every reading is tagged [measured] (read from pixels) or [estimated] (inferred: alignment,
anti-aliased text, detected frames). Write estimates with "~" in your notes.

Get a clean reference
  frame IMG [--to-width 1440] [-o OUT]          find the design inside a mockup/presentation, crop it
  frame IMG --box x0 y0 x1 y1 [--to-width W]     crop a box you chose (fractions or px)
  frame IMG --quad x1 y1 x2 y2 x3 y3 x4 y4 [--size WxH] [--to-width W]
                                                flatten a tilted screen (corners TL TR BR BL)
Read it
  grid IMG [-o OUT]                             10% grid to read proportions
  crop IMG x0 y0 x1 y1 [--scale 3] [-o OUT]     zoom a detail
  measure IMG x0 y0 x1 y1 [--design-width 1440] bounds of the element inside a box, in px, % and design px
  palette IMG [--region ...] [--k 8]            colour roles + small saturated accents
  sample IMG x1 y1 x2 y2 [--n 9] [--radius R] [--vs SHOT [--vs-region ... | --align]]
                                                colour stops along a line; --vs: same line in the build
Compare with the build
  align REF SHOT                                where does REF sit inside SHOT (scale + offset)
  compare REF SHOT [--region ...] [--shot-region ... | --align] [-o OUT]
                                                reference | result | 50% overlay, gridded
  diff REF SHOT [--region ...] [--shot-region ... | --align] [--cells 4] [-o OUT]
                                                heat map + score per cell: WHERE it is off
  contrast IMG x0 y0 x1 y1 [--min 4.5]  |  contrast --fg HEX --bg HEX
  shot URL|FILE [--size 1440x900] [--wait 3000] [--scale 1] [-o OUT]
                                                fresh headless capture (Chrome/Edge/Chromium or Playwright)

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
M, E = "[measured]", "[estimated]"


def _pil():
    try:
        from PIL import Image, ImageDraw
        return Image, ImageDraw
    except ImportError:
        sys.exit("refkit needs Pillow:  python -m pip install pillow numpy")


def _np():
    try:
        import numpy as np
        return np
    except ImportError:
        return None


def hexc(rgb) -> str:
    return "#{:02x}{:02x}{:02x}".format(*[int(v) for v in rgb[:3]])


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


def _open(path):
    Image, _ = _pil()
    return Image.open(path).convert("RGB")


def _box(img, box):
    """Region -> pixel box. All values <= 1: fractions; otherwise pixels."""
    x0, y0, x1, y1 = box
    if all(v <= 1 for v in box):
        b = (round(x0 * img.width), round(y0 * img.height), round(x1 * img.width), round(y1 * img.height))
    else:
        b = (round(x0), round(y0), round(x1), round(y1))
    b = (max(0, b[0]), max(0, b[1]), min(img.width, b[2]), min(img.height, b[3]))
    if b[0] >= b[2] or b[1] >= b[3]:
        sys.exit(f"Empty region {box} on a {img.width}x{img.height} image (x0<x1, y0<y1; fractions or px)")
    return b


def _pt(img, x, y):
    """Point -> fraction of the image (same rule as _box, decided per pair)."""
    if x <= 1 and y <= 1:
        return x, y
    return x / max(1, img.width - 1), y / max(1, img.height - 1)


def _fr(img, b):
    return f"({b[0] / img.width:.3f} {b[1] / img.height:.3f} {b[2] / img.width:.3f} {b[3] / img.height:.3f})"


# ------------------------------------------------------------------ palette
def _sat(rgb):
    mx, mn = max(rgb), min(rgb)
    return 0 if mx == 0 else (mx - mn) / mx


def _clusters(img, n=24):
    """k-means++ on a thumbnail (numpy) keeps small saturated accents; Pillow median cut otherwise."""
    Image, _ = _pil()
    small = img.convert("RGB")
    small.thumbnail((200, 200))
    np = _np()
    if np is not None:
        px = np.asarray(small, dtype=np.float32).reshape(-1, 3)
        rng = np.random.default_rng(7)
        cent = [px[rng.integers(len(px))]]
        for _ in range(n - 1):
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
    else:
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
    img = _open(a.img)
    if a.region:
        img = img.crop(_box(img, a.region))
    print(f"{a.img}  {img.width}x{img.height}  {M} cluster centres (averages: gradients and glows hide in them)")
    for rgb, share in palette(img, a.k):
        print(f"  {hexc(rgb)}  {share * 100:5.1f}%  L={lum(rgb):.2f}")
    acc = accents(img)
    if acc:
        print("  accents: " + "  ".join(f"{hexc(c)} {s * 100:.1f}%" for c, s in acc))
    return 0


# ------------------------------------------------------------------ sample
def _avg_at(img, tx, ty, radius):
    Image, _ = _pil()
    w, h = img.size
    r = max(2, min(w, h) // 200) if radius is None else radius
    x, y = int(round(tx * (w - 1))), int(round(ty * (h - 1)))
    box = img.crop((max(0, x - r), max(0, y - r), min(w, x + r + 1), min(h, y + r + 1)))
    return (x, y), box.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))


def cmd_sample(a):
    """Colour stops along a line. Draw lines ACROSS edges, glows and transitions."""
    img = _open(a.img)
    if a.n < 2 or (a.radius is not None and a.radius < 0):
        sys.exit("Expected --n >= 2 and --radius >= 0")
    (fx1, fy1), (fx2, fy2) = _pt(img, a.x1, a.y1), _pt(img, a.x2, a.y2)
    vs, vbox, tag = None, None, M
    if a.vs:
        vs = _open(a.vs)
        if a.align:
            vbox, score = _align(img, vs)
            tag = f"{E} (aligned, match {score:.2f})"
        elif a.vs_region:
            vbox = _box(vs, a.vs_region)
    total = worst = 0
    print(f"{a.img} line ({fx1:.3f},{fy1:.3f})->({fx2:.3f},{fy2:.3f})  {M}" + (f"   result {tag}" if vs else ""))
    for i in range(a.n):
        t = i / (a.n - 1)
        tx, ty = fx1 + (fx2 - fx1) * t, fy1 + (fy2 - fy1) * t
        (x, y), c = _avg_at(img, tx, ty, a.radius)
        line = f"  {t * 100:5.1f}%  ({x},{y})  {hexc(c)}  L={lum(c):.3f}"
        if vs is not None:
            if vbox:
                bx0, by0, bx1, by1 = vbox
                sx, sy = (bx0 + tx * (bx1 - bx0)) / max(1, vs.width - 1), (by0 + ty * (by1 - by0)) / max(1, vs.height - 1)
            else:
                sx, sy = tx, ty
            (px_, py_), c2 = _avg_at(vs, min(1, sx), min(1, sy), a.radius)
            d = sum(abs(p - q) for p, q in zip(c, c2))
            total += d
            worst = max(worst, d)
            line += f"   result ({px_},{py_}) {hexc(c2)}  L={lum(c2):.3f}  d={d}{'  <--' if d > 30 else ''}"
        print(line)
    if vs is not None:
        print(f"  mean d={total / a.n:.0f}  worst d={worst}   (|dR|+|dG|+|dB|, 0..765). "
              "Compare the SHAPE: where it peaks, how fast it fades, what tone it fades through.")
    return 0


# ------------------------------------------------------------------ crop / grid / measure
def cmd_crop(a):
    Image, _ = _pil()
    img = _open(a.img)
    box = _box(img, (a.x0, a.y0, a.x1, a.y1))
    part = img.crop(box)
    part = part.resize((part.width * a.scale, part.height * a.scale), Image.Resampling.LANCZOS)
    o = out_path(f"crop-{Path(a.img).stem}-{box[0]}-{box[1]}.png", a.o)
    part.save(o)
    print(f"{o}  region px {box} = {_fr(img, box)}")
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
    img = _open(a.img)
    o = out_path(f"grid-{Path(a.img).stem}.png", a.o)
    draw_grid(img).save(o)
    print(f"{o}  {img.width}x{img.height}")
    return 0


def _content_bounds(part, tol):
    """Bounding box of pixels that differ from the region's edge colour (its background)."""
    np = _np()
    if np is None:
        from PIL import ImageChops
        Image, _ = _pil()
        bg = Image.new("RGB", part.size, part.getpixel((0, 0)))
        return ImageChops.difference(part, bg).convert("L").point(lambda v: 255 if v * 3 > tol else 0).getbbox()
    arr = np.asarray(part, dtype=np.int16)
    edge = np.concatenate([arr[0], arr[-1], arr[:, 0], arr[:, -1]])
    bg = np.median(edge, axis=0)
    mask = np.abs(arr - bg).sum(-1) > tol
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def cmd_measure(a):
    """Exact size and position of the element inside a loose box: draw the box with a margin
    of background around the element; refkit finds the element's real edges."""
    img = _open(a.img)
    box = _box(img, (a.x0, a.y0, a.x1, a.y1))
    bb = _content_bounds(img.crop(box), a.tol)
    if not bb:
        print(f"nothing differs from the background inside {box}: widen the box or lower --tol")
        return 1
    b = (box[0] + bb[0], box[1] + bb[1], box[0] + bb[2], box[1] + bb[3])
    w, h = b[2] - b[0], b[3] - b[1]
    print(f"element px {b}  size {w}x{h}  {M}")
    print(f"  as fraction of image {_fr(img, b)}   width {w / img.width * 100:.1f}%  height {h / img.height * 100:.1f}%")
    if a.design_width:
        # run measure on a `frame` crop: in a mockup, image width != design width
        k = a.design_width / img.width
        print(f"  at design width {a.design_width}: x {b[0] * k:.0f}  y {b[1] * k:.0f}  w {w * k:.0f}  h {h * k:.0f} px  "
              f"{E} (scaled x{k:.3f}; sub-pixel detail of the reference is lost)")
    if bb == (0, 0, box[2] - box[0], box[3] - box[1]):
        print("  element touches every side of the box: the box may cut it; widen it to be sure")
    return 0


# ------------------------------------------------------------------ frame
def _detect_frame(img, tol):
    """Largest block that differs from a uniform presentation background (Dribbble/Behance mockups)."""
    np = _np()
    if np is None:
        sys.exit("frame detection needs numpy; pass --box instead")
    arr = np.asarray(img, dtype=np.int16)
    h, w, _ = arr.shape
    ring = max(2, min(w, h) // 100)
    edge = np.concatenate([arr[:ring].reshape(-1, 3), arr[-ring:].reshape(-1, 3),
                           arr[:, :ring].reshape(-1, 3), arr[:, -ring:].reshape(-1, 3)])
    bg = np.median(edge, axis=0)
    spread = np.abs(edge - bg).sum(-1)
    if np.percentile(spread, 75) > tol:
        return None, "background is not uniform (a photo or 3D scene): pass --box or --quad"
    mask = np.abs(arr - bg).sum(-1) > tol

    def run(v, thr):
        best, cur, start = (0, 0), 0, 0
        for i, on in enumerate(v > thr):
            if on:
                if cur == 0:
                    start = i
                cur += 1
                if cur > best[1] - best[0]:
                    best = (start, i + 1)
            else:
                cur = 0
        return best
    r0, r1 = run(mask.mean(1), 0.35)
    c0, c1 = run(mask[r0:r1].mean(0), 0.35)
    if (r1 - r0) * (c1 - c0) < 0.15 * w * h:
        return None, "no large framed block found: pass --box or --quad"
    # tighten: a design usually has its own (light) background; grow to the first row/col that is mostly bg
    return (int(c0), int(r0), int(c1), int(r1)), f"background {hexc(bg)}"


def _quad_coeffs(dst_w, dst_h, quad):
    np = _np()
    if np is None:
        sys.exit("--quad needs numpy")
    src = [(quad[i], quad[i + 1]) for i in range(0, 8, 2)]
    dst = [(0, 0), (dst_w, 0), (dst_w, dst_h), (0, dst_h)]
    A, B = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([u, v, 1, 0, 0, 0, -u * x, -v * x]); B.append(x)
        A.append([0, 0, 0, u, v, 1, -u * y, -v * y]); B.append(y)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def cmd_frame(a):
    Image, _ = _pil()
    img = _open(a.img)
    if a.quad:
        q = list(a.quad)
        if all(v <= 1 for v in q):
            q = [v * (img.width if i % 2 == 0 else img.height) for i, v in enumerate(q)]
        if a.size:
            tw, th = (int(v) for v in a.size.lower().split("x"))
        else:
            dist = lambda i, j: ((q[i] - q[j]) ** 2 + (q[i + 1] - q[j + 1]) ** 2) ** .5
            tw, th = round(max(dist(0, 2), dist(6, 4))), round(max(dist(0, 6), dist(2, 4)))
        out = img.transform((tw, th), Image.Transform.PERSPECTIVE, _quad_coeffs(tw, th, q), Image.Resampling.BICUBIC)
        how = f"flattened quad -> {tw}x{th}  {E} (resampled; aspect from corner distances unless --size)"
    else:
        if a.box:
            b, note = _box(img, a.box), "your box"
        else:
            b, note = _detect_frame(img, a.tol)
            if b is None:
                print(note)
                return 1
        out = img.crop(b)
        how = f"frame px {b} = {_fr(img, b)}  size {b[2] - b[0]}x{b[3] - b[1]}  {M}  ({note})"
    if a.to_width:
        k = a.to_width / out.width
        out = out.resize((a.to_width, round(out.height * k)), Image.Resampling.LANCZOS)
        how += f"\n  rescaled x{k:.3f} to {out.width}x{out.height}: px in this file = design px {E}"
    o = out_path(f"frame-{Path(a.img).stem}.png", a.o)
    out.save(o)
    print(o)
    print("  " + how)
    print("  check the crop by eye: shadows, device bezels and rounded corners belong to the mockup, not the design")
    return 0


# ------------------------------------------------------------------ align
def _align(ref, shot):
    """Find the box in SHOT that shows the same content as REF: scale search + phase correlation,
    verified by normalised cross-correlation. Returns (box in shot px, score 0..1)."""
    np = _np()
    if np is None:
        sys.exit("align needs numpy; crop both images to the same box instead (--shot-region)")
    Image, _ = _pil()
    base = 256 / max(ref.size)
    R = np.asarray(ref.convert("L").resize((max(8, round(ref.width * base)), max(8, round(ref.height * base))),
                                           Image.Resampling.BOX), float)
    rh, rw = R.shape
    Rz = R - R.mean()
    best = (-2, None)
    for m in np.geomspace(0.2, 5, 70):  # m = reference pixels per result pixel
        k = m * base
        sw, sh = round(shot.width * k), round(shot.height * k)
        if sw < 8 or sh < 8 or sw * sh > 1_200_000:
            continue
        S = np.asarray(shot.convert("L").resize((sw, sh), Image.Resampling.BOX), float)
        H, W = max(rh, sh) * 2, max(rw, sw) * 2
        fa = np.fft.rfft2(Rz, (H, W))
        fb = np.fft.rfft2(S - S.mean(), (H, W))
        cross = fa * np.conj(fb)
        corr = np.fft.irfft2(cross / (np.abs(cross) + 1e-9), (H, W))
        for idx in np.argsort(corr.ravel())[-4:]:
            dy, dx = np.unravel_index(idx, corr.shape)
            dy = dy - H if dy > H // 2 else dy
            dx = dx - W if dx > W // 2 else dx
            # R(y, x) ~ S(y - dy, x - dx): reference origin sits at (-dx, -dy) in S
            ox, oy = -dx, -dy
            x0, y0, x1, y1 = max(0, ox), max(0, oy), min(sw, ox + rw), min(sh, oy + rh)
            if (x1 - x0) * (y1 - y0) < 0.5 * rw * rh:
                continue
            a_ = R[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
            b_ = S[y0:y1, x0:x1]
            a_, b_ = a_ - a_.mean(), b_ - b_.mean()
            den = np.sqrt((a_ ** 2).sum() * (b_ ** 2).sum())
            score = float((a_ * b_).sum() / den) if den else -1
            if score > best[0]:
                best = (score, (ox / k, oy / k, (ox + rw) / k, (oy + rh) / k))
    if best[1] is None:
        sys.exit("could not align: crop both images to comparable regions by hand")
    b = tuple(int(round(v)) for v in best[1])
    return b, best[0]


def cmd_align(a):
    ref, shot = _open(a.ref), _open(a.shot)
    if a.region:
        ref = ref.crop(_box(ref, a.region))
    b, score = _align(ref, shot)
    print(f"reference sits at px {b} in {a.shot} = {_fr(shot, b)}  scale x{(b[2] - b[0]) / ref.width:.3f}  "
          f"match {score:.2f}  {E}")
    if score < 0.5:
        print("  weak match (<0.5): the layouts differ too much; crop comparable regions by hand (--shot-region)")
        return 1
    print(f"  reuse: compare/diff ... --shot-region {' '.join(str(v) for v in b)}")
    return 0


# ------------------------------------------------------------------ compare / diff
def _pair(a):
    ref, shot = _open(a.ref), _open(a.shot)
    if a.region:
        ref = ref.crop(_box(ref, a.region))
    note = ""
    if getattr(a, "align", False):
        b, score = _align(ref, shot)
        shot = shot.crop(_box(shot, b))
        note = f"aligned: result region px {b}, match {score:.2f} {E}" + ("  <-- weak, check by eye" if score < .5 else "")
    elif a.shot_region:
        shot = shot.crop(_box(shot, a.shot_region))
    elif a.region and not a.ref_only:
        shot = shot.crop(_box(shot, a.region))
    return ref, shot, note


def cmd_compare(a):
    Image, ImageDraw = _pil()
    ref, shot, note = _pair(a)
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
    if note:
        print("  " + note)
    ar, asr = ref.width / ref.height, shot.width / shot.height
    print(f"  aspect ref {ar:.3f}  result {asr:.3f}"
          f"{'   <-- frames differ: use --align or --shot-region before judging geometry' if abs(ar - asr) > .02 else ''}")
    for name, im in (("ref", ref), ("result", shot)):
        print(f"  palette {name}: " + "  ".join(f"{hexc(c)} {s * 100:.0f}%" for c, s in palette(im, 6)))
    return 0


def cmd_diff(a):
    """Per-pixel difference after scaling the result onto the reference frame."""
    Image, ImageDraw = _pil()
    ref, shot, note = _pair(a)
    shot = shot.resize(ref.size, Image.Resampling.LANCZOS)
    np = _np()
    if np is not None:
        dist = np.abs(np.asarray(ref, dtype=np.int16) - np.asarray(shot, dtype=np.int16)).sum(-1)
        heat = Image.fromarray(np.clip(dist * 255 // 180, 0, 255).astype("uint8"), "L")

        def score(x0, y0, x1, y1):
            return float(dist[y0:y1, x0:x1].mean())
    else:
        from PIL import ImageChops
        dl = ImageChops.difference(ref, shot).convert("L")
        heat = dl.point(lambda v: min(255, v * 4))

        def score(x0, y0, x1, y1):
            return dl.crop((x0, y0, x1, y1)).resize((1, 1), Image.Resampling.BOX).getpixel((0, 0)) * 3.0
    w, h = ref.size
    n = max(1, a.cells)
    vis = Image.blend(ref.convert("L").convert("RGB"),
                      Image.merge("RGB", (heat, Image.new("L", heat.size, 0), Image.new("L", heat.size, 0))), 0.7)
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
    if note:
        print("  " + note)
    print(f"  mean d={score(0, 0, w, h):.1f}  (0 identical; <15 hard to see; >40 obvious)  {w}x{h}  "
          "a pointer to regions, not a goal")
    worst = max(v for row in rows for v in row)
    for row in rows:
        print("  " + "  ".join(f"{v:5.1f}{'*' if v == worst else ' '}" for v in row))
    return 0


# ------------------------------------------------------------------ contrast
def _ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _hex(s):
    s = s.lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def cmd_contrast(a):
    """WCAG contrast. From CSS colours it is exact; from a screenshot region it is an estimate
    (anti-aliasing lightens thin text) against the WORST background in the region."""
    if a.fg and a.bg:
        r = _ratio(_hex(a.fg), _hex(a.bg))
        print(f"{a.fg} on {a.bg}: {r:.2f}:1  {'PASS' if r >= a.min else 'FAIL'} (min {a.min})  {M}")
        return 0 if r >= a.min else 1
    if a.img is None or a.y1 is None:
        sys.exit("contrast needs IMG x0 y0 x1 y1, or --fg HEX --bg HEX")
    img = _open(a.img)
    part = img.crop(_box(img, (a.x0, a.y0, a.x1, a.y1)))
    cl = sorted(_clusters(part, 6), key=lambda m: -m[1])
    bgs = [m for m in cl if m[1] >= 0.15] or cl[:1]
    fg = max(cl, key=lambda m: abs(lum(m[0]) - lum(bgs[0][0])))
    worst = min(bgs, key=lambda m: _ratio(fg[0], m[0]))
    r = _ratio(fg[0], worst[0])
    print(f"text ~{hexc(fg[0])} on bg {hexc(worst[0])}: {r:.2f}:1  {'PASS' if r >= a.min else 'FAIL'} "
          f"(min {a.min}; 4.5 body, 3 for >=24px or bold >=18.5px)  {E}")
    if len(bgs) > 1:
        print("  other backgrounds: " + "  ".join(f"{hexc(m[0])} {_ratio(fg[0], m[0]):.2f}:1" for m in bgs if m is not worst))
    if r < a.min + 1:
        print("  close to the limit: confirm with the CSS colours (--fg/--bg)")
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
    """Fresh screenshot at a fixed viewport; the old file is deleted first, so a failed run
    never leaves a stale capture behind."""
    w, h = (int(v) for v in a.size.lower().split("x"))
    o = out_path(f"shot-{w}x{h}.png", a.o)
    o.unlink(missing_ok=True)
    url = a.url if "://" in a.url else Path(a.url).resolve().as_uri()
    url += ("&" if "?" in url else "?") + f"refkit={int(time.time())}"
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
                     "Set REFKIT_CHROME or capture with your own browser tool.")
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

    def box4(s, name, **kw):
        s.add_argument(name, type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"), **kw)

    s = sub.add_parser("frame"); s.add_argument("img"); s.add_argument("-o")
    g = s.add_mutually_exclusive_group()
    box4(g, "--box")
    g.add_argument("--quad", type=float, nargs=8, metavar="V", help="TL TR BR BL corners")
    s.add_argument("--size"); s.add_argument("--to-width", type=int); s.add_argument("--tol", type=int, default=24)
    s = sub.add_parser("palette"); s.add_argument("img"); s.add_argument("--k", type=int, default=8); box4(s, "--region")
    s = sub.add_parser("sample"); s.add_argument("img")
    for n in ("x1", "y1", "x2", "y2"):
        s.add_argument(n, type=float)
    s.add_argument("--radius", type=int, help="pixel radius; 0 = single pixel (thin lines)")
    s.add_argument("--n", type=int, default=9); s.add_argument("--vs", help="result screenshot")
    g = s.add_mutually_exclusive_group()
    box4(g, "--vs-region", help="box in the result that shows the same area as the reference")
    g.add_argument("--align", action="store_true")
    for name in ("crop", "measure"):
        s = sub.add_parser(name); s.add_argument("img")
        for n in ("x0", "y0", "x1", "y1"):
            s.add_argument(n, type=float)
        if name == "crop":
            s.add_argument("--scale", type=int, default=3); s.add_argument("-o")
        else:
            s.add_argument("--design-width", type=int); s.add_argument("--tol", type=int, default=30)
    s = sub.add_parser("grid"); s.add_argument("img"); s.add_argument("-o")
    s = sub.add_parser("align"); s.add_argument("ref"); s.add_argument("shot"); box4(s, "--region")
    for name in ("compare", "diff"):
        s = sub.add_parser(name); s.add_argument("ref"); s.add_argument("shot"); s.add_argument("-o")
        box4(s, "--region")
        g = s.add_mutually_exclusive_group()
        box4(g, "--shot-region", help="different box on the result")
        g.add_argument("--ref-only", action="store_true", help="crop only the reference")
        g.add_argument("--align", action="store_true", help="find the matching box in the result automatically")
        if name == "diff":
            s.add_argument("--cells", type=int, default=4)
    s = sub.add_parser("contrast"); s.add_argument("img", nargs="?")
    for n in ("x0", "y0", "x1", "y1"):
        s.add_argument(n, type=float, nargs="?")
    s.add_argument("--fg"); s.add_argument("--bg"); s.add_argument("--min", type=float, default=4.5)
    s = sub.add_parser("shot"); s.add_argument("url"); s.add_argument("--size", default="1440x900")
    s.add_argument("--wait", type=int, default=3000); s.add_argument("--scale", type=int, default=1); s.add_argument("-o")
    a = p.parse_args()
    return globals()[f"cmd_{a.cmd}"](a)


if __name__ == "__main__":
    sys.exit(main())
