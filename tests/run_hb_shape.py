"""Runs tests/hb_shape_cases.txt through the hb-shape command-line tool for every built font.
Skips (exit 0) when hb-shape is not installed; tests/test_fonts.py covers the same ground via uharfbuzz."""
import glob
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HB = shutil.which("hb-shape")
if not HB:
    print("hb-shape not found on PATH - skipped")
    sys.exit(0)
cases = []
for line in open(os.path.join(ROOT, "tests", "hb_shape_cases.txt"), encoding="utf-8"):
    if line.strip() and not line.startswith("#"):
        cases.append(line.rstrip("\n").split("\t"))
bad = 0
fonts = sorted(glob.glob(os.path.join(ROOT, "fonts", "*", "*.[ot]tf")))
for font in fonts:
    for text, feats, want in cases:
        cmd = [HB, "--no-positions", "--no-clusters", "--script=taml", font, text]
        if feats != "-":
            cmd.insert(1, "--features=" + feats)
        got = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8").stdout.strip().strip("[]")
        if got != want:
            bad += 1
            print("FAIL", os.path.basename(font), text, feats, "->", got, "expected", want)
print(f"hb-shape: {len(fonts)} fonts x {len(cases)} cases, {bad} failures")
sys.exit(1 if bad else 0)
