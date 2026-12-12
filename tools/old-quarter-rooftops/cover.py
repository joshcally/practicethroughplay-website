"""Practice Through Play copy (2026-12-12) of bees-keys-website/tools/build-rhythm-run-old-quarter-rooftops-cover.py:
footer address is practicethroughplay.com, and page two no longer sends people to rhythmrunapp.com
(the App Store QR and button are the only way out). Run through build.py, not on its own.

Build the two-page cover that leads the Old Quarter Rooftops pre-staff book.

    /usr/bin/python3 tools/build-rhythm-run-old-quarter-rooftops-cover.py <cover.pdf>
    /usr/bin/python3 tools/build-rhythm-run-old-quarter-rooftops-cover.py --art <fan.png>   # transparent

The house cover grid (eyebrow, hairline rule, light title, coloured kicker,
fanned sheets on white stock, centred caption + subline, footer bar; page two
is glass panels + QR + App Store link), in Rhythm Run's navy and brass.

The book is Kristianna's Rhythm Run Volume I pre-staff melodies (Dec 11,
2026), built in the RhythmRun repo by `tools/prestaff-book/build.py`:
12 landscape pages, the book's own cover, "Reading pre-staff notes", then
levels 1-1 to 1-10. A limited-time freebie (through Dec 31, 2026).

Page two's claims come from rhythmrunapp.com and the RhythmRun README:
the first ten levels are free, 100 levels across six meters, one-time
purchases, iPhone and iPad (iOS 16+) and Apple silicon Macs. App Store only.

The output carries live store links as real PDF annotations, which is why
`tools/combine-printable.py` must be the thing that merges it.
"""

import io
import os
import sys

import pymupdf
from PIL import Image, ImageDraw
from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))

FONT = "/Users/josh/Repos/IntervalJump/IntervalJump/assets/font/Nunito-VariableFont_wght.ttf"
ICON = f"{HERE}/rhythmrun-icon.png"
BOOK = f"{HERE}/build/book.pdf"   # made by build.py from the published book pages

OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else f"{HERE}/build/cover.pdf"

SITE_URL = "https://practicethroughplay.com"

W, H = letter[1], letter[0]  # landscape, like the book

INK = HexColor("#373936")
MUTED = HexColor("#7D827B")
LINE = HexColor("#E5E7E1")
NIGHT = HexColor("#141D4A")
BRASS = HexColor("#E9B85C")
BRASS_DIM = HexColor("#8A6A34")
IVORY = HexColor("#F6EFDC")

pdfmetrics.registerFont(TTFont("Nunito", FONT))


# ---------------------------------------------------------------- assets

def book_page(index, dpi=170):
    doc = pymupdf.open(BOOK)
    pix = doc[index].get_pixmap(dpi=dpi)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    doc.close()
    return im


def rounded_icon(size=512, radius=0.225):
    im = Image.open(ICON).convert("RGBA").resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), int(size * radius), fill=255)
    im.putalpha(mask)
    return im


def draw(c, im, x, y, w, h=None):
    if h is None:
        h = w * im.height / im.width
    c.drawImage(ImageReader(im), x, y, w, h, mask="auto")


def jpeg(im, quality=85):
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality)
    buf.seek(0)
    return buf


def paper(c, im, cx, cy, w, angle=0.0, rim=4):
    """A whole sheet on white stock with a soft drop shadow."""
    h = w * im.height / im.width
    c.saveState()
    c.translate(cx, cy)
    c.rotate(angle)
    c.setFillColor(Color(0, 0, 0, alpha=0.11))
    c.roundRect(-w / 2 + 4, -h / 2 - 6, w, h, 4, fill=1, stroke=0)
    c.setFillColor(white)
    c.roundRect(-w / 2 - rim, -h / 2 - rim, w + 2 * rim, h + 2 * rim, 4, fill=1, stroke=0)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.roundRect(-w / 2 - rim, -h / 2 - rim, w + 2 * rim, h + 2 * rim, 4, fill=0, stroke=1)
    c.drawImage(ImageReader(jpeg(im)), -w / 2, -h / 2, w, h)
    c.restoreState()


def footer(c, icon):
    c.setStrokeColor(LINE)
    c.setLineWidth(0.7)
    c.line(52, 49, W - 52, 49)
    draw(c, icon, 52, 12, 30, 30)
    c.setFillColor(MUTED)
    c.setFont("Nunito", 7.5)
    c.drawString(91, 30, "Rhythm Run Printables")
    c.setFillColor(BRASS_DIM)
    c.drawCentredString(W / 2, 25, "practicethroughplay.com")
    c.setFillColor(MUTED)
    c.drawRightString(W - 52, 25, "Practice Through Play")
    c.linkURL(SITE_URL, (W / 2 - 55, 14, W / 2 + 55, 36), relative=0, thickness=0)


# ---------------------------------------------------------------- pages

def fan(c, sheets):
    """The book's navy cover behind, tilted left, and 1-1 Rooftop Stroll in
    front, tilted right: the Bees Friendsgiving Missing Beats fan, with the
    front sheet a little smaller and further right so more of the navy cover
    shows (Dec 12, 2026). Shared by the cover and the art."""
    back, front = sheets
    paper(c, back, 300, 318, 390, angle=-3.5)
    paper(c, front, 505, 294, 380, angle=1.8)


def flat_fan(sheets):
    """The fan pre-flattened to one upright bitmap on the page's white, so no
    viewer has to rasterize the tilted sheets itself (they come out jagged).
    Rendered at 600 dpi and Lanczos-downsampled to 300."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(W, H))
    c.setFillColor(white)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    fan(c, sheets)
    c.showPage()
    c.save()
    doc = pymupdf.open(stream=buf.getvalue(), filetype="pdf")
    pix = doc[0].get_pixmap(dpi=600)
    doc.close()
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return im.resize((pix.width // 2, pix.height // 2), Image.LANCZOS)


def page_one(c, sheets, icon):
    c.drawImage(ImageReader(jpeg(flat_fan(sheets), quality=80)), 0, 0, W, H)

    c.setFillColor(MUTED)
    c.setFont("Nunito", 10)
    c.drawString(42, H - 34, "Rhythm Run Printables")
    c.setStrokeColor(INK)
    c.setLineWidth(0.7)
    c.line(42, H - 44, W - 42, H - 44)

    c.setFillColor(INK)
    c.setFont("Nunito", 28)
    c.drawString(42, H - 92, "Old Quarter Rooftops")
    c.setFillColor(BRASS_DIM)
    c.setFont("Nunito", 9.5)
    c.drawString(43, H - 111, "PRE-STAFF MELODIES FOR PIANO  •  RHYTHM RUN VOLUME I")
    # The app icon takes the masthead slot the bee holds on the Bees Keys covers.
    draw(c, icon, W - 104, H - 118, 58, 58)

    c.setFillColor(INK)
    c.setFont("Nunito", 12)
    c.drawCentredString(W / 2, 100, "Pre-staff melodies from the first ten levels of Rhythm Run: Clockwork City")
    c.setFillColor(BRASS_DIM)
    c.setFont("Nunito", 8.3)
    c.drawCentredString(W / 2, 82, "Letter names in every note, keyboard diagrams, and color-coded hands for beginning pianists.")

    footer(c, icon)
    c.showPage()


def write_art(path, sheets, dpi=150):
    """The fan alone on a transparent ground, for the OG and social cards.
    Rendered at 4x and downsampled so the tilted edges stay smooth."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(W, H))
    fan(c, sheets)
    c.showPage()
    c.save()
    doc = pymupdf.open(stream=buf.getvalue(), filetype="pdf")
    pix = doc[0].get_pixmap(dpi=dpi * 4, alpha=True)
    doc.close()
    im = Image.frombytes("RGBA", (pix.width, pix.height), pix.samples)
    im = im.resize((pix.width // 4, pix.height // 4), Image.LANCZOS)
    im.save(path)
    print(f"{path}: {im.width}x{im.height} RGBA")


def main():
    sheets = (book_page(0), book_page(2))   # navy cover behind, 1-1 in front

    if "--art" in sys.argv:                 # the OG/social cards' fan
        write_art(sys.argv[sys.argv.index("--art") + 1], sheets)
        return

    icon = rounded_icon()
    c = canvas.Canvas(OUT, pagesize=(W, H))
    c.setTitle("Old Quarter Rooftops - Rhythm Run")
    c.setAuthor("Kristianna Callahan")
    page_one(c, sheets, icon)   # page 2, the Rhythm Run ad, is promo.py
    c.save()

    doc = pymupdf.open(OUT)
    links = [(i + 1, l["uri"]) for i, p in enumerate(doc) for l in p.get_links() if l.get("uri")]
    sizes = [(round(p.rect.width), round(p.rect.height)) for p in doc]
    doc.close()
    print(f"{OUT}: {len(sizes)} page {sizes}, {os.path.getsize(OUT) // 1024} KB")
    for page, uri in links:
        print(f"  p{page}  {uri}")
    if sizes != [(792, 612)]:
        sys.exit("cover must be landscape US Letter to match the sheets")


if __name__ == "__main__":
    main()
