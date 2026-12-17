from datetime import date, timedelta
import os
from pathlib import Path
import pytest
import requests
from playwright.sync_api import sync_playwright

API_BASE_URL = "https://restful-booker.herokuapp.com"
UI_BASE_URL = "https://www.saucedemo.com"
IS_CI = os.getenv("CI") == "true" or os.getenv("GITHUB_ACTIONS") == "true"


@pytest.fixture(scope="session")
def api_base_url():
    return API_BASE_URL


@pytest.fixture(scope="session")
def ui_base_url():
    return UI_BASE_URL


@pytest.fixture(scope="session")
def api_session():
    session = requests.Session()
    session.headers.update({
        "Accept": "application/json",
        "Content-Type": "application/json",
    })
    yield session
    session.close()


@pytest.fixture(scope="session")
def api_token(api_base_url, api_session):
    response = api_session.post(
        f"{api_base_url}/auth",
        json={"username": "admin", "password": "password123"},
        timeout=25,
    )
    response.raise_for_status()
    token = response.json().get("token")
    if not token:
        pytest.fail(f"API auth did not return a token: {response.text}")
    return token


@pytest.fixture
def booking_payload():
    checkin = date.today() + timedelta(days=14)
    checkout = checkin + timedelta(days=4)
    return {
        "firstname": "QA",
        "lastname": "Automation",
        "totalprice": 225,
        "depositpaid": True,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": checkout.isoformat(),
        },
        "additionalneeds": "Breakfast",
    }


@pytest.fixture(scope="session")
def edge_browser():
    with sync_playwright() as playwright:
        launch_kwargs = {
            "headless": IS_CI,
            "args": [] if IS_CI else ["--start-maximized"],
        }
        if not IS_CI:
            launch_kwargs["channel"] = "msedge"
        browser = playwright.chromium.launch(**launch_kwargs)
        yield browser
        browser.close()


@pytest.fixture
def page(edge_browser, request):
    context = edge_browser.new_context(
        viewport={"width": 1440, "height": 900},
        ignore_https_errors=False,
    )
    pg = context.new_page()
    yield pg

    report = getattr(request.node, "rep_call", None)
    if report and report.failed:
        screenshot_dir = Path("screenshots")
        screenshot_dir.mkdir(exist_ok=True)
        safe_name = "".join(
            ch if ch.isalnum() or ch in "-_" else "_"
            for ch in request.node.name
        )
        filepath = screenshot_dir / f"{safe_name}.png"
        try:
            pg.screenshot(path=str(filepath), full_page=True)
            request.node.user_properties.append(
                ("screenshot", str(filepath).replace("\\", "/"))
            )
        except Exception:
            pass
    context.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)