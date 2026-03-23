from dataclasses import dataclass
from datetime import date, timedelta

import allure
import pytest

from framework.business_assertions import assert_order_page_customer_backfill
from framework.business_records import CustomerRecord
from config.order_city_config import OrderCity, build_random_city_pairs, resolve_order_route_seed
from pages.order_page import OrderPage


@dataclass(frozen=True)
class OrderContactCase:
    case_id: str
    case_title: str
    route_attempts: int
    departure_after_days: int
    takeoff_hour: int
    takeoff_minute: int
    passenger_count: int
    customer_remark_prefix: str
    internal_remark_prefix: str


# 行程通用参数统一放在这里。
# 城市不再写死在测试里，而是从独立配置文件中随机读取。
ORDER_CONTACT_CASES = [
    pytest.param(
        OrderContactCase(
            case_id="O-001",
            case_title="客户联系人回填后可完成随机城市单程下单",
            route_attempts=8,
            departure_after_days=7,
            takeoff_hour=10,
            takeoff_minute=0,
            passenger_count=2,
            customer_remark_prefix="codex customer remark",
            internal_remark_prefix="codex internal remark",
        ),
        id="one_way_random_city_route",
    ),
]


@allure.feature("Order")
class TestOrderActions:
    @allure.title("Customer contact can be selected on order page to backfill customer info and submit order")
    @pytest.mark.order
    @pytest.mark.parametrize("case_data", ORDER_CONTACT_CASES)
    def test_order_can_be_created_from_customer_contact(
        self,
        home_page,
        environment,
        created_customer_record: CustomerRecord,
        case_data: OrderContactCase,
    ):
        # 报告中直接展示当前场景名称，方便查看是哪条参数化用例。
        allure.dynamic.title(case_data.case_title)

        order_page = OrderPage(home_page.page, environment)
        customer_name = created_customer_record.customer_name
        contact_name = created_customer_record.contact_name
        suffix = customer_name.rsplit(" ", 1)[-1]

        # 进入下单页，按联系人搜索并选择，校验客户信息已经自动回填。
        order_page.open()
        selected_contact_text = order_page.select_customer_contact(contact_name)
        assert_order_page_customer_backfill(
            order_page=order_page,
            customer_record=created_customer_record,
            selected_contact_text=selected_contact_text,
            expected_customer_type="个人直客",
        )

        # 从城市配置文件中随机取路线。
        route_seed = resolve_order_route_seed()
        allure.dynamic.parameter("route_seed", route_seed if route_seed is not None else "random")
        route_candidates = build_random_city_pairs(
            pair_count=case_data.route_attempts,
            seed=route_seed,
        )

        itinerary = None
        selected_departure_city = None
        selected_destination_city = None
        last_route_error = None

        # 随机路线如果遇到环境数据异常，就换下一组城市继续尝试。
        for attempt_index, (departure_city, destination_city) in enumerate(route_candidates, start=1):
            try:
                with allure.step(
                    f"尝试第 {attempt_index} 组随机路线: "
                    f"{departure_city.display_name} -> {destination_city.display_name}"
                ):
                    itinerary = self._fill_random_route_itinerary(
                        order_page=order_page,
                        case_data=case_data,
                        suffix=suffix,
                        departure_city=departure_city,
                        destination_city=destination_city,
                    )
                selected_departure_city = departure_city
                selected_destination_city = destination_city
                break
            except AssertionError as error:
                last_route_error = error
                if attempt_index == len(route_candidates):
                    raise

                # 重新打开下单页并重新选择联系人，保证下一次尝试从干净状态开始。
                order_page.open()
                order_page.select_customer_contact(contact_name)

        if itinerary is None or selected_departure_city is None or selected_destination_city is None:
            raise AssertionError(f"Failed to build itinerary with random city pairs: {last_route_error}")

        allure.dynamic.parameter("departure_city", selected_departure_city.display_name)
        allure.dynamic.parameter("destination_city", selected_destination_city.display_name)

        # 提交订单。如果出现“可能存在相同订单”，页面对象会自动点击“仍要下单”继续提交。
        order_page.submit_order()

        assert any(fragment in itinerary["departure"] for fragment in selected_departure_city.option_fragments)
        assert any(fragment in itinerary["destination"] for fragment in selected_destination_city.option_fragments)
        assert itinerary["passenger_count"] == str(case_data.passenger_count)
        assert "#/pc/order/add" not in order_page.current_url() or not order_page.validation_errors()

    def _fill_random_route_itinerary(
        self,
        *,
        order_page: OrderPage,
        case_data: OrderContactCase,
        suffix: str,
        departure_city: OrderCity,
        destination_city: OrderCity,
    ) -> dict[str, str]:
        return order_page.fill_trip_details(
            departure_keywords=departure_city.search_terms,
            departure_option_fragments=departure_city.option_fragments,
            departure_airport_keywords=departure_city.airport_keywords,
            destination_keywords=destination_city.search_terms,
            destination_option_fragments=destination_city.option_fragments,
            destination_airport_keywords=destination_city.airport_keywords,
            departure_date=date.today() + timedelta(days=case_data.departure_after_days),
            takeoff_hour=case_data.takeoff_hour,
            takeoff_minute=case_data.takeoff_minute,
            passenger_count=case_data.passenger_count,
            customer_remark=f"{case_data.customer_remark_prefix} {suffix}",
            internal_remark=f"{case_data.internal_remark_prefix} {suffix}",
        )
