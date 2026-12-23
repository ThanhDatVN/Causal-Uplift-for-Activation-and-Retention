"""Verify frozen confirmation results render in the read-only research console."""

from __future__ import annotations

import argparse
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8050")
    parser.add_argument("--channel", default=None)
    parser.add_argument("--output", type=Path, default=Path("reports/v4/browser_smoke/console.png"))
    args = parser.parse_args()
    deadline = time.monotonic() + 30
    while True:
        try:
            with urllib.request.urlopen(args.base_url, timeout=1) as response:
                if response.status == 200:
                    break
        except (OSError, TimeoutError):
            if time.monotonic() >= deadline:
                raise RuntimeError(
                    "Research console did not become ready within 30 seconds"
                ) from None
            time.sleep(0.25)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True, channel=args.channel)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(args.base_url + "/#cross-domain", wait_until="domcontentloaded")
        host = page.locator("#criteo-fixed-table")
        expect(host.locator("tbody tr")).to_have_count(2, timeout=30000)
        expect(host).to_contain_text("Criteo expanded R/X")
        expect(host.get_by_text("NO_PROMOTION", exact=True)).to_have_count(2)
        expect(host).to_contain_text("+0.027")
        expect(page.locator("#cd-table tbody tr")).to_have_count(8)
        expect(page.locator("#cd-caption")).to_contain_text("3 outer development folds")
        page.wait_for_load_state("networkidle")
        expect(page.locator("section .error")).to_have_count(0)
        assert page.get_by_text("Sample-Size Scaling Law", exact=False).count() == 0
        assert not errors, errors
        host.scroll_into_view_if_needed()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        host.screenshot(path=str(args.output))
        browser.close()
    print(
        "Research console: two frozen studies, intervals and decisions rendered; no JavaScript errors"
    )


if __name__ == "__main__":
    main()
