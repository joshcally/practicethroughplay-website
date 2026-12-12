# practicethroughplay.com

The Practice Through Play home page: the company's three apps (Bees Keys, Interval Jump,
Rhythm Run: Clockwork City) and every free printable in one place. Plain HTML
and CSS, no build step, served by GitHub Pages from `main`, the same setup as
`bees-keys-website` and `rhythmrun-website`. Preview with `python3 -m http.server` and
open http://localhost:8000.

## Files

- `index.html`: the home page: header, hero, apps, free printables, about, footer.
- `resources/`: the free printables (see below).
- `sitemap.xml`, `robots.txt`: hand-maintained; add a line when a page is added.
- `privacy.html`: the privacy policy, linked from every footer.
- `tools/stamp-copyright.py`, `tools/add-analytics.py`: see below.
- `tools/sync-app-cards.py`: the one place the apps' taglines and descriptions live. Edit `APPS`
  in it and run it; it rewrites every app card on the home page and the printable pages, which
  are marked with `data-app-tag` and `<!-- app-copy:... -->`. Don't edit the copy in the pages.
- `tools/combine-printable.py`: joins a printable's cover onto its worksheets, keeping its links.
- `styles.css`: colours and sizes are variables at the top. Each app card takes its
  colour from `--bees`, `--frog` or `--run`.
- `images/bee-logo.png`: the header logo (since 2026-12-12), the printables' bee from
  `bees-keys-website/images/bee-icon-large.png` with a white edge added so it reads on navy.
- `images/favicon.png`, `images/apple-touch-icon.png`, `favicon.ico`: the bee, as the browser-tab and home-screen icon.
- `images/*-icon.png`: the app icons, 256 px, from `bees-keys-website/images`.
- `fonts/BricolageGrotesque.ttf`: the brand font (chosen 2026-12-11), one variable file for every weight,
  used for headings and text alike. Free under the SIL Open Font License (`fonts/OFL-BricolageGrotesque.txt`),
  so it can also go on printables and in the apps.
- `CNAME`: points GitHub Pages at practicethroughplay.com.

## Free printables

`resources/index.html` (practicethroughplay.com/resources/) lists the printables; each one
has its own page beside it, `resources/<slug>.html`, with the PDF in `resources/files/`
and its preview images in `images/resources/`. `resources/resources.css` styles those pages
on top of `styles.css`. All 22 were ported from beeskeysapp.com on 2026-12-12, with the
same slugs and file names, so every old address maps to a new one by swapping
`beeskeysapp.com/resources.html` for `practicethroughplay.com/resources/` and
`beeskeysapp.com/resources/...` for `practicethroughplay.com/resources/...`.

The page bodies are Kristianna's copy, verbatim, and the class names match the Bees Keys
site, so a page can move between the two sites unchanged.

Downloads stay ungated: no email wall, no sign-up.

## Old Quarter Rooftops (limited-time freebie)

The full Rhythm Run Volume I pre-staff book is free through **Dec 31, 2026**; from Jan 1, 2027
the page offers a 3-piece sample. Everything lives in `tools/old-quarter-rooftops/`:

- `build.py` rebuilds both PDFs (full book and sample) and the page previews. The book's pages
  come from the copy published on Dec 11 with only the footer address changed, so the music is
  exactly as published. `SAMPLE_PIECES` picks the sample's pieces (now 1-1, 1-3, 1-8).
- `cover.py` draws page 1 (the fanned cover) and `promo.py` + `promo.html` page 2, the full-page Rhythm Run ad (reusable for later volumes: change `MATCH`); `og-card-full.html` / `og-card-sample.html` are the
  link-preview images (render at 1200x630 with headless Chrome, see the Bees Keys README).
- The sample page is staged next to the live one as
  `resources/rhythm-run-old-quarter-rooftops.after-dec-31.html` (noindex, not in the sitemap;
  preview it at /resources/rhythm-run-old-quarter-rooftops.after-dec-31.html).
- **On Jan 1:** `python3 tools/old-quarter-rooftops/switch-to-sample.py`, check, commit, push.

## Privacy and analytics

`privacy.html` is the Bees Keys policy with its "This Website" section written for this
domain. It says the site uses Google Analytics, so keep the two in step. The tag is
inserted by `tools/add-analytics.py <measurement-id>` (same script as the Bees Keys site),
on every page at the root and in `resources/`. GA4's built-in "File downloads" measurement
records each PDF download as a `file_download` event.

### Adding a printable

1. Drop the PDF in `resources/files/`, named for its URL slug. To put a cover on the
   worksheets without killing its App Store links, use
   `python3 tools/combine-printable.py cover.pdf worksheets.pdf resources/files/<slug>.pdf --title "..." --dpi 200`
   (needs `pip install pymupdf`; see the Bees Keys README for why 200 dpi).
2. Render previews (cover plus a page or two) into `images/resources/` at 1056x816, and
   a 1200x630 link-preview card as `images/resources/<slug>-og.png`.
3. Copy the closest existing page in `resources/` as the start, and add a `.res-card` to
   `resources/index.html`. **New printables go at the top.** Give the `<li>` a
   `data-topics` value (intervals, key-names, high-low, rhythm, games, studio-tools) and
   a matching `.res-topics` chip row.
4. Add the page to `sitemap.xml`.
5. Stamp the copyright line on the PDF (and on every PDF you add):
   `python3 tools/stamp-copyright.py resources/files/<slug>.pdf`. It puts
   "© 2026 Practice Through Play" low on every page, picks the clearest corner per page,
   keeps the links, and skips a file that already says ©. Needs PyMuPDF; on this Mac it is
   installed for `/Library/Developer/CommandLineTools/usr/bin/python3`.
6. If analytics is on, rerun `python3 tools/add-analytics.py <measurement-id>` so the new page
   gets the tag.

All 25 ported PDFs were stamped on 2026-12-12. Old Quarter Rooftops was left alone: it
already reads "© 2026 Kristianna Callahan" on every page.

### Still on beeskeysapp.com

The old pages still serve their own copies. To point everything here, turn each one into
a redirect to its new address (a `<meta http-equiv="refresh">` plus a `rel="canonical"`
link) so old links, pins and emails keep working. Never just delete a page. The link-preview
cards in `images/resources/*-og.png` were made for the Bees Keys site; remake them in this
brand as time allows.

## Email

The site has no backend, so "Get new ones by email", the "Send me new freebies" boxes and
the contact links are `mailto:` links to practicethroughplay@gmail.com (switched from
beeskeysapp@gmail.com on 2026-12-12). It appears on every page, the privacy policy
included; if it changes again, replace it across `*.html` and `resources/*.html`.
