from playwright.sync_api import Page


class OrderManagementPageLocators:
    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def departure_input(page: Page):
        return page.locator('input[id="depInfo"]')

    @staticmethod
    def destination_input(page: Page):
        return page.locator('input[id="arrInfo"]')

    @staticmethod
    def customer_or_contact_input(page: Page):
        return page.locator('input[id="contactName"]')

    @staticmethod
    def order_number_input(page: Page):
        return page.locator('input[id="dingdanNo"]')

    @staticmethod
    def contact_method_input(page: Page):
        return page.locator('input[id="contactMethod"]')

    @staticmethod
    def query_form(page: Page):
        return page.locator('input[id="dingdanNo"]').locator("xpath=ancestor::form[1]").first

    @staticmethod
    def query_button(page: Page):
        return OrderManagementPageLocators.query_form(page).locator("button.ant-btn.ant-btn-primary").first

    @staticmethod
    def reset_button(page: Page):
        return OrderManagementPageLocators.query_form(page).locator("button.ant-btn").nth(1)

    @staticmethod
    def status_tabs(page: Page):
        return page.locator(".ant-tabs-nav .ant-tabs-tab")

    @staticmethod
    def active_status_tab(page: Page):
        return page.locator(".ant-tabs-nav .ant-tabs-tab-active")

    @staticmethod
    def result_list_container(page: Page):
        return page.locator(".ant-pro-list-container")

    @staticmethod
    def result_cards(page: Page):
        return page.locator(
            ".ant-pro-list-container > .ant-spin-nested-loading > .ant-spin-container > .ant-row > div"
        )

    @staticmethod
    def visible_select_options(page: Page):
        return page.locator(
            ".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option"
        )
