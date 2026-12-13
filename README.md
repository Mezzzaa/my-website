# my-website

[![Site Tests](https://github.com/Mezzzaa/my-website/actions/workflows/tests.yml/badge.svg)](https://github.com/Mezzzaa/my-website/actions/workflows/tests.yml)

Personal portfolio of **Mirza Rohaizad**, Junior QA Automation Engineer.
Live site: https://mezzzaa.github.io/my-website/

Plain HTML and CSS, hosted on GitHub Pages, with its own automated test suite.

## Running the tests

The site is tested with **Playwright + pytest**. The tests start a local web server,
so they check your local files before anything is published.

```bash
uv sync                                # install test dependencies
uv run playwright install chromium     # first time only
uv run pytest                          # run everything
uv run pytest -m "not external"        # skip checks that need internet
uv run pytest -m a11y                  # only accessibility checks
```

An HTML report is written to `reports/report.html`. Failed tests also save a
Playwright trace in `test-results/` (open it with `uv run playwright show-trace <file>`).

| Marker       | What it checks                                                        |
| ------------ | --------------------------------------------------------------------- |
| `smoke`      | Page loads with no console errors, key content, nav, project links    |
| `a11y`       | axe-core scan, image alt text, heading order, skip link via keyboard  |
| `responsive` | No horizontal scroll and hero visible at 390, 768 and 1366 px widths  |
| `external`   | Every external link responds (LinkedIn skipped: it blocks bots)       |

## Continuous integration

`.github/workflows/tests.yml` runs on every push and pull request to `main`:

1. **Lint & Format:** `ruff check` and `ruff format --check`
2. **Playwright tests:** everything except `external`, then uploads the HTML report
   (and traces if something failed) as build artifacts

External links are checked in a separate job every Monday and on manual runs, so an outage
on another website can't block a pull request.
