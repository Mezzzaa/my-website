"""Layout checks at common screen widths."""

import pytest
from playwright.sync_api import Page, expect

from pages.portfolio_page import PortfolioPage

pytestmark = pytest.mark.responsive

VIEWPORTS = {
    "mobile": {"width": 390, "height": 844},
    "tablet": {"width": 768, "height": 1024},
    "desktop": {"width": 1366, "height": 800},
}


@pytest.fixture(params=VIEWPORTS.values(), ids=VIEWPORTS.keys())
def sized_portfolio(page: Page, request: pytest.FixtureRequest) -> PortfolioPage:
    page.set_viewport_size(request.param)
    portfolio = PortfolioPage(page)
    portfolio.open()
    return portfolio


def test_no_horizontal_scroll(sized_portfolio: PortfolioPage) -> None:
    overflow = sized_portfolio.page.evaluate(
        "document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )

    assert overflow == 0, f"Page is {overflow}px wider than the viewport"


def test_nav_and_hero_visible(sized_portfolio: PortfolioPage) -> None:
    expect(sized_portfolio.nav).to_be_visible()
    expect(sized_portfolio.heading).to_be_in_viewport()
    expect(sized_portfolio.page.get_by_role("link", name="View my test projects")).to_be_visible()
