import allure
from playwright.sync_api import TimeoutError

from locators.login_page_locators import LoginPageLocators
from pages.base_page import BasePage


class LoginPage(BasePage):
    AUTH_ERROR_MESSAGES = ("用户名或密码错误", "用户不存在")

    def wait_until_ready(self) -> None:
        LoginPageLocators.username_input(self.page).wait_for(state="visible", timeout=30000)
        LoginPageLocators.password_input(self.page).wait_for(state="visible", timeout=30000)
        LoginPageLocators.submit_button(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(LoginPageLocators.page_shell(self.page), "login page shell")
        self.wait_visible(LoginPageLocators.username_input(self.page), "username input")
        self.wait_visible(LoginPageLocators.password_input(self.page), "password input")
        self.wait_visible(LoginPageLocators.submit_button(self.page), "login submit button")

    def fill_username(self, username: str) -> None:
        self.fill(LoginPageLocators.username_input(self.page), username, "username")

    def fill_password(self, password: str) -> None:
        self.fill(LoginPageLocators.password_input(self.page), password, "password")

    def submit_login(self) -> None:
        self.click(LoginPageLocators.submit_button(self.page), "login submit button")

    def login(self, username: str, password: str) -> None:
        with allure.step("Submit login credentials"):
            self.wait_until_ready()
            self.fill_username(username)
            self.fill_password(password)
            self.submit_login()

    def wait_for_login_success(self) -> None:
        self.page.wait_for_function(
            """
            () => {
                const hash = window.location.hash || '';
                const hasSidebar = !!document.querySelector('aside .ant-menu');
                const hasWelcomeUser = (document.body?.innerText || '').includes('欢迎！管理员');
                return (hash.startsWith('#/pc/') && !hash.includes('/pc/user/login')) || hasSidebar || hasWelcomeUser;
            }
            """,
            timeout=30000,
        )

    def wait_for_login_error(self) -> None:
        for attempt in range(2):
            try:
                self.page.wait_for_function(
                    """
                    (messages) => {
                        const bodyText = document.body?.innerText || '';
                        return messages.some((message) => bodyText.includes(message));
                    }
                    """,
                    arg=list(self.AUTH_ERROR_MESSAGES),
                    timeout=15000,
                )
                return
            except TimeoutError:
                if attempt == 1:
                    raise
                self.submit_login()

    def wait_for_validation_messages(self, expected_count: int = 1) -> None:
        self.page.wait_for_function(
            "count => document.querySelectorAll('.ant-form-item-explain-error').length >= count",
            arg=expected_count,
            timeout=5000,
        )

    def validation_messages(self) -> list[str]:
        messages = LoginPageLocators.validation_messages(self.page)
        return [
            messages.nth(index).inner_text().strip()
            for index in range(messages.count())
            if messages.nth(index).inner_text().strip()
        ]

    def login_error_message(self) -> str:
        alert_locator = LoginPageLocators.login_error_alert(self.page)
        alert_messages = [
            alert_locator.nth(index).inner_text().strip()
            for index in range(alert_locator.count())
            if alert_locator.nth(index).inner_text().strip()
        ]

        for expected_message in self.AUTH_ERROR_MESSAGES:
            if expected_message in alert_messages:
                return expected_message

        body_text = self.page.locator("body").inner_text()
        for expected_message in self.AUTH_ERROR_MESSAGES:
            if expected_message in body_text:
                return expected_message

        return alert_messages[-1] if alert_messages else ""

    def is_on_login_page(self) -> bool:
        return "/pc/user/login" in self.current_url()

    def is_logged_in(self) -> bool:
        return "#/pc/" in self.current_url() and "#/pc/user/login" not in self.current_url()
