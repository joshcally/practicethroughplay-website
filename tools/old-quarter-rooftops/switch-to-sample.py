"""On Jan 1, 2027: end the free full book and offer the sample instead.

    python3 tools/old-quarter-rooftops/switch-to-sample.py

1. Replaces resources/rhythm-run-old-quarter-rooftops.html with the staged
   resources/rhythm-run-old-quarter-rooftops.after-dec-31.html (minus its noindex line).
2. Turns the card on resources/index.html into the sample's card.
3. Moves the full book PDF out of resources/files/ into this folder, so it is no
   longer served. (Old direct links to it will 404; the page itself stays.)

Then preview, commit and push. Safe to run twice: it stops if the switch is done.
"""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(ROOT, "resources")
LIVE = os.path.join(RES, "rhythm-run-old-quarter-rooftops.html")
STAGED = os.path.join(RES, "rhythm-run-old-quarter-rooftops.after-dec-31.html")
FULL = os.path.join(RES, "files", "rhythm-run-old-quarter-rooftops-pre-staff-melodies.pdf")
INDEX = os.path.join(RES, "index.html")

if not os.path.exists(STAGED):
    sys.exit("nothing staged: already switched?")

page = open(STAGED, encoding="utf-8").read()
page = re.sub(r'  <meta name="robots" content="noindex" />.*\n', "", page)
open(LIVE, "w", encoding="utf-8").write(page)
os.remove(STAGED)
print("page: now offers the sample")

idx = open(INDEX, encoding="utf-8").read()
for old, new in [
    ('<p class="app-tag">Free for a limited time</p>', '<p class="app-tag">Free sample</p>'),
    ("<li>10 pieces</li>\n              <li>Pre-staff notation</li>",
     "<li>3 of the 10 pieces</li>\n              <li>Pre-staff notation</li>"),
    ("Get the free sheet music →", "Get the free sample →"),
]:
    if old not in idx:
        sys.exit(f"resources/index.html: couldn't find {old!r}; edit the card by hand")
    idx = idx.replace(old, new)
idx = re.sub(r"      <!-- LIMITED TIME:.*?-->\n", "", idx, count=1, flags=re.S)
open(INDEX, "w", encoding="utf-8").write(idx)
print("index card: now the sample")

if os.path.exists(FULL):
    shutil.move(FULL, os.path.join(HERE, os.path.basename(FULL)))
    print("full book PDF: moved out of resources/files/")
