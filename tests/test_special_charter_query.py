import time

import allure
import pytest

from pages.special_charter_page import SpecialCharterPage


@allure.feature("Special Charter")
class TestSpecialCharterQuery:
    # 用例名称：登录后可以成功打开特惠包机页面，并看到搜索区、列表和关键工具按钮。
    @allure.title("Special charter page opens successfully after login")
    @pytest.mark.price
    def test_special_charter_page_opens_successfully(
        self,
        home_page,
        environment,
    ):
        special_charter_page = SpecialCharterPage(home_page.page, environment)
        special_charter_page.open()

        page_text = special_charter_page.page_text()

        assert special_charter_page.is_on_special_charter_page()
        assert "特惠包机" in page_text
        assert "搜索" in page_text
        assert "新增特惠包机" in page_text
        assert "导出" in page_text
        assert special_charter_page.result_row_count() > 0

    # 用例名称：按注册号搜索时，应只返回注册号匹配的特惠包机记录。
    @allure.title("Special charter list can be queried by registration number")
    @pytest.mark.price
    def test_special_charter_query_by_registration_number(
        self,
        home_page,
        environment,
    ):
        special_charter_page = SpecialCharterPage(home_page.page, environment)
        special_charter_page.open()
        first_row = special_charter_page.first_result_row()

        special_charter_page.open()
        special_charter_page.query_by_registration_number(first_row["registration_number"])
        special_charter_page.wait_for_registration_result(first_row["registration_number"])

        visible_registration_numbers = special_charter_page.visible_registration_numbers(limit=5)

        assert special_charter_page.registration_number_value() == first_row["registration_number"]
        assert visible_registration_numbers
        assert all(
            visible_registration_number == first_row["registration_number"]
            for visible_registration_number in visible_registration_numbers
        )

    # 用例名称：点击重置后，注册号和航司查询条件恢复为空，列表恢复默认展示。
    @allure.title("Special charter query filters can be reset")
    @pytest.mark.price
    def test_special_charter_query_filters_can_be_reset(
        self,
        home_page,
        environment,
    ):
        special_charter_page = SpecialCharterPage(home_page.page, environment)
        special_charter_page.open()
        first_row = special_charter_page.first_result_row()

        special_charter_page.fill_registration_number(first_row["registration_number"])
        special_charter_page.query()

        assert special_charter_page.registration_number_value() == first_row["registration_number"]

        special_charter_page.reset()

        assert special_charter_page.registration_number_value() == ""
        assert special_charter_page.airline_value() == ""
        assert special_charter_page.is_on_special_charter_page()
        assert special_charter_page.result_row_count() > 0

    # 用例名称：页面应展示新增特惠包机和导出两个关键工具入口。
    @allure.title("Special charter page shows new and export toolbar buttons")
    @pytest.mark.price
    def test_special_charter_page_shows_new_and_export_toolbar_buttons(
        self,
        home_page,
        environment,
    ):
        special_charter_page = SpecialCharterPage(home_page.page, environment)
        special_charter_page.open()

        toolbar_button_texts = special_charter_page.toolbar_button_texts()

        assert "新增特惠包机" in toolbar_button_texts
        assert "导出" in toolbar_button_texts

    # 用例名称：填写新增特惠包机表单并保存后，列表首条出现刚新增的记录，最后删除该记录避免产生垃圾数据。
    @allure.title("Special charter record can be created and cleaned up from create modal")
    @pytest.mark.price
    def test_special_charter_record_can_be_created(
        self,
        home_page,
        environment,
    ):
        special_charter_page = SpecialCharterPage(home_page.page, environment)
        special_charter_page.open()

        unique_suffix = str(int(time.time() * 1000))[-6:]
        created_record = None

        try:
            created_record = special_charter_page.create_special_charter(
                special_price=unique_suffix,
                market_price=str(int(unique_suffix) + 1000),
                status_text="下架",
            )

            assert special_charter_page.is_on_special_charter_page()
            assert created_record["special_price"] in "".join(
                character for character in created_record["first_row"] if character.isdigit()
            )
            assert created_record["status"] in created_record["first_row"]
        finally:
            if created_record is not None:
                special_charter_page.delete_first_row(created_record["special_price"])
