#!/usr/bin/env python3
"""Build the SDET Daily website from the days released so far.

    pip install -r requirements.txt
    python3 build.py      ->  _site/      the website (GitHub Actions publishes it to Pages)
                              COURSE.md   every released day, by level

Where things live:
    site.json        the site's settings: name, links, socials, short platforms, settings panel, analytics, legal lines
    levels.json      the levels and their day ranges
    days/NNN/        a day: day.json, README.md (the chapter), *.spec.ts (its code), cover.jpg (its video thumbnail)
                     day.json: title, hook, learn, level, module; "draft": true until Alay's go (not shown);
                     "videos" once posted: {"youtube": "<full video id>", "shorts": [{"youtube", "instagram", "tiktok"}]}
    templates/       the pages (pages/), their shared parts (partials/) and components (components/ui.html)
    site/            styles, the script, icons and the hero film
    sitegen/         the generator: config, content, markup, render, build
"""
import sys
from pathlib import Path

from sitegen.build import build
from sitegen.config import ConfigError
from sitegen.content import ContentError

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    preview = "--preview" in sys.argv          # drafts included, into _preview/ (never published)
    dest = root / ("_preview" if preview else "_site")
    try:
        course = build(root, dest, preview)
    except (ConfigError, ContentError) as e:
        sys.exit(f"build stopped: {e}")
    print(f"built: {len(course.released)} of {course.total} days out -> {dest}")
