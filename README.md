# Azlaku Tamil · அழகுத் தமிழ்

An original, open-source Unicode Tamil typeface family in the manner of classic Tamil text faces: thick upright stems, thin top bars and ball terminals in the loops. Upright by default, with a flowing 9.5° italic, in two weights and two widths.

![Azlaku Tamil specimen](docs/specimen.png)

- **Specimen and type tester:** https://selvabenz.github.io/azlaku-tamil/
- **Proof sheet (Straight vs. Italic):** https://selvabenz.github.io/azlaku-tamil/proof.html
- **Download:** [latest release](https://github.com/selvabenz/azlaku-tamil/releases/latest)
- **License:** [SIL Open Font License 1.1](OFL.txt). "Azlaku Tamil" and "அழகுத் தமிழ்" are Reserved Font Names.

> **Status: version 0.200, a pre-release.** The family is complete and shapes correctly, but the letterforms have not yet been reviewed by a professional Tamil type designer or tested in print production. See [Known limitations](#known-limitations) before using it for published work.

## The family

| Style | Static file | RIBBI family | Posture |
|---|---|---|---|
| Regular | `AzlakuTamil-Regular` | Azlaku Tamil | Straight 0° |
| Italic | `AzlakuTamil-Italic` | Azlaku Tamil | Italic 9.5° |
| Bold | `AzlakuTamil-Bold` | Azlaku Tamil | Straight 0° |
| Bold Italic | `AzlakuTamil-BoldItalic` | Azlaku Tamil | Italic 9.5° |
| Narrow | `AzlakuTamilNarrow-Regular` | Azlaku Tamil Narrow | Straight 0° |
| Narrow Italic | `AzlakuTamilNarrow-Italic` | Azlaku Tamil Narrow | Italic 9.5° |
| Narrow Bold | `AzlakuTamilNarrow-Bold` | Azlaku Tamil Narrow | Straight 0° |
| Narrow Bold Italic | `AzlakuTamilNarrow-BoldItalic` | Azlaku Tamil Narrow | Italic 9.5° |

All eight share the typographic family name (name ID 16) **Azlaku Tamil**. In applications with only Regular/Italic/Bold buttons, *Azlaku Tamil* and *Azlaku Tamil Narrow* each appear as a four-style group, and the **I** button switches between the 0° face and the 9.5° face.

Variable fonts:

| File | Axes |
|---|---|
| `AzlakuTamil[wdth,wght].ttf` | `wght` 400–700, `wdth` 80–100, upright |
| `AzlakuTamil-Italic[wdth,wght].ttf` | `wght` 400–700, `wdth` 80–100, italic |

The italic is a separate design, not a slanted upright: the pen leans with the stems, round letters are rebalanced, final stems get a soft exit stroke and the Latin uses true italic forms. Because the two postures have different outlines they cannot share one variable file, so there is no single three-axis font.

### Formats

| Folder | Contents | Use |
|---|---|---|
| `fonts/ttf` | 8 static TrueType fonts | Desktop, Office, general use |
| `fonts/otf` | 8 static OpenType/CFF fonts | Print and DTP |
| `fonts/variable` | 2 variable TrueType fonts | Apps and browsers with variable-font support |
| `fonts/webfonts` | WOFF2 of all of the above | Web |

## What it covers

- **Tamil:** vowels அ–ஔ, ஃ, anusvara ஂ, the 18 native consonants, Grantha ஜ ஶ ஷ ஸ ஹ and க்ஷ, all vowel signs, ௗ, puḷḷi, ௐ, Tamil numerals ௦–௯, ௰ ௱ ௲ and the calendar and accounting signs ௳–௺.
- **Fused forms:** every consonant with ி, ீ, ு and ூ is a pre-drawn glyph (including டி, டீ and the Grantha letters), plus க்ஷ and ஸ்ரீ. Both ஸ + ் + ர + ீ and ஶ + ் + ர + ீ produce ஸ்ரீ.
- **Classical alternates:** reformed ணா னா றா ணை னை லை ளை by default; the pre-reform forms are available through `ss01` or `hist`.
- **Latin:** A–Z, a–z, figures, punctuation, quotes, dashes, ₹, danda. Upright Latin with upright Tamil, true italic Latin with italic Tamil.
- **Helpers:** dotted circle ◌, ZWSP, ZWNJ, ZWJ, combining dot below and macron below.

313 glyphs per font.

### OpenType features

| Feature | What it does |
|---|---|
| `akhn` | க்ஷ and ஸ்ரீ conjuncts |
| `abvs` | consonant + ி / ீ fused forms |
| `blws` | native consonant + ு / ூ fused forms |
| `psts` | Grantha consonant + ு / ூ fused forms |
| `haln` | consonant + puḷḷi as one glyph |
| `abvm` | puḷḷi and anusvara anchored above bases (offset along the lean in the italics) |
| `blwm` | dot below and macron below anchored under bases |
| `dist` | spacing adjustments between Tamil letters |
| `kern` | Latin kerning |
| `hist`, `ss01` | classical Tamil letterforms |

Classical forms in CSS:

```css
.classical { font-feature-settings: "ss01"; }
```

### Vertical metrics

1000 units per em. Ascender 980, descender −340, line gap 0, identical in `hhea`, `OS/2` typo and `OS/2` win, with `USE_TYPO_METRICS` set. The tallest ink (டீ) reaches 920 and the deepest (ஆ) −238, so nothing clips in browsers, Word or PDF.

## Using it in Microsoft Word

Word keeps two fonts for every piece of text: one for Latin and one for "complex scripts", which includes Tamil. Choosing a font in the Home ribbon usually changes only the Latin one, so Tamil text stays in Nirmala UI or Latha. This happens with every Tamil font, including Microsoft's Nirmala UI, not just Azlaku Tamil.

To apply Azlaku Tamil to Tamil text:

1. Select the text.
2. Press **Ctrl+D** to open the **Font** dialog.
3. Under **Complex scripts**, set **Font** to **Azlaku Tamil**. Set the Latin font to Azlaku Tamil too if you want matching English.
4. Click **OK**. To use it in every new document, click **Set As Default** first.

If the dialog has no *Complex scripts* section, add Tamil under **File → Options → Language → Office authoring languages and proofing**, then restart Word.

Install all eight static fonts from `fonts/ttf` so that Word's **B** and **I** buttons use the real Bold and Italic, not a computer-generated imitation. Don't install the variable fonts alongside them on Windows, because both sets use the same family name.

Checked in Word for Microsoft 365 on Windows 11: with the Complex scripts font set, Word shapes கு, கூ, டி, ஸ்ரீ, கொ and puḷḷi (த்) correctly and embeds the font in exported PDFs.

## Using the web fonts

```css
@font-face {
  font-family: "Azlaku Tamil";
  src: url("AzlakuTamil[wdth,wght].woff2") format("woff2");
  font-weight: 400 700; font-stretch: 80% 100%; font-style: normal;
}
@font-face {
  font-family: "Azlaku Tamil";
  src: url("AzlakuTamil-Italic[wdth,wght].woff2") format("woff2");
  font-weight: 400 700; font-stretch: 80% 100%; font-style: italic;
}
body { font-family: "Azlaku Tamil", sans-serif; }
.narrow { font-stretch: 80%; }
```

## How it is made

No outline in this family was traced or copied from another font. Each glyph is a *skeleton*: a few hand-written centre-line knots joined by smooth splines, stored as Python in [`sources/drawing/glyphs`](sources/drawing/glyphs). The engine in [`sources/drawing/engine.py`](sources/drawing/engine.py) sweeps a broad flat pen (wide horizontally, thin vertically) along each skeleton to make the outline. The weight is in the pen, not the skeleton, so:

- Bold thickens the pen and thins it where strokes and loops join;
- Narrow condenses the skeleton but keeps the stem weight, with slightly lighter horizontals;
- Italic slants the skeleton, turns the pen with the stems and swaps in italic-specific shapes.

The generator writes ordinary UFO masters and designspace files, which open in Glyphs, FontLab, RoboFont or Fontra.

```
sources/
  drawing/            skeletons, pen engine, UFO and feature generators
  masters/            8 master UFOs (generated, committed)
  features/           AzlakuTamil.fea (generated)
  AzlakuTamil.designspace, AzlakuTamil-Italic.designspace
fonts/                built fonts
proofs/               HarfBuzz-rendered proof PNGs and glyph-run log
docs/                 specimen site and browser proof sheet
tests/                shaping, coverage, naming and metrics checks
build.py              the whole build
```

## Building

Python 3.10 or newer.

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt      # Windows: .venv\Scripts\pip
.venv/bin/python build.py                      # UFOs -> TTF, OTF, variable, WOFF2
.venv/bin/python tests/test_fonts.py           # shaping, coverage, names, metrics
.venv/bin/python scripts/make_proofs.py        # proof PNGs and HTML
```

`build.py` runs the skeleton generator and then [fontmake](https://github.com/googlefonts/fontmake). `python build.py --quick` builds only Regular and Italic for design work. `sources/drawing/preview.py` draws a contact sheet straight from the skeletons without building a font.

The tests shape with HarfBuzz through `uharfbuzz`. If the `hb-shape` command is installed, `python tests/run_hb_shape.py` repeats the key cases with it; CI does this on every push.

## Known limitations

- **Not yet reviewed by a type designer.** The shapes follow standard modern Tamil structure and were checked visually at every stage, but curves, proportions and spacing have not had expert refinement.
- **Calendar and accounting signs ௳–௺ and ௐ are first drafts.**
- **Bold at Narrow width is dense** in the multi-loop letters (ண, ஷ, ௵). They stay distinct but are tighter than the other styles.
- **Hairlines are thin.** Horizontal strokes are 30 units in Regular; check them in print below 9 pt.
- **Latin is secondary.** It shares the high-contrast pen but has had less attention than the Tamil.
- **Spacing is rule-based** with a small set of kerning pairs. Figures in the Narrow styles are too widely spaced.
- **No TrueType hinting.** Rendering relies on the system rasteriser, which is fine on macOS, modern Windows (DirectWrite) and high-density screens, and softer on old low-resolution Windows GDI.
- **Limited app testing.** Shaping is tested with HarfBuzz, and spot-checked in Word for Microsoft 365 on Windows. macOS/iOS (CoreText) and InDesign are untested.
- **Not printed yet.** No press or laser proofs have been made.

Open issues track each of these.

## Contributing

Corrections from Tamil readers and type designers are very welcome. Open an issue with a screenshot and the text that looks wrong. To change a letter, edit its skeleton in `sources/drawing/glyphs/`, run `build.py --quick` and attach a before/after image to the pull request.

## License

Copyright 2026 The Azlaku Tamil Project Authors. Licensed under the [SIL Open Font License 1.1](OFL.txt). You may use, embed, modify and redistribute the fonts freely; modified versions may not use the Reserved Font Names "Azlaku Tamil" or "அழகுத் தமிழ்".

The design takes its general warmth and rhythm from the tradition of Tamil text faces. It is not derived from, and contains no data from, any proprietary font.
