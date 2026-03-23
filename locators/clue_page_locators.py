from playwright.sync_api import Page


class CluePageLocators:
    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def contact_name_input(page: Page):
        return page.locator("#name")

    @staticmethod
    def update_by_input(page: Page):
        return page.locator("#updateBy")

    @staticmethod
    def source_search_input(page: Page):
        return page.locator("#channelName")

    @staticmethod
    def office_search_input(page: Page):
        return page.locator("#orgId")

    @staticmethod
    def query_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-primary")

    @staticmethod
    def reset_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-default")

    @staticmethod
    def status_tabs(page: Page):
        return page.locator(".ant-tabs-tab")

    @staticmethod
    def active_status_tab(page: Page):
        return page.locator(".ant-tabs-tab-active")

    @staticmethod
    def table_headers(page: Page):
        return page.locator("thead th")

    @staticmethod
    def table_rows(page: Page):
        return page.locator("tbody tr")

    @staticmethod
    def row_action_links(page: Page):
        return page.locator("tbody tr a")

    @staticmethod
    def first_drawer(page: Page):
        return page.locator(".ant-drawer")

    @staticmethod
    def first_modal(page: Page):
        return page.locator(".ant-modal")

    @staticmethod
    def drawer_descriptions(page: Page):
        return page.locator(".ant-drawer .ant-descriptions")

    @staticmethod
    def modal_title(page: Page):
        return page.locator(".ant-modal-title")

    @staticmethod
    def dropdown_options(page: Page):
        return page.locator(
            ".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option"
        )

    @staticmethod
    def modal_primary_button(page: Page):
        return page.locator(".ant-modal .ant-btn-primary")
