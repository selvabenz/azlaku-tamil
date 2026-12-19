"""Quick contact sheet straight from the skeletons (no font build needed).

usage: python preview.py OUT.png MASTER [cols] [size] glyphname...
       names may be 'all', 'tamil', 'latin' or a prefix* pattern
"""
import fnmatch
import sys

import pathops
from PIL import Image, ImageChops, ImageDraw, ImageFont

import engine
import glyphs  # noqa: F401  (registers everything)


def flatten(contour, n=10):
    pts = []
    for p0, p1, p2, p3 in contour:
        for i in range(n):
            t = i / n
            u = 1 - t
            z = u ** 3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t ** 3 * p3
            pts.append((z.real, z.imag))
    return pts


def union(contours):
    path = pathops.Path()
    pen = path.getPen()
    for c in contours:
        pen.moveTo((c[0][0].real, c[0][0].imag))
        for _, p1, p2, p3 in c:
            pen.curveTo((p1.real, p1.imag), (p2.real, p2.imag), (p3.real, p3.imag))
        pen.closePath()
    path.simplify(fix_winding=True, keep_starting_points=False)
    out = []
    for contour in path.contours:
        pts = []
        cur = None
        for verb, ps in contour.segments:
            if verb == "moveTo":
                cur = ps[0]
                pts.append(cur)
            elif verb == "lineTo":
                cur = ps[0]
                pts.append(cur)
            elif verb == "qCurveTo":
                a = cur
                b, c = ps[0], ps[-1]
                for i in range(1, 9):
                    t = i / 8
                    u = 1 - t
                    pts.append((u * u * a[0] + 2 * u * t * b[0] + t * t * c[0], u * u * a[1] + 2 * u * t * b[1] + t * t * c[1]))
                cur = c
            elif verb == "curveTo":
                a = cur
                b, c, d = ps
                for i in range(1, 11):
                    t = i / 10
                    u = 1 - t
                    pts.append((u ** 3 * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t ** 3 * d[0],
                                u ** 3 * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t ** 3 * d[1]))
                cur = d
        out.append(pts)
    return out


def sheet(out, master, names, cols=10, size=120, raw=False):
    m = engine.MASTERS[master]
    cw, ch = int(size * 1.5), int(size * 1.75)
    rows = (len(names) + cols - 1) // cols
    img = Image.new("L", (cols * cw, rows * ch), 255)
    d = ImageDraw.Draw(img)
    sc = size / 1000
    try:
        lab = ImageFont.truetype("arial.ttf", 11)
    except Exception:
        lab = ImageFont.load_default()
    for i, name in enumerate(names):
        g = engine.get(name, m)
        contours, adv, anchors = engine.build(g, m)
        cx, cy = (i % cols) * cw, (i // cols) * ch
        ox = cx + (cw - adv * sc) / 2
        oy = cy + size * 1.08
        for yy, col in ((0, 170), (600, 215), (-220, 235), (480, 235)):
            d.line([cx, oy - yy * sc, cx + cw, oy - yy * sc], fill=col)
        d.line([ox, oy - 620 * sc, ox, oy + 30 * sc], fill=225)
        d.line([ox + adv * sc, oy - 620 * sc, ox + adv * sc, oy + 30 * sc], fill=225)
        mask = Image.new("1", img.size, 0)
        polys = [flatten(c) for c in contours] if raw else union(contours)
        for pts in polys:
            if len(pts) < 3:
                continue
            pp = [(ox + x * sc, oy - y * sc) for x, y in pts]
            mm = Image.new("1", img.size, 0)
            ImageDraw.Draw(mm).polygon(pp, fill=1)
            mask = ImageChops.logical_xor(mask, mm)
        img.paste(0, mask=mask)
        for an, (ax, ay) in anchors.items():
            d.ellipse([ox + ax * sc - 2, oy - ay * sc - 2, ox + ax * sc + 2, oy - ay * sc + 2], outline=120)
        d.text((cx + 3, cy + 2), name, fill=110, font=lab)
    img.save(out)


def resolve(args):
    names = []
    for a in args:
        if a == "all":
            names += engine.ORDER
        elif "*" in a:
            names += [n for n in engine.ORDER if fnmatch.fnmatch(n, a)]
        else:
            names.append(a)
    return names


if __name__ == "__main__":
    out, master = sys.argv[1], sys.argv[2]
    rest = sys.argv[3:]
    cols, size = 10, 120
    if rest and rest[0].isdigit():
        cols = int(rest.pop(0))
    if rest and rest[0].isdigit():
        size = int(rest.pop(0))
    sheet(out, master, resolve(rest), cols, size)
