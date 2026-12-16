"""The site's settings, from site.json. Everything that is not code or course content lives there."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

GA4_ID = re.compile(r"G-[A-Z0-9]{6,12}")
REGION = re.compile(r"[A-Z]{2}")


class ConfigError(ValueError):
    """site.json is missing something or holds a value the site cannot use."""


@dataclass(frozen=True)
class Social:
    id: str
    name: str
    url: str


@dataclass(frozen=True)
class ShortPlatform:
    """Where a day's short is posted, and how its link is made from what day.json stores."""
    id: str
    label: str
    link: str  # "{}" is replaced by the stored id or URL

    def url(self, value: str) -> str:
        return self.link.format(value)


@dataclass(frozen=True)
class Setting:
    name: str
    label: str
    default: str
    options: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class Limits:
    hook_words: int
    learn_words: int
    words_per_minute: int
    latest_cards: int


@dataclass(frozen=True)
class Analytics:
    ga4: str
    consent_regions: tuple[str, ...]

    @property
    def on(self) -> bool:
        return bool(self.ga4)


@dataclass(frozen=True)
class SiteConfig:
    name: str
    description: str
    tagline: str
    url: str
    repo: str
    days: int
    review_every: int
    release_time: str
    limits: Limits
    social: tuple[Social, ...]
    shorts: tuple[ShortPlatform, ...]
    settings: tuple[Setting, ...]
    analytics: Analytics
    legal: tuple[str, ...]

    def social_url(self, social_id: str) -> str:
        for s in self.social:
            if s.id == social_id:
                return s.url
        raise ConfigError(f"site.json has no social link with id {social_id!r}")


def _https(value: str, field: str) -> str:
    if not value.startswith("https://"):
        raise ConfigError(f"site.json {field} must be an https:// URL, got {value!r}")
    return value


def load_config(path: Path) -> SiteConfig:
    try:
        raw = json.loads(path.read_text())
    except FileNotFoundError as e:
        raise ConfigError(f"{path} is missing") from e
    try:
        analytics = Analytics(raw["analytics"]["ga4"], tuple(raw["analytics"]["consent_regions"]))
        cfg = SiteConfig(
            name=raw["name"], description=raw["description"], tagline=raw["tagline"],
            url=_https(raw["url"], "url").rstrip("/") + "/", repo=_https(raw["repo"], "repo").rstrip("/"),
            days=int(raw["days"]), review_every=int(raw["review_every"]), release_time=raw["release_time"],
            limits=Limits(**raw["limits"]),
            social=tuple(Social(s["id"], s["name"], _https(s["url"], f"social {s['id']}")) for s in raw["social"]),
            shorts=tuple(ShortPlatform(**p) for p in raw["shorts"]),
            settings=tuple(Setting(s["name"], s["label"], s["default"], tuple(tuple(o) for o in s["options"]))
                           for s in raw["settings"]),
            analytics=analytics, legal=tuple(raw["legal"]),
        )
    except (KeyError, TypeError) as e:
        raise ConfigError(f"site.json: missing or malformed {e}") from e
    if analytics.ga4 and not GA4_ID.fullmatch(analytics.ga4):
        raise ConfigError(f"site.json analytics.ga4 {analytics.ga4!r} is not a GA4 measurement id (G-XXXXXXXXXX)")
    if bad := [r for r in analytics.consent_regions if not REGION.fullmatch(r)]:
        raise ConfigError(f"site.json analytics.consent_regions: not ISO country codes: {bad}")
    for s in cfg.settings:
        if s.default not in {v for v, _ in s.options}:
            raise ConfigError(f"site.json setting {s.name}: default {s.default!r} is not one of its options")
    return cfg
