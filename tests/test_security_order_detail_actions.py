import time

import allure
import pytest

from config.security_order_seeds import GUARANTEE_SEARCH_SEEDS
from pages.security_order_detail_page import SecurityOrderDetailPage


@allure.feature("Security Order")
class TestSecurityOrderDetailActions:
    def _open_guarantee_order_detail(self, home_page, environment, guarantee_seed: dict) -> SecurityOrderDetailPage:
        # 保障详情相关用例统一复用同一套种子数据，从这里进入详情页。
        security_order_detail_page = SecurityOrderDetailPage(home_page.page, environment)
        security_order_detail_page.open(
            order_number=guarantee_seed["order_number"],
            itinerary_id=guarantee_seed["itinerary_id"],
        )
        return security_order_detail_page

    @allure.title("Security order detail can add passenger from choose passenger drawer")
    @pytest.mark.order
    def test_security_order_detail_can_add_passenger(
        self,
        home_page,
        environment,
    ):
        guarantee_seed = GUARANTEE_SEARCH_SEEDS[0]
        security_order_detail_page = self._open_guarantee_order_detail(home_page, environment, guarantee_seed)

        unique_suffix = str(int(time.time() * 1000))[-6:]
        passenger_name = f"AutoPassenger{unique_suffix}"
        passenger_remark = f"codex passenger note {unique_suffix}"

        security_order_detail_page.add_passenger(
            passenger_name=passenger_name,
            country="中国",
            birth_date="1990-01-02",
            passenger_remark=passenger_remark,
        )

        assert security_order_detail_page.is_on_security_order_detail_page(guarantee_seed["order_number"])
        assert security_order_detail_page.has_passenger_name(passenger_name)

    @allure.title("Security order detail can issue itinerary from itinerary modal")
    @pytest.mark.order
    def test_security_order_detail_can_issue_itinerary(
        self,
        home_page,
        environment,
    ):
        guarantee_seed = GUARANTEE_SEARCH_SEEDS[0]
        security_order_detail_page = self._open_guarantee_order_detail(home_page, environment, guarantee_seed)

        unique_suffix = str(int(time.time() * 1000))[-6:]
        flight_number = f"JT{unique_suffix}"

        security_order_detail_page.open_issue_itinerary_modal()
        if not security_order_detail_page.has_issue_itinerary_flight_info_form():
            security_order_detail_page.close_issue_itinerary_modal()
            pytest.skip("Current guarantee seed opens issue itinerary modal without editable flight-info form")

        security_order_detail_page.save_issue_itinerary_from_open_modal(
            flight_number=flight_number,
            arrival_time="11:40",
            flight_duration="01H40M",
        )

        assert security_order_detail_page.is_on_security_order_detail_page(guarantee_seed["order_number"])
        assert security_order_detail_page.has_itinerary_record(flight_number)

    @allure.title("Security order detail can complete meal sheet from meal modal")
    @pytest.mark.order
    def test_security_order_detail_can_complete_meal_sheet(
        self,
        home_page,
        environment,
    ):
        guarantee_seed = GUARANTEE_SEARCH_SEEDS[0]
        security_order_detail_page = self._open_guarantee_order_detail(home_page, environment, guarantee_seed)

        unique_suffix = str(int(time.time() * 1000))[-6:]
        security_order_detail_page.complete_meal_sheet(
            meal_category=f"AutoMeal{unique_suffix}",
            restaurant_name=f"AutoRestaurant{unique_suffix}",
            dish_category=f"MealItem{unique_suffix}",
            meal_content=f"Auto meal content {unique_suffix}",
        )

        assert security_order_detail_page.is_on_security_order_detail_page(guarantee_seed["order_number"])
        assert security_order_detail_page.has_meal_sheet_record()
