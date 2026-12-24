
import re
import allure
import pytest

from playwright.sync_api import Page, expect
from allure_commons.types import AttachmentType


# ==========================================
# REUSABLE REPORTING METHOD
# ==========================================

def execute_step(page, step_name, action):

    with allure.step(step_name):
        try:
            action()

            allure.attach(
                f"PASS: {step_name}",
                name="Execution Details",
                attachment_type=AttachmentType.TEXT
            )

        except Exception as error:

            allure.attach(
                str(error),
                name="Failure Error",
                attachment_type=AttachmentType.TEXT
            )

            try:
                allure.attach(
                    page.screenshot(full_page=True),
                    name="Failure Screenshot",
                    attachment_type=AttachmentType.PNG
                )
            except Exception:
                pass

            raise


# ==========================================
# TEST CASE
# ==========================================

@allure.feature("SauceDemo Application")
@allure.story("Login Functionality")
@allure.title("Verify successful login")
@allure.severity(allure.severity_level.CRITICAL)

def test_saucedemo_login(page: Page):

    execute_step(
        page,
        "Open SauceDemo Application",
        lambda: page.goto("https://www.saucedemo.com/")
    )

    execute_step(
        page,
        "Verify Application Title",
        lambda: expect(page).to_have_title(
            re.compile("Swag Labs")
        )
    )

    execute_step(
        page,
        "Enter Username",
        lambda: page.fill("#user-name", "standard_user")
    )

    execute_step(
        page,
        "Enter Password",
        lambda: page.fill("#password", "secret_sauce")
    )

    execute_step(
        page,
        "Click Login Button",
        lambda: page.click("#login-button")
    )

    execute_step(
        page,
        "Verify Successful Login",
        lambda: expect(page).to_have_url(
            re.compile("inventory.html")
        )
    )

    execute_step(
        page,
        "Verify Inventory Page",
        lambda: expect(
            page.locator(".inventory_list")
        ).to_be_visible()
    )


# ==========================================
# AUTOMATIC FAILURE SCREENSHOT
# ==========================================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:

        page = item.funcargs.get("page")

        if page:
            try:
                allure.attach(
                    page.screenshot(full_page=True),
                    name="Final Failure Screenshot",
                    attachment_type=AttachmentType.PNG
                )
            except Exception:
                pass


# ==========================================
# EXECUTION
# ==========================================

if __name__ == "__main__":

    pytest.main([
        __file__,
        "-v",
        "-s",
        "--alluredir=allure-results",
        "--clean-alluredir"
    ])
