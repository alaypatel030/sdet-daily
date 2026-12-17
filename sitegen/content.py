"""The course: levels.json and every days/NNN/ folder, loaded and checked.

A day is out when its folder has day.json (not a draft) and README.md. Days come out in order, one at a time.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .config import SiteConfig


class ContentError(ValueError):
    """The course content breaks one of its rules (order, word limits, missing chapter)."""


@dataclass(frozen=True)
class Level:
    name: str
    slug: str
    goal: str
    first: int
    last: int

    @property
    def size(self) -> int:
        return self.last - self.first + 1

    def holds(self, n: int) -> bool:
        return self.first <= n <= self.last


@dataclass(frozen=True)
class Short:
    """One short, as posted on each platform: {platform id: id or URL}, and an optional title."""
    links: dict[str, str]
    title: str = ""


@dataclass(frozen=True)
class Day:
    number: int
    level: Level
    out: bool = False
    kind: str = "lesson"
    title: str = ""
    hook: str = ""
    learn: str = ""
    module: str = ""
    folder: Path | None = None
    specs: tuple[Path, ...] = ()
    youtube: str = ""                      # the full video (YouTube only)
    shorts: tuple[Short, ...] = ()         # the short on YouTube Shorts, Instagram and TikTok
    has_cover: bool = False

    @property
    def slug(self) -> str:
        return f"{self.number:03d}"

    @property
    def path(self) -> str:
        return f"day/{self.slug}/"

    def chapter_source(self) -> str:
        assert self.folder is not None
        return (self.folder / "README.md").read_text()


@dataclass(frozen=True)
class Course:
    levels: tuple[Level, ...]
    days: tuple[Day, ...]
    total: int
    review_every: int

    @property
    def released(self) -> list[Day]:
        return [d for d in self.days if d.out]

    @property
    def newest(self) -> Day:
        return self.released[-1]

    @property
    def next_number(self) -> int | None:
        """The day that comes out next, or None once the course is complete."""
        n = len(self.released) + 1
        return n if n <= self.total else None

    def day(self, n: int) -> Day:
        return self.days[n - 1]

    def released_in(self, level: Level) -> list[Day]:
        return [d for d in self.released if d.level == level]

    def is_review(self, n: int) -> bool:
        return n % self.review_every == 0

    def outline(self) -> list[dict]:
        """Each level with its released days grouped by module, and tomorrow's day where it falls."""
        result = []
        for lv in self.levels:
            modules: dict[str, list[Day]] = {}
            for d in self.released_in(lv):
                modules.setdefault(d.module, []).append(d)
            nxt = self.next_number
            result.append({"level": lv, "modules": modules, "count": sum(map(len, modules.values())),
                           "soon": nxt if nxt and lv.holds(nxt) else None})
        return result


@dataclass
class _Reader:
    cfg: SiteConfig
    root: Path
    errors: list[str] = field(default_factory=list)
    preview: bool = False   # include draft days (build.py --preview, for the overnight page recording)

    def levels(self) -> tuple[Level, ...]:
        raw = json.loads((self.root / "levels.json").read_text())
        levels = tuple(Level(r["level"], r["slug"], r["goal"], r["first"], r["last"]) for r in raw)
        covered = [n for lv in levels for n in range(lv.first, lv.last + 1)]
        if covered != list(range(1, self.cfg.days + 1)):
            raise ContentError(f"levels.json must cover days 1 to {self.cfg.days} once each, in order")
        return levels

    def day(self, n: int, level: Level) -> Day:
        folder = self.root / "days" / f"{n:03d}"
        meta_path = folder / "day.json"
        if not meta_path.is_file():
            return Day(n, level)
        meta = json.loads(meta_path.read_text())
        if meta.get("draft") and not self.preview:   # built overnight, waiting for Alay's go (preview shows it)
            return Day(n, level)
        if meta.get("day") != n:
            self.errors.append(f"{meta_path}: says day {meta.get('day')}")
        limits = self.cfg.limits
        for name, cap in (("hook", limits.hook_words), ("learn", limits.learn_words)):
            if len(meta.get(name, "").split()) > cap:
                self.errors.append(f"day {n}: {name} has {len(meta[name].split())} words, max {cap}")
        if not (folder / "README.md").is_file():
            self.errors.append(f"day {n}: day.json without its chapter README.md")
        videos = meta.get("videos", {})
        known = {p.id for p in self.cfg.shorts}
        shorts = []
        for s in videos.get("shorts", []):
            links = {k: v for k, v in s.items() if k in known and v}
            if unknown := set(s) - known - {"title"}:
                self.errors.append(f"day {n}: videos.shorts has unknown platforms {sorted(unknown)}")
            shorts.append(Short(links, s.get("title", "")))
        return Day(n, level, out=True, kind=meta.get("kind", "lesson"), title=meta["title"], hook=meta["hook"],
                   learn=meta["learn"], module=meta["module"], folder=folder,
                   specs=tuple(sorted(folder.glob("*.spec.ts"))), youtube=videos.get("youtube", ""),
                   shorts=tuple(shorts), has_cover=(folder / "cover.jpg").is_file())


def load_course(root: Path, cfg: SiteConfig, preview: bool = False) -> Course:
    reader = _Reader(cfg, root, preview=preview)
    levels = reader.levels()
    days = tuple(reader.day(n, next(lv for lv in levels if lv.holds(n))) for n in range(1, cfg.days + 1))
    released = [d.number for d in days if d.out]
    if released != list(range(1, len(released) + 1)):
        reader.errors.append(f"days are released in order, one at a time; found {released}")
    if not released:
        reader.errors.append("no day is out yet")
    if reader.errors:
        raise ContentError("\n".join(reader.errors))
    return Course(levels, days, cfg.days, cfg.review_every)
