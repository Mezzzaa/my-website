"""Page object for the single-page portfolio site.

Holds locators and actions only. Assertions live in the tests.
"""

from playwright.sync_api import Locator, Page

SECTION_IDS = ("about", "skills", "projects", "experience", "contact")


class PortfolioPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.skip_link = page.get_by_role("link", name="Skip to content")
        self.main = page.get_by_role("main")
        self.nav = page.get_by_role("navigation", name="Main")
        self.heading = page.get_by_role("heading", level=1)
        self.project_cards = page.locator("#projects article.project")
        self.email_link = page.get_by_role("link", name="Email me")
        self.resume_link = page.get_by_role("link", name="Resume (PDF)")

    def open(self) -> None:
        self.page.goto("/")

    def nav_link(self, name: str) -> Locator:
        return self.nav.get_by_role("link", name=name, exact=True)

    def section(self, section_id: str) -> Locator:
        return self.page.locator(f"section#{section_id}")

    def project_card(self, title: str) -> Locator:
        return self.project_cards.filter(has=self.page.get_by_role("heading", name=title))

    def external_links(self) -> list[str]:
        """Every unique http(s) link on the page."""
        hrefs = self.page.locator("a[href^='http']").evaluate_all("links => links.map(a => a.href)")
        return sorted(set(hrefs))

    def local_assets(self) -> list[str]:
        """Every same-site stylesheet, icon and image URL the page references."""
        return self.page.evaluate(
            """() => {
                const urls = [
                    ...[...document.querySelectorAll('link[rel=stylesheet], link[rel=icon]')]
                        .map(l => l.href),
                    ...[...document.images].map(img => img.src),
                ];
                return [...new Set(urls)].filter(u => u.startsWith(location.origin));
            }"""
        )
