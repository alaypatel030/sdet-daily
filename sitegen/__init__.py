"""sitegen: the SDET Daily website generator.

config.py   site.json → SiteConfig (checked: URLs, ids, analytics)
content.py  levels.json + days/NNN/ → Course (checked: order, word limits, chapters, drafts hidden)
markup.py   a chapter's Markdown → HTML with highlighted code and a table of contents
render.py   Course + SiteConfig → pages, through the Jinja templates in templates/
build.py    the whole build: _site/ and COURSE.md
"""
