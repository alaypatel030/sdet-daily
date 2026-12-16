"""The site generator: settings and content are checked on load, drafts stay hidden, and the build is whole."""
import json
import shutil
from pathlib import Path

import pytest

from sitegen.build import build
from sitegen.config import ConfigError, load_config
from sitegen.content import ContentError, load_course
from sitegen.render import and_list, external_links_in_new_tab, spell

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture
def site(tmp_path: Path) -> Path:
    """A copy of the real site with a fresh days/ folder the test fills in."""
    for name in ("site.json", "levels.json", "templates", "site", "fonts", "brand"):
        src = REPO / name
        (shutil.copytree if src.is_dir() else shutil.copy)(src, tmp_path / name)
    (tmp_path / "days").mkdir()
    return tmp_path


def add_day(root: Path, n: int, **meta: object) -> Path:
    folder = root / "days" / f"{n:03d}"
    folder.mkdir()
    base = {"day": n, "kind": "lesson", "title": f"Lesson {n}", "hook": "A short hook.", "learn": "One thing.",
            "level": "Fresher", "module": "Start here"}
    (folder / "day.json").write_text(json.dumps(base | meta))
    (folder / "README.md").write_text(f"# Day {n}\n\n## First part\n\nText.\n\n## Second part\n\nMore.\n")
    return folder


def edit_config(root: Path, change) -> None:
    raw = json.loads((root / "site.json").read_text())
    change(raw)
    (root / "site.json").write_text(json.dumps(raw))


# ---- settings

def test_the_real_site_json_loads():
    cfg = load_config(REPO / "site.json")
    assert cfg.days == 365 and cfg.url.endswith("/") and {p.id for p in cfg.shorts} == {"youtube", "instagram", "tiktok"}


def test_a_ga4_id_that_is_not_one_is_refused(site):
    edit_config(site, lambda c: c["analytics"].update(ga4="UA-12345"))
    with pytest.raises(ConfigError, match="GA4 measurement id"):
        load_config(site / "site.json")


def test_a_link_that_is_not_https_is_refused(site):
    edit_config(site, lambda c: c.update(repo="http://example.com/repo"))
    with pytest.raises(ConfigError, match="https"):
        load_config(site / "site.json")


def test_a_setting_whose_default_is_not_an_option_is_refused(site):
    edit_config(site, lambda c: c["settings"][0].update(default="purple"))
    with pytest.raises(ConfigError, match="default 'purple'"):
        load_config(site / "site.json")


# ---- content

def test_a_draft_day_stays_off_the_site(site):
    add_day(site, 1)
    add_day(site, 2, draft=True)
    course = load_course(site, load_config(site / "site.json"))
    assert [d.number for d in course.released] == [1] and course.next_number == 2


def test_days_must_come_out_in_order(site):
    add_day(site, 1)
    add_day(site, 3)
    with pytest.raises(ContentError, match="in order"):
        load_course(site, load_config(site / "site.json"))


def test_a_hook_over_the_word_limit_is_refused(site):
    add_day(site, 1, hook="one two three four five six seven eight nine ten eleven twelve thirteen")
    with pytest.raises(ContentError, match="hook has 13 words, max 12"):
        load_course(site, load_config(site / "site.json"))


def test_a_short_on_an_unknown_platform_is_refused(site):
    add_day(site, 1, videos={"shorts": [{"youtube": "abcdefghijk", "myspace": "https://example.com"}]})
    with pytest.raises(ContentError, match="unknown platforms"):
        load_course(site, load_config(site / "site.json"))


def test_the_outline_puts_tomorrow_in_its_own_level(site):
    add_day(site, 1)
    rows = load_course(site, load_config(site / "site.json")).outline()
    assert rows[0]["soon"] == 2 and all(r["soon"] is None for r in rows[1:])


# ---- rendering

def test_links_to_other_sites_open_in_a_new_tab_and_own_links_do_not():
    page = ('<a href="https://www.tiktok.com/@x">a</a><a href="https://me.example/day/1/">b</a>'
            '<a href="day/2/">c</a><a href="https://y.example" rel="me">d</a>')
    out = external_links_in_new_tab(page, "https://me.example/")
    assert '<a href="https://www.tiktok.com/@x" rel="noopener" target="_blank">' in out
    assert '<a href="https://me.example/day/1/">' in out and '<a href="day/2/">' in out
    assert 'rel="me noopener" target="_blank"' in out


def test_words_for_small_counts_and_lists():
    assert spell(5) == "five" and spell(12) == "12"
    assert and_list(["YouTube Shorts", "Instagram", "TikTok"]) == "YouTube Shorts, Instagram and TikTok"


def test_the_build_writes_every_page_and_the_search_index(site):
    add_day(site, 1, videos={"youtube": "AAAAAAAAAAA", "shorts": [{"tiktok": "https://www.tiktok.com/@a/video/1"}]})
    add_day(site, 2)
    build(site, site / "_site")
    out = site / "_site"
    for page in ("index.html", "days/index.html", "day/001/index.html", "day/002/index.html"):
        assert (out / page).is_file(), page
    assert [d["day"] for d in json.loads((out / "days.json").read_text())] == [1, 2]
    day1 = (out / "day/001/index.html").read_text()
    assert 'data-yt="AAAAAAAAAAA"' in day1 and "https://www.tiktok.com/@a/video/1" in day1
    assert '<a href="#first-part">First part</a>' in day1
