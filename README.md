# practicethroughplay.com

The Practice Through Play home page: the company's three apps (Bees Keys, Interval Jump,
Rhythm Run: Clockwork City) and, in time, every free printable in one place. Plain HTML
and CSS, no build step, served by GitHub Pages from `main`, the same setup as
`bees-keys-website` and `rhythmrun-website`. Preview with `python3 -m http.server` and
open http://localhost:8000.

## Files

- `index.html`: the whole page: header, hero, apps, free printables, about, footer.
- `styles.css`: colours and sizes are variables at the top. Each app card takes its
  colour from `--bees`, `--frog` or `--run`.
- `images/mark.svg`: the logo mark and favicon (a play button with a note).
- `images/*-icon.png`: the app icons, 256 px, from `bees-keys-website/images`.
- `fonts/BricolageGrotesque.ttf`: the brand font (chosen 2026-12-11), one variable file for every weight,
  used for headings and text alike. Free under the SIL Open Font License (`fonts/OFL-BricolageGrotesque.txt`),
  so it can also go on printables and in the apps.
- `CNAME`: points GitHub Pages at practicethroughplay.com.

## The printables move

Right now the Free printables section links to https://beeskeysapp.com/resources, where
all 22 printables live. Plan for moving them here, one app at a time:

1. Copy an app's printable pages and PDFs into `resources/` here.
2. On beeskeysapp.com, turn each moved page into a redirect to its new address
   (a `<meta http-equiv="refresh">` plus a `rel="canonical"` link), so old links,
   pins and emails keep working. Never just delete a page.
3. Check that the downloads work, then do the next app. Bees Keys goes last.

Downloads stay ungated: no email wall, no third-party scripts.

## Email

The site has no backend, so "Get new ones by email" and the contact link are `mailto:`
links to beeskeysapp@gmail.com, the same list the Bees Keys site already uses. Change
both in `index.html` if the address changes.
