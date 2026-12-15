<p align="center"><img src="brand/profile-glass.png" alt="SDET Daily" width="120"></p>

<h1 align="center">SDET Daily</h1>

<p align="center">Learn Playwright with TypeScript, one test a day.<br>365 short lessons, from your first test to staff level.</p>

<p align="center">
  <a href="https://github.com/alaypatel030/sdet-daily/actions/workflows/pages.yml"><img alt="Publish site" src="https://github.com/alaypatel030/sdet-daily/actions/workflows/pages.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="Code: MIT" src="https://img.shields.io/badge/code-MIT-white"></a>
  <a href="LICENSE-content"><img alt="Lessons: CC BY 4.0" src="https://img.shields.io/badge/lessons-CC%20BY%204.0-white"></a>
</p>

<p align="center">
  <a href="https://alaypatel030.github.io/sdet-daily/">Website</a> ·
  <a href="https://www.youtube.com/@SDETDaily">YouTube</a> ·
  <a href="https://www.instagram.com/sdet.daily/">Instagram</a> ·
  <a href="https://www.tiktok.com/@sdet.daily">TikTok</a>
</p>

---

## How it works

Every day there is one short reel, one written chapter and one piece of code that really runs.

1. **Watch the reel.** Under a minute, one idea, shown in real code.
2. **Read the chapter.** The same idea in plain words, in `days/NNN/README.md` and on the website.
3. **Run it yourself.** Every lesson's code is a Playwright test in this repo, and CI runs all of them before the site updates.

## Start

| Level | Days | You will be able to |
|---|---|---|
| Fresher | 1 to 89 | write and run your first tests |
| Junior | 90 to 172 | write tests a team can keep working on |
| Mid-level | 173 to 253 | make tests fast, stable and trusted |
| Senior | 254 to 312 | design the framework and the test plan |
| Staff | 313 to 365 | lead testing across teams |

Every day released so far is in [COURSE.md](COURSE.md). Start with [day 1](days/001/README.md). A new day lands every day.

## Run the lessons

```bash
git clone https://github.com/alaypatel030/sdet-daily.git
cd sdet-daily
npm ci
npx playwright install chromium
npx playwright test
```

## Repo layout

```
days/NNN/             one released day: day.json, README.md (the chapter), *.spec.ts (tested code), notes.md
levels.json           the five levels and their day ranges
build.py              builds the website into _site/ and writes COURSE.md
site/                 the website's styles
.github/workflows/    ci.yml (tests on every pull request), pages.yml (tests, builds and publishes on main)
```

## Contribute

Found a mistake or want a topic? See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licences

Code: [MIT](LICENSE). Lesson text: [CC BY 4.0](LICENSE-content). Fonts: SIL Open Font License 1.1.
The reels use an AI voice; the code is real and tested.
Playwright is a trademark of Microsoft. SDET Daily is independent and not affiliated with Microsoft.
