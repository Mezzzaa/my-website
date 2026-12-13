"""Shared fixtures: serve the site locally and point Playwright at it."""

import functools
import http.server
import socketserver
import threading
from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Page

from pages.portfolio_page import PortfolioPage

SITE_ROOT = Path(__file__).parent


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        pass  # keep pytest output clean


@pytest.fixture(scope="session")
def base_url() -> Iterator[str]:
    """Serve the repo root on a free local port for the whole test session.

    Overrides pytest-base-url's fixture, so page.goto("/") opens the local copy.
    Testing the local files (not the live GitHub Pages URL) means a PR is
    checked before it is published.
    """
    handler = functools.partial(_QuietHandler, directory=str(SITE_ROOT))
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as server:
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        yield f"http://127.0.0.1:{port}"
        server.shutdown()


@pytest.fixture
def portfolio(page: Page) -> PortfolioPage:
    """The home page, already opened."""
    portfolio = PortfolioPage(page)
    portfolio.open()
    return portfolio
