import allure
import pytest


@allure.feature("Airport Management")
class TestAirportManagementQuery:
    @allure.title("Airport management page opens successfully after login")
    @pytest.mark.basic
    def test_airport_management_page_opens_successfully(self, airport_management_page):
        page_text = airport_management_page.page_text()
        header_names = airport_management_page.table_header_names()

        assert airport_management_page.is_on_airport_management_page()
        assert airport_management_page.query_tab_names() == ["地区查询", "精确搜索"]
        assert "机场名称" in page_text
        assert "精确搜索" in page_text
        assert "机场名称" in header_names
        assert "机场英文名称" in header_names
        assert "三字码" in header_names
        assert "四字码" in header_names
        assert airport_management_page.result_row_count() > 0

    @allure.title("Airport management exact search tab can be opened")
    @pytest.mark.basic
    def test_airport_management_exact_search_tab_can_be_opened(self, airport_management_page):
        airport_management_page.switch_to_exact_search_tab()

        assert airport_management_page.active_query_tab_name() == "精确搜索"
        assert airport_management_page.page.locator('input[id="cityName"]').is_visible()
        assert airport_management_page.page.locator('input[id="airportName"]').is_visible()
        assert airport_management_page.page.locator('input[id="icaoCode"]').is_visible()
        assert airport_management_page.page.locator('input[id="iataCode"]').is_visible()

    @allure.title("Airport management list can be queried by ICAO code")
    @pytest.mark.basic
    def test_airport_management_query_by_icao_code(self, airport_management_page):
        first_row = airport_management_page.first_result_row()

        airport_management_page.query_by_icao_code(first_row["icao_code"])
        airport_management_page.wait_for_icao_query_result(first_row["icao_code"])

        visible_icao_codes = airport_management_page.visible_icao_codes(limit=5)

        assert visible_icao_codes
        assert all(visible_icao_code == first_row["icao_code"] for visible_icao_code in visible_icao_codes)

    @allure.title("Airport management list can be queried by city name")
    @pytest.mark.basic
    def test_airport_management_query_by_city_name(self, airport_management_page):
        first_row = airport_management_page.first_result_row()

        airport_management_page.query_by_city_name(first_row["city"])
        airport_management_page.wait_for_city_query_result(first_row["city"])

        visible_city_names = airport_management_page.visible_city_names(limit=5)

        assert visible_city_names
        assert all(first_row["city"] in visible_city_name for visible_city_name in visible_city_names)
