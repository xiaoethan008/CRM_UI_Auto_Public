import allure
import pytest

from config.security_order_seeds import GUARANTEE_SEARCH_SEEDS
from framework.business_records import OrderRecord
from pages.security_order_page import SecurityOrderPage


@allure.feature("Security Order")
class TestSecurityOrderQuery:
    @allure.title("Security order search can show guarantee order in drawer and open detail page")
    @pytest.mark.order
    def test_security_order_search_can_open_guarantee_order_detail(
        self,
        home_page,
        environment,
    ):
        security_order_page = SecurityOrderPage(home_page.page, environment)
        # 使用稳定的保障中种子单验证正向搜索链路，避免依赖临时创建订单的状态流转。
        guarantee_seed = GUARANTEE_SEARCH_SEEDS[0]

        security_order_page.open()
        security_order_page.search_by_itinerary_and_customer_or_contact(
            itinerary_name=guarantee_seed["itinerary_name"],
            customer_or_contact=guarantee_seed["customer_or_contact"],
        )
        security_order_page.wait_for_search_result(guarantee_seed["order_number"])
        assert security_order_page.has_search_result_drawer()
        assert security_order_page.has_search_result(guarantee_seed["order_number"])

        security_order_page.open_search_result(guarantee_seed["order_number"])
        security_order_page.wait_for_order_detail_entry(guarantee_seed["order_number"])

        assert guarantee_seed["order_number"] in security_order_page.current_url()
        assert SecurityOrderPage.SECURITY_LIST_HASH not in security_order_page.current_url()

    @allure.title("Security order search only returns orders already in guarantee")
    @pytest.mark.order
    def test_security_order_search_excludes_non_guarantee_order(
        self,
        home_page,
        environment,
        created_order_record: OrderRecord,
    ):
        security_order_page = SecurityOrderPage(home_page.page, environment)
        # 新建订单尚未进入保障流程，因此不应该出现在保障订单搜索结果里。
        itinerary_name = f"{created_order_record.departure_city}-{created_order_record.destination_city}"

        security_order_page.open()
        security_order_page.search_by_itinerary_and_customer_or_contact(
            itinerary_name=itinerary_name,
            customer_or_contact=created_order_record.customer.customer_name,
        )
        security_order_page.wait_for_no_search_results()

        assert security_order_page.search_result_card_count() == 0
        assert not security_order_page.has_search_result(created_order_record.order_number)
