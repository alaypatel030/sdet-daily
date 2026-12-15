# Contributing

Thanks for helping. SDET Daily is one lesson a day, from a first test to staff level, and every lesson's code must really run.

## Found a problem in a lesson?

Open an issue with the "Something is wrong in a lesson" form. Say which day, what you did and what happened.

## Changing a lesson

1. Each released day lives in `days/NNN/`:
   - `day.json`, its title, hook and what you learn
   - `README.md`, the written chapter
   - `*.spec.ts`, the lesson's code, a real Playwright test
   - `script.md`, the reel's words
   - `notes.md`, where every number in the lesson comes from
2. Run the tests and build the site:
   ```bash
   npm ci
   npx playwright install chromium
   npx playwright test
   pip install -r requirements.txt
   python3 build.py        # writes _site/; open _site/index.html
   ```
3. Open a pull request. CI runs every lesson's code and builds the site.

## Rules for lesson text

- Plain words. Write for someone in their first month of testing.
- A hook is 12 words or fewer, a "what you learn" line 18 or fewer (in `day.json`). `build.py` refuses longer ones.
- No made-up numbers. A time, a count or a version must come from a real run, noted in `notes.md`.

## Suggesting a future topic

Days are released one at a time. To ask for a topic, open an issue with the "Suggest a topic" form.
