"""Writes the eight master UFOs, the two designspaces and the feature file.

    python sources/drawing/make_ufos.py

Output:
    sources/masters/AzlakuTamil-*.ufo
    sources/AzlakuTamil.designspace          (upright:  wght x wdth)
    sources/AzlakuTamil-Italic.designspace   (italic:   wght x wdth)
    sources/features/AzlakuTamil.fea
"""
import os
import shutil
import sys

import ufoLib2
from fontTools.designspaceLib import (AxisDescriptor, DesignSpaceDocument, InstanceDescriptor,
                                      SourceDescriptor)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import engine  # noqa: E402
import glyphs  # noqa: E402,F401
from glyphs import tamil as tm  # noqa: E402
from glyphs import tamil_ligatures as tl  # noqa: E402
from glyphs.common import uname  # noqa: E402
import features  # noqa: E402

SRC = os.path.dirname(HERE)
MASTER_DIR = os.path.join(SRC, "masters")

FAMILY = "Azlaku Tamil"
FAMILY_TA = "அழகுத் தமிழ்"
VERSION = (0, 300)
COPYRIGHT = "Copyright 2026 The Azlaku Tamil Project Authors (https://github.com/selvabenz/azlaku-tamil)"
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
ASCENDER, DESCENDER = 980, -340

# style table: master name -> (typographic style, RIBBI family, RIBBI style, ps name, weight, width class)
STYLES = {
    "Regular": ("Regular", FAMILY, "regular", "AzlakuTamil-Regular", 400, 5),
    "RegularItalic": ("Italic", FAMILY, "italic", "AzlakuTamil-Italic", 400, 5),
    "Bold": ("Bold", FAMILY, "bold", "AzlakuTamil-Bold", 700, 5),
    "BoldItalic": ("Bold Italic", FAMILY, "bold italic", "AzlakuTamil-BoldItalic", 700, 5),
    "NarrowRegular": ("Narrow", FAMILY + " Narrow", "regular", "AzlakuTamilNarrow-Regular", 400, 3),
    "NarrowRegularItalic": ("Narrow Italic", FAMILY + " Narrow", "italic", "AzlakuTamilNarrow-Italic", 400, 3),
    "NarrowBold": ("Narrow Bold", FAMILY + " Narrow", "bold", "AzlakuTamilNarrow-Bold", 700, 3),
    "NarrowBoldItalic": ("Narrow Bold Italic", FAMILY + " Narrow", "bold italic", "AzlakuTamilNarrow-BoldItalic", 700, 3),
}

TAMIL_MARKS = {uname(0x0BCD), uname(0x0B82), "dotbelowcomb", "macronbelowcomb"}


def is_tamil(name):
    return name.startswith("uni0B") and name not in TAMIL_MARKS


# ---------------------------------------------------------------------------
# kerning
# ---------------------------------------------------------------------------

def kerning_data(names):
    have = set(names)
    g1, g2, pairs = {}, {}, {}

    def grp(d, prefix, key, members):
        members = [x for x in members if x in have]
        if members:
            d[prefix + key] = members
        return prefix + key if members else None

    def fam(short, signs=("", "_" + uname(0x0BCD))):
        b = tl.bname(short)
        return [b + s for s in signs]

    lat1 = {"A": ["A"], "T": ["T"], "V": ["V", "W"], "Y": ["Y"], "F": ["F"], "P": ["P"], "L": ["L"],
            "K": ["K", "X"], "r": ["r"], "o": ["o", "b", "p", "e"], "v": ["v", "w", "y"], "O": ["O", "D", "Q"]}
    lat2 = {"A": ["A"], "T": ["T"], "V": ["V", "W"], "Y": ["Y"], "o": ["o", "c", "d", "e", "q", "g", "a"],
            "O": ["O", "C", "G", "Q"], "v": ["v", "w", "y"], "period": ["period", "comma", "ellipsis"],
            "u": ["u", "n", "m", "r", "s", "x", "z", "p"]}
    k1 = {k: grp(g1, "public.kern1.", k, v) for k, v in lat1.items()}
    k2 = {k: grp(g2, "public.kern2.", k, v) for k, v in lat2.items()}
    table = [("A", "T", -70), ("A", "V", -55), ("A", "Y", -70), ("A", "v", -30), ("A", "O", -20),
             ("T", "A", -70), ("T", "o", -80), ("T", "u", -60), ("T", "period", -80),
             ("V", "A", -55), ("V", "o", -45), ("V", "u", -30), ("V", "period", -70),
             ("Y", "A", -70), ("Y", "o", -80), ("Y", "u", -55), ("Y", "period", -80),
             ("F", "A", -45), ("F", "o", -20), ("F", "period", -70), ("P", "A", -50), ("P", "period", -90),
             ("L", "T", -80), ("L", "V", -60), ("L", "Y", -80), ("L", "v", -30),
             ("K", "o", -25), ("K", "v", -30), ("K", "O", -25), ("r", "period", -60), ("r", "o", -10),
             ("o", "v", -10), ("v", "o", -12), ("v", "period", -50),
             ("O", "A", -20), ("O", "V", -20), ("O", "Y", -35), ("O", "T", -25)]
    for a, b, v in table:
        if k1.get(a) and k2.get(b):
            pairs[(k1[a], k2[b])] = v

    # Tamil (compiled into the 'dist' feature by ufo2ft)
    i_ii = ("", "_" + uname(0x0BCD), "_" + uname(0x0BBF), "_" + uname(0x0BC0))
    t_open = grp(g1, "public.kern1.", "ta_tta", fam("tta"))          # open above the bar
    t_ra = grp(g1, "public.kern1.", "ta_ra", fam("ra"))              # open under the bar
    bars = []
    for s in ("ka", "ca", "ta", "na", "ra", "nga"):
        bars += fam(s, i_ii)
    t_bar = grp(g2, "public.kern2.", "ta_bar", bars)
    rounds = []
    for s in ("nna", "nnna", "la", "lla", "va", "ssa", "sa"):
        rounds += fam(s, i_ii)
    rounds += [uname(c) for c in (0x0BC6, 0x0BC7, 0x0BC8, 0x0B8E, 0x0B8F, 0x0B92, 0x0B93)]
    t_round = grp(g2, "public.kern2.", "ta_round", rounds)
    stems = []
    for s in ("pa", "ma", "ya", "tta", "zha", "rra"):
        stems += fam(s, i_ii)
    t_stem = grp(g2, "public.kern2.", "ta_stem", stems)
    if t_open:
        if t_bar:
            pairs[(t_open, t_bar)] = -45
        if t_round:
            pairs[(t_open, t_round)] = -30
        if t_stem:
            pairs[(t_open, t_stem)] = -20
    if t_ra:
        if t_round:
            pairs[(t_ra, t_round)] = -30
        if t_stem:
            pairs[(t_ra, t_stem)] = -22
        if t_bar:
            pairs[(t_ra, t_bar)] = -10
    groups = dict(g1)
    groups.update(g2)
    return groups, pairs


# ---------------------------------------------------------------------------
# UFO writing
# ---------------------------------------------------------------------------

def draw(glyph, contours):
    pen = glyph.getPen()
    for c in contours:
        pen.moveTo((round(c[0][0].real), round(c[0][0].imag)))
        for _, p1, p2, p3 in c[:-1]:
            pen.curveTo((round(p1.real), round(p1.imag)), (round(p2.real), round(p2.imag)),
                        (round(p3.real), round(p3.imag)))
        _, p1, p2, _ = c[-1]
        s = c[0][0]
        pen.curveTo((round(p1.real), round(p1.imag)), (round(p2.real), round(p2.imag)),
                    (round(s.real), round(s.imag)))
        pen.closePath()


def bounds(contours):
    ys = [p.imag for c in contours for seg in c for p in seg]
    return (min(ys), max(ys)) if ys else (0, 0)


def make_master(mname, fea_text):
    m = engine.MASTERS[mname]
    style, ribbi_family, ribbi_style, psname, weight, widthclass = STYLES[mname]
    font = ufoLib2.Font()
    info = font.info
    info.familyName = FAMILY
    info.styleName = style
    info.styleMapFamilyName = ribbi_family
    info.styleMapStyleName = ribbi_style
    info.openTypeNamePreferredFamilyName = FAMILY
    info.openTypeNamePreferredSubfamilyName = style
    info.postscriptFontName = psname
    info.postscriptFullName = f"{FAMILY} {style}"
    info.versionMajor, info.versionMinor = VERSION
    info.openTypeNameVersion = "Version %d.%03d" % VERSION
    info.openTypeNameUniqueID = "%d.%03d;AZLK;%s" % (VERSION + (psname,))
    info.copyright = COPYRIGHT
    info.openTypeNameLicense = LICENSE
    info.openTypeNameLicenseURL = "https://openfontlicense.org"
    info.openTypeNameDesigner = "The Azlaku Tamil Project Authors"
    info.openTypeNameManufacturer = "The Azlaku Tamil Project"
    info.openTypeNameManufacturerURL = "https://github.com/selvabenz/azlaku-tamil"
    info.openTypeNameDesignerURL = "https://github.com/selvabenz/azlaku-tamil"
    info.openTypeNameDescription = ("Azlaku Tamil (அழகுத் தமிழ்) is an original open-source Tamil typeface "
                                    "with an upright default and a flowing italic, in two weights and two widths.")
    info.openTypeNameSampleText = "அழகுத் தமிழ் எழுத்துரு"
    ta_family = FAMILY_TA + (" Narrow" if "Narrow" in mname else "")
    info.openTypeNameRecords = [dict(nameID=1, platformID=3, encodingID=1, languageID=0x0449, string=ta_family)]
    if "Narrow" in mname:
        info.openTypeNameRecords.append(
            dict(nameID=16, platformID=3, encodingID=1, languageID=0x0449, string=FAMILY_TA))
    info.openTypeOS2VendorID = "AZLK"
    info.unitsPerEm = 1000
    info.ascender = ASCENDER
    info.descender = DESCENDER
    info.xHeight = 480
    info.capHeight = 660
    info.italicAngle = -m.slant
    info.openTypeHheaAscender = ASCENDER
    info.openTypeHheaDescender = DESCENDER
    info.openTypeHheaLineGap = 0
    info.openTypeOS2TypoAscender = ASCENDER
    info.openTypeOS2TypoDescender = DESCENDER
    info.openTypeOS2TypoLineGap = 0
    info.openTypeOS2WinAscent = ASCENDER
    info.openTypeOS2WinDescent = -DESCENDER
    info.openTypeOS2WeightClass = weight
    info.openTypeOS2WidthClass = widthclass
    info.openTypeOS2Selection = [7]
    info.openTypeOS2Type = []
    info.postscriptUnderlinePosition = -150
    info.postscriptUnderlineThickness = 50 if weight == 400 else 70
    info.openTypeOS2StrikeoutPosition = 260
    info.openTypeOS2StrikeoutSize = 50 if weight == 400 else 70
    info.openTypeGaspRangeRecords = [dict(rangeMaxPPEM=65535, rangeGaspBehavior=[0, 1, 2, 3])]
    info.postscriptBlueValues = [-12, 0, 480, 492, 600, 612, 660, 672]
    info.postscriptStemSnapH = [round(2 * m.b)]
    info.postscriptStemSnapV = [round(2 * m.a)]

    names = []
    cats = {}
    built = {}
    for name in engine.ORDER:
        fn, uni = engine.REGISTRY[name]
        g = fn(m)
        contours, adv, anchors = engine.build(g, m)
        built[name] = (g, contours, adv, anchors)
        gl = font.newGlyph(name)
        gl.width = adv
        if uni is not None:
            gl.unicodes = [uni]
        draw(gl, contours)
        ymin, _ = bounds(contours)
        if g.mark:
            cats[name] = "mark"
        elif name in tl.LIGS or "_uni0BCD_" in name or name.endswith(".hist") and "_" in name:
            cats[name] = "ligature"
        else:
            cats[name] = "base"
        # anchors
        if not g.mark and "top" in anchors:
            x, y = anchors["top"]
            gl.appendAnchor(dict(name="top", x=x, y=y))
        for an in ("_top", "_bottom"):
            if an in anchors:
                x, y = anchors[an]
                gl.appendAnchor(dict(name=an, x=x, y=y))
        letter = (is_tamil(name) and uni is not None and (0x0B85 <= uni <= 0x0BB9)) or name in tl.LIGS \
            or (len(name) == 1 and name.isalpha()) or name == tl.KSSA
        if letter and contours:
            cx = adv / 2
            by = min(0, round(ymin)) if ymin < -40 else 0
            gl.appendAnchor(dict(name="bottom", x=round(cx + by * m.tan), y=by))
        names.append(name)

    # composites: two-part vowel signs
    for cp, (left, right) in tm.SPLIT.items():
        name = uname(cp)
        gl = font.newGlyph(name)
        gl.unicodes = [cp]
        l, r = font[uname(left)], font[uname(right)]
        gl.width = l.width + r.width
        gl.components.append(ufoLib2.objects.Component(uname(left)))
        gl.components.append(ufoLib2.objects.Component(uname(right), (1, 0, 0, 1, l.width, 0)))
        cats[name] = "base"
        names.append(name)

    # composites: consonant + pulli
    pulli = font[uname(0x0BCD)]
    px, py = [(a.x, a.y) for a in pulli.anchors if a.name == "_top"][0]
    for lig, basename in tl.HALN.items():
        b = font[basename]
        tx, ty = [(a.x, a.y) for a in b.anchors if a.name == "top"][0]
        gl = font.newGlyph(lig)
        gl.width = b.width
        gl.components.append(ufoLib2.objects.Component(basename))
        gl.components.append(ufoLib2.objects.Component(uname(0x0BCD), (1, 0, 0, 1, tx - px, ty - py)))
        for a in b.anchors:
            if a.name == "bottom":
                gl.appendAnchor(dict(name="bottom", x=a.x, y=a.y))
        cats[lig] = "ligature"
        names.append(lig)

    order = [n for n in names if n == "space"] + [n for n in names if n != "space"]
    font.lib["public.glyphOrder"] = order
    font.lib["public.openTypeCategories"] = cats
    groups, pairs = kerning_data(names)
    for k, v in groups.items():
        font.groups[k] = v
    scale = 0.8 if "Narrow" in mname else 1.0
    for k, v in pairs.items():
        font.kerning[k] = round(v * scale)
    font.features.text = fea_text
    path = os.path.join(MASTER_DIR, f"AzlakuTamil-{mname}.ufo")
    if os.path.exists(path):
        shutil.rmtree(path)
    font.save(path, overwrite=True)
    return path


def make_designspace(italic):
    doc = DesignSpaceDocument()
    for tag, name, lo, default, hi in (("wght", "Weight", 400, 400, 700), ("wdth", "Width", 80, 100, 100)):
        a = AxisDescriptor()
        a.tag, a.name, a.minimum, a.default, a.maximum = tag, name, lo, default, hi
        doc.addAxis(a)
    suffix = "Italic" if italic else ""
    for mname in ("Regular", "Bold", "NarrowRegular", "NarrowBold"):
        full = mname + suffix
        style, ribbi_family, ribbi_style, psname, weight, _ = STYLES[full]
        loc = dict(Weight=weight, Width=80 if "Narrow" in mname else 100)
        s = SourceDescriptor()
        s.filename = f"masters/AzlakuTamil-{full}.ufo"
        s.path = os.path.join(SRC, s.filename)
        s.familyName, s.styleName, s.location = FAMILY, style, loc
        if mname == "Regular":
            s.copyLib = s.copyInfo = s.copyGroups = s.copyFeatures = True
        doc.addSource(s)
        i = InstanceDescriptor()
        i.familyName, i.styleName, i.location = FAMILY, style, loc
        i.styleMapFamilyName, i.styleMapStyleName = ribbi_family, ribbi_style
        i.postScriptFontName = psname
        i.filename = f"instances/{psname}.ufo"
        doc.addInstance(i)
    path = os.path.join(SRC, "AzlakuTamil-Italic.designspace" if italic else "AzlakuTamil.designspace")
    doc.write(path)
    return path


def main():
    os.makedirs(MASTER_DIR, exist_ok=True)
    fea = features.build_fea()
    os.makedirs(os.path.join(SRC, "features"), exist_ok=True)
    with open(os.path.join(SRC, "features", "AzlakuTamil.fea"), "w", encoding="utf-8", newline="\n") as f:
        f.write(fea)
    for mname in STYLES:
        print("master", make_master(mname, fea))
    print(make_designspace(False))
    print(make_designspace(True))


if __name__ == "__main__":
    main()
