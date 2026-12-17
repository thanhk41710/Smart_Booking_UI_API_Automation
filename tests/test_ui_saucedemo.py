import pytest
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.ui

VALID_USER = "standard_user"
VALID_PASS = "secret_sauce"


def test_ui_login_success(page, ui_base_url):
    """UI: Login with valid credentials."""
    login_page = LoginPage(page)
    login_page.open(ui_base_url)
    login_page.login(VALID_USER, VALID_PASS)
    login_page.assert_logged_in()

    inventory_page = InventoryPage(page)
    inventory_page.assert_loaded()


@pytest.mark.parametrize(
    "username, password, expected_msg",
    [
        (VALID_USER, "wrong_password", "Username and password do not match"),
        ("locked_out_user", VALID_PASS, "Sorry, this user has been locked out"),
        ("", "", "Username is required"),
    ],
)
def test_ui_login_negative_cases(page, ui_base_url, username, password, expected_msg):
    """UI: Invalid or empty credentials show proper error feedback."""
    login_page = LoginPage(page)
    login_page.open(ui_base_url)
    login_page.login(username, password)
    login_page.assert_error_contains(expected_msg)


def test_ui_add_item_and_logout(page, ui_base_url):
    """UI: Add item to cart and logout back to login screen."""
    login_page = LoginPage(page)
    login_page.open(ui_base_url)
    login_page.login(VALID_USER, VALID_PASS)
    login_page.assert_logged_in()

    inventory_page = InventoryPage(page)
    inventory_page.add_first_item_to_cart()
    inventory_page.logout()
    login_page.login_button.wait_for(state="visible")
