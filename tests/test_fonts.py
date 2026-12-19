"""Shaping, coverage and metadata checks for the built fonts.

    python tests/test_fonts.py            (or: pytest tests)

Shaping is verified with HarfBuzz through the uharfbuzz bindings; CI repeats
the key cases with the hb-shape command-line tool (tests/hb_shape_cases.txt).
"""
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from hb import Face  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

FONTS = sorted(glob.glob(os.path.join(ROOT, "fonts", "ttf", "*.ttf")) +
               glob.glob(os.path.join(ROOT, "fonts", "otf", "*.otf")) +
               glob.glob(os.path.join(ROOT, "fonts", "variable", "*.ttf")))

NATIVE = "கஙசஞடணதநபமயரலவழளறன"
GRANTHA = "ஜஶஷஸஹ"
REQUIRED = (list(range(0x0B85, 0x0B8B)) + [0x0B8E, 0x0B8F, 0x0B90, 0x0B92, 0x0B93, 0x0B94, 0x0B82, 0x0B83] +
            [ord(c) for c in NATIVE + GRANTHA] +
            [0x0BBE, 0x0BBF, 0x0BC0, 0x0BC1, 0x0BC2, 0x0BC6, 0x0BC7, 0x0BC8, 0x0BCA, 0x0BCB, 0x0BCC, 0x0BCD,
             0x0BD0, 0x0BD7] + list(range(0x0BE6, 0x0BFB)) + [0x25CC, 0x200B, 0x200C, 0x200D] +
            list(range(0x20, 0x7F)) + [0xA0, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x20B9])


def u(cp):
    return "uni%04X" % cp


def check(font_path):
    errors = []
    tt = TTFont(font_path)
    face = Face(font_path)
    cmap = tt.getBestCmap()

    def expect(text, names, features=None):
        got = face.names(text, features)
        if got != names:
            errors.append(f"{text!r} {features or ''}: expected {names}, got {got}")

    for cp in REQUIRED:
        if cp not in cmap:
            errors.append("missing U+%04X" % cp)

    # every consonant x i, ii, u, uu fuses into one glyph; pulli makes one glyph
    for c in NATIVE + GRANTHA:
        for sign in (0x0BBF, 0x0BC0, 0x0BC1, 0x0BC2, 0x0BCD):
            expect(c + chr(sign), [f"{u(ord(c))}_{u(sign)}"])
        # pre-base signs reorder, two-part signs split around the consonant
        expect(c + "ெ", [u(0x0BC6), u(ord(c))])
        expect(c + "ே", [u(0x0BC7), u(ord(c))])
        expect(c + "ை", [u(0x0BC8), u(ord(c))])
        if c not in "ணறன":
            expect(c + "ொ", [u(0x0BC6), u(ord(c)), u(0x0BBE)])
            expect(c + "ோ", [u(0x0BC7), u(ord(c)), u(0x0BBE)])
        expect(c + "ௌ", [u(0x0BC6), u(ord(c)), u(0x0BD7)])

    kssa = "uni0B95_uni0BCD_uni0BB7"
    shri = "uni0BB8_uni0BCD_uni0BB0_uni0BC0"
    expect("க்ஷ", [kssa])
    expect("க்ஷி", [kssa + "_uni0BBF"])
    expect("க்ஷு", [kssa + "_uni0BC1"])
    expect("க்ஷூ", [kssa + "_uni0BC2"])
    expect("க்ஷ்", [kssa + "_uni0BCD"])
    expect("ஸ்ரீ", [shri])     # SA  + PULLI + RA + II
    expect("ஶ்ரீ", [shri])     # SHA + PULLI + RA + II
    # ZWNJ blocks the conjunct (HarfBuzz shows the invisible joiner as a zero-width space glyph)
    got = face.names("க்\u200cஷ")
    if got[0] != u(0x0B95) + "_uni0BCD" or got[-1] != u(0x0BB7) or len(got) != 3:
        errors.append(f"ZWNJ did not block the conjunct: {got}")

    # reformed forms by default, classical forms on request
    for feat in ("hist", "ss01"):
        on = {feat: True}
        for c in "ணறன":
            expect(c + "ா", [u(ord(c)), u(0x0BBE)])
            expect(c + "ா", [f"{u(ord(c))}_uni0BBE.hist"], on)
            expect(c + "ொ", [u(0x0BC6), f"{u(ord(c))}_uni0BBE.hist"], on)
        for c in "ணனலள":
            expect(c + "ை", [u(0x0BC8), u(ord(c))])
            expect(c + "ை", ["uni0BC8.hist", u(ord(c))], on)
        expect("கை", [u(0x0BC8), u(0x0B95)], on)

    # mark positioning: pulli and anusvara on the dotted circle, dot below on a consonant
    for text in ("\u25cc\u0bcd", "\u25cc\u0b82", "\u0b95\u0323", "n\u0331"):
        g = face.shape(text)
        if len(g) != 2 or g[1][2] != 0 or (g[1][3] == 0 and g[1][4] == 0):
            errors.append(f"mark not positioned in {text!r}: {g}")

    # Latin kerning and Tamil distance adjustment
    if face.shape("AV")[0][2] >= face.shape("AH")[0][2]:
        errors.append("kern: AV not kerned")
    if face.shape("டக")[0][2] >= face.shape("டட")[0][2]:
        errors.append("dist: ட+க not adjusted")

    # layout tables and features
    feats = {r.FeatureTag for r in tt["GSUB"].table.FeatureList.FeatureRecord}
    feats |= {r.FeatureTag for r in tt["GPOS"].table.FeatureList.FeatureRecord}
    for tag in ("akhn", "abvs", "blws", "psts", "haln", "abvm", "blwm", "dist", "kern", "hist", "ss01"):
        if tag not in feats:
            errors.append(f"feature {tag} missing")
    if "GDEF" not in tt:
        errors.append("GDEF missing")

    # nothing may clip: every outline sits inside the declared vertical metrics
    os2, hhea, head = tt["OS/2"], tt["hhea"], tt["head"]
    from fontTools.pens.boundsPen import BoundsPen
    gs = tt.getGlyphSet()
    lo, hi = 0, 0
    for gname in tt.getGlyphOrder():
        if gname == ".notdef":
            continue
        bp = BoundsPen(gs)
        gs[gname].draw(bp)
        if bp.bounds:
            lo, hi = min(lo, bp.bounds[1]), max(hi, bp.bounds[3])
    if hi > os2.usWinAscent - 20 or -lo > os2.usWinDescent - 20:
        errors.append(f"ink {lo}..{hi} too close to / beyond win metrics")
    if hi > hhea.ascent or lo < hhea.descent:
        errors.append(f"ink {lo}..{hi} exceeds hhea metrics")
    if (hhea.ascent, hhea.descent, hhea.lineGap) != (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap):
        errors.append("hhea and typo metrics differ")
    if not os2.fsSelection & (1 << 7):
        errors.append("USE_TYPO_METRICS not set")
    if os2.fsType != 0:
        errors.append("fsType is not 0 (installable)")

    # naming / RIBBI
    name = tt["name"]
    fam, sub = name.getDebugName(1), name.getDebugName(2)
    fam, sub = str(name.getName(1, 3, 1, 0x409)), str(name.getName(2, 3, 1, 0x409))
    typo_fam = str(name.getName(16, 3, 1, 0x409) or fam)
    base = os.path.basename(font_path)
    if typo_fam != "Azlaku Tamil":
        errors.append(f"typographic family is {typo_fam!r}")
    if "fvar" not in tt:
        italic = "Italic" in base
        bold = "Bold" in base
        narrow = "Narrow" in base
        want_fam = "Azlaku Tamil Narrow" if narrow else "Azlaku Tamil"
        want_sub = {(0, 0): "Regular", (0, 1): "Italic", (1, 0): "Bold", (1, 1): "Bold Italic"}[(bold, italic)]
        if (fam, sub) != (want_fam, want_sub):
            errors.append(f"RIBBI names are {fam!r}/{sub!r}, wanted {want_fam!r}/{want_sub!r}")
        sel = os2.fsSelection
        if bool(sel & 1) != italic or bool(sel & 32) != bold or bool(sel & 64) != (not bold and not italic):
            errors.append(f"fsSelection {sel:#x} does not match style")
        if bool(head.macStyle & 1) != bold or bool(head.macStyle & 2) != italic:
            errors.append("macStyle does not match style")
        if os2.usWeightClass != (700 if bold else 400):
            errors.append("usWeightClass wrong")
        angle = tt["post"].italicAngle
        if italic and not (-10.01 <= angle <= -8.99):
            errors.append(f"italic angle {angle}")
        if not italic and angle != 0:
            errors.append(f"upright angle {angle}")
    else:
        tags = sorted(a.axisTag for a in tt["fvar"].axes)
        if tags != ["wdth", "wght"]:
            errors.append(f"axes {tags}")
        if "STAT" not in tt:
            errors.append("STAT missing")
    if not any(r.langID == 0x449 and r.nameID == 1 and "அழகுத் தமிழ்" in r.toUnicode() for r in name.names):
        errors.append("Tamil family name missing")
    return errors


def test_all_fonts():
    assert FONTS, "no fonts built - run python build.py"
    failed = 0
    for f in FONTS:
        errs = check(f)
        print(("FAIL " if errs else "ok   ") + os.path.relpath(f, ROOT))
        for e in errs[:25]:
            print("     ", e)
        failed += bool(errs)
    assert not failed, f"{failed} font(s) failed"


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    test_all_fonts()
    print("all fonts pass")
