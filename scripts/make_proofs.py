"""Builds the proofing material.

    python scripts/make_proofs.py

  proofs/matrix-regular.png, matrix-bold.png ...  consonant x vowel-sign grids, Straight | Italic,
                                                   rasterised from HarfBuzz output (hb-view equivalent)
  proofs/text.png                                  conjuncts, classical alternates, mixed paragraphs
  proofs/hb-shape.txt                              glyph runs for every proof string (hb-shape equivalent)
  docs/proof.html, docs/index.html                 browser proof + specimen (GitHub Pages), with web fonts
"""
import html
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from hb import Face  # noqa: E402

TTF = os.path.join(ROOT, "fonts", "ttf")
PROOFS = os.path.join(ROOT, "proofs")
DOCS = os.path.join(ROOT, "docs")

CONSONANTS = list("கஙசஞடணதநபமயரலவழளறனஜஶஷஸஹ") + ["க்ஷ"]
SIGNS = ["", "்", "ா", "ி", "ீ", "ு", "ூ", "ெ", "ே", "ை", "ொ", "ோ", "ௌ"]
VOWELS = "அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ ஃ"
DIGITS = "௦ ௧ ௨ ௩ ௪ ௫ ௬ ௭ ௮ ௯ ௰ ௱ ௲   ௳ ௴ ௵ ௶ ௷ ௸ ௹ ௺ ௐ"
CLASSICAL = ["ணா", "றா", "னா", "ணை", "னை", "லை", "ளை", "ணொ", "றோ", "னொ"]
PARAS = [
    "யாதும் ஊரே; யாவரும் கேளிர். தீதும் நன்றும் பிறர் தர வாரா. நோதலும் தணிதலும் அவற்றோ ரன்ன.",
    "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு. கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக.",
    "Azlaku Tamil (அழகுத் தமிழ்) pairs an upright Tamil with a humanist Latin: “Typography” 2026, ₹1,250.50.",
    "தமிழ் Unicode எழுத்துரு — OpenType features: akhn, abvs, blws, psts, haln. ஸ்ரீ ரங்கம், க்ஷேத்திரம், ஜூன் 19.",
    "The quick brown fox jumps over the lazy dog. 0123456789 — விரைவான பழுப்பு நரி சோம்பேறி நாயைத் தாண்டுகிறது.",
]
STYLES = [
    ("Regular", "AzlakuTamil-Regular", "AzlakuTamil-Italic"),
    ("Bold", "AzlakuTamil-Bold", "AzlakuTamil-BoldItalic"),
    ("Narrow", "AzlakuTamilNarrow-Regular", "AzlakuTamilNarrow-Italic"),
    ("Narrow Bold", "AzlakuTamilNarrow-Bold", "AzlakuTamilNarrow-BoldItalic"),
]


def label_font(size=15):
    for cand in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(cand, size)
        except Exception:
            pass
    return ImageFont.load_default()


def matrix(label, up, it, out, log):
    size, cw, ch = 46, 132, 92
    faces = [Face(os.path.join(TTF, up + ".ttf")), Face(os.path.join(TTF, it + ".ttf"))]
    block = len(SIGNS) * cw + 40
    img = Image.new("L", (block * 2 + 20, ch * len(CONSONANTS) + 80), 255)
    d = ImageDraw.Draw(img)
    lab = label_font()
    for b, (face, title) in enumerate(zip(faces, (f"{label} — Straight 0°", f"{label} Italic — 9.5°"))):
        x0 = 20 + b * block
        d.text((x0, 14), title, fill=60, font=label_font(22))
        for r, c in enumerate(CONSONANTS):
            y = 80 + r * ch + 58
            d.line([x0, y, x0 + block - 50, y], fill=228)
            for k, s in enumerate(SIGNS):
                text = c + s
                face.draw(img, text, x0 + k * cw, y, size)
                log.append("%-28s %-6s %s" % (os.path.basename(face.path), text,
                                               "|".join(face.names(text))))
    d.line([block + 4, 60, block + 4, img.size[1] - 10], fill=150)
    img.save(out)


def text_sheet(out, log):
    lab = label_font(16)
    size = 34
    rows = []
    for label, up, it in STYLES:
        for fname in (up, it):
            rows.append((fname, Face(os.path.join(TTF, fname + ".ttf"))))
    lines_per = 7 + len(PARAS)
    img = Image.new("L", (2500, len(rows) * (lines_per * 58 + 60) + 30), 255)
    d = ImageDraw.Draw(img)
    y = 30
    for fname, face in rows:
        d.text((20, y), fname, fill=90, font=lab)
        y += 62
        x = 20
        for t in ("ஸ்ரீ", "ஶ்ரீ", "க்ஷ", "க்ஷி", "க்ஷூ", "ஜு", "ஹூ", "டி", "டீ", "கூ", "மூ", "ழூ", "ஞூ"):
            x += face.draw(img, t, x, y, size) + 26
            log.append("%-28s %-6s %s" % (fname, t, "|".join(face.names(t))))
        y += 58
        face.draw(img, VOWELS, 20, y, size)
        y += 58
        face.draw(img, DIGITS, 20, y, size)
        y += 58
        x = 20
        d.text((x, y - 44), "reformed (default)", fill=120, font=label_font(12))
        for t in CLASSICAL:
            x += face.draw(img, t, x, y, size) + 22
        x += 60
        d.text((x, y - 44), "classical (ss01 / hist)", fill=120, font=label_font(12))
        for t in CLASSICAL:
            x += face.draw(img, t, x, y, size, {"ss01": True}) + 22
            log.append("%-28s %-6s ss01: %s" % (fname, t, "|".join(face.names(t, {"ss01": True}))))
        y += 62
        for p in PARAS:
            face.draw(img, p, 20, y, size)
            y += 58
        y += 60
    img.crop((0, 0, 2500, y)).save(out)


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------

FACE_CSS = """
@font-face{font-family:"Azlaku Tamil";src:url(fonts/AzlakuTamil[wdth,wght].woff2) format("woff2");font-weight:400 700;font-stretch:80% 100%;font-style:normal;font-display:swap}
@font-face{font-family:"Azlaku Tamil";src:url(fonts/AzlakuTamil-Italic[wdth,wght].woff2) format("woff2");font-weight:400 700;font-stretch:80% 100%;font-style:italic;font-display:swap}
"""

BASE_CSS = FACE_CSS + """
:root{--ink:#1c1b19;--paper:#faf7f1;--rule:#d9d2c4;--accent:#9a3b1f;--muted:#6b6558}
@media (prefers-color-scheme:dark){:root{--ink:#efe9dd;--paper:#171614;--rule:#3a372f;--accent:#e58a63;--muted:#a39c8c}}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Azlaku Tamil",system-ui,sans-serif;line-height:1.75;font-size:18px}
main{max-width:1180px;margin:0 auto;padding:32px 24px 96px}
a{color:var(--accent)}
h1{font-size:clamp(44px,9vw,104px);line-height:1.25;margin:.2em 0 0;font-weight:700;text-wrap:balance}
h2{font-size:15px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:700;margin:56px 0 12px;border-top:1px solid var(--rule);padding-top:14px}
.lede{font-size:clamp(20px,2.6vw,28px);line-height:1.7;max-width:34em}
.narrow{font-stretch:80%}.bold{font-weight:700}.it{font-style:italic}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:28px}
@media (max-width:760px){.pair{grid-template-columns:1fr}}
.cap{font-size:13px;color:var(--muted);letter-spacing:.04em}
.scroll{overflow-x:auto}
table{border-collapse:collapse;font-size:28px;line-height:1.9}
td,th{padding:2px 12px;border-bottom:1px solid var(--rule);white-space:nowrap;text-align:left}
th{font-size:12px;color:var(--muted);font-weight:400}
.big{font-size:clamp(30px,5vw,56px);line-height:1.8}
.ss01{font-feature-settings:"ss01"}
.styles div{font-size:clamp(24px,3.6vw,40px);line-height:1.9;border-bottom:1px solid var(--rule)}
.styles small{font:400 12px system-ui,sans-serif;color:var(--muted);display:block;line-height:1;padding-top:10px}
nav{display:flex;gap:18px;flex-wrap:wrap;font-size:16px}
code{font:14px ui-monospace,Consolas,monospace;background:color-mix(in srgb,var(--ink) 8%,transparent);padding:1px 5px;border-radius:4px}
input[type=range]{width:220px;vertical-align:middle}
.tester{font-size:44px;line-height:1.8;border:1px solid var(--rule);border-radius:8px;padding:18px 22px;outline:none;min-height:3em}
.controls{display:flex;gap:22px;flex-wrap:wrap;align-items:center;font:14px system-ui,sans-serif;color:var(--muted);margin:10px 0}
"""


def page(title, body):
    return f"""<!DOCTYPE html>
<html lang="ta">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>{BASE_CSS}</style>
</head>
<body><main>
{body}
</main></body>
</html>
"""


def matrix_html(cls):
    rows = ["<tr><th></th>" + "".join(f"<th>{'◌' + s if s else 'base'}</th>" for s in SIGNS) + "</tr>"]
    for c in CONSONANTS:
        rows.append("<tr><th>%s</th>%s</tr>" % (
            "U+%04X" % ord(c[0]) if len(c) == 1 else "conj.", "".join(f"<td>{c}{s}</td>" for s in SIGNS)))
    return f'<div class="scroll"><table class="{cls}">' + "\n".join(rows) + "</table></div>"


def proof_html():
    b = ['<nav><a href="index.html">← Specimen</a><a href="https://github.com/selvabenz/azlaku-tamil">GitHub</a></nav>',
         "<h1>அழகுத் தமிழ் · Proof</h1>",
         '<p class="lede">Straight (0°) beside Italic (9.5°) for every consonant × vowel sign, both ஸ்ரீ input sequences, '
         'the classical alternates and mixed Tamil–English text. This page is shaped by your browser; the PNG proofs in '
         '<code>proofs/</code> are rasterised from HarfBuzz output.</p>']
    for label, cls in (("Regular", ""), ("Bold", "bold"), ("Narrow", "narrow"), ("Narrow Bold", "narrow bold")):
        b.append(f"<h2>{label}: consonant × vowel sign</h2>")
        b.append('<div class="pair"><div><div class="cap">Straight 0°</div>%s</div>'
                 '<div><div class="cap">Italic 9.5°</div>%s</div></div>' % (matrix_html(cls), matrix_html(cls + " it")))
    b.append("<h2>ஸ்ரீ: both input sequences, and க்ஷ</h2>")
    for cls in ("", "it"):
        b.append(f'<p class="big {cls}">ஸ்ரீ <span class="cap">ஸ + ் + ர + ீ</span> &nbsp; ஶ்ரீ '
                 f'<span class="cap">ஶ + ் + ர + ீ</span> &nbsp; க்ஷ க்ஷி க்ஷீ க்ஷு க்ஷூ க்ஷ் &nbsp; க்&zwnj;ஷ '
                 f'<span class="cap">with ZWNJ</span></p>')
    b.append("<h2>Reformed (default) and classical (ss01 / hist)</h2>")
    cl = " ".join(CLASSICAL)
    for cls in ("", "it"):
        b.append(f'<div class="pair big {cls}"><div><div class="cap">default</div>{cl}</div>'
                 f'<div class="ss01"><div class="cap">font-feature-settings: "ss01"</div>{cl}</div></div>')
    b.append("<h2>Vowels, numerals and signs</h2>")
    for cls in ("", "it", "bold", "bold it"):
        b.append(f'<p class="big {cls}" style="font-size:34px">{VOWELS}<br>{DIGITS}<br>◌் ◌ஂ க் ங் ஞ் ட் ண் ழ் ற் ன்</p>')
    b.append("<h2>Mixed Tamil–English paragraphs</h2>")
    paras = "".join(f"<p>{html.escape(p)}</p>" for p in PARAS)
    for label, cls in (("Regular", ""), ("Bold", "bold"), ("Narrow", "narrow"), ("Narrow Bold", "narrow bold")):
        b.append(f'<div class="pair"><div class="{cls}"><div class="cap">{label}</div>{paras}</div>'
                 f'<div class="{cls} it"><div class="cap">{label} Italic</div>{paras}</div></div>')
    b.append("<h2>Small sizes</h2>")
    for px in (11, 13, 15):
        b.append(f'<div class="pair" style="font-size:{px}px"><div>{paras}</div><div class="it">{paras}</div></div>')
    return page("Azlaku Tamil — proof sheet", "\n".join(b))


def index_html():
    b = ['<nav><a href="proof.html">Proof sheet</a><a href="https://github.com/selvabenz/azlaku-tamil">GitHub</a>'
         '<a href="https://github.com/selvabenz/azlaku-tamil/releases/latest">Download</a></nav>',
         "<h1>அழகுத் தமிழ்</h1>",
         '<p class="lede">Azlaku Tamil is an original, open-source Tamil typeface family: a calm upright for reading, '
         'a flowing italic for emphasis, in two weights and two widths. <span class="it">யாதும் ஊரே; யாவரும் கேளிர்.</span></p>',
         '<p class="cap">SIL Open Font License 1.1 · version 0.100 · Unicode Tamil U+0B80–0BFF, basic Latin</p>',
         "<h2>Try it</h2>",
         '<div class="controls"><label>Weight <input id="w" type="range" min="400" max="700" value="400"></label>'
         '<label>Width <input id="d" type="range" min="80" max="100" value="100"></label>'
         '<label><input id="i" type="checkbox"> Italic</label>'
         '<label><input id="c" type="checkbox"> Classical forms (ss01)</label></div>',
         '<div id="t" class="tester" contenteditable="true" spellcheck="false">தமிழ் மொழி இனிமையானது. ஸ்ரீ லங்கா, க்ஷேத்திரம், '
         'அண்ணா, யானை, மலை — Type here.</div>',
         '<script>const t=document.getElementById("t"),g=id=>document.getElementById(id);function u(){t.style.fontWeight=g("w").value;'
         't.style.fontStretch=g("d").value+"%";t.style.fontStyle=g("i").checked?"italic":"normal";'
         't.style.fontFeatureSettings=g("c").checked?\'"ss01"\':"normal"}["w","d","i","c"].forEach(k=>g(k).addEventListener("input",u));</script>',
         "<h2>Eight styles</h2>", '<div class="styles">']
    for label, cls in (("Regular", ""), ("Italic", "it"), ("Bold", "bold"), ("Bold Italic", "bold it"),
                       ("Narrow", "narrow"), ("Narrow Italic", "narrow it"), ("Narrow Bold", "narrow bold"),
                       ("Narrow Bold Italic", "narrow bold it")):
        b.append(f'<div class="{cls}"><small>{label}</small>கற்க கசடறக் கற்பவை — Azlaku Tamil 123</div>')
    b.append("</div>")
    b.append("<h2>Letters</h2>")
    b.append(f'<p class="big">{VOWELS}<br>{" ".join(CONSONANTS)}</p>')
    b.append(f'<p class="big it">{VOWELS}<br>{" ".join(CONSONANTS)}</p>')
    b.append("<h2>Text</h2>")
    paras = "".join(f"<p>{html.escape(p)}</p>" for p in PARAS)
    b.append(f'<div class="pair"><div>{paras}</div><div class="it">{paras}</div></div>')
    b.append("<h2>Use on the web</h2>")
    b.append("<pre><code>" + html.escape(FACE_CSS.strip().replace("fonts/", "https://selvabenz.github.io/azlaku-tamil/fonts/")
                                         .replace("}@", "}\n@")) +
             '\nbody { font-family: "Azlaku Tamil", sans-serif; }</code></pre>')
    return page("Azlaku Tamil — அழகுத் தமிழ்", "\n".join(b))


def main():
    os.makedirs(PROOFS, exist_ok=True)
    os.makedirs(os.path.join(DOCS, "fonts"), exist_ok=True)
    log = []
    for label, up, it in STYLES:
        matrix(label, up, it, os.path.join(PROOFS, "matrix-%s.png" % label.lower().replace(" ", "-")), log)
    text_sheet(os.path.join(PROOFS, "text.png"), log)
    with open(os.path.join(PROOFS, "hb-shape.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# font, input text, glyph run as shaped by HarfBuzz\n" + "\n".join(log) + "\n")
    for name in os.listdir(os.path.join(ROOT, "fonts", "webfonts")):
        if "[" in name:
            shutil.copy(os.path.join(ROOT, "fonts", "webfonts", name), os.path.join(DOCS, "fonts", name))
    for name, text in (("proof.html", proof_html()), ("index.html", index_html())):
        with open(os.path.join(DOCS, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print("proofs written to", PROOFS, "and", DOCS)


if __name__ == "__main__":
    main()
