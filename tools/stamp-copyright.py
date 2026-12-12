"""Stamp a small copyright line on every page of a printable PDF.

    python3 tools/stamp-copyright.py resources/files/<slug>.pdf [more.pdf ...]

Each page gets "© 2026 Practice Through Play" low in its bottom margin. The
pages differ (white margins, footers, full-bleed meadows), so the script looks
at the bottom-left, bottom-centre and bottom-right spots, takes the one with the
least artwork under it, and only on a busy spot puts a white backing behind the
text so it stays legible. It edits the file in place, keeps the link annotations
(the App Store links on the covers) and skips a file that already says ©.

Needs PyMuPDF (`pip install pymupdf`). Rerun it after rebuilding a PDF.
"""
import os, statistics, sys
import fitz

TEXT = "© 2026 Practice Through Play"
SIZE = 6.5
FONT = os.path.join(os.path.dirname(__file__), "..", "fonts", "BricolageGrotesque.ttf")
BASELINE_FROM_BOTTOM = 11   # points; about 0.15 in
SIDE_MARGIN = 30
GREY = (0.42, 0.42, 0.45)


def spot_score(page, rect):
    """Lower is clearer: spread of brightness, plus how far from white it is."""
    pix = page.get_pixmap(clip=rect, dpi=72, colorspace=fitz.csGRAY)
    vals = list(pix.samples)
    return statistics.pstdev(vals) + (255 - statistics.mean(vals)) / 8, vals


def stamp(path):
    doc = fitz.open(path)
    if any("©" in p.get_text() for p in doc):
        print(f"skip (already has ©): {path}")
        return
    font = fitz.Font(fontfile=FONT)
    width = font.text_length(TEXT, fontsize=SIZE)
    links_before = sum(len(p.get_links()) for p in doc)
    for page in doc:
        r = page.rect
        y = r.height - BASELINE_FROM_BOTTOM
        xs = {"right": r.width - SIDE_MARGIN - width, "left": SIDE_MARGIN, "centre": (r.width - width) / 2}
        best = None
        for name, x in xs.items():
            box = fitz.Rect(x - 4, y - SIZE - 1.5, x + width + 4, y + 3)
            score, vals = spot_score(page, box)
            if best is None or score < best[0]:
                best = (score, x, box, vals)
        score, x, box, vals = best
        if statistics.mean(vals) < 248 or statistics.pstdev(vals) > 4:
            page.draw_rect(box, color=None, fill=(1, 1, 1), fill_opacity=0.85, overlay=True,
                           radius=0.5)
        page.insert_font(fontname="ptp", fontbuffer=font.buffer)
        page.insert_text((x, y), TEXT, fontname="ptp", fontsize=SIZE, color=GREY, overlay=True)
    doc.subset_fonts()
    tmp = path + ".tmp"
    doc.save(tmp, garbage=3, deflate=True)
    doc.close()
    check = fitz.open(tmp)
    links_after = sum(len(p.get_links()) for p in check)
    check.close()
    if links_after != links_before:
        os.remove(tmp)
        sys.exit(f"links changed ({links_before} -> {links_after}) in {path}; left it untouched")
    os.replace(tmp, path)
    print(f"stamped {path} ({links_after} links kept)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        stamp(p)
