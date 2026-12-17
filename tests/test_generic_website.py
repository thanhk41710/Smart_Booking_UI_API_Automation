import os
from urllib.parse import urljoin, urlparse
import requests
from playwright.sync_api import sync_playwright

TARGET_URL = os.getenv("TARGET_URL", "https://example.com")
MAX_LINKS_TO_CHECK = int(os.getenv("MAX_LINKS_TO_CHECK", "15"))
IS_CI = os.getenv("CI") == "true" or os.getenv("GITHUB_ACTIONS") == "true"


def _launch_browser(p):
    kwargs = {"headless": IS_CI}
    if not IS_CI:
        kwargs["channel"] = "msedge"
    return p.chromium.launch(**kwargs)


def test_generic_page_loads_and_no_console_errors():
    console_errors = []
    page_errors = []

    with sync_playwright() as p:
        browser = _launch_browser(p)
        context = browser.new_context(viewport={"width": 1366, "height": 768})
        page = context.new_page()

        page.on(
            "console",
            lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
        )
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        response = page.goto(TARGET_URL, wait_until="domcontentloaded", timeout=20000)
        assert response is not None, "Không nhận được phản hồi HTTP từ trang."
        assert response.status < 400, f"HTTP status lỗi: {response.status}"
        assert page.title().strip() != "", "Trang không có tiêu đề (title)."

        body_text = page.locator("body").inner_text().strip()
        assert len(body_text) > 0, "Nội dung trang trống."

        os.makedirs("screenshots", exist_ok=True)
        page.screenshot(path="screenshots/generic_check.png", full_page=True)

        browser.close()

    assert not console_errors, f"Lỗi Console: {console_errors}"
    assert not page_errors, f"Lỗi PageError: {page_errors}"


def test_generic_broken_links_sample():
    with sync_playwright() as p:
        browser = _launch_browser(p)
        page = browser.new_page()
        page.goto(TARGET_URL, wait_until="domcontentloaded", timeout=20000)

        hrefs = page.eval_on_selector_all(
            "a[href]",
            "els => els.map(e => e.getAttribute('href')).filter(Boolean)",
        )
        browser.close()

    checked = set()
    broken = []

    for href in hrefs:
        if href.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue

        full_url = urljoin(TARGET_URL, href)
        parsed = urlparse(full_url)
        if parsed.scheme not in ("http", "https") or full_url in checked:
            continue

        checked.add(full_url)
        if len(checked) > MAX_LINKS_TO_CHECK:
            break

        try:
            resp = requests.head(full_url, allow_redirects=True, timeout=8)
            if resp.status_code in (405, 403):
                resp = requests.get(full_url, allow_redirects=True, timeout=8)
            if resp.status_code >= 400:
                broken.append((full_url, resp.status_code))
        except requests.RequestException as exc:
            broken.append((full_url, str(exc)))

    assert not broken, f"Phát hiện liên kết lỗi: {broken}"