"""Tamil letters, vowel signs, digits and symbols (U+0B80-U+0BFF).

All coordinates below were written by hand for Azlaku Tamil.  They are
centre-lines; see common.py for the grid.
"""
from .common import G, S, Dot, glyph, bar, stem, fstem, uname, T, B, M

# ---------------------------------------------------------------------------
# recurring pieces
# ---------------------------------------------------------------------------


def bowl(wd=232, h=1.0, m=None):
    """The curled bowl that opens எ ஒ ண ல வ ள ன ெ ...  Ends going up the
    left stem at x=0."""
    k = wd / 232.0
    it = 6 if (m is not None and m.italic) else 0
    return [
        (126 * k, 236 * h, None, 0.66, 30),
        (176 * k - it, 322 * h, 0, 0.82),
        (wd, 200 * h, 270, 0.92),
        (120 * k, 32, 180, 0.9),
        (0, 172 * h, 90),
    ]


def hook(x=0, y=0, s=1.0):
    """The '2'-like hook that opens உ and ஹ."""
    return [
        (x + 104 * s, y + 380 * s, None, 0.78, 33),
        (x + 56 * s, y + 462 * s, None),
        (x + 168 * s, y + 572 * s, 0),
        (x + 264 * s, y + 440 * s, 270),
        (x + 150 * s, y + 195 * s, None),
        (x + 26 * s, y + 46 * s, None),
    ]


def small_hook(x):
    """Reduced உ sitting on the baseline: used by கூ, சூ and some symbols."""
    return [
        S([(x + 100, 296, None, 0.8, 30), (x + 172, 425, 0), (x + 250, 312, 270),
           (x + 160, 130, None), (x + 78, 46, None)], "rb"),
    ]


def curl_ii(ax, ay):
    """The spiral of ீ springing from (ax, ay)."""
    return [
        (ax, ay, 60),
        (ax + 105, ay + 128, 90),
        (ax + 15, ay + 252, 180),
        (ax - 82, ay + 160, 270),
        (ax - 8, ay + 84, 0),
        (ax + 48, ay + 142, None, 0.8, 30),
    ]


def arc_i(m, ax, ay, xs, kind="bar"):
    """The arch of ி from (ax, ay) over to a stem at x=xs."""
    if kind == "stem":
        k = [(ax, ay - 70, 90), (ax + (xs - ax) * 0.5, 702, 0)]
    else:
        k = [(ax - 22, ay, 30), (max(ax + 40, xs - 92), 702, 0)]
    if m.italic:
        k += [(xs, 585, 270), (xs, 150, 270), (xs + 42, 40, -32)]
        return S(k, "bt")
    k += [(xs, 585, 270), (xs, B)]
    return S(k, "bs")


# ---------------------------------------------------------------------------
# consonant bodies.  Each returns a G; keyword switches give the variants the
# u/uu ligatures need.
# ---------------------------------------------------------------------------

CONS = {}      # short name -> (codepoint, builder)


def cons(short, cp):
    def deco(fn):
        CONS[short] = (cp, fn)
        glyph(uname(cp), cp)(lambda m, fn=fn: fn(m))
        return fn
    return deco


@cons("ka", 0x0B95)
def ka(m, foot=True):
    g = G(w=500, attach=(500, T, "bar"))
    g.strokes = [
        bar(0, 500),
        stem(215, T, B, "bs"),
        S([(500, B), (500, 225, 90), (415, M, 180), (115, M, 180, 0.88), (8, 208, 270, 0.92),
           (112, 84, 0, 0.88), (215, 160, 58, 0.78)], "sb"),
    ]
    g.anchors = {"top": (250, 600)}
    return g


@cons("nga", 0x0B99)
def nga(m, body=False):
    g = G(w=470, attach=(140, T, "bar"))
    g.strokes = [
        stem(0), bar(0, 140), bar(0, 280, B), stem(280, B, M),
        bar(280, 470, M),
    ]
    if not body:
        g.strokes.append(stem(470, M, B))
    g.anchors = {"top": (235, 600)}
    return g


@cons("ca", 0x0B9A)
def ca(m, tick=True):
    g = G(w=500, attach=(500, T, "bar"))
    k = [(238, T), (238, 215, 270), (132, 86, 180, 0.9), (26, 208, 90),
         (132, M, 0, 0.9), (420, M, 0), (500, 262, 270)]
    k.append((500, 200) if tick else (500, B))
    g.strokes = [bar(0, 500), S(k, "br" if tick else "bs")]
    g.anchors = {"top": (250, 600)}
    return g


@cons("nya", 0x0B9E)
def nya(m):
    g = G(w=575, attach=(430, T, "bar"), lsb=52, rsb=52)
    g.strokes = [
        bar(170, 430),
        S([(170, T, 180), (8, 290, 270), (290, -82, 0), (572, 125, 90), (560, 310)], "sr"),
        stem(238, T, 152, "bs"), bar(238, 410, 152), stem(410, 152, 395, "sr"),
    ]
    g.anchors = {"top": (300, 600)}
    return g


@cons("tta", 0x0B9F)
def tta(m):
    g = G(w=400, attach=(0, T, "tta"), rsb=42)
    g.strokes = [stem(0), bar(0, 400, B)]
    g.anchors = {"top": (190, 600)}
    return g


def _arches(m, n, bw=220):
    """bowl + n round arches, ending on the up-stroke after the last U."""
    k = bowl(bw, m=m) + [(0, 400, 90)]
    x = 0
    first = True
    for _ in range(n):
        wd = 320 if first else 230
        d = 8 if m.italic else 0
        k += [(x + wd / 2 - d, 573, 0), (x + wd, 400, 270), (x + wd, 135, 270, 0.9),
              (x + wd + 65, 33, 0, 0.8), (x + wd + 130, 135, 90, 0.9), ]
        x += wd + 130
        if _ < n - 1:
            k += [(x, 400, 90)]
        first = False
    k += [(x, T)]
    return k, x


@cons("nna", 0x0BA3)
def nna(m):
    k, x = _arches(m, 2)
    g = G(w=x + 195, attach=(x + 195, T, "bar"))
    g.strokes = [S(k, "rs"), bar(x, x + 195), fstem(m, x + 195)]
    g.anchors = {"top": (g.w / 2, 600)}
    g.info["last"] = x + 195
    return g


@cons("ta", 0x0BA4)
def ta(m, tail=True):
    g = G(w=480, attach=(480, T, "bar"))
    k = [(222, T), (222, 252, 270), (150, 166, 180, 0.9), (70, 248, 90), (150, M, 0, 0.9)]
    if tail:
        k += [(380, M, 0), (480, 205, 270), (365, 40, 180), (100, 40, 180), (12, -22, 255), (5, -108)]
        g.strokes = [bar(0, 480), S(k, "br")]
    else:
        k += [(480, M)]
        g.strokes = [bar(0, 480), S(k, "bs")]
    g.anchors = {"top": (240, 600)}
    return g


@cons("na", 0x0BA8)
def na(m, tail=True):
    g = G(w=450, attach=(300, T, "bar"))
    g.strokes = [bar(0, 300), stem(88, T, M)]
    if tail:
        g.strokes.append(S([(88, M), (330, M, 0), (450, 200, 270), (335, 40, 180), (100, 40, 180),
                            (12, -22, 255), (5, -108)], "sr"))
    else:
        g.strokes.append(bar(88, 450, M))
    g.anchors = {"top": (200, 600)}
    return g


@cons("pa", 0x0BAA)
def pa(m):
    g = G(w=420, attach=(420, T, "stem"))
    g.strokes = [stem(0), bar(0, 420, B), stem(420, B, T)]
    g.anchors = {"top": (210, 600)}
    return g


@cons("ma", 0x0BAE)
def ma(m):
    g = G(w=470, attach=(418, 525, "free"), rsb=52)
    d = -14 if m.italic else 0
    g.strokes = [
        stem(0),
        S([(0, B), (300, B, 0), (470, 285 + d, 90), (348 + d, 573, 180), (228, 430, 270, 0.9), (228, B)], "sb"),
    ]
    g.anchors = {"top": (235, 600)}
    return g


@cons("ya", 0x0BAF)
def ya(m):
    g = G(w=450, attach=(450, T, "stem"))
    g.strokes = [stem(0), bar(0, 450, B), stem(128, B, 440, "br"), stem(450, B, T)]
    g.anchors = {"top": (225, 600)}
    return g


@cons("ra", 0x0BB0)
def ra(m, slash=True):
    g = G(w=330, attach=(330, T, "bar"), rsb=47)
    g.strokes = [bar(0, 330), stem(78, T, B)]
    if slash:
        g.strokes.append(S([(98, 22), (16, -108)], "br"))
    g.anchors = {"top": (165, 600)}
    return g


@cons("la", 0x0BB2)
def la(m, up=True):
    g = G(w=455, attach=(455, 505, "stem"), lsb=54)
    k = bowl(220, m=m) + [(0, 400, 90), (160, 573, 0), (320, 400, 270), (320, 135, 270, 0.9)]
    if up:
        k += [(387, 33, 0, 0.8), (455, 135, 90, 0.9), (455, 505)]
    else:
        k += [(387, 33, 0, 0.8), (455, 135, 90, 0.9), (455, T)]
    g.strokes = [S(k, "rr" if up else "rs")]
    g.anchors = {"top": (222, 600)}
    return g


@cons("va", 0x0BB5)
def va(m):
    g = G(w=460, attach=(460, T, "bar"), lsb=54)
    g.strokes = [S(bowl(m=m) + [(0, T)], "rs"), bar(0, 460), stem(460, T, B), bar(120, 460, B, "bs")]
    g.anchors = {"top": (230, 600)}
    return g


@cons("zha", 0x0BB4)
def zha(m, tail=True):
    g = ma(m)
    if tail:
        g.strokes.append(S([(290, B, 0), (440, -58, 270), (330, -152, 180), (195, -152, 180),
                            (122, -95, 90), (170, -38, 40, 0.8, 30)], "br"))
    return g


@cons("lla", 0x0BB3)
def lla(m):
    g = G(w=520, attach=(520, T, "bar"), lsb=54)
    g.strokes = [S(bowl(220, m=m) + [(0, T)], "rs"), bar(0, 520), stem(320, T, B), fstem(m, 520)]
    g.anchors = {"top": (260, 600)}
    return g


@cons("rra", 0x0BB1)
def rra(m, tail=True):
    g = G(w=530, attach=(500, 535, "free"))
    k = [(0, B), (0, 420, 90), (110, 573, 0), (220, 420, 270), (220, 135, 270, 0.9), (285, 33, 0, 0.8),
         (350, 135, 90, 0.9), (350, 410, 90), (440, 573, 0), (530, 410, 270)]
    if tail:
        k += [(530, 140, 270), (415, -62, 180), (90, -62, 180), (8, -105, 262), (5, -155)]
        g.strokes = [S(k, "sr")]
    else:
        k += [(530, B)]
        g.strokes = [S(k, "ss")]
    g.anchors = {"top": (265, 600)}
    return g


@cons("nnna", 0x0BA9)
def nnna(m):
    k, x = _arches(m, 1)
    g = G(w=x + 200, attach=(x + 200, T, "bar"), lsb=54)
    g.strokes = [S(k, "rs"), bar(x, x + 200), fstem(m, x + 200)]
    g.anchors = {"top": (g.w / 2, 600)}
    return g


@cons("ja", 0x0B9C)
def ja(m):
    g = G(w=450 * 1.2, attach=(240 * 1.2, T, "free"), lsb=52, rsb=52)
    g.strokes = [S([(130, 384, None, 0.78, 33), (84, 466, None), (190, 573, 0), (290, 455, 270), (160, 300, 205), (20, 160, 270),
                    (115, 25, 0), (235, 150, 55), (350, 292, 0), (442, 175, 270), (330, 15, 180),
                    (215, -68, 250), (268, -168, 0), (348, -112, 90, 0.8, 30)], "rr").shifted(sx=1.2)]
    g.anchors = {"top": (240, 600)}
    return g


@cons("sha", 0x0BB6)
def sha(m):
    g = G(w=530, attach=(530, 480, "stem"), lsb=42)
    g.strokes = [
        bar(0, 70), stem(70), bar(70, 300, B),
        S([(300, B), (300, 430, 90, 0.9), (415, 573, 0), (530, 430, 270), (530, B)], "ss"),
    ]
    g.anchors = {"top": (300, 600)}
    return g


@cons("ssa", 0x0BB7)
def ssa(m):
    g = G(w=650, attach=(160, T, "free"), lsb=54)
    k = bowl(220, m=m) + [(0, 400, 90), (160, 573, 0), (320, 400, 270), (320, 135, 270, 0.9),
                          (385, 33, 0, 0.8), (450, 135, 90, 0.9), (450, M)]
    g.strokes = [S(k, "rs"), bar(450, 650, M), stem(650, M, B), S([(572, 240), (486, -108)], "rr")]
    g.anchors = {"top": (325, 600)}
    return g


@cons("sa", 0x0BB8)
def sa(m):
    g = G(w=545, attach=(545, T, "stem"), lsb=54)
    k = bowl(220, m=m) + [(0, 400, 90), (160, 573, 0), (320, 400, 270), (320, B)]
    g.strokes = [S(k, "rs"), bar(320, 545, B), stem(545, B, T)]
    g.anchors = {"top": (272, 600)}
    return g


@cons("ha", 0x0BB9)
def ha(m):
    g = G(w=545, attach=(445, T, "free"))
    g.strokes = [
        S(hook(), "rb"), bar(0, 345, B),
        S([(345, B), (345, 410, 90, 0.9), (445, 573, 0), (545, 410, 270), (545, 140, 270), (435, -72, 180),
           (90, -72, 180), (8, -112, 262), (5, -162)], "sr"),
    ]
    g.anchors = {"top": (272, 600)}
    return g


NATIVE = ["ka", "nga", "ca", "nya", "tta", "nna", "ta", "na", "pa", "ma", "ya", "ra", "la", "va",
          "zha", "lla", "rra", "nnna"]
GRANTHA = ["ja", "sha", "ssa", "sa", "ha"]

# ---------------------------------------------------------------------------
# independent vowels
# ---------------------------------------------------------------------------


def _a_body():
    return [
        S([(108, 400, None, 0.78, 33), (52, 474, None), (152, 573, 0), (250, 478, 270), (160, 320, 215), (25, 192, 262),
           (122, 32, 0), (235, 118, 70), (246, 190)], "rb"),
        S([(25, 190), (490, 190)], "bb"),
    ]


AW = 1.16   # அ ஆ are drawn on a narrow grid and widened
AX = 490 * AW


def _a_wide():
    return [st.shifted(sx=AW) for st in _a_body()]


@glyph(uname(0x0B85), 0x0B85)
def a(m):
    g = G(w=AX)
    g.strokes = _a_wide() + [stem(AX, T, B)]
    g.anchors = {"top": (AX / 2, 600)}
    return g


@glyph(uname(0x0B86), 0x0B86)
def aa(m):
    g = G(w=AX + 55, rsb=42)
    d = AX - 490
    g.strokes = _a_wide() + [
        stem(AX, T, 60, "sb"),
        S([(490 + d, 80, 270), (428 + d, -92, 255), (505 + d, -208, 0), (600 + d, -120, 90), (584 + d, -55, None, 1, 30)], "br"),
    ]
    return g


@glyph(uname(0x0B87), 0x0B87)
def i(m):
    g = G(w=495 * 1.16, lsb=30, rsb=52)
    g.strokes = [S([(150, 395, None, 0.8, 32), (262, 492, 0), (374, 388, 270), (265, 188, 232), (140, 32, 180, 0.9),
                    (35, 160, 90), (35, 450, 90), (265, 722, 0), (495, 450, 270), (495, 160, 270),
                    (390, 32, 180, 0.9), (265, 188, 128), (168, 296, None, 0.8, 30)], "rr").shifted(dx=-35 * 1.16, sx=1.16)]
    return g


@glyph(uname(0x0B88), 0x0B88)
def ii(m):
    g = G(w=440)
    g.strokes = [bar(0, 440), stem(0), bar(0, 440, M, "bs"), stem(220, M, B, "bs"),
                 Dot(108, 168, 40), Dot(335, 168, 40)]
    return g


@glyph(uname(0x0B89), 0x0B89)
def u(m):
    g = G(w=540, rsb=47)
    g.strokes = [S(hook(), "rb"), bar(0, 540, B)]
    return g


def _lla_small(m, dx, s=0.8):
    out = []
    for st in lla(m).strokes:
        out.append(st.shifted(dx=dx, sx=s))
    return out


@glyph(uname(0x0B8A), 0x0B8A)
def uu(m):
    g = G(w=800, rsb=57)
    g.strokes = [S(hook(), "rb"), bar(0, 800, B)] + _lla_small(m, 384, 0.8)
    return g


def _e(m):
    return [S(bowl(m=m) + [(0, T)], "rs"), bar(0, 335), stem(335, T, B)]


@glyph(uname(0x0B8E), 0x0B8E)
def e(m):
    g = G(w=335, lsb=54)
    g.strokes = _e(m)
    return g


@glyph(uname(0x0B8F), 0x0B8F)
def ee(m):
    g = G(w=335, lsb=54)
    g.strokes = _e(m) + [S([(352, 22), (268, -112)], "br")]
    return g


@glyph(uname(0x0B90), 0x0B90)
def ai(m):
    g = G(w=430 * 1.24, lsb=52, rsb=52)
    g.strokes = [st.shifted(sx=1.24) for st in _ai_body()]
    return g


def _ai_body():
    g = G(w=430)
    g.strokes = [
        S([(130, 384, None, 0.78, 33), (84, 466, None), (190, 573, 0), (290, 452, 270), (155, 292, 205), (20, 150, 270),
           (110, -40, 0), (203, 90, 85), (208, 200)], "rr"),
        S([(208, 200), (228, 60, 285), (322, -40, 0), (422, 95, 90), (362, 228, 165), (300, 180, None, 0.8, 30)], "rr"),
    ]
    return g.strokes


def _o(m, loop=False, sx=1.0):
    d = -12 if m.italic else 0
    k = [(122, 228, None, 0.74, 33), (172, 310, 0, 0.9), (232, 195, 270), (120, 96, 180), (10, 215, 90),
         (10, 400, 90), (225 + d, 575, 0), (442, 330 + d, 270)]
    if loop:
        k += [(300, 45, 190), (150, 4, 200), (72, -78, 270), (140, -152, 0), (208, -85, 90), (150, -15, 150, 0.8, 30)]
    else:
        k += [(290, 45, 192), (52, -72, 215)]
    s = S(k, "rr")
    return s.shifted(sx=sx) if sx != 1.0 else s


@glyph(uname(0x0B92), 0x0B92)
def o(m):
    g = G(w=445, lsb=52, rsb=52)
    g.strokes = [_o(m)]
    return g


@glyph(uname(0x0B93), 0x0B93)
def oo(m):
    g = G(w=445, lsb=52, rsb=52)
    g.strokes = [_o(m, loop=True)]
    return g


@glyph(uname(0x0B94), 0x0B94)
def au(m):
    g = G(w=565 + 416, lsb=52)
    g.strokes = [_o(m)] + _lla_small(m, 565, 0.8)
    return g


def ring(cx, cy, r, w=0.62):
    return S([(cx + r, cy, 90), (cx, cy + r, 180), (cx - r, cy, 270), (cx, cy - r, 0)], closed=True, w=w)


@glyph(uname(0x0B83), 0x0B83)
def aytam(m):
    g = G(w=390)
    g.strokes = [ring(195, 470, 66), ring(66, 130, 66), ring(324, 130, 66)]
    return g


# ---------------------------------------------------------------------------
# marks and vowel signs
# ---------------------------------------------------------------------------

MARK_X = -230


@glyph(uname(0x0B82), 0x0B82)
def anusvara(m):
    g = G(w=0, mark=True)
    g.strokes = [ring(MARK_X, 742, 50, 0.6)]
    g.anchors = {"_top": (MARK_X, 600)}
    return g


@glyph(uname(0x0BCD), 0x0BCD)
def pulli(m):
    g = G(w=0, mark=True)
    g.strokes = [Dot(MARK_X, 742, 52)]
    g.anchors = {"_top": (MARK_X, 600)}
    return g


@glyph("dotbelowcomb", 0x0323)
def dotbelow(m):
    g = G(w=0, mark=True)
    g.strokes = [Dot(MARK_X, -105, 40)]
    g.anchors = {"_bottom": (MARK_X, 0)}
    return g


@glyph("macronbelowcomb", 0x0331)
def macronbelow(m):
    g = G(w=0, mark=True)
    g.strokes = [S([(MARK_X - 110, -100), (MARK_X + 110, -100)], "rr", w=0.85)]
    g.anchors = {"_bottom": (MARK_X, 0)}
    return g


@glyph(uname(0x0BBE), 0x0BBE)
def aa_sign(m):
    g = G(w=250)
    g.strokes = [stem(0), bar(0, 250), fstem(m, 250)]
    return g


@glyph(uname(0x0BBF), 0x0BBF)
def i_sign(m):
    g = G(w=150, lsb=52)
    g.strokes = [arc_i(m, -90, 590, 150, "free")]
    return g


@glyph(uname(0x0BC0), 0x0BC0)
def ii_sign(m):
    g = G(w=60, lsb=32, rsb=42)
    g.strokes = [S(curl_ii(-40, 585), "rr", w=0.9)]
    return g


def _u_sign():
    return [S([(0, 455), (120, 455, 0), (194, 524, 90), (126, 594, 180), (60, 527, 270), (112, 468, -30, 0.8, 26)],
              "rr", w=0.9)]


def _uu_sign():
    return [S([(0, 455), (120, 455, 0), (194, 524, 90), (126, 594, 180), (60, 527, 270), (130, 458, 0),
               (250, 458, 0), (322, 524, 90), (268, 590, 170, 0.8, 26)], "rr", w=0.9)]


@glyph(uname(0x0BC1), 0x0BC1)
def u_sign(m):
    g = G(w=194, lsb=32, rsb=57)
    g.strokes = _u_sign()
    return g


@glyph(uname(0x0BC2), 0x0BC2)
def uu_sign(m):
    g = G(w=322, lsb=32, rsb=57)
    g.strokes = _uu_sign()
    return g


def _e_sign(m):
    d = -10 if m.italic else 0
    return S(bowl(m=m) + [(0, 400, 90), (165 + d, 575, 0), (330, 400, 270), (330, B)], "rs")


@glyph(uname(0x0BC6), 0x0BC6)
def e_sign(m):
    g = G(w=330, lsb=54)
    g.strokes = [_e_sign(m)]
    return g


@glyph(uname(0x0BC7), 0x0BC7)
def ee_sign(m):
    g = G(w=360, lsb=54)
    k = bowl(232, 0.84, m=m) + [(0, 300, 90), (70, 452, 58), (150, 500, 0, 0.8), (216, 425, 270, 0.85), (142, 350, 180, 0.8),
                                (52, 432, 96), (56, 486, 86), (205, 575, 0), (360, 400, 270), (360, B)]
    g.strokes = [S(k, "rs")]
    return g


@glyph(uname(0x0BC8), 0x0BC8)
def ai_sign(m):
    g = G(w=605, lsb=54)
    k = bowl(220, m=m) + [(0, 400, 90), (160, 573, 0), (320, 400, 270), (320, 135, 270, 0.9), (385, 33, 0, 0.8),
                          (450, 135, 90, 0.9), (450, 410, 90), (528, 573, 0), (605, 410, 270), (605, B)]
    g.strokes = [S(k, "rs")]
    return g


@glyph(uname(0x0BD7), 0x0BD7)
def au_mark(m):
    g = lla(m)
    g.anchors = {}
    g.attach = None
    return g


# two-part vowel signs are never shaped as single glyphs, but they need to
# exist for cmap completeness: the build makes them composites (see ufo.py).
SPLIT = {0x0BCA: (0x0BC6, 0x0BBE), 0x0BCB: (0x0BC7, 0x0BBE), 0x0BCC: (0x0BC6, 0x0BD7)}

# ---------------------------------------------------------------------------
# conjuncts
# ---------------------------------------------------------------------------


@glyph("uni0B95_uni0BCD_uni0BB7")
def kssa(m):
    g = ka(m)
    s = ssa(m)
    g.add(s, dx=580)
    g.w = 580 + s.w
    g.attach = (160 + 580, T, "free")
    g.anchors = {"top": (g.w / 2, 600)}
    return g


@glyph("uni0BB8_uni0BCD_uni0BB0_uni0BC0")
def shri(m):
    g = G(w=520, lsb=87, rsb=52)
    g.strokes = [
        stem(0), bar(0, 250, B), stem(250, B, T), bar(250, 480),
        S([(392, T), (392, 70, 270), (290, -88, 180), (60, -88, 180), (-48, 0, 90), (-36, 62)], "br"),
        S(curl_ii(480, T), "br", w=0.9),
    ]
    return g


# ---------------------------------------------------------------------------
# digits and symbols
# ---------------------------------------------------------------------------


@glyph(uname(0x0BE6), 0x0BE6)
def d0(m):
    g = G(w=300, lsb=54, rsb=54)
    g.strokes = [S([(300, 300, 90), (150, 576, 180), (0, 300, 270), (150, 24, 0)], closed=True)]
    return g


@glyph(uname(0x0BE7), 0x0BE7)
def d1(m):
    return G(w=500, strokes=ka(m).strokes)


@glyph(uname(0x0BE8), 0x0BE8)
def d2(m):
    g = u(m)
    return G(w=g.w, strokes=g.strokes, rsb=47)


@glyph(uname(0x0BE9), 0x0BE9)
def d3(m):
    g = nga(m)
    g.strokes[2] = bar(0, 610, B)
    return G(w=610, strokes=g.strokes, rsb=47)


@glyph(uname(0x0BEA), 0x0BEA)
def d4(m):
    g = ca(m)
    g.strokes.append(S([(590, 600), (590, 470)], "rr"))
    return G(w=590, strokes=g.strokes)


@glyph(uname(0x0BEC), 0x0BEC)
def d6(m):
    g = ca(m, tick=False)
    g.strokes.append(bar(500, 700, B))
    return G(w=700, strokes=g.strokes, rsb=47)


@glyph(uname(0x0BED), 0x0BED)
def d7(m):
    return G(w=335, strokes=_e(m), lsb=54)


@glyph(uname(0x0BEE), 0x0BEE)
def d8(m):
    return G(w=AX, strokes=a(m).strokes)


@glyph(uname(0x0BF0), 0x0BF0)
def n10(m):
    g = G(w=450)
    g.strokes = [S([(0, T), (0, 132, 270), (64, 33, 0, 0.85), (128, 132, 90), (128, 445)], "sr"),
                 bar(110, 450, B, "bs"), stem(450, B, T)]
    return g


@glyph(uname(0x0BF1), 0x0BF1)
def n100(m):
    g = G(w=400)
    g.strokes = [stem(0), bar(0, 400), stem(400), bar(-70, 0, B, "sb")]
    g.lsb = 122
    return g


@glyph(uname(0x0BF2), 0x0BF2)
def n1000(m):
    g = ta(m)
    g.strokes += [bar(380, 830, B, "bs")] + small_hook(490)
    return G(w=830, strokes=g.strokes, rsb=47)


@glyph(uname(0x0BF3), 0x0BF3)
def day(m):
    g = G(w=580, lsb=54, rsb=47)
    g.strokes = [_e_sign(m), bar(330, 580, B)]
    return g


@glyph(uname(0x0BF4), 0x0BF4)
def month(m):
    g = ma(m)
    g.strokes += [S(curl_ii(418, 530), "br", w=0.9), bar(300, 600, B, "bs")]
    return G(w=600, strokes=g.strokes, rsb=47)


@glyph(uname(0x0BF5), 0x0BF5)
def year(m):
    g = va(m)
    out = G(w=850, lsb=162, rsb=62)
    out.strokes = g.strokes + [
        S([(460, 60, 270), (350, -92, 180), (60, -92, 180), (-105, 90, 90), (-105, 480, 90), (80, 705, 0),
           (500, 705, 0), (650, 560, 270), (650, B)], "bs"),
        bar(650, 850, B), stem(850, B, 420, "sr"),
    ]
    return out


@glyph(uname(0x0BF6), 0x0BF6)
def debit(m):
    g = G(w=640)
    g.strokes = [stem(0), bar(0, 640, B), stem(320, B, T), stem(640, T, -150, "sr")]
    return g


@glyph(uname(0x0BF7), 0x0BF7)
def credit(m):
    g = G(w=690, lsb=54, rsb=47)
    g.strokes = _e(m) + [bar(335, 690, B, "bs")] + small_hook(345)
    return g


@glyph(uname(0x0BF8), 0x0BF8)
def asabove(m):
    g = G(w=760, lsb=54, rsb=42)
    g.strokes = [_e_sign(m), stem(440), bar(440, 760, B), S([(700, 250), (590, -108)], "rr")]
    return g


@glyph(uname(0x0BFA), 0x0BFA)
def number(m):
    g = na(m)
    g.strokes.append(S(curl_ii(300, T), "br", w=0.9))
    return G(w=450, strokes=g.strokes)


@glyph(uname(0x0BD0), 0x0BD0)
def om(m):
    g = G(w=600, lsb=52, rsb=52)
    g.strokes = [_o(m, loop=True, sx=1.34)]
    for st in ma(m).strokes:
        s2 = st.shifted(dx=342, dy=150, sx=0.36, sy=0.36)
        s2.w = 0.72
        g.strokes.append(s2)
    return g


@glyph("uni25CC", 0x25CC)
def dottedcircle(m):
    import math
    g = G(w=520, lsb=57, rsb=57)
    for n in range(12):
        t = 2 * math.pi * n / 12
        g.strokes.append(Dot(260 + 232 * math.cos(t), 300 + 258 * math.sin(t), 23))
    g.anchors = {"top": (260, 600)}
    return g


for _name, _cp in (("uni200B", 0x200B), ("uni200C", 0x200C), ("uni200D", 0x200D)):
    glyph(_name, _cp)(lambda m: G(w=0, strokes=[], fixed=True, zone="none"))
