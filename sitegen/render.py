"""Pages from the templates. Every page gets the same base context; each page adds only its own data."""
from __future__ import annotations

import re
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape
from markupsafe import Markup

from .config import Setting, SiteConfig
from .content import Course, Day
from .markup import chapter_html, contents, read_minutes

STORAGE_KEY = "sdet-daily:v1"   # the browser's saved settings and progress; site.js uses the same key
ANCHOR = re.compile(r'<a\s[^>]*?href="(https?://[^"]+)"[^>]*>')
WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def external_links_in_new_tab(page: str, own_url: str) -> str:
    """Every link to another site opens in a new tab, safely (noopener); links within the course stay in the tab."""
    def fix(m: re.Match) -> str:
        tag, href = m.group(0), m.group(1)
        if href.startswith(own_url) or " target=" in tag:
            return tag
        if ' rel="' in tag:
            tag = re.sub(r' rel="([^"]*)"', lambda r: f' rel="{r.group(1)} noopener"', tag, count=1)
        else:
            tag = tag[:-1] + ' rel="noopener"' + ">"
        return tag[:-1] + ' target="_blank">'
    return ANCHOR.sub(fix, page)


def spell(n: int) -> str:
    """Small counts in words, as in prose ("Five levels"); larger ones as digits."""
    return WORDS[n] if 0 <= n < len(WORDS) else str(n)


def and_list(items: list[str]) -> str:
    """["a", "b", "c"] -> "a, b and c"."""
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


class Renderer:
    def __init__(self, root: Path, cfg: SiteConfig, course: Course) -> None:
        self.cfg, self.course = cfg, course
        icons = {p.stem: Markup(p.read_text().strip()) for p in sorted((root / "site" / "icons").glob("*.svg"))}

        def icon(name: str) -> Markup:
            if name not in icons:
                raise KeyError(f"no icon site/icons/{name}.svg")
            return icons[name]
        self.env = Environment(loader=FileSystemLoader(root / "templates"), autoescape=select_autoescape(["html"]),
                               undefined=StrictUndefined, trim_blocks=False, lstrip_blocks=False)
        self.env.globals.update(icon=icon, cfg=cfg)
        self.env.filters.update(spell=spell, and_list=and_list)

    @property
    def settings(self) -> list[Setting]:
        """The Settings panel: site.json's settings, plus the Usage stats switch when analytics is on."""
        extra = [Setting("analytics", "Usage stats (anonymous, Google Analytics)", "on", (("on", "On"), ("off", "Off")))]
        return list(self.cfg.settings) + (extra if self.cfg.analytics.on else [])

    def _page(self, template: str, path: str, title: str, description: str, here: str = "",
              body_class: str = "", **extra: object) -> str:
        depth = path.count("/")
        up = "../" * depth
        page = self.env.get_template(template).render(
            course=self.course, path=path, up=up, base=up or "./", title=title, description=description,
            here=here, body_class=body_class, storage_key=STORAGE_KEY, settings=self.settings,
            defaults={s.name: s.default for s in self.settings}, **extra)
        return external_links_in_new_tab(page, self.cfg.url)

    def home(self) -> str:
        return self._page("pages/home.html", "", f"{self.cfg.name}: learn Playwright with TypeScript, one day at a time",
                          self.cfg.description, here="home", body_class="home")

    def all_days(self) -> str:
        n = len(self.course.released)
        return self._page("pages/days.html", "days/", f"All days | {self.cfg.name}",
                          f"Every released {self.cfg.name} lesson, {n} of {self.course.total}, by level.",
                          here="days", body_class="all-page")

    def day(self, d: Day) -> str:
        source = d.chapter_source()
        chapter = chapter_html(source)
        prev = self.course.day(d.number - 1) if d.number > 1 else None
        nxt = self.course.day(d.number + 1) if d.number < self.course.total else None
        return self._page("pages/day.html", d.path, f"Day {d.number}: {d.title} | {self.cfg.name}", f"{d.hook} {d.learn}",
                          here="start" if d.number == 1 else "", body_class="day-page", day=d,
                          chapter=Markup(chapter), toc=contents(chapter),
                          minutes=read_minutes(source, self.cfg.limits.words_per_minute), prev=prev, next=nxt)


__all__ = ["STORAGE_KEY", "Renderer"]
