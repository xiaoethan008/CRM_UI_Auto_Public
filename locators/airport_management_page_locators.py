from playwright.sync_api import Page


class AirportManagementPageLocators:
    PAGE_HASH = "#/pc/basic/cityList"

    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def content(page: Page):
        return page.locator(".ka-content").first

    @staticmethod
    def query_tabs(page: Page):
        return page.locator(".ant-tabs-tab")

    @staticmethod
    def active_query_tab(page: Page):
        return page.locator(".ant-tabs-tab-active")

    @staticmethod
    def exact_search_tab(page: Page):
        return AirportManagementPageLocators.query_tabs(page).nth(1)

    @staticmethod
    def city_name_input(page: Page):
        return page.locator('input[id="cityName"]').first

    @staticmethod
    def airport_name_input(page: Page):
        return page.locator('input[id="airportName"]').first

    @staticmethod
    def icao_code_input(page: Page):
        return page.locator('input[id="icaoCode"]').first

    @staticmethod
    def iata_code_input(page: Page):
        return page.locator('input[id="iataCode"]').first

    @staticmethod
    def search_button(page: Page):
        return page.locator(
            '.ant-tabs-tabpane-active button.ant-btn.ant-btn-primary'
        ).first

    @staticmethod
    def table_headers(page: Page):
        return page.locator("thead th")

    @staticmethod
    def table_rows(page: Page):
        return page.locator(".ant-table-tbody > tr.ant-table-row")

    @staticmethod
    def table_row_cells(page: Page, row_index: int):
        return AirportManagementPageLocators.table_rows(page).nth(row_index).locator("td")
