"""Azlaku Tamil drawing engine.

Every glyph in the family is described as a *skeleton*: a handful of knots
joined by smooth Hobby splines.  The engine turns each skeleton stroke into an
outline by sweeping an elliptical ("flat pen") nib along it.  Because the
weight lives in the nib and not in the skeleton, the same skeleton yields the
Regular, Bold, Narrow and Italic masters with point-compatible outlines.

Nothing here reads, traces or imports outline data from any other font.
"""
from __future__ import annotations

import cmath
import math
from dataclasses import dataclass, field

import numpy as np

# --------------------------------------------------------------------------
# Hobby splines
# --------------------------------------------------------------------------


def _wrap(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a <= -math.pi:
        a += 2 * math.pi
    return a


def _vel(theta, phi):
    st, ct, sp, cp = math.sin(theta), math.cos(theta), math.sin(phi), math.cos(phi)
    num = 2 + math.sqrt(2) * (st - sp / 16) * (sp - st / 16) * (ct - cp)
    den = 1 + 0.5 * (math.sqrt(5) - 1) * ct + 0.5 * (3 - math.sqrt(5)) * cp
    return max(0.15, min(num / den, 4.0)) / 3.0


def _hobby_open(z, dir0=None, dir1=None):
    """Cubic segments through points z (complex) with optional end directions."""
    n = len(z) - 1
    d = [abs(z[k + 1] - z[k]) for k in range(n)]
    ang = [cmath.phase(z[k + 1] - z[k]) for k in range(n)]
    psi = [0.0] * (n + 1)
    for k in range(1, n):
        psi[k] = _wrap(ang[k] - ang[k - 1])
    A = np.zeros((n + 1, n + 1))
    rhs = np.zeros(n + 1)
    if dir0 is not None:
        A[0, 0] = 1
        rhs[0] = _wrap(dir0 - ang[0])
    else:
        A[0, 0] = 1
        A[0, 1] = 1
        rhs[0] = -psi[1]
    for k in range(1, n):
        A[k, k - 1] = 1 / d[k - 1]
        A[k, k] = 2 / d[k - 1] + 2 / d[k]
        A[k, k + 1] = 1 / d[k]
        rhs[k] = -2 * psi[k] / d[k - 1] - psi[k + 1] / d[k]
    if dir1 is not None:
        A[n, n] = 1
        rhs[n] = _wrap(dir1 - ang[n - 1])
    else:
        A[n, n] = 1
        A[n, n - 1] = 1
        rhs[n] = 0
    if n == 1 and dir0 is None and dir1 is None:
        th = [0.0, 0.0]
    else:
        th = list(np.linalg.solve(A, rhs))
    segs = []
    for k in range(n):
        theta = th[k]
        phi = -psi[k + 1] - th[k + 1]
        c1 = z[k] + d[k] * _vel(theta, phi) * cmath.exp(1j * (ang[k] + theta))
        c2 = z[k + 1] - d[k] * _vel(phi, theta) * cmath.exp(1j * (ang[k] - phi))
        segs.append((z[k], c1, c2, z[k + 1]))
    return segs


def _hobby_cyclic(z):
    n = len(z)
    d = [abs(z[(k + 1) % n] - z[k]) for k in range(n)]
    ang = [cmath.phase(z[(k + 1) % n] - z[k]) for k in range(n)]
    psi = [_wrap(ang[k] - ang[k - 1]) for k in range(n)]
    A = np.zeros((n, n))
    rhs = np.zeros(n)
    for k in range(n):
        p, q = (k - 1) % n, (k + 1) % n
        A[k, p] += 1 / d[p]
        A[k, k] += 2 / d[p] + 2 / d[k]
        A[k, q] += 1 / d[k]
        rhs[k] = -2 * psi[k] / d[p] - psi[q] / d[k]
    th = list(np.linalg.solve(A, rhs))
    segs = []
    for k in range(n):
        q = (k + 1) % n
        theta = th[k]
        phi = -psi[q] - th[q]
        c1 = z[k] + d[k] * _vel(theta, phi) * cmath.exp(1j * (ang[k] + theta))
        c2 = z[q] - d[k] * _vel(phi, theta) * cmath.exp(1j * (ang[k] - phi))
        segs.append((z[k], c1, c2, z[q]))
    return segs


def hobby(points, dirs, closed=False):
    """points: complex list; dirs: per-point direction (radians) or None."""
    n = len(points)
    if closed:
        fixed = [i for i in range(n) if dirs[i] is not None]
        if not fixed:
            return _hobby_cyclic(points)
        s = fixed[0]
        points = points[s:] + points[:s] + [points[s]]
        dirs = dirs[s:] + dirs[:s] + [dirs[s]]
        n = len(points)
    segs = []
    start = 0
    for i in range(1, n):
        if dirs[i] is not None or i == n - 1:
            segs += _hobby_open(points[start:i + 1], dirs[start], dirs[i])
            start = i
    return segs


# --------------------------------------------------------------------------
# Masters
# --------------------------------------------------------------------------

BALLS = False      # ball terminals (off: plain rounded stroke ends)
TAMIL_SX = 1.16    # Tamil letters are drawn on a narrow grid and widened here
REF_B = 30.0   # half thickness of a horizontal stroke in skeleton space
REF_A = 38.0

ZONES = {
    # name: list of skeleton centre-lines that must land on fixed outline heights
    "tamil": [(30, 0, +1), (570, 600, -1)],
    "lower": [(-190, -220, +1), (30, 0, +1), (450, 480, -1), (670, 700, -1)],
    "caps": [(30, 0, +1), (630, 660, -1)],
    "fig": [(30, 0, +1), (610, 640, -1)],
    "none": [],
}


@dataclass
class Master:
    name: str
    a: float            # half width of a vertical stem
    b: float            # half thickness of a horizontal bar
    sx: float = 1.0     # horizontal scale of the skeleton
    sb: float = 1.0     # side-bearing scale
    thin: float = 1.0   # how strongly joins are thinned
    slant: float = 0.0  # degrees, positive = forward lean
    wght: int = 400
    wdth: int = 100
    italic: bool = False

    @property
    def tan(self):
        return math.tan(math.radians(self.slant))

    def ymap(self, y, zone):
        pts = [(ref, out + sign * self.b) for ref, out, sign in ZONES[zone]]
        if not pts:
            return y, 1.0
        if y <= pts[0][0]:
            return pts[0][1] + (y - pts[0][0]), 1.0
        if y >= pts[-1][0]:
            return pts[-1][1] + (y - pts[-1][0]), 1.0
        for (r0, o0), (r1, o1) in zip(pts, pts[1:]):
            if r0 <= y <= r1:
                s = (o1 - o0) / (r1 - r0)
                return o0 + (y - r0) * s, s
        return y, 1.0

    def nib(self, n, scale=1.0):
        """Support point of the elliptical nib for unit normal n (complex)."""
        rot = cmath.exp(-1j * math.radians(self.slant))  # nib leans with the stems
        m = n / rot
        vx, vy = self.a * m.real, self.b * m.imag
        norm = math.hypot(vx, vy) or 1.0
        return complex(self.a * vx / norm, self.b * vy / norm) * rot * scale

    def wscale(self, w):
        return 1 - (1 - w) * self.thin if w < 1 else w


def make_masters():
    out = {}
    base = [
        ("Regular", dict(a=33, b=29, sx=1.0, sb=1.0, thin=1.0, wght=400, wdth=100)),
        ("Bold", dict(a=54, b=43, sx=1.08, sb=0.85, thin=1.5, wght=700, wdth=100)),
        ("NarrowRegular", dict(a=31, b=27.5, sx=0.78, sb=0.80, thin=1.0, wght=400, wdth=80)),
        ("NarrowBold", dict(a=47, b=38, sx=0.86, sb=0.68, thin=1.7, wght=700, wdth=80)),
    ]
    for name, kw in base:
        out[name] = Master(name=name, **kw)
        ikw = dict(kw)
        ikw["sx"] = kw["sx"] * 0.965
        ikw["a"] = kw["a"] * 0.975
        out[name + "Italic"] = Master(name=name + "Italic", slant=9.5, italic=True, **ikw)
    return out


MASTERS = make_masters()

# --------------------------------------------------------------------------
# Glyph description
# --------------------------------------------------------------------------

CAPS = {
    "r": (1.0, 0.56),    # round terminal
    "s": (1.0, 0.86),    # soft square (corners, feet on the baseline)
    "t": (0.55, 0.62),   # short soft terminal
    "b": (0.10, 0.60),   # butt (hidden joins)
}


@dataclass
class S:
    """A stroke: knots are (x, y[, dir_deg[, width]])"""
    knots: list
    caps: str = "rr"
    closed: bool = False
    w: float = 1.0          # overall width multiplier

    def shifted(self, dx=0, dy=0, sx=1.0, sy=1.0, ox=0.0, oy=0.0):
        ks = []
        for k in self.knots:
            k = tuple(k)
            x = ox + (k[0] - ox) * sx + dx
            y = oy + (k[1] - oy) * sy + dy
            d = k[2] if len(k) > 2 else None
            if d is not None and (sx != sy):
                d = math.degrees(math.atan2(math.sin(math.radians(d)) * sy, math.cos(math.radians(d)) * sx))
            ks.append((x, y, d) + tuple(k[3:]))
        return S(ks, self.caps, self.closed, self.w)


@dataclass
class Dot:
    x: float
    y: float
    r: float = 46          # radius at Regular weight
    ry: float | None = None

    def shifted(self, dx=0, dy=0, sx=1.0, sy=1.0, ox=0.0, oy=0.0):
        return Dot(ox + (self.x - ox) * sx + dx, oy + (self.y - oy) * sy + dy, self.r, self.ry)


@dataclass
class G:
    w: float                       # skeleton advance (centre-line to centre-line)
    strokes: list = field(default_factory=list)
    lsb: float = 64
    rsb: float = 64
    zone: str = "tamil"
    anchors: dict = field(default_factory=dict)
    mark: bool = False             # zero-width combining mark
    fixed: bool = False            # advance is not scaled (spaces etc.)
    attach: tuple | None = None    # where i/ii signs spring from
    info: dict = field(default_factory=dict)

    def add(self, other, dx=0, dy=0, sx=1.0, sy=1.0, ox=0.0, oy=0.0):
        for s in other.strokes if isinstance(other, G) else other:
            self.strokes.append(s.shifted(dx, dy, sx, sy, ox, oy))
        return self


# --------------------------------------------------------------------------
# Expansion
# --------------------------------------------------------------------------


def _split(seg, t=0.5):
    p0, p1, p2, p3 = seg
    a = p0 + (p1 - p0) * t
    b = p1 + (p2 - p1) * t
    c = p2 + (p3 - p2) * t
    d = a + (b - a) * t
    e = b + (c - b) * t
    f = d + (e - d) * t
    return (p0, a, d, f), (f, e, c, p3)


def _pt(seg, t):
    p0, p1, p2, p3 = seg
    u = 1 - t
    return u ** 3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t ** 3 * p3


def _tan(seg, t):
    p0, p1, p2, p3 = seg
    u = 1 - t
    v = 3 * u * u * (p1 - p0) + 6 * u * t * (p2 - p1) + 3 * t * t * (p3 - p2)
    if abs(v) < 1e-6:
        v = p3 - p0
    if abs(v) < 1e-9:
        v = 1 + 0j
    return v / abs(v)


def _offset_piece(seg, m, side, w0, w1):
    p0, p1, p2, p3 = seg
    t0, t1, tm = _tan(seg, 0), _tan(seg, 1), _tan(seg, 0.5)
    q0 = p0 + side * m.nib(1j * t0, w0)
    q3 = p3 + side * m.nib(1j * t1, w1)
    qm = _pt(seg, 0.5) + side * m.nib(1j * tm, (w0 + w1) / 2)
    a0, a1 = abs(p1 - p0), abs(p3 - p2)
    chord = abs(p3 - p0) or 1.0
    kf = abs(q3 - q0) / chord
    v = 0.375 * (a0 * t0 - a1 * t1)
    dd = qm - (q0 + q3) / 2
    if abs(v) > 1e-3 * chord:
        k = (dd.real * v.real + dd.imag * v.imag) / (abs(v) ** 2)
        if not (0.25 * kf <= k <= 2.5 * max(kf, 0.4)):
            k = kf
    else:
        k = kf
    k = max(k, 0.02)
    return (q0, q0 + k * a0 * t0, q3 - k * a1 * t1, q3)


def expand(stroke: S, m: Master, zone: str, xf):
    """Return list of contours; each contour is a list of cubic segments."""
    pts, dirs, ws = [], [], []
    for k in stroke.knots:
        x, y = k[0], k[1]
        d = k[2] if len(k) > 2 else None
        w = k[3] if len(k) > 3 else 1.0
        X, Y, jx, jy = xf(x, y)
        pts.append(complex(X, Y))
        if d is None:
            dirs.append(None)
        else:
            r = math.radians(d)
            vx, vy = math.cos(r) * jx, math.sin(r) * jy
            vx += vy * m.tan
            dirs.append(math.atan2(vy, vx))
        ws.append(m.wscale(w) * stroke.w)
    segs = hobby(pts, dirs, stroke.closed)
    nseg = len(segs)
    if stroke.closed:
        fixed = [i for i, d in enumerate(dirs) if d is not None]
        s = fixed[0] if fixed else 0
        ws = ws[s:] + ws[:s] + [ws[s]]
    pieces = []
    for i, seg in enumerate(segs):
        wa, wb = ws[i], ws[i + 1]
        h1, h2 = _split(seg)
        wm = (wa + wb) / 2
        pieces.append((h1, wa, wm))
        pieces.append((h2, wm, wb))
    left = [_offset_piece(p, m, +1, a, b) for p, a, b in pieces]
    right = [_offset_piece(p, m, -1, a, b) for p, a, b in pieces]
    rrev = [(s[3], s[2], s[1], s[0]) for s in reversed(right)]
    if stroke.closed:
        return [[_rev(s) for s in reversed(left)], [_rev(s) for s in reversed(rrev)]]

    def cap(seg, t, w, style, sign):
        ext, kk = CAPS[style]
        P = _pt(seg, t)
        T = _tan(seg, t) * sign
        nL = m.nib(1j * _tan(seg, t), w)
        E = m.nib(T, w) * ext
        Lp, Rp = P + sign * nL, P - sign * nL
        tip = P + E
        return [(Lp, Lp + kk * E, tip + kk * (Lp - P), tip),
                (tip, tip + kk * (Rp - P), Rp + kk * E, Rp)]

    balls = []
    for kn in stroke.knots:
        if BALLS and len(kn) > 4 and kn[4]:
            balls.append(dot_contour(Dot(kn[0], kn[1], kn[4]), m, xf))
    first, last = pieces[0], pieces[-1]
    contour = list(left)
    contour += cap(last[0], 1, last[2], stroke.caps[1], +1)
    contour += rrev
    contour += cap(first[0], 0, first[1], stroke.caps[0], -1)
    return [[_rev(s) for s in reversed(contour)]] + balls


def _rev(s):
    return (s[3], s[2], s[1], s[0])


def dot_contour(dot: Dot, m: Master, xf):
    X, Y, _, _ = xf(dot.x, dot.y)
    f = (m.a / REF_A) ** 0.45
    rx = dot.r * f * (0.9 if m.wdth < 100 else 1.0)
    ry = (dot.ry or dot.r) * f
    c = complex(X, Y)
    k = 0.5523
    px = [complex(rx, 0), complex(0, ry), complex(-rx, 0), complex(0, -ry)]
    segs = []
    for i in range(4):
        p, q = px[i], px[(i + 1) % 4]
        segs.append((c + p, c + p + k * q, c + q + k * p, c + q))
    return segs


def build(g: G, m: Master):
    """Return (contours, advance, anchors) for glyph g in master m.

    contours: list of contours, each a list of cubic segments (complex).
    """
    a = m.a
    if g.mark:
        x0 = 0.0
    else:
        x0 = g.lsb * m.sb + a
    sx = 1.0 if g.fixed else m.sx * (TAMIL_SX if g.zone == "tamil" else 1.0)

    def xf(x, y):
        Y, jy = m.ymap(y, g.zone)
        X = x0 + x * sx
        return X + Y * m.tan, Y, sx, jy

    contours = []
    for s in g.strokes:
        if isinstance(s, Dot):
            contours.append(dot_contour(s, m, xf))
        else:
            contours += expand(s, m, g.zone, xf)
    if g.mark:
        adv = 0
    elif g.fixed:
        adv = g.w
    else:
        adv = g.lsb * m.sb + a + g.w * sx + a + g.rsb * m.sb
    anchors = {}
    for name, (ax, ay) in g.anchors.items():
        X, Y, _, _ = xf(ax, ay)
        anchors[name] = (round(X), round(Y))
    return contours, round(adv), anchors


# --------------------------------------------------------------------------
# Glyph registry
# --------------------------------------------------------------------------

REGISTRY = {}   # name -> (func, unicode or None)
ORDER = []


def glyph(name, uni=None):
    def deco(fn):
        REGISTRY[name] = (fn, uni)
        if name not in ORDER:
            ORDER.append(name)
        return fn
    return deco


def get(name, m):
    return REGISTRY[name][0](m)
