"""Accessibility checks: automated axe-core scan plus a few manual-style checks."""

import re

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import expect

from pages.portfolio_page import PortfolioPage

pytestmark = pytest.mark.a11y


def test_no_axe_violations(portfolio: PortfolioPage) -> None:
    results = Axe().run(portfolio.page)

    assert results.violations_count == 0, results.generate_report()


def test_every_image_has_alt_text(portfolio: PortfolioPage) -> None:
    images = portfolio.page.locator("img")
    expect(images.first).to_be_attached()

    for i in range(images.count()):
        alt = images.nth(i).get_attribute("alt")
        assert alt and alt.strip(), f"Image #{i} ({images.nth(i).get_attribute('src')}) has no alt"


def test_single_h1_and_no_skipped_heading_levels(portfolio: PortfolioPage) -> None:
    levels = portfolio.page.locator("h1, h2, h3, h4, h5, h6").evaluate_all(
        "els => els.map(el => Number(el.tagName[1]))"
    )

    assert levels.count(1) == 1, f"Expected exactly one h1, got {levels.count(1)}"
    for previous, current in zip(levels, levels[1:], strict=False):
        assert current <= previous + 1, f"Heading jumps from h{previous} to h{current}"


def test_skip_link_is_first_tab_stop_and_moves_focus_to_main(portfolio: PortfolioPage) -> None:
    page = portfolio.page

    page.keyboard.press("Tab")
    expect(portfolio.skip_link).to_be_focused()
    expect(portfolio.skip_link).to_be_in_viewport()

    page.keyboard.press("Enter")
    expect(page).to_have_url(re.compile(r"#main$"))
