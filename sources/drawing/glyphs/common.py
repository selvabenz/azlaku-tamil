"""Shared constants and tiny helpers for glyph skeletons.

Skeleton space: 1000 units/em, y up, baseline 0.  Coordinates are stroke
*centre-lines*.  A horizontal stroke has reference half-thickness 30, so a bar
resting on the baseline is drawn at y=30 and the engine moves it so the
outline lands exactly on y=0 in every weight.
"""
from engine import G, S, Dot, glyph, get, REGISTRY  # noqa: F401

# Tamil zone
T = 570     # top bar centre-line   (outline top = 600)
B = 30      # baseline bar centre-line
M = 330     # middle arm

# Latin zones (centre-lines)
XH = 450    # x-height 480
ASC = 670   # ascender 700
DSC = -190  # descender -220
CAP = 630   # cap height 660
FIG = 610   # figure height 640


def bar(x0, x1, y=T, caps="ss", w=1.0):
    return S([(x0, y), (x1, y)], caps, w=w)


def stem(x, y0=T, y1=B, caps="ss", w=1.0):
    return S([(x, y0), (x, y1)], caps, w=w)


def fstem(m, x, y0=T, y1=B, caps="ss"):
    """Final (right-hand) stem.  Upright: a plain stem.  Italic: a soft exit."""
    if m.italic and y1 == B and y0 - y1 > 250:
        return S([(x, y0), (x, 150, 270), (x + 42, 40, -32)], caps[0] + "t")
    return S([(x, y0), (x, y1)], caps)


def uname(cp):
    return "uni%04X" % cp
