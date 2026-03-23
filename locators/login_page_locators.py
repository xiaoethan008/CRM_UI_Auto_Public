from playwright.sync_api import Page


class LoginPageLocators:
    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def username_input(page: Page):
        return page.locator("#username")

    @staticmethod
    def password_input(page: Page):
        return page.locator("#passwd")

    @staticmethod
    def submit_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-primary.ant-btn-lg")

    @staticmethod
    def validation_messages(page: Page):
        return page.locator(".ant-form-item-explain-error")

    @staticmethod
    def login_error_alert(page: Page):
        return page.locator(".ant-alert[role='alert'] .ant-alert-message")
