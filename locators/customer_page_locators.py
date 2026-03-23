from playwright.sync_api import Page


class CustomerPageLocators:
    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def customer_name_input(page: Page):
        return page.locator("#customerName")

    @staticmethod
    def contact_method_input(page: Page):
        return page.locator("#contactMethod")

    @staticmethod
    def company_name_input(page: Page):
        return page.locator("#companyNameList")

    @staticmethod
    def query_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-primary").first

    @staticmethod
    def reset_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-default").first

    @staticmethod
    def new_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-primary").nth(1)

    @staticmethod
    def primary_buttons(page: Page):
        return page.locator("button.ant-btn.ant-btn-primary")

    @staticmethod
    def customer_tabs(page: Page):
        return page.locator(".ant-tabs-tab")

    @staticmethod
    def active_customer_tab(page: Page):
        return page.locator(".ant-tabs-tab-active")

    @staticmethod
    def table_headers(page: Page):
        return page.locator("thead th")

    @staticmethod
    def table_rows(page: Page):
        return page.locator("tbody tr")

    @staticmethod
    def first_modal(page: Page):
        return page.locator(".ant-modal")

    @staticmethod
    def modal_title(page: Page):
        return page.locator(".ant-modal .ant-modal-title")

    @staticmethod
    def modal_close_button(page: Page):
        return page.locator(".ant-modal .ant-modal-close")

    @staticmethod
    def modal_primary_button(page: Page):
        return page.locator(".ant-modal .ant-btn-primary")

    @staticmethod
    def modal_cancel_button(page: Page):
        return page.locator(".ant-modal .ant-btn-default")

    @staticmethod
    def dropdown_options(page: Page):
        return page.locator(
            ".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option"
        )

    @staticmethod
    def cascader_items(page: Page):
        return page.locator(
            ".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-cascader-menu-item"
        )

    @staticmethod
    def customer_detail_tabs(page: Page):
        return page.locator(".ant-tabs-tab")
