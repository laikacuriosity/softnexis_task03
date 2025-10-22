# src/playwright_helper.py
# Optional helper that launches Playwright and returns page HTML.
# Requires `playwright` and `playwright install` done.
from playwright.sync_api import sync_playwright
import random

def fetch_with_playwright(url: str, proxy: str = None, timeout: int = 30000):
    """
    proxy: like "http://ip:port" or None
    it returns HTML string
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context_args = {
            "viewport": {"width": random.choice([1200, 1366, 1440]), "height": random.choice([700, 768, 900])},
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/117.0"
        }
        if proxy:
            context_args["proxy"] = {"server": proxy}
        context = browser.new_context(**context_args)
        page = context.new_page()
        page.goto(url, wait_until="networkidle", timeout=timeout)
        html = page.content()
        browser.close()
        return html
