#!/usr/bin/env python3
"""Build the SDET Daily website from the days released so far.

    pip install -r requirements.txt
    python3 build.py      ->  _site/      the website (GitHub Actions publishes it to Pages)
                              COURSE.md   every released day, by level

Inputs: levels.json (the five levels and their day ranges) and days/NNN/ for each released day:
    day.json     title, hook, what you learn, level, module
    README.md    the chapter
    *.spec.ts    the lesson's code, a real Playwright test (most days)
    poster.jpg   a frame from the day's reel (optional)
Days not released yet have no folder: the site shows them as "coming", with no title.
"""
import html
import json
import re
import shutil
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
OUT = HERE / "_site"
DAYS = 365
MAX_HOOK_WORDS = 12
MAX_LEARN_WORDS = 18
REPO = "https://github.com/alaypatel030/sdet-daily"
SOCIAL = [("YouTube", "https://www.youtube.com/@SDETDaily"),
          ("Instagram", "https://www.instagram.com/sdet.daily/"),
          ("TikTok", "https://www.tiktok.com/@sdet.daily")]


# ---------------------------------------------------------------- the released days

def load() -> tuple[list[dict], list[dict]]:
    levels = json.loads((HERE / "levels.json").read_text())

    def level_of(n: int) -> dict:
        return next(lv for lv in levels if lv["first"] <= n <= lv["last"])
    days = []
    for n in range(1, DAYS + 1):
        folder = HERE / "days" / f"{n:03d}"
        lv = level_of(n)
        if (folder / "day.json").is_file():
            d = json.loads((folder / "day.json").read_text())
            if d["day"] != n:
                raise SystemExit(f"{folder}/day.json says day {d['day']}")
            for what, cap in (("hook", MAX_HOOK_WORDS), ("learn", MAX_LEARN_WORDS)):  # plain words
                if len(d[what].split()) > cap:
                    raise SystemExit(f"day {n}: {what} has {len(d[what].split())} words, max {cap}")
            if not (folder / "README.md").is_file():
                raise SystemExit(f"day {n}: day.json without its chapter README.md")
            d.update(out=True, folder=folder, specs=sorted(folder.glob("*.spec.ts")), stage=lv["slug"])
        else:
            d = {"day": n, "out": False, "level": lv["level"], "stage": lv["slug"], "specs": []}
        days.append(d)
    released = [d["day"] for d in days if d["out"]]
    if released != list(range(1, len(released) + 1)):
        raise SystemExit(f"days are released in order, one at a time; found {released}")
    return levels, days


# ---------------------------------------------------------------- code highlighting

TOKEN = re.compile(r"(?P<c>//[^\n]*)|(?P<s>`(?:\\.|[^`\\])*`|'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\")"
                   r"|(?P<n>\b\d+(?:\.\d+)?\b)"
                   r"|(?P<k>\b(?:import|from|export|const|let|var|await|async|return|if|else|for|of|new|class|"
                   r"extends|type|interface|true|false|null|undefined)\b)"
                   r"|(?P<f>\b[A-Za-z_$][\w$]*(?=\s*\())|(?P<p>[{}()\[\];,.=>])")


def highlight(code: str) -> str:
    """TypeScript and shell to spans, colours from the reels (tokens in site/tokens.css)."""
    out, pos = [], 0
    for m in TOKEN.finditer(code):
        out.append(html.escape(code[pos:m.start()]))
        out.append(f'<span class="t{m.lastgroup}">{html.escape(m.group())}</span>')
        pos = m.end()
    out.append(html.escape(code[pos:]))
    return "".join(out)


def chapter_html(md_text: str) -> str:
    """A day's README.md (minus its title, which the page sets) to HTML, with highlighted code."""
    body = re.sub(r"\A# .*\n+", "", md_text)
    rendered = markdown.markdown(body, extensions=["fenced_code", "tables"])

    def code(m: re.Match) -> str:
        return f"<pre><code>{highlight(html.unescape(m.group(2)))}</code></pre>"
    return re.sub(r'<pre><code(?: class="language-(\w+)")?>(.*?)</code></pre>', code, rendered, flags=re.S)


# ---------------------------------------------------------------- page parts

def page(title: str, desc: str, body: str, depth: int, script: str = "") -> str:
    up = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{up}brand/profile-glass.png">
<meta name="theme-color" content="#000000">
<link rel="icon" href="{up}brand/icon-64.png">
<link rel="preload" href="{up}fonts/geist-sans-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/site.css">
</head>
<body>
<header class="container nav">
  <a class="wordmark" href="{up}"><img src="{up}brand/icon-64.png" alt="" width="36" height="36">SDET Daily</a>
  <nav aria-label="Main"><ul>
    <li><a href="{up}#levels">Levels</a></li>
    <li><a href="{up}#path">All days</a></li>
    <li class="hide-s"><a href="{REPO}">GitHub</a></li>
  </ul></nav>
</header>
<main>
{body}
</main>
<footer><div class="container foot">
  <div>
    <a class="wordmark" href="{up}"><img src="{up}brand/icon-64.png" alt="" width="36" height="36">SDET Daily</a>
    <small>Playwright with TypeScript, from fresher to staff. The reels use an AI voice; the code is real and tested.
    Playwright is a trademark of Microsoft. SDET Daily is independent and not affiliated with Microsoft.</small>
  </div>
  <nav aria-label="Elsewhere"><ul>
    {''.join(f'<li><a href="{u}">{n}</a></li>' for n, u in SOCIAL)}
    <li><a href="{REPO}">GitHub</a></li>
    <li><a href="{REPO}/blob/main/CONTRIBUTING.md">Contribute</a></li>
  </ul></nav>
</div></footer>
{f'<script>{script}</script>' if script else ''}
</body>
</html>
"""


def run_panel(d: dict) -> str:
    """The hero's proof: a released lesson's real code, and the real result recorded in its notes."""
    spec = d["specs"][0]
    notes = (d["folder"] / "notes.md").read_text() if (d["folder"] / "notes.md").is_file() else ""
    m = re.search(r'"(✓ [^"]+)"', notes)
    result = m.group(1) if m else "✓ passed"
    return f"""<div class="lit"><figure class="glass run" aria-label="Day {d['day']}’s test and its result">
  <div class="file">{spec.relative_to(HERE)}</div>
  <pre><code>{highlight(spec.read_text().rstrip())}</code></pre>
  <div class="term">$ npx playwright test days/{d['day']:03d}<br><span class="ok">{html.escape(result)}</span></div>
</figure></div>
<p class="caption">Day {d['day']}’s real code and result. Every lesson’s code runs as a Playwright test before the site updates.</p>"""


def latest_card(d: dict) -> str:
    """Before the first lesson with code: the newest day, on glass."""
    return f"""<div class="lit"><a class="glass latest" href="day/{d['day']:03d}/">
  <b>Day {d['day']}: {html.escape(d['title'])}</b>
  <span class="hook">{html.escape(d['hook'])}</span>
  <span class="learn">{html.escape(d['learn'])}</span>
</a></div>
<p class="caption">A new lesson every day. Each one with real code that runs.</p>"""


PEEK_JS = """const peek=document.getElementById('peek');
document.querySelectorAll('.cells [aria-label]').forEach(a=>{const show=()=>{peek.textContent=a.getAttribute('aria-label')};
a.addEventListener('mouseenter',show);a.addEventListener('focus',show);});"""


def build_index(levels: list[dict], days: list[dict]) -> str:
    out_days = [d for d in days if d["out"]]
    newest = out_days[-1]
    coded = [d for d in out_days if d["specs"]]
    hero = f"""<div class="container hero">
  <div>
    <h1>Learn Playwright, one test a day.</h1>
    <p class="lead">365 short lessons in TypeScript, from your first test to staff level.</p>
    <div class="actions"><a class="btn" href="day/001/">Start day 1</a><a class="link" href="#levels">Find your level</a></div>
  </div>
  <div>{run_panel(coded[-1]) if coded else latest_card(newest)}</div>
</div>"""

    rows = []
    for lv in levels:
        sd = [d for d in days if d["stage"] == lv["slug"]]
        cells = "".join(
            (f'<li class="out {d["kind"]}"><a href="day/{d["day"]:03d}/" aria-label="Day {d["day"]}: '
             f'{html.escape(d["title"])} (out now)" title="Day {d["day"]}: {html.escape(d["title"])}"></a></li>')
            if d["out"] else
            f'<li class="{"review" if d["day"] % 7 == 0 else "lesson"}"><span tabindex="0" '
            f'aria-label="Day {d["day"]}: coming soon"></span></li>'
            for d in sd)
        rows.append(f'<div class="map-row"><h3>{lv["level"]}<span class="range">Days {lv["first"]} to {lv["last"]}</span></h3>'
                    f'<ul class="cells">{cells}</ul></div>')
    n_out = len(out_days)
    path = f"""<section id="path"><div class="container">
  <div class="head"><h2>All 365 days</h2>
  <p>{n_out} out, {DAYS - n_out} to come. A new lesson every day, and every seventh day a quick review.</p></div>
  <div class="map">{''.join(rows)}</div>
  <ul class="legend"><li><i class="i-out"></i>Out now</li><li><i></i>Coming</li><li><i class="i-review"></i>Review day</li></ul>
  <p class="peek" id="peek" aria-live="polite"></p>
</div></section>"""

    band, blocks = [], []
    for lv in levels:
        count = lv["last"] - lv["first"] + 1
        band.append(f'<a href="#{lv["slug"]}" style="flex-grow:{count}"><b>{lv["level"]}</b><span>{count} days</span></a>')
        mine = [d for d in out_days if d["stage"] == lv["slug"]]
        items = ("".join(f'<li><a href="day/{d["day"]:03d}/">Day {d["day"]}: {html.escape(d["title"])}</a></li>' for d in mine)
                 if mine else f'<li><span class="later">Starts on day {lv["first"]}</span></li>')
        blocks.append(f'<div class="level" id="{lv["slug"]}"><div><h3>{lv["level"]}</h3>'
                      f'<p>{lv["goal"]}. Days {lv["first"]} to {lv["last"]}.</p></div><ul>{items}</ul></div>')
    levels_html = f"""<section id="levels"><div class="container">
  <div class="head"><h2>Five levels, one path</h2>
  <p>Start at day 1 if you are new. Already testing at work? Jump in where it gets new for you.</p></div>
  <div class="band">{''.join(band)}</div>
  <div class="levels">{''.join(blocks)}</div>
</div></section>"""

    posters = [d for d in out_days if (d["folder"] / "poster.jpg").is_file()]
    img = (f'<img class="reel" src="day/{posters[-1]["day"]:03d}/poster.jpg" alt="A frame from day {posters[-1]["day"]}’s '
           f'reel" width="540" height="960" loading="lazy">') if posters else ""
    how = f"""<section id="how"><div class="container{' day-how' if img else ''}">
  {img}
  <div>
    <div class="head" style="grid-template-columns:minmax(0,1fr);margin-bottom:var(--space-xl)"><h2>How a day works</h2></div>
    <ol class="steps">
      <li><div><h3>Watch the reel</h3><p>Under a minute, on YouTube, Instagram and TikTok. One idea, shown in real code.</p></div></li>
      <li><div><h3>Read the chapter</h3><p>The same idea in plain words, line by line, on that day’s page.</p></div></li>
      <li><div><h3>Run it yourself</h3><p>Every lesson’s code is in the repo and passes in CI. Clone it and see it go green.</p></div></li>
    </ol>
    <p style="margin-top:var(--space-xl)"><a class="link" href="day/{newest['day']:03d}/">See day {newest['day']}</a></p>
  </div>
</div></section>"""
    return page("SDET Daily: learn Playwright with TypeScript, one test a day",
                "365 short lessons in Playwright with TypeScript, from your first test to staff level. Real code, tested.",
                hero + path + levels_html + how, 0, PEEK_JS)


def build_day(d: dict, days: list[dict]) -> str:
    n = d["day"]
    crumbs = (f'<nav class="container crumbs" aria-label="Breadcrumb"><a href="../../#{d["stage"]}">{d["level"]}</a>'
              f'<span>/</span><span>{html.escape(d["module"])}</span><span>/</span><span>Day {n} of {DAYS}</span></nav>')
    head = (f'<div class="container day-head"><h1>{html.escape(d["title"])}</h1>'
            f'<p class="lead">{html.escape(d["hook"])}</p><p class="learn">{html.escape(d["learn"])}</p></div>')
    chapter = chapter_html((d["folder"] / "README.md").read_text())
    poster = (d["folder"] / "poster.jpg").is_file()
    code_box = (f'<div class="glass"><h2>The code</h2><p>This lesson’s test passes in CI on every change.</p>'
                f'<p><a class="link" href="{REPO}/tree/main/days/{n:03d}">Open it on GitHub</a></p></div>') if d["specs"] else ""
    aside_inner = (f'<img class="reel" src="poster.jpg" alt="A frame from day {n}’s reel" width="540" height="960">'
                   if poster else "") + code_box
    aside = f'<aside class="aside">{aside_inner}</aside>' if aside_inner else ""
    body = f'<div class="container day-body"><article class="chapter">{chapter}</article>{aside}</div>'
    prev_ = (f'<a href="../{n - 1:03d}/"><span>Previous</span><b>Day {n - 1}: {html.escape(days[n - 2]["title"])}</b></a>'
             if n > 1 else "")
    if n < DAYS and days[n]["out"]:
        next_ = f'<a class="next" href="../{n + 1:03d}/"><span>Next</span><b>Day {n + 1}: {html.escape(days[n]["title"])}</b></a>'
    elif n < DAYS:
        next_ = f'<p class="next later-day"><span>Next</span><b>Day {n + 1} comes out tomorrow</b></p>'
    else:
        next_ = ""
    pager = f'<nav class="container pager" aria-label="Days">{prev_}{next_}</nav>'
    return page(f"Day {n}: {d['title']} | SDET Daily", f"{d['hook']} {d['learn']}", crumbs + head + body + pager, 2)


def build_course_md(levels: list[dict], days: list[dict]) -> str:
    lines = ["# The course so far", "", "Every released day of SDET Daily, by level. A new one every day.", ""]
    for lv in levels:
        mine = [d for d in days if d["out"] and d["stage"] == lv["slug"]]
        lines += [f"## {lv['level']}: days {lv['first']} to {lv['last']}", "", lv["goal"] + ".", ""]
        lines += ([f"- Day {d['day']}: [{d['title']}](days/{d['day']:03d}/README.md)" for d in mine]
                  or [f"Starts on day {lv['first']}."])
        lines.append("")
    lines.append("Generated by `build.py`. The website: https://alaypatel030.github.io/sdet-daily/")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- build

def build() -> None:
    levels, days = load()
    for d in days:  # a released day's reel script must show exactly the tested code
        if d["specs"] and (d["folder"] / "script.md").is_file():
            if d["specs"][0].read_text().strip() not in (d["folder"] / "script.md").read_text():
                raise SystemExit(f"day {d['day']}: script.md does not show the code in {d['specs'][0].name}")

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in ("tokens.css", "base.css", "site.css"):
        shutil.copy(HERE / "site" / f, OUT / "assets" / f)
    shutil.copytree(HERE / "fonts", OUT / "fonts")
    (OUT / "brand").mkdir()
    for f in ("profile-glass.png", "icon-64.png"):
        shutil.copy(HERE / "brand" / f, OUT / "brand" / f)
    (OUT / ".nojekyll").write_text("")

    (OUT / "index.html").write_text(build_index(levels, days))
    for d in days:
        if not d["out"]:
            continue
        folder = OUT / "day" / f"{d['day']:03d}"
        folder.mkdir(parents=True)
        (folder / "index.html").write_text(build_day(d, days))
        if (d["folder"] / "poster.jpg").is_file():
            shutil.copy(d["folder"] / "poster.jpg", folder / "poster.jpg")
    (HERE / "COURSE.md").write_text(build_course_md(levels, days))
    print(f"built: {sum(d['out'] for d in days)} of {DAYS} days out -> {OUT}")


if __name__ == "__main__":
    build()
