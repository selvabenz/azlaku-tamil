"""Latin companion glyphs for Azlaku Tamil.

A calm humanist sans with soft terminals, drawn as skeletons like the Tamil.
Every coordinate here is written by hand; nothing is traced from another font.
"""
import math

from .common import G, S, Dot, glyph, fstem, XH, ASC, DSC, CAP, FIG, B, T

OV = 8          # overshoot of round shapes
ST = 60         # side bearing beside a straight stem
RD = 38         # side bearing beside a round side
SQ = 0.735     # 0.707 would be a plain ellipse
DX = 6         # diagonals run this far past the line; their soft ends are short
EXIT = 42       # how far an italic exit stroke reaches to the right


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def flip(s, w):
    """Mirror a stroke left-right inside a glyph of skeleton width w."""
    if isinstance(s, Dot):
        return Dot(w - s.x, s.y, s.r, s.ry)
    ks = []
    for k in s.knots:
        k = tuple(k)
        d = k[2] if len(k) > 2 else None
        ks.append((w - k[0], k[1], None if d is None else 180 - d) + k[3:])
    return S(ks, s.caps, s.closed, s.w)


def rot(s, cx, cy):
    """Rotate a stroke half a turn about (cx, cy)."""
    if isinstance(s, Dot):
        return Dot(2 * cx - s.x, 2 * cy - s.y, s.r, s.ry)
    ks = []
    for k in s.knots:
        k = tuple(k)
        d = k[2] if len(k) > 2 else None
        ks.append((2 * cx - k[0], 2 * cy - k[1], None if d is None else d + 180) + k[3:])
    return S(ks, s.caps, s.closed, s.w)


def line(x0, y0, x1, y1, caps="ss", w=1.0):
    return S([(x0, y0), (x1, y1)], caps, w=w)


def ring(x0, x1, y0, y1, w=1.0):
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = (x1 - x0) / 2 * SQ, (y1 - y0) / 2 * SQ      # slightly squared shoulders
    return S([(xm, y1, 180), (xm - dx, ym + dy), (x0, ym, 270), (xm - dx, ym - dy),
              (xm, y0, 0), (xm + dx, ym - dy), (x1, ym, 90), (xm + dx, ym + dy)], closed=True, w=w)


def ex(m):
    return EXIT if m.italic else 0


def rs(m, r=ST):
    """Right side bearing after a stem that gets an italic exit stroke."""
    return 20 if m.italic else r


def arch(m, x0, x1, top=XH, tail=True):
    """Shoulder springing from a stem at x0 and coming down as a stem at x1."""
    ks = [(x0, top - 128, 66, 0.78), (x0 + (x1 - x0) * 0.56, top + OV, 0), (x1, top - 150, 270)]
    if m.italic and tail:
        return S(ks + [(x1, 150, 270), (x1 + EXIT, 40, -32)], "bt")
    return S(ks + [(x1, B)], "bs")


def bowl(x0, x1, top=XH, bot=B):
    """Bowl bulging to the right of a stem at x0 (b, p; flipped for d, q, g)."""
    xm = x0 + (x1 - x0) * 0.52
    return S([(x0, top - 118, 62, 0.78), (xm, top + OV, 0), (x1, (top + bot) / 2, 270),
              (xm, bot - OV, 180), (x0, bot + 118, 118, 0.78)], "bb")


def lower(w, strokes, lsb=ST, rsb=ST):
    return G(w=w, strokes=strokes, lsb=lsb, rsb=rsb, zone="lower")


def caps(w, strokes, lsb=ST + 5, rsb=ST + 5):
    return G(w=w, strokes=strokes, lsb=lsb, rsb=rsb, zone="caps")


def fig(w, strokes, lsb=None, rsb=None, adv=520):
    """Figures sit on a common advance; spare space is split evenly."""
    spare = adv - 74 - w
    if lsb is None and rsb is None:
        lsb = rsb = spare / 2
    elif rsb is None:
        rsb = spare - lsb
    return G(w=w, strokes=strokes, lsb=lsb, rsb=rsb, zone="fig")


# --------------------------------------------------------------------------
# lowercase
# --------------------------------------------------------------------------

@glyph("a", 0x61)
def _a(m):
    if m.italic:
        w = 300
        return lower(w + ex(m), [flip(bowl(0, w), w), fstem(m, w, XH)], lsb=RD, rsb=rs(m))
    w = 270
    return lower(w, [
        S([(26, 368), (138, XH + OV, 0), (w, 320, 270), (w, B)], "rs"),
        S([(w, 258, 165, 0.8), (140, 284, 180), (0, 150, 270), (122, B - OV, 0), (w, 132, 62, 0.8)], "bb"),
    ], lsb=RD + 4, rsb=ST - 4)


@glyph("b", 0x62)
def _b(m):
    w = 310
    return lower(w, [S([(0, ASC), (0, B)], "ss"), bowl(0, w)], rsb=RD)


@glyph("c", 0x63)
def _c(m):
    return lower(280, [S([(272, 368), (160, XH + OV, 180), (0, 240, 270), (160, B - OV, 0), (278, 108)], "rr")],
                 lsb=RD, rsb=22)


@glyph("d", 0x64)
def _d(m):
    w = 310
    return lower(w + ex(m), [flip(bowl(0, w), w), fstem(m, w, ASC)], lsb=RD, rsb=rs(m))


@glyph("e", 0x65)
def _e(m):
    w = 310
    return lower(w, [
        S([(w, 250, 90), (158, XH + OV, 180), (0, 240, 270), (162, B - OV, 0), (296, 96)], "sr"),
        line(0, 250, w, 250, "bb"),
    ], lsb=RD, rsb=RD)


@glyph("f", 0x66)
def _f(m):
    return lower(225, [
        S([(225, 656), (165, ASC + 5, 180), (85, 560, 270), (85, B)], "rs"),
        line(0, XH, 205, XH, "rr"),
    ], lsb=18, rsb=0)


@glyph("g", 0x67)
def _g(m):
    w = 310
    return lower(w, [
        flip(bowl(0, w), w),
        S([(w, XH), (w, -50, 270), (168, DSC - 2, 180), (30, -138)], "sr"),
    ], lsb=RD, rsb=ST)


@glyph("h", 0x68)
def _h(m):
    w = 290
    return lower(w + ex(m), [S([(0, ASC), (0, B)], "ss"), arch(m, 0, w)], rsb=rs(m, ST - 4))


@glyph("i", 0x69)
def _i(m):
    return lower(ex(m), [fstem(m, 0, XH), Dot(0, 625, 47)], rsb=rs(m))


@glyph("j", 0x6A)
def _j(m):
    return lower(95, [S([(95, XH), (95, -70, 270), (0, DSC + 4, 185)], "sr"), Dot(95, 625, 47)], lsb=-25)


@glyph("k", 0x6B)
def _k(m):
    return lower(270, [
        S([(0, ASC), (0, B)], "ss"),
        line(255, XH + DX, 12, 212, "tb"),
        line(98, 298, 270, B - DX, "bt"),
    ], rsb=12)


@glyph("l", 0x6C)
def _l(m):
    return lower(ex(m), [fstem(m, 0, ASC)], rsb=rs(m))


@glyph("m", 0x6D)
def _m(m):
    w = 510
    return lower(w + ex(m), [S([(0, XH), (0, B)], "ss"), arch(m, 0, w / 2, tail=False), arch(m, w / 2, w)],
                 rsb=rs(m, ST - 4))


@glyph("n", 0x6E)
def _n(m):
    w = 290
    return lower(w + ex(m), [S([(0, XH), (0, B)], "ss"), arch(m, 0, w)], rsb=rs(m, ST - 4))


@glyph("o", 0x6F)
def _o(m):
    return lower(330, [ring(0, 330, B - OV, XH + OV)], lsb=RD, rsb=RD)


@glyph("p", 0x70)
def _p(m):
    w = 310
    return lower(w, [S([(0, XH), (0, DSC)], "ss"), bowl(0, w)], rsb=RD)


@glyph("q", 0x71)
def _q(m):
    w = 310
    return lower(w, [flip(bowl(0, w), w), S([(w, XH), (w, DSC)], "ss")], lsb=RD)


@glyph("r", 0x72)
def _r(m):
    return lower(200, [
        S([(0, XH), (0, B)], "ss"),
        S([(0, XH - 128, 66, 0.78), (128, XH + 5, 0), (200, 428)], "br"),
    ], rsb=10)


@glyph("s", 0x73)
def _s(m):
    return lower(250, [
        S([(234, 372), (128, XH + OV, 180), (16, 342, 270), (125, 242, -16), (240, 136, 270),
           (122, B - OV, 180), (0, 104)], "rr"),
    ], lsb=30, rsb=30)


@glyph("t", 0x74)
def _t(m):
    return lower(225, [
        S([(88, 590), (88, 140, 270), (158, B - 4, 0), (222, 44, 16)], "sr"),
        line(0, XH, 210, XH, "rr"),
    ], lsb=18, rsb=16)


@glyph("u", 0x75)
def _u(m):
    w = 285
    return lower(w + ex(m), [
        S([(0, XH), (0, 175, 270), (128, B - OV, 0), (w, 152, 66, 0.78)], "sb"),
        fstem(m, w, XH),
    ], lsb=ST - 4, rsb=rs(m))


@glyph("v", 0x76)
def _v(m):
    return lower(290, [line(0, XH + DX, 145, 26, "tt"), line(290, XH + DX, 145, 26, "tt")], lsb=12, rsb=12)


@glyph("w", 0x77)
def _w(m):
    return lower(520, [
        line(0, XH + DX, 130, 26, "tt"), line(260, XH, 130, 26, "tt", w=0.92),
        line(260, XH, 390, 26, "tt", w=0.92), line(520, XH + DX, 390, 26, "tt"),
    ], lsb=12, rsb=12)


@glyph("x", 0x78)
def _x(m):
    return lower(280, [line(0, XH + DX, 280, B - DX, "tt"), line(280, XH + DX, 0, B - DX, "tt")], lsb=14, rsb=14)


@glyph("y", 0x79)
def _y(m):
    return lower(290, [
        S([(290, XH + DX), (132, 0, 250.9), (72, -148), (0, DSC + 4, 182)], "tr"),
        line(0, XH + DX, 142, 42, "tt"),
    ], lsb=12, rsb=12)


@glyph("z", 0x7A)
def _z(m):
    w = 255
    return lower(w, [line(0, XH, w, XH), line(w - 12, XH - 6, 12, B + 6, "rr"), line(0, B, w, B)],
                 lsb=28, rsb=28)


# --------------------------------------------------------------------------
# capitals
# --------------------------------------------------------------------------

def cstem(x, y0=CAP, y1=B, c="ss"):
    return S([(x, y0), (x, y1)], c)


@glyph("A", 0x41)
def _A(m):
    return caps(490, [line(0, B - DX, 245, CAP + DX, "tt"), line(490, B - DX, 245, CAP + DX, "tt"), line(82, 205, 408, 205, "bb")],
                lsb=12, rsb=12)


@glyph("B", 0x42)
def _B(m):
    return caps(355, [
        cstem(0),
        S([(0, CAP), (185, CAP, 0), (328, 487, 270), (185, 345, 180), (0, 345)], "sb"),
        S([(0, 345), (200, 345, 0), (355, 187, 270), (200, B, 180), (0, B)], "bs"),
    ], rsb=RD)


@glyph("C", 0x43)
def _C(m):
    return caps(430, [S([(418, 518), (250, CAP + OV, 180), (0, 330, 270), (250, B - OV, 0), (425, 138)], "rr")],
                lsb=RD + 4, rsb=24)


@glyph("D", 0x44)
def _D(m):
    return caps(440, [
        cstem(0),
        S([(0, CAP), (190, CAP, 0), (440, 330, 270), (190, B, 180), (0, B)], "ss"),
    ], rsb=RD + 4)


@glyph("E", 0x45)
def _E(m):
    return caps(290, [cstem(0), line(0, CAP, 290, CAP), line(0, 340, 262, 340, "bs"), line(0, B, 290, B)],
                rsb=30)


@glyph("F", 0x46)
def _F(m):
    return caps(280, [cstem(0), line(0, CAP, 280, CAP), line(0, 325, 250, 325, "bs")], rsb=22)


@glyph("G", 0x47)
def _G(m):
    return caps(450, [
        S([(425, 525), (255, CAP + OV, 180), (0, 330, 270), (255, B - OV, 0), (450, 185, 90), (450, 305)], "rs"),
        line(275, 305, 450, 305, "rs"),
    ], lsb=RD + 4, rsb=ST - 5)


@glyph("H", 0x48)
def _H(m):
    return caps(440, [cstem(0), cstem(440), line(0, 335, 440, 335, "bb")])


@glyph("I", 0x49)
def _I(m):
    return caps(0, [cstem(0)], lsb=ST + 8, rsb=ST + 8)


@glyph("J", 0x4A)
def _J(m):
    return caps(235, [S([(235, CAP), (235, 185, 270), (118, B - OV, 180), (0, 105)], "sr")], lsb=22)


@glyph("K", 0x4B)
def _K(m):
    return caps(410, [cstem(0), line(395, CAP + DX, 12, 285, "tb"), line(150, 412, 410, B - DX, "bt")], rsb=12)


@glyph("L", 0x4C)
def _L(m):
    return caps(285, [cstem(0), line(0, B, 285, B)], rsb=18)


@glyph("M", 0x4D)
def _M(m):
    w = 580
    return caps(w, [cstem(0), cstem(w), line(8, CAP - 14, w / 2, 130, "rt"), line(w - 8, CAP - 14, w / 2, 130, "rt")])


@glyph("N", 0x4E)
def _N(m):
    return caps(455, [cstem(0), cstem(455), line(9, CAP - 14, 446, B + 14, "rr")])


@glyph("O", 0x4F)
def _O(m):
    return caps(500, [ring(0, 500, B - OV, CAP + OV)], lsb=RD + 4, rsb=RD + 4)


@glyph("P", 0x50)
def _P(m):
    return caps(340, [
        cstem(0),
        S([(0, CAP), (180, CAP, 0), (340, 462, 270), (180, 295, 180), (0, 295)], "sb"),
    ], rsb=28)


@glyph("Q", 0x51)
def _Q(m):
    return caps(500, [ring(0, 500, B - OV, CAP + OV), line(300, 150, 455, -40, "rr")],
                lsb=RD + 4, rsb=RD + 4)


@glyph("R", 0x52)
def _R(m):
    return caps(360, [
        cstem(0),
        S([(0, CAP), (180, CAP, 0), (335, 468, 270), (180, 305, 180), (0, 305)], "sb"),
        line(175, 305, 360, B - DX, "bt"),
    ], rsb=14)


@glyph("S", 0x53)
def _S(m):
    return caps(350, [
        S([(330, 522), (180, CAP + OV, 180), (22, 478, 270), (176, 338, -17), (338, 186, 270),
           (170, B - OV, 180), (0, 134)], "rr"),
    ], lsb=RD, rsb=RD)


@glyph("T", 0x54)
def _T(m):
    return caps(420, [line(0, CAP, 420, CAP), cstem(210)], lsb=18, rsb=18)


@glyph("U", 0x55)
def _U(m):
    return caps(430, [S([(0, CAP), (0, 235, 270), (215, B - OV, 0), (430, 235, 90), (430, CAP)], "ss")],
                lsb=ST, rsb=ST)


@glyph("V", 0x56)
def _V(m):
    return caps(470, [line(0, CAP + DX, 235, 26, "tt"), line(470, CAP + DX, 235, 26, "tt")], lsb=12, rsb=12)


@glyph("W", 0x57)
def _W(m):
    return caps(740, [
        line(0, CAP + DX, 185, 26, "tt"), line(370, CAP, 185, 26, "tt", w=0.94),
        line(370, CAP, 555, 26, "tt", w=0.94), line(740, CAP + DX, 555, 26, "tt"),
    ], lsb=12, rsb=12)


@glyph("X", 0x58)
def _X(m):
    return caps(420, [line(0, CAP + DX, 420, B - DX, "tt"), line(420, CAP + DX, 0, B - DX, "tt")], lsb=14, rsb=14)


@glyph("Y", 0x59)
def _Y(m):
    return caps(440, [line(0, CAP + DX, 220, 290, "tr"), line(440, CAP + DX, 220, 290, "tr"), cstem(220, 290, B, "rs")],
                lsb=10, rsb=10)


@glyph("Z", 0x5A)
def _Z(m):
    w = 400
    return caps(w, [line(0, CAP, w, CAP), line(w - 12, CAP - 6, 12, B + 6, "rr"), line(0, B, w, B)],
                lsb=30, rsb=30)


# --------------------------------------------------------------------------
# figures
# --------------------------------------------------------------------------

@glyph("zero", 0x30)
def _zero(m):
    return fig(350, [ring(0, 350, B - OV, FIG + OV)])


@glyph("one", 0x31)
def _one(m):
    return fig(150, [cstem(150, FIG, B), line(0, 480, 146, FIG - 4, "rr")], lsb=135)


@glyph("two", 0x32)
def _two(m):
    return fig(330, [
        S([(10, 478), (152, FIG + OV, 0), (305, 455, 270), (185, 240, 228), (8, 40)], "rr"),
        line(0, B, 330, B),
    ])


@glyph("three", 0x33)
def _three(m):
    return fig(325, [
        S([(12, 512), (150, FIG + OV, 0), (296, 474, 270), (170, 338, 180), (128, 338)], "rr"),
        S([(128, 338), (172, 338, 0), (325, 184, 270), (158, B - OV, 180), (0, 122)], "rr"),
    ])


@glyph("four", 0x34)
def _four(m):
    return fig(365, [cstem(270, FIG, B), line(264, FIG - 6, 8, 196, "rr"), line(0, 188, 365, 188)])


@glyph("five", 0x35)
def _five(m):
    return fig(325, [
        line(52, FIG, 300, FIG),
        line(52, FIG, 36, 338, "sr"),
        S([(36, 334, 55, 0.8), (168, 404, 0), (325, 212, 270), (156, B - OV, 180), (0, 112)], "br"),
    ])


def _six_stroke():
    return S([(292, 566), (204, FIG + OV, 180), (0, 258, 270), (172, B - OV, 0), (340, 206, 90),
              (178, 396, 180), (14, 286, 250, 0.75)], "rb")


@glyph("six", 0x36)
def _six(m):
    return fig(340, [_six_stroke()])


@glyph("seven", 0x37)
def _seven(m):
    return fig(330, [line(0, FIG, 330, FIG), line(322, FIG - 6, 105, B, "rs")])


@glyph("eight", 0x38)
def _eight(m):
    return fig(345, [ring(30, 315, 346, FIG + OV), ring(0, 345, B - OV, 352)])


@glyph("nine", 0x39)
def _nine(m):
    return fig(340, [rot(_six_stroke(), 170, 320)])


# --------------------------------------------------------------------------
# punctuation and symbols
# --------------------------------------------------------------------------

PR = 50      # radius of the period


@glyph("space", 0x20)
def _space(m):
    return G(w=240, strokes=[], fixed=True, zone="none")


@glyph("uni00A0", 0xA0)
def _nbsp(m):
    return G(w=240, strokes=[], fixed=True, zone="none")


def _comma(dy=0):
    return [Dot(30, 50 + dy, PR), S([(42, 52 + dy, 270, 0.85), (0, -98 + dy, 232, 0.45)], "bt")]


@glyph("period", 0x2E)
def _period(m):
    return lower(0, [Dot(0, 50, PR)], lsb=72, rsb=72)


@glyph("comma", 0x2C)
def _commag(m):
    return lower(40, _comma(), lsb=58, rsb=58)


@glyph("colon", 0x3A)
def _colon(m):
    return lower(0, [Dot(0, 50, PR), Dot(0, 410, PR)], lsb=78, rsb=78)


@glyph("semicolon", 0x3B)
def _semicolon(m):
    return lower(40, _comma() + [Dot(30, 410, PR)], lsb=62, rsb=62)


@glyph("ellipsis", 0x2026)
def _ellipsis(m):
    return lower(660, [Dot(0, 50, PR), Dot(330, 50, PR), Dot(660, 50, PR)], lsb=130, rsb=130)


@glyph("periodcentered", 0xB7)
def _periodcentered(m):
    return lower(0, [Dot(0, 255, PR)], lsb=72, rsb=72)


@glyph("bullet", 0x2022)
def _bullet(m):
    return lower(0, [Dot(0, 270, 92)], lsb=120, rsb=120)


@glyph("exclam", 0x21)
def _exclam(m):
    return caps(0, [S([(0, CAP, None, 1.0), (0, 205, None, 0.78)], "sr"), Dot(0, 50, PR)], lsb=78, rsb=78)


@glyph("question", 0x3F)
def _question(m):
    return caps(255, [
        S([(0, 512), (124, CAP + OV, 0), (255, 492, 270), (124, 285, 262), (124, 195, 270)], "rr"),
        Dot(124, 50, PR),
    ], lsb=30, rsb=34)


QY = 555


@glyph("quoteright", 0x2019)
def _quoteright(m):
    return lower(40, _comma(QY), lsb=52, rsb=52)


@glyph("quoteleft", 0x2018)
def _quoteleft(m):
    return lower(40, [rot(s, 20, QY + 2) for s in _comma(QY)], lsb=52, rsb=52)


def _shift(strokes, dx):
    return [s.shifted(dx) for s in strokes]


@glyph("quotedblright", 0x201D)
def _quotedblright(m):
    return lower(200, _comma(QY) + _shift(_comma(QY), 160), lsb=52, rsb=52)


@glyph("quotedblleft", 0x201C)
def _quotedblleft(m):
    one = [rot(s, 20, QY + 2) for s in _comma(QY)]
    return lower(200, one + _shift(one, 160), lsb=52, rsb=52)


def _tick(x):
    return S([(x, ASC, None, 1.0), (x, 478, None, 0.7)], "sr")


@glyph("quotesingle", 0x27)
def _quotesingle(m):
    return lower(0, [_tick(0)], lsb=58, rsb=58)


@glyph("quotedbl", 0x22)
def _quotedbl(m):
    return lower(150, [_tick(0), _tick(150)], lsb=58, rsb=58)


@glyph("grave", 0x60)
def _grave(m):
    return lower(110, [S([(0, 676, None, 1.0), (110, 560, None, 0.8)], "rr")], lsb=70, rsb=70)


@glyph("hyphen", 0x2D)
def _hyphen(m):
    return lower(190, [line(0, 248, 190, 248, "rr")], lsb=42, rsb=42)


@glyph("endash", 0x2013)
def _endash(m):
    return lower(380, [line(0, 248, 380, 248, "rr")], lsb=23, rsb=23)


@glyph("emdash", 0x2014)
def _emdash(m):
    return lower(860, [line(0, 248, 860, 248, "rr")], lsb=33, rsb=33)


@glyph("underscore", 0x5F)
def _underscore(m):
    return lower(426, [line(0, -90, 426, -90)], lsb=0, rsb=0)


@glyph("slash", 0x2F)
def _slash(m):
    return lower(250, [line(250, 690, 0, -110, "rr")], lsb=14, rsb=14)


@glyph("backslash", 0x5C)
def _backslash(m):
    return lower(250, [line(0, 690, 250, -110, "rr")], lsb=14, rsb=14)


@glyph("bar", 0x7C)
def _bar(m):
    return lower(0, [line(0, 720, 0, -200, "rr")], lsb=95, rsb=95)


def _paren():
    return S([(128, 716), (0, 258, 270), (128, -200)], "rr")


@glyph("parenleft", 0x28)
def _parenleft(m):
    return lower(128, [_paren()], lsb=48, rsb=14)


@glyph("parenright", 0x29)
def _parenright(m):
    return lower(128, [flip(_paren(), 128)], lsb=14, rsb=48)


def _bracket():
    return [line(0, 706, 0, -190), line(0, 706, 125, 706), line(0, -190, 125, -190)]


@glyph("bracketleft", 0x5B)
def _bracketleft(m):
    return lower(125, _bracket(), lsb=70, rsb=14)


@glyph("bracketright", 0x5D)
def _bracketright(m):
    return lower(125, [flip(s, 125) for s in _bracket()], lsb=14, rsb=70)


def _brace():
    return [
        S([(165, 712, 180), (88, 628, 270), (88, 345, 270), (0, 258, 180)], "rr"),
        S([(165, -196, 180), (88, -112, 90), (88, 171, 90), (0, 258, 180)], "rr"),
    ]


@glyph("braceleft", 0x7B)
def _braceleft(m):
    return lower(165, _brace(), lsb=34, rsb=14)


@glyph("braceright", 0x7D)
def _braceright(m):
    return lower(165, [flip(s, 165) for s in _brace()], lsb=14, rsb=34)


@glyph("plus", 0x2B)
def _plus(m):
    return fig(370, [line(0, 300, 370, 300, "rr"), line(185, 485, 185, 115, "rr")])


@glyph("equal", 0x3D)
def _equal(m):
    return fig(370, [line(0, 385, 370, 385, "rr"), line(0, 215, 370, 215, "rr")])


def _less():
    return [line(360, 500, 0, 300, "rr"), line(0, 300, 360, 100, "rr")]


@glyph("less", 0x3C)
def _lessg(m):
    return fig(360, _less())


@glyph("greater", 0x3E)
def _greater(m):
    return fig(360, [flip(s, 360) for s in _less()])


@glyph("asciicircum", 0x5E)
def _asciicircum(m):
    return fig(330, [line(0, 370, 165, FIG, "rr"), line(330, 370, 165, FIG, "rr")])


@glyph("asciitilde", 0x7E)
def _asciitilde(m):
    return fig(370, [S([(0, 268), (98, 345, 0), (272, 255, 0), (370, 332)], "rr")])


@glyph("asterisk", 0x2A)
def _asterisk(m):
    cx, cy, r = 115, 505, 118
    out = []
    for ang in (90, 30, 150):
        dx, dy = r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))
        out.append(line(cx + dx, cy + dy, cx - dx, cy - dy, "rr", w=0.8))
    return G(w=230, strokes=out, lsb=38, rsb=38, zone="caps")


@glyph("numbersign", 0x23)
def _numbersign(m):
    return fig(420, [
        line(170, FIG, 110, B, "rr", w=0.85), line(345, FIG, 285, B, "rr", w=0.85),
        line(28, 415, 420, 415, "rr", w=0.85), line(0, 220, 392, 220, "rr", w=0.85),
    ], adv=560)


@glyph("dollar", 0x24)
def _dollar(m):
    return fig(330, [
        S([(312, 500), (170, 596, 180), (20, 456, 270), (166, 322, -17), (320, 180, 270),
           (160, 44, 180), (0, 142)], "rr"),
        line(166, 700, 166, 590, "rb"), line(166, 50, 166, -60, "br"),
    ])


@glyph("percent", 0x25)
def _percent(m):
    return fig(620, [
        ring(0, 190, 322, FIG + OV, w=0.72), ring(430, 620, B - OV, 318, w=0.72),
        line(480, FIG + 6, 140, B - 6, "rr", w=0.78),
    ], adv=760)


@glyph("ampersand", 0x26)
def _ampersand(m):
    return caps(450, [
        S([(450, B), (190, 345, 128), (98, 502, 90), (196, CAP + OV, 0), (292, 512, 270),
           (0, 178, 270), (172, B - OV, 0), (425, 318, 72)], "sr"),
    ], lsb=RD + 4, rsb=14)


@glyph("at", 0x40)
def _at(m):
    return lower(660, [
        ring(215, 445, 112, 388, w=0.78),
        S([(445, 392), (445, 196, 270), (522, 112, 0), (660, 262, 90), (330, 622, 180), (0, 250, 270),
           (330, -122, 0), (556, -56)], "tr", w=0.78),
    ], lsb=RD, rsb=RD)


@glyph("uni20B9", 0x20B9)
def _rupee(m):
    return fig(335, [
        line(0, FIG, 335, FIG, "rr"),
        line(0, 458, 335, 458, "rr"),
        S([(0, FIG), (105, FIG, 0), (248, 458, 270), (105, 306, 180), (0, 306)], "rs"),
        line(8, 300, 255, B, "rs"),
    ])


@glyph("uni0964", 0x964)
def _danda(m):
    return G(w=0, strokes=[S([(0, T), (0, B)], "ss")], lsb=75, rsb=75, zone="tamil")


@glyph("uni0965", 0x965)
def _ddanda(m):
    return G(w=200, strokes=[S([(0, T), (0, B)], "ss"), S([(200, T), (200, B)], "ss")],
             lsb=75, rsb=75, zone="tamil")
