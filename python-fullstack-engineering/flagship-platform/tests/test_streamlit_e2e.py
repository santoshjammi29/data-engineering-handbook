"""Headless Playwright E2E smoke test for the Streamlit Flagship Control Centre.

Marked `@pytest.mark.e2e` and skipped unless `--run-e2e` or `BDEIP_RUN_E2E=1` is set
(e.g. in CI after `playwright install chromium`).
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

TRACK_ROOT = Path(__file__).resolve().parents[2]
STREAMLIT_APP = TRACK_ROOT / "flagship-platform" / "apps" / "frontend" / "app.py"


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.mark.e2e
@pytest.mark.skipif(
    os.getenv("BDEIP_RUN_E2E", "0") != "1",
    reason="Set BDEIP_RUN_E2E=1 with Chromium installed to run Playwright Streamlit E2E",
)
def test_streamlit_control_centre_e2e_smoke() -> None:
    from playwright.sync_api import sync_playwright

    port = _free_port()
    url = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(STREAMLIT_APP),
            "--server.port",
            str(port),
            "--server.headless",
            "true",
            "--browser.gatherUsageStats",
            "false",
        ],
        cwd=str(TRACK_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        ready = False
        for _ in range(40):
            try:
                resp = httpx.get(f"{url}/_stcore/health", timeout=1.0)
                if resp.status_code == 200:
                    ready = True
                    break
            except httpx.HTTPError:
                pass
            time.sleep(0.5)
        assert ready, "Streamlit server failed to become healthy within 20s"

        with sync_playwright() as p:
            chrome_app = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
            launch_kwargs: dict[str, object] = {"headless": True}
            if chrome_app.exists() and os.getenv("GITHUB_ACTIONS") != "true":
                launch_kwargs["executable_path"] = str(chrome_app)
            browser = p.chromium.launch(**launch_kwargs)  # type: ignore[arg-type]
            page = browser.new_page()
            page_errors: list[str] = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))

            page.goto(url, wait_until="networkidle", timeout=30000)
            page.wait_for_selector("text=BDEIP Control Centre", timeout=20000)
            page.wait_for_selector("text=01. Platform Overview", timeout=20000)
            page.wait_for_selector("text=Audit Chain Valid", timeout=20000)

            # Navigate to Module 19 (Governed AI Assistant) via sidebar radio
            page.get_by_text("19. Governed AI Assistant").click()
            page.wait_for_selector("h1:has-text('19. Governed AI Assistant')", timeout=15000)

            # Basic landmark / heading accessibility check
            assert page.locator("h1").count() >= 1
            assert not page_errors, f"Uncaught browser errors: {page_errors}"
            browser.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
