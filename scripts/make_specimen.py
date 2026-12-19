"""Render docs/specimen.png from the built fonts (HarfBuzz shaping)."""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from hb import Face  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda n: Face(os.path.join(ROOT, "fonts", "ttf", n + ".ttf"))  # noqa: E731
LINES = [
    ("AzlakuTamil-Regular", 150, "நான் அழகுத் தமிழ்"),
    ("AzlakuTamil-Regular", 62, "யாதும் ஊரே; யாவரும் கேளிர். தீதும் நன்றும் பிறர் தர வாரா."),
    ("AzlakuTamil-Regular", 62, "கற்க கசடறக் கற்பவை கற்றபின் நிற்க அதற்குத் தக. ஸ்ரீ க்ஷ"),
    ("AzlakuTamil-Bold", 62, "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு"),
    ("AzlakuTamil-Italic", 62, "யாதும் ஊரே; யாவரும் கேளிர். — Azlaku Tamil Italic"),
    ("AzlakuTamilNarrow-Regular", 62, "Narrow: தீதும் நன்றும் பிறர் தர வாரா. 0123456789"),
    ("AzlakuTamilNarrow-Bold", 62, "Narrow Bold: மண்ணில் நல்ல வண்ணம் வாழலாம்"),
    ("AzlakuTamil-Regular", 62, "Azlaku Tamil — The quick brown fox jumps over the lazy dog. ₹1,250"),
]
img = Image.new("L", (2100, 1200), 255)
y = 190
for name, size, text in LINES:
    F(name).draw(img, text, 40, y, size)
    y += 150 if size > 100 else 120
img.save(os.path.join(ROOT, "docs", "specimen.png"))
