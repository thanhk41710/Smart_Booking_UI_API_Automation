import re
from playwright.sync_api import Page, expect


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.username_input = page.locator('[data-test="username"]')
        self.password_input = page.locator('[data-test="password"]')
        self.login_button = page.locator('[data-test="login-button"]')
        self.error_banner = page.locator('[data-test="error"]')

    def open(self, base_url: str) -> None:
        self.page.goto(base_url, wait_until="domcontentloaded", timeout=45000)

    def login(self, username: str, password: str) -> None:
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()

    def assert_logged_in(self) -> None:
        expect(self.page).to_have_url(re.compile(r".*inventory\.html.*"))
        expect(self.page.locator(".inventory_list")).to_be_visible()

    def assert_error_contains(self, expected_text: str) -> None:
        expect(self.error_banner).to_be_visible()
        expect(self.error_banner).to_contain_text(expected_text)
