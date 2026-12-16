#!/usr/bin/env python3
"""Build the SDET Daily website from the days released so far.

    pip install -r requirements.txt
    python3 build.py      ->  _site/      the website (GitHub Actions publishes it to Pages)
                              COURSE.md   every released day, by level

Inputs: levels.json (the five levels and their day ranges) and days/NNN/ for each released day:
    day.json     title, hook, what you learn, level, module
    README.md    the chapter
    *.spec.ts    the lesson's code, a real Playwright test (most days)
    day.json     also "draft": true until Alay's go (not shown), and "videos" once posted:
                 {"youtube": "<long video id>", "shorts": [{"youtube": "<id>", "tiktok": "<url>", "instagram": "<url>"}]}
    poster.jpg   a frame from the day's reel (optional)
    cover.jpg    the long video's thumbnail, 1280x720 (the card and the top of the day's page)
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
SITE_URL = "https://alaypatel030.github.io/sdet-daily/"
# Google Analytics 4: the measurement id lives in site.json ({"ga4": "G-XXXXXXXXXX"}); empty means no analytics code.
CONFIG = json.loads((HERE / "site.json").read_text()) if (HERE / "site.json").is_file() else {}
GA4 = CONFIG.get("ga4", "")
if GA4 and not re.fullmatch(r"G-[A-Z0-9]{6,12}", GA4):
    raise SystemExit(f"site.json ga4 {GA4!r} is not a GA4 measurement id (G-XXXXXXXXXX)")
# No analytics cookie until asked in the EEA, the UK and Switzerland; elsewhere on unless turned off in Settings.
CONSENT_REGIONS = ("AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE "
                   "IS LI NO GB CH").split()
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
        draft = (folder / "day.json").is_file() and json.loads((folder / "day.json").read_text()).get("draft")
        if (folder / "day.json").is_file() and not draft:  # a draft waits for Alay's go (bin/sdet releases it)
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
    rendered = markdown.markdown(body, extensions=["fenced_code", "tables", "toc"])

    def code(m: re.Match) -> str:
        return f"<pre><code>{highlight(html.unescape(m.group(2)))}</code></pre>"
    return re.sub(r'<pre><code(?: class="language-(\w+)")?>(.*?)</code></pre>', code, rendered, flags=re.S)


# ---------------------------------------------------------------- page parts

ICON = {
    "search": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="m20 20-3.5-3.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "gear": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 15.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7Z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M19.4 13.5a7.6 7.6 0 0 0 0-3l2-1.6-2-3.4-2.4 1a7.4 7.4 0 0 0-2.6-1.5L14 2.5h-4l-.4 2.5A7.4 7.4 0 0 0 7 6.5l-2.4-1-2 3.4 2 1.6a7.6 7.6 0 0 0 0 3l-2 1.6 2 3.4 2.4-1a7.4 7.4 0 0 0 2.6 1.5l.4 2.5h4l.4-2.5a7.4 7.4 0 0 0 2.6-1.5l2.4 1 2-3.4Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "down": '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "check": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "close": '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "play": '<svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path d="M8 5.5v13l11-6.5Z" fill="currentColor"/></svg>',
    "pause": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z" fill="currentColor"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

# Settings are read before the first paint, so a light theme or a bigger text size never flashes.
EARLY_JS = ("try{var s=JSON.parse(localStorage.getItem('sdet-daily:v1')||'{}'),r=document.documentElement;"
            "r.dataset.theme=s.theme||'dark';r.dataset.text=s.text||'m';r.dataset.code=s.code||'m';"
            "r.dataset.motion=s.motion||'system'}catch(e){}")


def analytics_head() -> str:
    if not GA4:
        return ""
    regions = json.dumps(CONSENT_REGIONS)
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>\n'
            "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}"
            "var off=false;try{off=JSON.parse(localStorage.getItem('sdet-daily:v1')||'{}').analytics==='off'}catch(e){}"
            "var no={analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'};"
            f"gtag('consent','default',Object.assign({{region:{regions}}},no));"
            "gtag('consent','default',off?no:{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});"
            f"gtag('js',new Date());gtag('config','{GA4}');</script>")


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def dpath(n: int) -> str:
    return f"day/{n:03d}/"


def radio_group(name: str, legend: str, options: list[tuple[str, str]], default: str) -> str:
    items = "".join(f'<label><input type="radio" name="{name}" value="{v}" data-default="{default}"><span>{t}</span></label>'
                    for v, t in options)
    return f'<fieldset class="seg"><legend>{legend}</legend><div>{items}</div></fieldset>'


def levels_menu(levels: list[dict], days: list[dict], up: str) -> str:
    cards = []
    for lv in levels:
        out = [d for d in days if d["out"] and d["stage"] == lv["slug"]]
        state = f"{len(out)} out" if out else f"Starts on day {lv['first']}"
        cards.append(f'<li><a href="{up}days/#{lv["slug"]}"><b>{lv["level"]}</b>'
                     f'<span>{lv["goal"]}</span><small>Days {lv["first"]}–{lv["last"]} · {state}</small></a></li>')
    return "".join(cards)


def page(title: str, desc: str, body: str, depth: int, levels: list[dict], days: list[dict],
         here: str = "", body_class: str = "") -> str:
    up = "../" * depth
    base = up or "./"

    def cur(name: str) -> str:
        return ' aria-current="page"' if here == name else ""
    social = "".join(f'<li><a href="{u}" rel="me">{n}</a></li>' for n, u in SOCIAL)
    menu_levels = levels_menu(levels, days, up)
    return f"""<!DOCTYPE html>
<html lang="en" data-base="{base}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SDET Daily">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE_URL}brand/profile-glass.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#000000">
<link rel="icon" href="{up}brand/icon-64.png">
<link rel="preload" href="{up}fonts/geist-sans-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}fonts/geist-sans-latin-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/site.css">
<script>{EARLY_JS}</script>
{analytics_head()}
<script src="{up}assets/site.js" defer></script>
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="bar">
    <a class="wordmark" href="{base}"><img src="{up}brand/icon-64.png" alt="" width="32" height="32">SDET Daily</a>
    <nav class="primary" aria-label="Main"><ul>
      <li><a href="{up}{dpath(1)}"{cur("start")}>Start here</a></li>
      <li class="has-menu"><button type="button" class="nav-btn" data-disclosure aria-expanded="false" aria-controls="levels-menu">Levels {ICON["down"]}</button>
        <div class="mega" id="levels-menu" hidden><ul>{menu_levels}</ul></div></li>
      <li><a href="{up}days/"{cur("days")}>All days</a></li>
      <li><a href="{SOCIAL[0][1]}">Watch</a></li>
    </ul></nav>
    <div class="tools">
      <button type="button" class="search-btn" data-open-search aria-label="Search lessons" aria-keyshortcuts="/ Control+K Meta+K">{ICON["search"]}<span>Search lessons</span><kbd>/</kbd></button>
      <button type="button" class="icon-btn" data-open-settings aria-label="Settings">{ICON["gear"]}</button>
      <button type="button" class="icon-btn menu-btn" data-drawer="menu" aria-label="Open the menu">{ICON["menu"]}</button>
    </div>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div class="container"><div class="foot-panel">
    <div class="foot-grid">
      <div class="foot-brand">
        <a class="wordmark" href="{base}"><img src="{up}brand/icon-64.png" alt="" width="32" height="32">SDET Daily</a>
        <p>One Playwright lesson a day for 365 days, in TypeScript. Free, with code that runs.</p>
      </div>
      <nav aria-label="Course"><h2>Course</h2><ul>
        <li><a href="{up}{dpath(1)}">Start with day 1</a></li>
        <li><a href="{up}days/">All days</a></li>
        {"".join(f'<li><a href="{up}days/#{lv["slug"]}">{lv["level"]}</a></li>' for lv in levels)}
      </ul></nav>
      <nav aria-label="Watch"><h2>Watch</h2><ul>{social}</ul></nav>
      <nav aria-label="Project"><h2>Project</h2><ul>
        <li><a href="{REPO}">Code on GitHub</a></li>
        <li><a href="{REPO}/blob/main/CONTRIBUTING.md">Contribute</a></li>
        <li><a href="{REPO}/issues/new">Report a mistake</a></li>
        <li><button type="button" class="link-btn" data-open-settings>Settings</button></li>
      </ul></nav>
    </div>
    <div class="foot-base">
      <small>The videos use an AI voice; the code is real and tested. Playwright is a trademark of Microsoft; SDET Daily is independent and not affiliated with Microsoft.</small>
      <small>Code MIT · lessons CC BY 4.0</small>
    </div>
  </div></div>
</footer>

<dialog id="settings" class="sheet" aria-labelledby="settings-title">
  <form method="dialog" class="sheet-in">
    <div class="sheet-head"><h2 id="settings-title">Settings</h2><button class="icon-btn" aria-label="Close settings">{ICON["close"]}</button></div>
    {radio_group("theme", "Theme", [("dark", "Dark"), ("light", "Light"), ("system", "System")], "dark")}
    {radio_group("text", "Text size", [("s", "Small"), ("m", "Medium"), ("l", "Large")], "m")}
    {radio_group("code", "Code size", [("s", "Small"), ("m", "Medium"), ("l", "Large")], "m")}
    {radio_group("motion", "Motion", [("system", "System"), ("full", "Full"), ("reduce", "Reduced")], "system")}
    {radio_group("analytics", "Usage stats (anonymous, Google Analytics)", [("on", "On"), ("off", "Off")], "on") if GA4 else ""}
    <fieldset class="seg"><legend>Your progress</legend>
      <p class="hint">Saved in this browser only. Nothing is sent anywhere.</p>
      <div class="row"><button type="button" class="btn small ghost" data-export>Download progress</button><button type="button" class="btn small ghost" data-reset>Clear progress</button></div>
    </fieldset>
  </form>
</dialog>

<dialog id="search" class="palette" aria-label="Search lessons">
  <div class="palette-in">
    <label class="palette-field">{ICON["search"]}<span class="visually-hidden">Search lessons</span>
      <input type="search" placeholder="Search by day, topic or word" autocomplete="off" role="combobox" aria-expanded="true" aria-controls="search-results" aria-autocomplete="list"></label>
    <ul id="search-results" role="listbox" aria-label="Lessons"></ul>
    <p class="palette-empty" data-empty hidden>No lesson matches yet. A new one comes out every day.</p>
    <p class="palette-keys"><kbd>↑</kbd><kbd>↓</kbd> move · <kbd>Enter</kbd> open · <kbd>Esc</kbd> close</p>
  </div>
</dialog>

<dialog id="menu" class="drawer" aria-label="Menu">
  <nav class="drawer-in" aria-label="Menu">
    <form method="dialog" class="drawer-head"><span class="wordmark">SDET Daily</span><button class="icon-btn" aria-label="Close the menu">{ICON["close"]}</button></form>
    <ul class="drawer-links">
      <li><a href="{up}{dpath(1)}">Start here</a></li>
      <li><a href="{up}days/">All days</a></li>
      <li><a href="{SOCIAL[0][1]}">Watch on YouTube</a></li>
    </ul>
    <h2>Levels</h2>
    <ul class="drawer-levels">{menu_levels}</ul>
  </nav>
</dialog>
</body>
</html>
"""


def sidebar(d: dict, levels: list[dict], days: list[dict]) -> str:
    """The course outline beside a day: every level; the released days by module; tomorrow's day dated."""
    n_out = sum(x["out"] for x in days)
    parts = []
    for lv in levels:
        mine = [x for x in days if x["out"] and x["stage"] == lv["slug"]]
        if not mine:
            parts.append(f'<li class="lv later"><span>{lv["level"]}</span><small>Day {lv["first"]}</small></li>')
            continue
        groups: dict[str, list[dict]] = {}
        for x in mine:
            groups.setdefault(x["module"], []).append(x)
        inner = []
        for mod, xs in groups.items():
            links = "".join(
                f'<li><a href="../{x["day"]:03d}/" data-day-link="{x["day"]}"'
                f'{" aria-current=" + chr(34) + "page" + chr(34) if x["day"] == d["day"] else ""}>'
                f'<span class="n">{x["day"]}</span><span class="t">{esc(x["title"])}</span>'
                f'<span class="tick">{ICON["check"]}</span></a></li>' for x in xs)
            inner.append(f'<li class="mod"><h3>{esc(mod)}</h3><ul>{links}</ul></li>')
        if lv["first"] <= n_out + 1 <= lv["last"] and n_out < DAYS:
            inner.append(f'<li class="mod"><ul><li class="soon"><span class="n">{n_out + 1}</span>'
                         f'<span class="t">Out tomorrow</span></li></ul></li>')
        open_ = " open" if lv["slug"] == d["stage"] else ""
        parts.append(f'<li class="lv"><details{open_}><summary>{lv["level"]}<small>{len(mine)} of '
                     f'{lv["last"] - lv["first"] + 1}</small></summary><ul>{"".join(inner)}</ul></details></li>')
    return f'<ul class="outline">{"".join(parts)}</ul>'


def watch_block(d: dict) -> str:
    """Watch this lesson: the short on YouTube Shorts, Instagram and TikTok, then the full video (YouTube only).
    Before the videos are posted: the long video's thumbnail."""
    v = d.get("videos", {})
    rows = []
    shorts = v.get("shorts", [])
    for i, sh in enumerate(shorts):
        links = [(f"https://www.youtube.com/shorts/{esc(sh['youtube'])}", "YouTube Shorts", "youtube_short") if sh.get("youtube") else None,
                 (esc(sh["instagram"]), "Instagram", "instagram") if sh.get("instagram") else None,
                 (esc(sh["tiktok"]), "TikTok", "tiktok") if sh.get("tiktok") else None]
        pills = "".join(f'<li><a class="pill" href="{u}" data-track="watch_short" data-platform="{k}" data-day="{d["day"]}">{n}{ICON["arrow"]}</a></li>'
                        for u, n, k in filter(None, links))
        name = f"The short: {esc(sh['title'])}" if sh.get("title") and len(shorts) > 1 else "Watch the short"
        rows.append(f'<div class="short-row"><span class="short-name">{name}</span><ul>{pills}</ul></div>')
    if v.get("youtube"):
        vid = esc(v["youtube"])
        long_ = (f'<div class="video" data-yt="{vid}" data-day="{d["day"]}"><button type="button" class="play" aria-label="Play the full video lesson">'
                 f'<img src="https://i.ytimg.com/vi/{vid}/maxresdefault.jpg" alt="" width="1280" height="720" loading="lazy">'
                 f'<span class="play-dot">{ICON["play"]}</span></button></div>')
    elif has_cover(d):
        long_ = '<div class="video"><img src="cover.jpg" alt="" width="1280" height="720"></div>'
    else:
        long_ = ""
    if not rows and not long_:
        return ""
    head = '<h2 class="watch-title">Full video</h2>' if rows and v.get("youtube") else ""
    return f'<section class="watch" aria-label="Watch this lesson">{"".join(rows)}{head}{long_}</section>'


def read_minutes(md_text: str) -> int:
    return max(1, round(len(re.sub(r"```.*?```", "", md_text, flags=re.S).split()) / 200))


def has_cover(d: dict) -> bool:
    return d["out"] and (d["folder"] / "cover.jpg").is_file()


def day_card(d: dict, up: str) -> str:
    cover = (f'<span class="cover"><img src="{up}{dpath(d["day"])}cover.jpg" alt="" width="1280" height="720" loading="lazy"></span>'
             if has_cover(d) else "")
    return (f'<li><a class="card" href="{up}{dpath(d["day"])}" data-day-link="{d["day"]}">{cover}<span class="card-body">'
            f'<span class="eyebrow">Day {d["day"]} · {esc(d["module"])}</span><b>{esc(d["title"])}</b>'
            f'<span class="hook">{esc(d["hook"])}</span><span class="tick">{ICON["check"]} Done</span></span></a></li>')


def build_index(levels: list[dict], days: list[dict]) -> str:
    out_days = [d for d in days if d["out"]]
    newest = out_days[-1]
    n_out = len(out_days)
    hero = f"""<section class="hero" data-enter aria-labelledby="hero-title">
  <video class="hero-media" data-hero autoplay muted loop playsinline preload="metadata" poster="assets/media/hero.jpg" aria-hidden="true">
    <source src="assets/media/hero.mp4" type="video/mp4"></video>
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="container hero-in">
    <a class="chip" href="{dpath(newest['day'])}"><span class="dot" aria-hidden="true"></span>New today · Day {newest['day']}: {esc(newest['title'])}</a>
    <h1 id="hero-title">Learn Playwright with TypeScript, one day at a time.</h1>
    <p class="lead">365 short lessons, from your first test to staff level. Every lesson’s code runs as a real test before it ships.</p>
    <div class="actions">
      <a class="btn" href="{dpath(1)}" data-continue="{newest['day']}"><span data-label>Start with day 1</span>{ICON["arrow"]}</a>
      <a class="btn ghost" href="days/">Browse all days</a>
    </div>
    <dl class="facts">
      <div><dt>Lessons</dt><dd>365</dd></div><div><dt>Levels</dt><dd>5</dd></div>
      <div><dt>Out now</dt><dd>{n_out}</dd></div><div><dt>Price</dt><dd>Free</dd></div>
    </dl>
  </div>
  <button type="button" class="hero-pause" data-hero-pause aria-label="Pause the background video">{ICON["pause"]}</button>
</section>"""

    latest = f"""<section id="latest" aria-labelledby="latest-title"><div class="container">
  <div class="head"><h2 id="latest-title">Latest lessons</h2>
  <p>A new day comes out every evening at 5 PM New York time, with a video and a chapter you can read.</p></div>
  <ul class="cards" style="--n: {min(len(out_days), 3)}">{"".join(day_card(d, "") for d in reversed(out_days[-6:]))}</ul>
  <p class="more"><a class="link" href="days/">See every day {ICON["arrow"]}</a></p>
</div></section>"""

    lv_cards = []
    for lv in levels:
        mine = [d for d in out_days if d["stage"] == lv["slug"]]
        count = lv["last"] - lv["first"] + 1
        go = (f'<a class="link" href="{dpath(lv["first"])}">Start at day {lv["first"]} {ICON["arrow"]}</a>' if mine
              else f'<span class="later">Opens on day {lv["first"]}</span>')
        lv_cards.append(f'<li class="lvl"><h3>{lv["level"]}</h3><p>{lv["goal"]}.</p>'
                        f'<p class="range">Days {lv["first"]}–{lv["last"]} · {count} lessons</p>'
                        f'<div class="meter" data-level-bar="{lv["first"]},{lv["last"]},{len(mine)}" role="presentation">'
                        f'<i></i></div><p class="range"><span data-count>0 done</span></p>{go}</li>')
    rows = []
    for lv in levels:
        sd = [d for d in days if d["stage"] == lv["slug"]]
        cells = "".join(
            (f'<li class="out"><a href="{dpath(d["day"])}" data-day-link="{d["day"]}" aria-label="Day {d["day"]}: '
             f'{esc(d["title"])}"></a></li>')
            if d["out"] else
            f'<li class="{"review" if d["day"] % 7 == 0 else "lesson"}"><span aria-hidden="true"></span></li>'
            for d in sd)
        rows.append(f'<div class="map-row"><h3>{lv["level"]}</h3><ul class="cells">{cells}</ul></div>')
    path = f"""<section id="path" aria-labelledby="path-title"><div class="container">
  <div class="head"><h2 id="path-title">Five levels, one path</h2>
  <p>New to testing? Start at day 1. Already testing at work? Jump to the level where it gets new for you.</p></div>
  <ol class="lvls">{"".join(lv_cards)}</ol>
  <div class="map" aria-label="All 365 days: {n_out} out, {DAYS - n_out} to come">{"".join(rows)}</div>
  <ul class="legend"><li><i class="i-out"></i>Out now</li><li><i class="i-done"></i>Done by you</li><li><i></i>Coming</li><li><i class="i-review"></i>Review day</li></ul>
</div></section>"""

    how = """<section id="how" aria-labelledby="how-title"><div class="container">
  <div class="head"><h2 id="how-title">How a day works</h2>
  <p>Fifteen minutes a day. Watch, read, run, and mark the day done.</p></div>
  <ol class="steps">
    <li><h3>Watch the video</h3><p>A one-minute short for the idea and a longer video that builds it, on YouTube, TikTok and Instagram.</p></li>
    <li><h3>Read the chapter</h3><p>The same idea in plain words on the day’s page, with code you can copy in one click.</p></li>
    <li><h3>Run the code</h3><p>Every lesson’s test passes in CI on every change. Clone the repo and watch it go green.</p></li>
  </ol>
</div></section>"""

    close = f"""<section class="close" aria-labelledby="close-title"><div class="container close-in">
  <h2 id="close-title">Your first test is a few days away.</h2>
  <div class="actions"><a class="btn" href="{dpath(1)}">Start with day 1 {ICON["arrow"]}</a>
  <a class="btn ghost" href="{SOCIAL[0][1]}">Follow on YouTube</a></div>
</div></section>"""
    return page("SDET Daily: learn Playwright with TypeScript, one day at a time",
                "365 short lessons in Playwright with TypeScript, from your first test to staff level. Real code, tested.",
                hero + latest + path + how + close, 0, levels, days, here="home", body_class="home")


def build_day(d: dict, levels: list[dict], days: list[dict]) -> str:
    n = d["day"]
    md_text = (d["folder"] / "README.md").read_text()
    chapter = chapter_html(md_text)
    toc = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', chapter)
    toc_html = ("<nav class=\"toc\" aria-label=\"On this page\" data-toc><h2>On this page</h2><ul>"
                + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc) + "</ul></nav>") if toc else ""
    head = f"""<header class="day-head">
  <p class="eyebrow">Day {n} of {DAYS} · <a href="../../days/#{d['stage']}">{d['level']}</a> · {esc(d['module'])}</p>
  <h1>{esc(d['title'])}</h1>
  <p class="lead">{esc(d['hook'])}</p>
  <div class="learn"><b>You will learn</b><p>{esc(d['learn'])}</p></div>
  <div class="meta"><span>{read_minutes(md_text)} min read</span>
    <button type="button" class="btn small ghost done-btn" data-mark-done="{n}" aria-pressed="false">{ICON["check"]}<span data-label>Mark as done</span></button>
    <button type="button" class="btn small ghost course-btn" data-drawer="course">Course outline</button></div>
</header>"""
    code_box = (f'<aside class="code-box"><b>The code</b><p>This lesson’s test passes in CI on every change.</p>'
                f'<a class="link" href="{REPO}/tree/main/days/{n:03d}">Open day {n} on GitHub {ICON["arrow"]}</a></aside>'
                ) if d["specs"] else ""
    prev_ = (f'<a href="../{n - 1:03d}/" rel="prev"><span>Previous</span><b>Day {n - 1}: {esc(days[n - 2]["title"])}</b></a>'
             if n > 1 else "<span></span>")
    if n < DAYS and days[n]["out"]:
        next_ = f'<a class="next" href="../{n + 1:03d}/" rel="next"><span>Next</span><b>Day {n + 1}: {esc(days[n]["title"])}</b></a>'
    elif n < DAYS:
        next_ = f'<p class="next later-day"><span>Next</span><b>Day {n + 1} comes out tomorrow</b></p>'
    else:
        next_ = ""
    outline = sidebar(d, levels, days)
    body = f"""<div class="docs">
  <nav class="sidebar" aria-label="Course outline">{outline}</nav>
  <article class="day">
    {head}
    {watch_block(d)}
    <div class="chapter">{chapter}</div>
    {code_box}
    <div class="finish"><button type="button" class="btn done-btn" data-mark-done="{n}" aria-pressed="false">{ICON["check"]}<span data-label>Mark as done</span></button>
      <a class="link" href="{REPO}/issues/new?title=Day%20{n}%3A%20">Found a mistake? Tell us</a></div>
    <nav class="pager" aria-label="Previous and next day">{prev_}{next_}</nav>
  </article>
  {toc_html}
</div>
<dialog id="course" class="drawer left" aria-label="Course outline"><div class="drawer-in">
  <form method="dialog" class="drawer-head"><span class="wordmark">Course outline</span><button class="icon-btn" aria-label="Close the outline">{ICON["close"]}</button></form>
  {outline}</div></dialog>"""
    return page(f"Day {n}: {d['title']} | SDET Daily", f"{d['hook']} {d['learn']}", body, 2, levels, days,
                here="start" if n == 1 else "", body_class="day-page")


def build_all_days(levels: list[dict], days: list[dict]) -> str:
    out_days = [d for d in days if d["out"]]
    n_out = len(out_days)
    blocks = []
    for lv in levels:
        mine = [d for d in out_days if d["stage"] == lv["slug"]]
        rows = "".join(
            f'<li data-row data-level="{lv["slug"]}"><a href="../{dpath(d["day"])}" data-day-link="{d["day"]}">'
            f'<span class="n">Day {d["day"]}</span><span class="t"><b>{esc(d["title"])}</b><span>{esc(d["hook"])}</span></span>'
            f'<span class="m">{esc(d["module"])}</span><span class="tick">{ICON["check"]}</span></a></li>' for d in mine)
        if lv["first"] <= n_out + 1 <= lv["last"] and n_out < DAYS:
            rows += (f'<li class="soon" data-row data-level="{lv["slug"]}"><span class="n">Day {n_out + 1}</span>'
                     f'<span class="t"><b>Out tomorrow at 5 PM New York time</b></span></li>')
        if not mine and not rows:
            rows = f'<li class="soon" data-row data-level="{lv["slug"]}"><span class="n">Day {lv["first"]}</span><span class="t"><b>This level opens on day {lv["first"]}</b></span></li>'
        blocks.append(f'<section class="lv-block" id="{lv["slug"]}" aria-labelledby="h-{lv["slug"]}">'
                      f'<div class="lv-head"><h2 id="h-{lv["slug"]}">{lv["level"]}</h2><p>{lv["goal"]}. Days {lv["first"]}–{lv["last"]}.</p></div>'
                      f'<ul class="rows">{rows}</ul></section>')
    opts = "".join(f'<option value="{lv["slug"]}">{lv["level"]}</option>' for lv in levels)
    body = f"""<div class="container all">
  <header class="page-head"><h1>All days</h1>
  <p class="lead">{n_out} of {DAYS} lessons are out. A new one every day.</p></header>
  <form class="filters" data-filters role="search" onsubmit="return false">
    <label class="field"><span>Find a lesson</span><input name="q" type="search" placeholder="Locators, assertions, day 12…" autocomplete="off"></label>
    <label class="field"><span>Level</span><select name="level"><option value="">All levels</option>{opts}</select></label>
    <output data-shown aria-live="polite"></output>
  </form>
  {"".join(blocks)}
</div>"""
    return page("All days | SDET Daily", f"Every released SDET Daily lesson, {n_out} of {DAYS}, by level.",
                body, 1, levels, days, here="days", body_class="all-page")


def days_json(days: list[dict]) -> str:
    return json.dumps([{k: d[k] for k in ("day", "title", "hook", "learn", "level", "module")}
                       for d in days if d["out"]], ensure_ascii=False)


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
    for f in ("tokens.css", "base.css", "site.css", "site.js"):
        shutil.copy(HERE / "site" / f, OUT / "assets" / f)
    shutil.copytree(HERE / "site" / "media", OUT / "assets" / "media")
    shutil.copytree(HERE / "fonts", OUT / "fonts")
    (OUT / "brand").mkdir()
    for f in ("profile-glass.png", "icon-64.png"):
        shutil.copy(HERE / "brand" / f, OUT / "brand" / f)
    (OUT / ".nojekyll").write_text("")

    (OUT / "index.html").write_text(build_index(levels, days))
    (OUT / "days").mkdir()
    (OUT / "days" / "index.html").write_text(build_all_days(levels, days))
    (OUT / "days.json").write_text(days_json(days))
    for d in days:
        if not d["out"]:
            continue
        folder = OUT / "day" / f"{d['day']:03d}"
        folder.mkdir(parents=True)
        (folder / "index.html").write_text(build_day(d, levels, days))
        for img in ("poster.jpg", "cover.jpg"):
            if (d["folder"] / img).is_file():
                shutil.copy(d["folder"] / img, folder / img)
    (HERE / "COURSE.md").write_text(build_course_md(levels, days))
    print(f"built: {sum(d['out'] for d in days)} of {DAYS} days out -> {OUT}")


if __name__ == "__main__":
    build()
