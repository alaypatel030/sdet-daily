"""Draft days stay off the real site but show in the preview the overnight video records (2026-12-17)."""
import json
import shutil
from pathlib import Path

from sitegen.build import build

ROOT = Path(__file__).resolve().parents[2]


def test_drafts_only_in_preview(tmp_path):
    root = tmp_path / "site"
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns("node_modules", "_site", "_preview", ".git", "test-results"))
    real = build(root, root / "_site")
    nxt = root / "days" / f"{len(real.released) + 1:03d}"
    if not (nxt / "day.json").is_file():
        return   # no next day written yet: nothing to preview
    meta = json.loads((nxt / "day.json").read_text())
    (nxt / "day.json").write_text(json.dumps({**meta, "draft": True}))
    real = build(root, root / "_site")
    course_md = (root / "COURSE.md").read_text()

    prev = build(root, root / "_preview", preview=True)

    assert len(prev.released) == len(real.released) + 1
    assert not (root / "_site" / "day" / nxt.name).exists()
    assert (root / "_preview" / "day" / nxt.name / "index.html").is_file()
    assert (root / "COURSE.md").read_text() == course_md   # the preview never rewrites COURSE.md
