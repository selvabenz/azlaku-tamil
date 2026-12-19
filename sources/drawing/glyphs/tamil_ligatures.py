"""Fused consonant + vowel-sign forms (ி ீ ு ூ), classical alternates and the
symbols that are built from them.  Everything is assembled from the consonant
skeletons in tamil.py plus hand-placed joining strokes."""
from .common import G, S, glyph, bar, stem, fstem, uname, T, B, M
from . import tamil as tm
from .tamil import CONS, NATIVE, GRANTHA, arc_i, curl_ii, small_hook

I, II, U, UU, AA, AI = 0x0BBF, 0x0BC0, 0x0BC1, 0x0BC2, 0x0BBE, 0x0BC8
KSSA = "uni0B95_uni0BCD_uni0BB7"
LIGS = {}   # glyph name -> (list of component glyph names, feature tag)


def shift(g, dx):
    g.strokes = [s.shifted(dx=dx) for s in g.strokes]
    g.w += dx
    g.anchors = {k: (x + dx, y) for k, (x, y) in g.anchors.items()}
    if g.attach:
        g.attach = (g.attach[0] + dx,) + tuple(g.attach[1:])
    return g


def base(short, m, **kw):
    if short == "kssa":
        return tm.kssa(m)
    return CONS[short][1](m, **kw)


def bname(short):
    return KSSA if short == "kssa" else uname(CONS[short][0])


def reg(short, sign, tag):
    name = bname(short) + "_" + uname(sign)

    def deco(fn):
        glyph(name)(fn)
        LIGS[name] = ([bname(short), uname(sign)], tag)
        return fn
    return deco


ALL = NATIVE + GRANTHA + ["kssa"]

# ---------------------------------------------------------------------------
# ி and ீ
# ---------------------------------------------------------------------------


def make_i(short):
    def f(m):
        g = base(short, m)
        ax, ay, kind = g.attach
        if kind == "tta":
            g.strokes.append(S([(0, 480, 90), (160, 660, 0), (418, 470, 277), (440, 170, 264), (385, -118, 242)], "br"))
            g.w = 440
            g.rsb = 52
            return g
        xs = ax + 150 if kind == "stem" else g.w + 145
        g.strokes.append(arc_i(m, ax, ay, xs, kind))
        g.w = xs
        g.rsb = 62
        return g
    return f


def make_ii(short):
    def f(m):
        g = base(short, m)
        ax, ay, kind = g.attach
        if kind == "tta":
            g.strokes.append(S([(0, 480, 90), (118, 632, 15), (300, 650, 20), (415, 770, 90), (325, 892, 180),
                                (228, 800, 270), (302, 724, 0), (358, 782, None, 0.8, 30)], "br", w=0.95))
            g.w = 430
            return g
        if kind == "stem":
            g.strokes.append(S(curl_ii(ax, ay - 12), "br", w=0.92))
        else:
            g.strokes.append(S(curl_ii(ax - 12, ay), "br", w=0.92))
        g.w = max(g.w, ax + 55)
        return g
    return f


for _s in ALL:
    reg(_s, I, "abvs")(make_i(_s))
    reg(_s, II, "abvs")(make_ii(_s))

# ---------------------------------------------------------------------------
# ு and ூ
# ---------------------------------------------------------------------------


def wrap(x0, y0=75, left=-100, long=False, bar_start=False, over=False):
    """Tail that leaves the foot, runs under the letter and climbs its left side."""
    if bar_start:
        k = [(x0 - 70, B, 0), (x0 + 40, -28, 270), (x0 - 60, -92, 180)]
    else:
        k = [(x0, y0, 270), (x0 - 100, -90, 180)]
    if long:
        left -= 105
    k += [(70, -90, 180), (left, 75, 90)]
    if over:
        k += [(left, 455, 90), (left + 170, 702, 0), (left + 352, 648, 318), (left + 400, 555, None, 0.85)]
        if long:
            k = k[:-2] + [(left + 440, 610, 300), (left + 362, 520, 180), (left + 312, 585, 90), (left + 345, 630, None, 0.8)]
    elif long:
        k += [(left, 370, 90), (left + 72, 568, 0), (left + 140, 500, 270), (left + 72, 432, 180), (left + 28, 492, 80, 0.8, 28)]
    else:
        k += [(left, 340, 90), (left + 42, 505, 58, 1, 30)]
    return S(k, "br"), -left


def drop(x, top, long=False):
    """Straight descender (பு) / descender with a returning hook (பூ)."""
    if long:
        return S([(x, top), (x, -62, 270), (x + 78, -152, 0), (x + 160, -78, 90), (x + 118, -8, 150, 0.8, 30)], "br")
    return S([(x, top), (x, -150)], "bs")


def swoosh(x, long=False):
    """Under-stroke of ணு து நு லு று னு."""
    return S([(x, 10, 255), (x - 105, -80, 180), (75, -80, 180), (-48, 0, 90), (-36, 66, None, 1, 28)], "br")


def make_u(short, long):
    sign = UU if long else U

    def f(m):
        if short == "ka":
            if long:
                g = base("ka", m)
                g.strokes += [bar(500, 850, B, "bs")] + small_hook(505)
                g.w = 850
                g.rsb = 47
                return g
            g = base("ka", m)
            s, dx = wrap(500, 90)
            g.strokes.append(s)
            return shift(g, dx)
        if short == "ca":
            g = base("ca", m, tick=False)
            if long:
                g.strokes += [bar(500, 850, B, "bs")] + small_hook(505)
                g.w = 850
                g.rsb = 47
            return g
        if short in ("tta", "ma", "zha"):
            g = base(short, m) if short != "zha" else base("zha", m, tail=False)
            x0 = 400 if short == "tta" else 320
            s, dx = wrap(x0, long=long, bar_start=True, over=(short == "tta"))
            g.strokes.append(s)
            return shift(g, dx)
        if short == "ra":
            g = base("ra", m, slash=False)
            left = -205 if long else -112
            k = [(78, 80, 270), (-5, -88, 180), (left, 70, 90)]
            if long:
                k += [(left, 370, 90), (left + 72, 568, 0), (left + 140, 500, 270), (left + 72, 432, 180), (left + 28, 492, 80, 0.8, 28)]
            else:
                k += [(left, 340, 90), (left + 42, 505, 58, 1, 30)]
            g.strokes.append(S(k, "br"))
            return shift(g, -left)
        if short == "lla":
            g = base("lla", m)
            s, dx = wrap(520, 90, long=long)
            g.strokes.append(s)
            return shift(g, dx)
        if short in ("nga", "pa", "ya", "va", "nya"):
            g = base(short, m)
            x = {"nga": 470, "pa": 420, "ya": 450, "va": 460, "nya": 572}[short]
            top = {"nga": 60, "nya": 330}.get(short, 60)
            if short == "nya" and long:
                g.strokes += [stem(572, T, -150), bar(572, 790), fstem(m, 790)]
                g.w = 790
                return g
            g.strokes.append(drop(x, top, long))
            if long:
                g.w += 120
            return g
        if short in ("nna", "nnna", "la", "rra", "ta", "na"):
            kw = {}
            if short in ("ta", "na", "rra"):
                kw["tail"] = False
            if short == "la":
                kw["up"] = not long
            g = base(short, m, **kw)
            x = g.w
            top = {"la": 480, "ta": M, "na": M}.get(short, 60)
            if long and short in ("ta", "na"):
                top = T
            if long and short == "la":
                top = T
            g.strokes += [stem(x, top, -98, "bs"), swoosh(x)]
            if long:
                g.strokes += [bar(x, x + 215), fstem(m, x + 215)]
                g.w = x + 215
            return shift(g, 48)
        # Grantha letters take the free-standing sign, drawn as one glyph
        g = base(short, m)
        sg = tm._uu_sign() if long else tm._u_sign()
        gap = 95
        for st in sg:
            g.strokes.append(st.shifted(dx=g.w + gap))
        g.w += gap + (322 if long else 194)
        g.rsb = 57
        return g
    return f


for _s in ALL:
    reg(_s, U, "psts")(make_u(_s, False))
    reg(_s, UU, "psts")(make_u(_s, True))

# ---------------------------------------------------------------------------
# classical (pre-reform) alternates: hist / ss01
# ---------------------------------------------------------------------------

HIST = {}   # glyph name -> components


def _old_aa(short):
    """ணா றா னா with the old hanging loop instead of a separate ா."""
    def f(m):
        if short == "rra":
            g = base("rra", m, tail=False)
            x = 530
        else:
            g = base(short, m)
            g.strokes = g.strokes[:-1] + [stem(g.w, T, 60, "sb")]
            x = g.w
        g.strokes.append(S([(x, 110, 270), (x + 20, -30, 285), (x + 130, -118, 0), (x + 232, -20, 90),
                            (x + 150, 78, 180), (x + 78, 10, 262), (x + 96, -60, None, 0.8, 28)], "br"))
        g.w = x + 200
        g.rsb = 52
        return g
    return f


for _s in ("nna", "rra", "nnna"):
    _n = bname(_s) + "_" + uname(AA) + ".hist"
    glyph(_n)(_old_aa(_s))
    HIST[_n] = [bname(_s), uname(AA)]


@glyph(uname(AI) + ".hist")
def ai_hist(m):
    """The old 'elephant trunk' ை used before ண ன ல ள."""
    g = G(w=420, lsb=54, rsb=32)
    g.strokes = [S([(150, 300, None, 0.78, 30), (205, 372, 0, 0.9), (262, 262, 270), (150, 150, 180), (30, 290, 90),
                    (30, 430, 90), (190, 600, 25), (330, 690, 0), (420, 600, 270), (350, 505, 180), (290, 560, 90),
                    (330, 612, None, 0.8, 28)], "rr")]
    return g


# ---------------------------------------------------------------------------
# symbols that reuse ligature shapes
# ---------------------------------------------------------------------------


@glyph(uname(0x0BEB), 0x0BEB)
def d5(m):
    return make_u("ra", False)(m)


@glyph(uname(0x0BEF), 0x0BEF)
def d9(m):
    return make_u("ka", True)(m)


@glyph(uname(0x0BF9), 0x0BF9)
def rupee(m):
    g = make_u("ra", True)(m)
    g.strokes.append(bar(205, 535, 440, "ss"))
    return g


# pulli forms (haln): consonant + pulli as one glyph, built as composites in ufo.py
HALN = {bname(s) + "_" + uname(0x0BCD): bname(s) for s in ALL}
