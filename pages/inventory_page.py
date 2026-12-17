from playwright.sync_api import Page, expect


class InventoryPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator(".title")
        self.items = page.locator(".inventory_item")
        self.cart_badge = page.locator(".shopping_cart_badge")
        self.menu_button = page.locator("#react-burger-menu-btn")
        self.logout_link = page.locator("#logout_sidebar_link")

    def assert_loaded(self) -> None:
        expect(self.title).to_have_text("Products")
        expect(self.items.first).to_be_visible()

    def add_first_item_to_cart(self) -> None:
        self.items.first.locator("button").click()
        expect(self.cart_badge).to_have_text("1")

    def logout(self) -> None:
        self.menu_button.click()
        self.logout_link.click()
