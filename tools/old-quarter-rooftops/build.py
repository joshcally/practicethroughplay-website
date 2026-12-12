"""Build the Old Quarter Rooftops downloads: the full book and the free sample.

    /Library/Developer/CommandLineTools/usr/bin/python3 tools/old-quarter-rooftops/build.py

(Any Python with pymupdf, reportlab, qrcode and Pillow.)

1. The book's 12 pages (its own cover, "Reading pre-staff notes", pieces 1-1 to 1-10)
   are taken from the copy published on 2026-12-11, published-2026-12-11.pdf. The
   engraving source lives in the RhythmRun repo (tools/prestaff-book), but rebuilding
   it would re-engrave every piece from the game's current level files; this keeps the
   published music exactly as it was. Only the piece footers change: rhythmrunapp.com
   becomes practicethroughplay.com, in the same font, size, colour and position.
2. cover.py draws page 1 (the fanned cover); promo.py draws page 2, the full-page
   Rhythm Run ad (promo.html).
3. Writes, into resources/files/:
     rhythm-run-old-quarter-rooftops-pre-staff-melodies.pdf   the full book (free through Dec 31, 2026)
     rhythm-run-old-quarter-rooftops-sample.pdf               the sample for after that
   and the page previews into images/resources/.

To change which pieces are in the sample, edit SAMPLE_PIECES.
"""
import os, subprocess, sys
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUILD = os.path.join(HERE, "build")
PUBLISHED = os.path.join(HERE, "published-2026-12-11.pdf")
LORA = "/Users/josh/Repos/RhythmRun/RhythmRun/Resources/Fonts/Lora-Regular.ttf"
FILES = os.path.join(ROOT, "resources", "files")
PREVIEWS = os.path.join(ROOT, "images", "resources")

OLD_SITE, NEW_SITE = "rhythmrunapp.com", "practicethroughplay.com"
SAMPLE_PIECES = ["1-1", "1-3", "1-8"]   # Kristianna's pick for the sample

META = dict(
    title="Old Quarter Rooftops: Pre-Staff Melodies for Piano - Rhythm Run Printables",
    author="Kristianna Callahan",
    subject="Ten pre-staff piano melodies from levels 1 to 10 of Rhythm Run: Clockwork City",
    keywords="pre-staff notation, beginning piano, sheet music, Rhythm Run, piano teacher, rhythm",
    creator="Practice Through Play", producer="", creationDate="", modDate="",
)


def book_master():
    """The published book pages, with the footer address swapped."""
    src = pymupdf.open(PUBLISHED)
    book = pymupdf.open()
    book.insert_pdf(src, from_page=2, to_page=src.page_count - 1)
    font = pymupdf.Font(fontfile=LORA)
    swapped = 0
    for page in book:
        for b in page.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                for s in line["spans"]:
                    if s["text"].strip() != OLD_SITE:
                        continue
                    r = pymupdf.Rect(s["bbox"])
                    right, base = r.x1, s["origin"][1]
                    c = s["color"]
                    rgb = ((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255
                    page.add_redact_annot(r + (-1, -1, 1, 1), fill=(1, 1, 1))
                    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,
                                          graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
                    page.insert_font(fontname="lora", fontbuffer=font.buffer)
                    w = font.text_length(NEW_SITE, fontsize=s["size"])
                    page.insert_text((right - w, base), NEW_SITE, fontname="lora",
                                     fontsize=s["size"], color=rgb)
                    swapped += 1
    book.subset_fonts()
    os.makedirs(BUILD, exist_ok=True)
    path = os.path.join(BUILD, "book.pdf")
    book.save(path, garbage=3, deflate=True)
    print(f"book master: {book.page_count} pages, footer swapped on {swapped}")
    return path


def piece_index(book, label):
    for i, page in enumerate(book):
        if any(line.split()[:1] == [label] for line in page.get_text().splitlines()):
            return i
    sys.exit(f"no page starts with {label}")


def join(cover, book, pages, out):
    doc = pymupdf.open()
    doc.insert_pdf(cover)
    for i in pages:
        doc.insert_pdf(book, from_page=i, to_page=i)
    doc.set_metadata(META)
    doc.save(out, garbage=3, deflate=True)
    links = sum(len(p.get_links()) for p in doc)
    text = "".join(p.get_text() for p in doc)
    assert "beeskeysapp.com" not in text and OLD_SITE not in text, "an old address survived"
    print(f"{os.path.relpath(out, ROOT)}: {doc.page_count} pages, {links} links, "
          f"{os.path.getsize(out) / 1e6:.1f} MB")
    return doc


def preview(doc, index, name):
    pix = doc[index].get_pixmap(dpi=96)          # 1056x816, what the pages size their <img> at
    path = os.path.join(PREVIEWS, name)
    pix.pil_save(path, quality=86, optimize=True)
    print(f"  preview {os.path.relpath(path, ROOT)} {pix.width}x{pix.height}")


def main():
    book_path = book_master()
    cover_path, promo_path = os.path.join(BUILD, "cover.pdf"), os.path.join(BUILD, "promo.pdf")
    subprocess.run([sys.executable, os.path.join(HERE, "cover.py"), cover_path], check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "promo.py"), promo_path], check=True)
    cover = pymupdf.open(cover_path)
    cover.insert_pdf(pymupdf.open(promo_path))
    book = pymupdf.open(book_path)

    full = join(cover, book, range(book.page_count),
                os.path.join(FILES, "rhythm-run-old-quarter-rooftops-pre-staff-melodies.pdf"))
    sample_pages = [0, 1] + [piece_index(book, p) for p in SAMPLE_PIECES]
    join(cover, book, sample_pages, os.path.join(FILES, "rhythm-run-old-quarter-rooftops-sample.pdf"))

    preview(full, 0, "rhythm-run-old-quarter-rooftops-cover.jpg")
    preview(full, 2 + piece_index(book, "1-1"), "rhythm-run-old-quarter-rooftops-1-1.jpg")


if __name__ == "__main__":
    main()
