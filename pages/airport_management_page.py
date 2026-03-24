import time

import allure
from playwright.sync_api import Error, TimeoutError

from locators.airport_management_page_locators import AirportManagementPageLocators
from pages.base_page import BasePage


class AirportManagementPage(BasePage):
    DEFAULT_EXACT_TAB_INDEX = 1

    def open(self) -> None:
        with allure.step("Open airport management module"):
            page_url = self.environment.get("base_url", "").replace("/user/login", "/basic/cityList")
            last_error: Error | TimeoutError | None = None

            for _ in range(3):
                try:
                    self.page.wait_for_load_state("domcontentloaded")
                    if page_url:
                        self.page.goto(page_url, wait_until="domcontentloaded")
                    if AirportManagementPageLocators.PAGE_HASH not in self.page.url:
                        self.page.evaluate("() => { window.location.hash = '#/pc/basic/cityList'; }")
                    self.page.wait_for_function(
                        """
                        () => {
                            const hash = window.location.hash || '';
                            const hasTabs = document.querySelectorAll('.ant-tabs-tab').length >= 2;
                            const hasTable = document.querySelectorAll('.ant-table-tbody > tr.ant-table-row').length >= 1;
                            return hash.includes('/pc/basic/cityList') && hasTabs && hasTable;
                        }
                        """,
                        timeout=30000,
                    )
                    last_error = None
                    break
                except (Error, TimeoutError) as error:
                    last_error = error
                    self.page.wait_for_timeout(1500)

            if last_error is not None:
                raise last_error

            self.wait_until_ready()

    def wait_until_ready(self) -> None:
        AirportManagementPageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        AirportManagementPageLocators.content(self.page).wait_for(state="visible", timeout=30000)
        AirportManagementPageLocators.query_tabs(self.page).nth(0).wait_for(state="visible", timeout=30000)
        AirportManagementPageLocators.table_rows(self.page).first.wait_for(state="visible", timeout=30000)
        self.page.wait_for_timeout(1000)

    def is_on_airport_management_page(self) -> bool:
        return AirportManagementPageLocators.PAGE_HASH in self.current_url()

    def page_text(self) -> str:
        return AirportManagementPageLocators.content(self.page).inner_text()

    def query_tab_names(self) -> list[str]:
        tabs = AirportManagementPageLocators.query_tabs(self.page)
        return [tabs.nth(index).inner_text().strip() for index in range(tabs.count())]

    def active_query_tab_name(self) -> str:
        return AirportManagementPageLocators.active_query_tab(self.page).inner_text().strip()

    def switch_to_exact_search_tab(self) -> None:
        with allure.step("Switch airport management page to exact search tab"):
            AirportManagementPageLocators.exact_search_tab(self.page).click(force=True)
            AirportManagementPageLocators.city_name_input(self.page).wait_for(state="visible", timeout=30000)
            self.page.wait_for_function(
                """
                () => {
                    const activeTab = document.querySelector('.ant-tabs-tab-active');
                    const activeText = activeTab ? activeTab.innerText.trim() : '';
                    return activeText.includes('精确搜索');
                }
                """,
                timeout=30000,
            )
            self.page.wait_for_timeout(500)

    def fill_city_name(self, city_name: str) -> None:
        self.fill(AirportManagementPageLocators.city_name_input(self.page), city_name, "airport city name")

    def fill_airport_name(self, airport_name: str) -> None:
        self.fill(
            AirportManagementPageLocators.airport_name_input(self.page),
            airport_name,
            "airport name",
        )

    def fill_icao_code(self, icao_code: str) -> None:
        self.fill(AirportManagementPageLocators.icao_code_input(self.page), icao_code, "airport ICAO code")

    def fill_iata_code(self, iata_code: str) -> None:
        self.fill(AirportManagementPageLocators.iata_code_input(self.page), iata_code, "airport IATA code")

    def query(self) -> None:
        self.click(AirportManagementPageLocators.search_button(self.page), "airport search button")
        self.page.wait_for_timeout(1500)

    def query_by_icao_code(self, icao_code: str) -> None:
        with allure.step(f"Query airport list by ICAO code: {icao_code}"):
            self.switch_to_exact_search_tab()
            self.fill_icao_code(icao_code)
            self.query()

    def query_by_city_name(self, city_name: str) -> None:
        with allure.step(f"Query airport list by city name: {city_name}"):
            self.switch_to_exact_search_tab()
            self.fill_city_name(city_name)
            self.query()

    def table_header_names(self) -> list[str]:
        headers = AirportManagementPageLocators.table_headers(self.page)
        return [headers.nth(index).inner_text().strip() for index in range(headers.count())]

    def result_row_count(self) -> int:
        rows = AirportManagementPageLocators.table_rows(self.page)
        count = 0
        for index in range(rows.count()):
            cells = self.row_values(index)
            if cells["airport_name"]:
                count += 1
        return count

    def row_values(self, row_index: int) -> dict[str, str]:
        cells = AirportManagementPageLocators.table_row_cells(self.page, row_index)
        values = [cells.nth(index).inner_text().strip() for index in range(cells.count())]
        if len(values) < 9:
            raise AssertionError(f"Airport management result row had too few cells: {values!r}")

        return {
            "airport_name": values[0],
            "airport_english_name": values[1],
            "region": values[2],
            "country": values[3],
            "city": values[4],
            "current_time": values[5],
            "operating_time": values[6],
            "iata_code": values[7],
            "icao_code": values[8],
            "raw": " | ".join(values),
        }

    def first_result_row(self) -> dict[str, str]:
        if self.result_row_count() == 0:
            raise AssertionError("Airport management page did not show any result rows")
        return self.row_values(0)

    def visible_icao_codes(self, limit: int = 5) -> list[str]:
        return self._collect_column_values("icao_code", limit=limit)

    def visible_city_names(self, limit: int = 5) -> list[str]:
        return self._collect_column_values("city", limit=limit)

    def _collect_column_values(self, field_name: str, *, limit: int) -> list[str]:
        values: list[str] = []
        rows = AirportManagementPageLocators.table_rows(self.page)
        for index in range(rows.count()):
            if len(values) >= limit:
                break
            row = self.row_values(index)
            if row["airport_name"]:
                values.append(row[field_name])
        return values

    def wait_for_icao_query_result(self, icao_code: str, timeout_seconds: int = 15) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            visible_icao_codes = self.visible_icao_codes(limit=5)
            if visible_icao_codes and all(value == icao_code for value in visible_icao_codes):
                return
            self.page.wait_for_timeout(500)
        raise AssertionError(
            "Airport management ICAO query did not return the expected rows in time. "
            f"expected={icao_code!r}, actual={self.visible_icao_codes(limit=5)!r}"
        )

    def wait_for_city_query_result(self, city_name: str, timeout_seconds: int = 15) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            visible_city_names = self.visible_city_names(limit=5)
            if visible_city_names and all(city_name in value for value in visible_city_names):
                return
            self.page.wait_for_timeout(500)
        raise AssertionError(
            "Airport management city query did not return the expected rows in time. "
            f"expected={city_name!r}, actual={self.visible_city_names(limit=5)!r}"
        )
