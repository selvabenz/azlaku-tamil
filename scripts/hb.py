"""Small HarfBuzz helpers used by the tests and the proof generator.

`shape()` is the equivalent of `hb-shape`, `render()` of `hb-view`; both run on
the uharfbuzz bindings so the build needs no system packages.
"""
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw


class _Flat(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.contours = []

    def _moveTo(self, p):
        self.contours.append([p])

    def _lineTo(self, p):
        self.contours[-1].append(p)

    def _curveToOne(self, a, b, c):
        p0 = self.contours[-1][-1]
        for i in range(1, 9):
            t = i / 8
            u = 1 - t
            self.contours[-1].append((u ** 3 * p0[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t ** 3 * c[0],
                                      u ** 3 * p0[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t ** 3 * c[1]))

    def _qCurveToOne(self, a, c):
        p0 = self.contours[-1][-1]
        for i in range(1, 7):
            t = i / 6
            u = 1 - t
            self.contours[-1].append((u * u * p0[0] + 2 * u * t * a[0] + t * t * c[0],
                                      u * u * p0[1] + 2 * u * t * a[1] + t * t * c[1]))


class Face:
    def __init__(self, path, variations=None):
        self.path = path
        self.tt = TTFont(path)
        self.order = self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm
        self.hbfont = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
        if variations:
            self.hbfont.set_variations(variations)
        self.gs = self.tt.getGlyphSet(location=variations) if variations else self.tt.getGlyphSet()
        self._cache = {}

    @staticmethod
    def itemize(text):
        """Split text into script runs the way a layout engine would (Tamil / everything else)."""
        runs, cur, cur_script = [], "", None
        for ch in text:
            cp = ord(ch)
            if 0x0B80 <= cp <= 0x0BFF:
                sc = "Taml"
            elif ch.isalpha():
                sc = "Latn"
            else:
                sc = None          # common / inherited: stays with the current run
            if sc and cur_script and sc != cur_script:
                runs.append((cur, cur_script))
                cur = ""
            if sc:
                cur_script = sc
            cur += ch
        if cur:
            runs.append((cur, cur_script or "Latn"))
        return runs

    def shape(self, text, features=None):
        out = []
        offset = 0
        for run, script in self.itemize(text):
            buf = hb.Buffer()
            buf.add_str(run)
            buf.guess_segment_properties()
            buf.script = script
            hb.shape(self.hbfont, buf, features or {})
            out += [(self.order[i.codepoint], i.cluster + offset, p.x_advance, p.x_offset, p.y_offset)
                    for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
            offset += len(run)
        return out

    def names(self, text, features=None):
        return [g[0] for g in self.shape(text, features)]

    def outline(self, name):
        if name not in self._cache:
            pen = _Flat(self.gs)
            self.gs[name].draw(pen)
            self._cache[name] = pen.contours
        return self._cache[name]

    def draw(self, img, text, x, y, size, features=None, fill=0):
        """Draw shaped text with its baseline at (x, y). Returns the advance in px."""
        sc = size / self.upm
        # supersample 3x for clean edges
        ss = 3
        glyphs = self.shape(text, features)
        total = sum(g[2] for g in glyphs)
        w = int(total * sc) + int(size * 1.2)
        h = int(size * 1.9)
        mask = Image.new("1", (w * ss, h * ss), 0)
        ox, oy = size * 0.4 * ss, size * 1.25 * ss
        pen_x = 0
        for name, _, adv, xo, yo in glyphs:
            for c in self.outline(name):
                if len(c) < 3:
                    continue
                pts = [(ox + (pen_x + xo + px) * sc * ss, oy - (yo + py) * sc * ss) for px, py in c]
                m = Image.new("1", mask.size, 0)
                ImageDraw.Draw(m).polygon(pts, fill=1)
                mask = ImageChops.logical_xor(mask, m)
            pen_x += adv
        small = mask.convert("L").resize((w, h), Image.LANCZOS)
        img.paste(fill, (int(x - size * 0.4), int(y - size * 1.25)), small)
        return total * sc
