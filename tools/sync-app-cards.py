#!/usr/bin/env python3
"""Keep every app description on the site identical.

    python3 tools/sync-app-cards.py

The one place to edit an app's tagline or description is APPS below. The script
writes them into every card that carries the markers:

    <p class="app-tag" data-app-tag="run">...</p>          the tagline
    <!-- app-copy:run --> ... <!-- /app-copy -->           the description

on the home page (index.html) and on every printable page (resources/*.html).
A new printable page gets the copy by giving its app card those two markers,
copied from any existing page, and running this. Prints what it changed.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Matches the App Store listings (trimmed for the home page cards, 2026-12-12).
APPS = {
    "bees": {
        "tag": "Learn piano key names",
        "copy": [
            "Learn the piano keys by matching the bee&rsquo;s letter to the correct key. Perfect for first "
            "piano lessons, with customizable challenges and practice on a real piano using microphone or MIDI.",
        ],
    },
    "frog": {
        "tag": "Develop sight-reading skills",
        "copy": [
            "Learn to recognize intervals on the staff as you help a friendly frog leap across the river. "
            "Start with repeats, steps, and skips, then progress to larger intervals, in lessons or at home.",
        ],
    },
    "run": {
        "tag": "Learn to read and play rhythms",
        "copy": [
            "Explore a clockwork city through 100 levels, each featuring original music. Learn rhythms from "
            "quarter notes to advanced syncopation as you tap, hold, and rest in time with the music. Create, "
            "share, and save custom rhythm exercises with Teacher Studio.",
            "The first 10 levels are free to play, with optional one-time upgrades.",
        ],
    },
}

TAG = re.compile(r'(<p class="[^"]*" data-app-tag="(\w+)">)[^<]*(</p>)')
COPY = re.compile(r'([ \t]*)<!-- app-copy:(\w+) -->.*?<!-- /app-copy -->', re.S)


def render_copy(m):
    indent, app = m.group(1), m.group(2)
    paras = "\n".join(f"{indent}<p>{p}</p>" for p in APPS[app]["copy"])
    return f"{indent}<!-- app-copy:{app} -->\n{paras}\n{indent}<!-- /app-copy -->"


def main():
    pages = [ROOT / "index.html"] + sorted((ROOT / "resources").glob("*.html"))
    changed = 0
    for page in pages:
        html = page.read_text(encoding="utf-8")
        new = TAG.sub(lambda m: m.group(1) + APPS[m.group(2)]["tag"] + m.group(3), html)
        new = COPY.sub(render_copy, new)
        if new != html:
            page.write_text(new, encoding="utf-8")
            changed += 1
            print("updated", page.relative_to(ROOT))
    print(f"{changed} page(s) changed")


if __name__ == "__main__":
    main()
