"""Smoke checks: the page loads cleanly and shows the right QA-focused content."""

import re

import pytest
from playwright.sync_api import Page, expect

from pages.portfolio_page import SECTION_IDS, PortfolioPage

pytestmark = pytest.mark.smoke


def test_page_loads_without_console_errors_or_failed_requests(page: Page) -> None:
    errors: list[str] = []
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("requestfailed", lambda req: errors.append(f"request failed: {req.url}"))

    PortfolioPage(page).open()
    page.wait_for_load_state("networkidle")

    assert errors == [], f"Unexpected errors on load: {errors}"


def test_title_and_hero_target_qa_automation(portfolio: PortfolioPage) -> None:
    expect(portfolio.page).to_have_title(re.compile("QA Automation"))
    expect(portfolio.heading).to_have_text("Mirza Rohaizad")
    expect(portfolio.page.get_by_text("Junior QA Automation Engineer", exact=True)).to_be_visible()


def test_local_assets_return_200(portfolio: PortfolioPage) -> None:
    for url in portfolio.local_assets():
        response = portfolio.page.request.get(url)
        assert response.status == 200, f"{url} returned {response.status}"


@pytest.mark.parametrize("section_id", SECTION_IDS)
def test_nav_link_scrolls_to_its_section(portfolio: PortfolioPage, section_id: str) -> None:
    portfolio.nav_link(section_id.capitalize()).click()

    expect(portfolio.page).to_have_url(re.compile(f"#{section_id}$"))
    expect(portfolio.section(section_id)).to_be_in_viewport()


@pytest.mark.parametrize(
    ("title", "repo"),
    [
        ("AutomationExercise: API + UI hybrid suite", "automationexercise-api-ui-automation"),
        ("SauceDemo: cross-browser UI suite", "saucedemo-ui-automation"),
        ("Exam marking: UI, API and SQL suite", "exam-marking-test-automation"),
    ],
)
def test_project_card_links_to_repo_and_ci(portfolio: PortfolioPage, title: str, repo: str) -> None:
    card = portfolio.project_card(title)

    expect(card).to_have_count(1)
    expect(card.get_by_role("link", name="View code")).to_have_attribute(
        "href", f"https://github.com/Mezzzaa/{repo}"
    )
    expect(card.get_by_role("link", name="CI runs")).to_have_attribute(
        "href", re.compile(f"^https://github.com/Mezzzaa/{repo}/actions/workflows/")
    )
    expect(card.get_by_role("img", name=re.compile("CI status"))).to_have_attribute(
        "src", re.compile(r"badge\.svg$")
    )


def test_contact_email_link(portfolio: PortfolioPage) -> None:
    expect(portfolio.email_link).to_have_attribute("href", "mailto:mirzarohaizad@gmail.com")


def test_resume_link_opens_a_pdf(portfolio: PortfolioPage) -> None:
    expect(portfolio.resume_link).to_be_visible()

    href = portfolio.resume_link.evaluate("link => link.href")
    response = portfolio.page.request.get(href)

    assert response.status == 200, f"{href} returned {response.status}"
    assert response.body().startswith(b"%PDF"), f"{href} is not a PDF"
