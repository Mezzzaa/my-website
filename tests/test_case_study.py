"""Checks for the SauceDemo case study page."""

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page, expect

from pages.portfolio_page import PortfolioPage

CASE_STUDY_PATH = "/case-studies/saucedemo.html"


@pytest.mark.smoke
def test_sauce_demo_card_opens_the_case_study(portfolio: PortfolioPage) -> None:
    card = portfolio.project_card("SauceDemo: cross-browser UI suite")
    card.get_by_role("link", name="Read case study").click()

    expect(portfolio.heading).to_have_text("SauceDemo QA case study")
    expect(portfolio.page.locator("article.bug")).to_have_count(3)


@pytest.mark.smoke
def test_case_study_assets_return_200(page: Page) -> None:
    page.goto(CASE_STUDY_PATH)

    for url in PortfolioPage(page).local_assets():
        response = page.request.get(url)
        assert response.status == 200, f"{url} returned {response.status}"


@pytest.mark.a11y
def test_case_study_has_no_axe_violations(page: Page) -> None:
    page.goto(CASE_STUDY_PATH)
    results = Axe().run(page)

    assert results.violations_count == 0, results.generate_report()


@pytest.mark.responsive
@pytest.mark.parametrize("width", [390, 768, 1366])
def test_case_study_has_no_horizontal_scroll(page: Page, width: int) -> None:
    page.set_viewport_size({"width": width, "height": 844})
    page.goto(CASE_STUDY_PATH)
    overflow = page.evaluate(
        "document.documentElement.scrollWidth - document.documentElement.clientWidth"
    )

    assert overflow == 0, f"Page is {overflow}px wider than the viewport"
