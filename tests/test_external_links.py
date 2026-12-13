"""Checks every external link still works. Needs internet, so it has its own marker.

Run only these:      uv run pytest -m external
Skip them offline:   uv run pytest -m "not external"
"""

import pytest
from playwright.sync_api import APIRequestContext, Error, Playwright

from pages.portfolio_page import PortfolioPage

pytestmark = pytest.mark.external

# LinkedIn answers automated requests with HTTP 999, even for valid profiles.
UNCHECKABLE_HOSTS = ("linkedin.com",)


@pytest.fixture(scope="module")
def http(playwright: Playwright):
    context = playwright.request.new_context(
        extra_http_headers={"User-Agent": "Mozilla/5.0 (portfolio link check)"}
    )
    yield context
    context.dispose()


def test_external_links_respond(portfolio: PortfolioPage, http: APIRequestContext) -> None:
    broken: list[str] = []

    for url in portfolio.external_links():
        if any(host in url for host in UNCHECKABLE_HOSTS):
            continue
        try:
            response = http.get(url, max_redirects=5, timeout=15_000)
        except Error as exc:  # DNS failure, timeout, refused connection...
            broken.append(f"ERROR {url} ({exc.message.splitlines()[0]})")
            continue
        if response.status >= 400:
            broken.append(f"{response.status} {url}")

    assert broken == [], "Broken links:\n" + "\n".join(broken)
