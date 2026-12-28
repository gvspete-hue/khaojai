#!/usr/bin/env python3
"""Capture KhaoJai UI screenshots with Playwright against a local mock server.

Usage (from projects/khaojai/):

    python scripts/take_screenshots.py

Starts `uvicorn app.main:app` in mock mode on a free port, drives the page
with sample documents in English and Korean, saves PNGs to screenshots/,
then stops the server.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "screenshots"


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_health(base: str, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(base + "/api/health", timeout=2) as resp:
                if resp.status == 200:
                    return
        except Exception:
            time.sleep(0.2)
    raise TimeoutError("server did not start")


def wait_result(page, badge: str) -> None:
    page.wait_for_selector(".rc-footer", timeout=20000)
    page.wait_for_function(
        "(b) => { const el = document.querySelector('.doc-badge'); return el && el.textContent.includes(b); }",
        arg=badge,
        timeout=20000,
    )
    page.wait_for_timeout(500)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    env = {**os.environ, "KHAOJAI_PROVIDER": "mock", "KHAOJAI_RATE_LIMIT_PER_HOUR": "1000"}
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_health(base)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            context = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
            page = context.new_page()
            errors: list[str] = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto(base + "/web/", wait_until="networkidle")
            page.wait_for_timeout(400)
            page.screenshot(path=str(OUT / "01-landing.png"))

            # 1) 90-day receipt, English
            page.click('.chip.sample[data-sample="90day"]')
            wait_result(page, "90-day")
            page.locator("#resultCard").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / "02-result-90day-en.png"))
            page.screenshot(path=str(OUT / "03-result-90day-en-full.png"), full_page=True)

            # 2) MEA bill — shows the deterministic B.E. → C.E. date correction
            page.click('.chip.sample[data-sample="mea"]')
            wait_result(page, "Electricity")
            page.locator("#resultCard").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / "04-result-mea-correction-en.png"))

            # 3) Korean + school invoice — verification corrections applied
            page.click('.lang-switch button[data-lang="ko"]')
            page.wait_for_timeout(200)
            page.click('.chip.sample[data-sample="school"]')
            wait_result(page, "학비")
            page.locator("#resultCard").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / "05-result-school-ko.png"))

            # save to desk, add another, then capture the desk
            page.click(".rc-footer .btn.primary")
            page.wait_for_timeout(200)
            page.click('.chip.sample[data-sample="90day"]')
            wait_result(page, "90일")
            page.click(".rc-footer .btn.primary")
            page.wait_for_timeout(200)
            page.locator("#deskSection").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / "06-desk-ko.png"))

            # hero with Korean UI
            page.click('.lang-switch button[data-lang="en"]')
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / "07-landing-after-analysis.png"))

            # mobile
            mobile = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True)
            mpage = mobile.new_page()
            mpage.on("pageerror", lambda exc: errors.append(str(exc)))
            mpage.goto(base + "/web/", wait_until="networkidle")
            mpage.wait_for_timeout(300)
            mpage.screenshot(path=str(OUT / "08-mobile-landing.png"))
            mpage.click('.chip.sample[data-sample="90day"]')
            mpage.wait_for_selector(".rc-footer", timeout=20000)
            mpage.wait_for_function(
                "(b) => { const el = document.querySelector('.doc-badge'); return el && el.textContent.includes(b); }",
                arg="90-day",
                timeout=20000,
            )
            mpage.wait_for_timeout(500)
            mpage.locator("#resultCard").scroll_into_view_if_needed()
            mpage.wait_for_timeout(300)
            mpage.screenshot(path=str(OUT / "09-mobile-result.png"))
            mobile.close()

            if errors:
                print("PAGE ERRORS:", errors)
            else:
                print("no page errors")
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
    print("screenshots in", OUT)


if __name__ == "__main__":
    main()
