"""Checks the picture that WhatsApp and LinkedIn show when a page is shared."""

import pytest
from playwright.sync_api import Page

LIVE_SITE = "https://mezzzaa.github.io/my-website"


@pytest.mark.smoke
@pytest.mark.parametrize("path", ["/", "/case-studies/saucedemo.html"])
def test_link_preview_image_exists(page: Page, path: str) -> None:
    page.goto(path)
    image_url = page.locator("meta[property='og:image']").get_attribute("content")

    assert image_url and image_url.startswith(LIVE_SITE)
    # Check the local copy, so a missing file is caught before it is published.
    response = page.request.get(image_url.removeprefix(LIVE_SITE))
    assert response.status == 200, f"{image_url} returned {response.status}"
