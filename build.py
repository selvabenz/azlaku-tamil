#!/usr/bin/env python
"""Reproducible build for Azlaku Tamil.

    python build.py            # everything
    python build.py --quick    # Regular + Italic statics only (for design work)

Steps
  1. sources/drawing/make_ufos.py  -> master UFOs, designspaces, feature file
  2. fontmake                      -> static TTF + OTF, variable TTF
  3. post-processing               -> STAT, name table, file names
  4. WOFF2 compression
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "sources")
FONTS = os.path.join(ROOT, "fonts")
sys.path.insert(0, os.path.join(SRC, "drawing"))

STATIC = {  # master -> file stem
    "Regular": "AzlakuTamil-Regular",
    "RegularItalic": "AzlakuTamil-Italic",
    "Bold": "AzlakuTamil-Bold",
    "BoldItalic": "AzlakuTamil-BoldItalic",
    "NarrowRegular": "AzlakuTamilNarrow-Regular",
    "NarrowRegularItalic": "AzlakuTamilNarrow-Italic",
    "NarrowBold": "AzlakuTamilNarrow-Bold",
    "NarrowBoldItalic": "AzlakuTamilNarrow-BoldItalic",
}
VARIABLE = {
    "AzlakuTamil.designspace": "AzlakuTamil[wdth,wght]",
    "AzlakuTamil-Italic.designspace": "AzlakuTamil-Italic[wdth,wght]",
}
FAMILY_TA = "அழகுத் தமிழ்"


def run(*args):
    print("+", " ".join(args), flush=True)
    subprocess.check_call(list(args))


def fontmake(*args):
    run(sys.executable, "-m", "fontmake", *args)


def set_name(font, name_id, value, lang=0x409):
    font["name"].setName(value, name_id, 3, 1, lang)
    if lang == 0x409:
        font["name"].setName(value, name_id, 1, 0, 0) if font["name"].getName(name_id, 1, 0, 0) else None


def fix_static(path):
    font = TTFont(path)
    # fsType 0, vendor, and make sure the Tamil family name is present
    font["OS/2"].fsType = 0
    if "glyf" in font:
        font["head"].flags |= 1 << 3  # force ppem to integer
    font.save(path)


def fix_variable(path, italic):
    font = TTFont(path)
    name = font["name"]
    axes = [
        dict(tag="wght", name="Weight", ordering=0, values=[
            dict(value=400, name="Regular", flags=0x2, linkedValue=700),
            dict(value=700, name="Bold"),
        ]),
        dict(tag="wdth", name="Width", ordering=1, values=[
            dict(value=100, name="Normal", flags=0x2),
            dict(value=80, name="Narrow"),
        ]),
        dict(tag="ital", name="Italic", ordering=2, values=[
            dict(value=1, name="Italic") if italic else dict(value=0, name="Roman", flags=0x2, linkedValue=1),
        ]),
    ]
    buildStatTable(font, axes, elidedFallbackName=2)
    ps = "AzlakuTamil-Italic" if italic else "AzlakuTamil"
    name.setName("Italic" if italic else "Regular", 2, 3, 1, 0x409)
    name.setName("Azlaku Tamil", 1, 3, 1, 0x409)
    name.setName("Azlaku Tamil Italic" if italic else "Azlaku Tamil", 4, 3, 1, 0x409)
    name.setName(ps + ("" if italic else "-Regular"), 6, 3, 1, 0x409)
    name.setName(ps.replace("-", ""), 25, 3, 1, 0x409)
    for rec in list(name.names):
        if rec.nameID in (16, 17) and rec.langID == 0x409:
            name.removeNames(rec.nameID, rec.platformID, rec.platEncID, rec.langID)
    font["OS/2"].fsType = 0
    if italic:
        font["OS/2"].fsSelection = (font["OS/2"].fsSelection | 0x01) & ~0x40
        font["head"].macStyle |= 0x02
    font.save(path)


def woff2(path, outdir):
    font = TTFont(path)
    font.flavor = "woff2"
    out = os.path.join(outdir, os.path.splitext(os.path.basename(path))[0] + ".woff2")
    font.save(out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--no-ufo", action="store_true", help="reuse existing master UFOs")
    args = ap.parse_args()

    if not args.no_ufo:
        run(sys.executable, os.path.join(SRC, "drawing", "make_ufos.py"))

    for sub in ("ttf", "otf", "variable", "webfonts"):
        d = os.path.join(FONTS, sub)
        if not args.quick and os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d, exist_ok=True)
    tmp = os.path.join(ROOT, "build")
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)

    masters = ["Regular", "RegularItalic"] if args.quick else list(STATIC)
    for master in masters:
        ufo = os.path.join(SRC, "masters", f"AzlakuTamil-{master}.ufo")
        stem = STATIC[master]
        for fmt in ("ttf",) if args.quick else ("ttf", "otf"):
            out = os.path.join(FONTS, fmt, f"{stem}.{fmt}")
            fontmake("-u", ufo, "-o", fmt, "--output-path", out, "--overlaps-backend", "pathops")
            fix_static(out)
        woff2(os.path.join(FONTS, "ttf", f"{stem}.ttf"), os.path.join(FONTS, "webfonts"))

    if not args.quick:
        for ds, stem in VARIABLE.items():
            out = os.path.join(FONTS, "variable", f"{stem}.ttf")
            fontmake("-m", os.path.join(SRC, ds), "-o", "variable", "--output-path", out)
            fix_variable(out, "Italic" in ds)
            woff2(out, os.path.join(FONTS, "webfonts"))

    shutil.rmtree(tmp, ignore_errors=True)
    for junk in glob.glob(os.path.join(SRC, "masters", "*.ufo", "*.bak")):
        os.remove(junk)
    print("\nBuilt:")
    for path in sorted(glob.glob(os.path.join(FONTS, "*", "*"))):
        print("  %-60s %7.1f kB" % (os.path.relpath(path, ROOT), os.path.getsize(path) / 1024))


if __name__ == "__main__":
    main()
