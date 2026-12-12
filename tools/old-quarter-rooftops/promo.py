"""Page 2 of the book: the full-page Rhythm Run ad (promo.html), as a one-page PDF.

    /Library/Developer/CommandLineTools/usr/bin/python3 tools/old-quarter-rooftops/promo.py [out.pdf]

For a later volume, copy this folder and change MATCH (and FREE if the free levels change).
White page, so it prints kindly. The gameplay panel is cut from the approved email
art (~/Downloads/RhythmRun-Email) along its gold frame, leaving behind the navy sky
and the dated "Out now on the App Store" line; the logo is the game's own transparent
logo (finale-logo.png in the RhythmRun repo's assets).
"""
import os, subprocess, sys, tempfile
import qrcode
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONTS = "/Users/josh/Repos/RhythmRun/RhythmRun/Resources/Fonts"
AD = os.path.join(HERE, "email-rooftops.jpg")
PANEL = (56, 310, 1144, 888)       # px: the gameplay panel's gold frame in the email art
PANEL_RADIUS = 24
LOGO = "/Users/josh/Repos/RhythmRun/RhythmRun/Resources/Assets.xcassets/FinaleLogo.imageset/finale-logo.png"
APP_STORE = "https://apps.apple.com/us/app/rhythm-run-clockwork-city/id6798901426"

FREE = "10"
MATCH = "Levels 1 to 10 are the ten pieces in this collection."


def on_white(im):
    """The page is white, so flatten transparency onto white: JPEG keeps the PDF small."""
    flat = Image.new("RGB", im.size, "white")
    flat.paste(im, mask=im.getchannel("A"))
    return flat


def main(out):
    os.makedirs(BUILD, exist_ok=True)
    art = os.path.join(BUILD, "promo-panel.jpg")
    panel = Image.open(AD).convert("RGBA").crop(PANEL)
    k = 4                                          # supersampled mask for smooth corners
    mask = Image.new("L", (panel.width * k, panel.height * k), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), PANEL_RADIUS * k, fill=255)
    panel.putalpha(mask.resize(panel.size, Image.LANCZOS))
    on_white(panel).save(art, quality=90)

    logo = os.path.join(BUILD, "promo-logo.jpg")
    im = Image.open(LOGO).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    im.thumbnail((1400, 1400), Image.LANCZOS)
    on_white(im).save(logo, quality=90)

    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=12, border=0)
    qr.add_data(APP_STORE)
    qr_png = os.path.join(BUILD, "promo-qr.png")
    qr.make_image(fill_color="#1d2a4d", back_color="white").save(qr_png)

    page = open(os.path.join(HERE, "promo.html"), encoding="utf-8").read()
    for key, value in {"FONTS": "file://" + FONTS, "ART": "file://" + art, "LOGO": "file://" + logo, "QR": "file://" + qr_png,
                       "APP_STORE": APP_STORE, "FREE": FREE, "MATCH": MATCH}.items():
        page = page.replace("{{" + key + "}}", value)
    with tempfile.NamedTemporaryFile("w", suffix=".html", dir=BUILD, delete=False, encoding="utf-8") as f:
        f.write(page)
    try:
        profile = tempfile.mkdtemp(prefix="promo-chrome-")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={profile}", "--no-first-run",
                        "--allow-file-access-from-files", "--virtual-time-budget=4000",
                        f"--print-to-pdf={os.path.abspath(out)}", "file://" + f.name],
                       check=True, capture_output=True, timeout=90)
    finally:
        os.remove(f.name)
    print(f"{out}: Rhythm Run page")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(BUILD, "promo.pdf"))
