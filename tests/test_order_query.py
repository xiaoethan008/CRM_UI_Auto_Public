import allure
import pytest

from framework.business_records import OrderRecord


@allure.feature("Order")
class TestOrderQuery:
    # 用例名称：登录后可以成功打开订单管理页面，并看到查询区、状态页签和订单卡片列表。
    @allure.title("Order management page opens successfully after login")
    @pytest.mark.order
    def test_order_management_page_opens_successfully(self, order_management_page):
        status_tabs = order_management_page.status_tab_names()
        normalized_tabs = [tab.split("(")[0].strip() for tab in status_tabs]

        assert order_management_page.is_on_order_management_page()
        assert normalized_tabs[:8] == [
            "全部",
            "我的标记",
            "已接单",
            "沟通中",
            "行程保障中",
            "航班已结束",
            "已取消",
            "已挂起",
        ]
        assert order_management_page.result_card_count() > 0

    # 用例名称：按订单号精确查询时，应返回目标订单。
    @allure.title("Order list can be queried by order number")
    @pytest.mark.order
    def test_order_query_by_order_number(self, order_management_page, created_order_record: OrderRecord):
        order_number = created_order_record.order_number

        order_management_page.open()
        order_management_page.query_by_order_number(order_number)
        visible_order_numbers = order_management_page.visible_order_numbers(limit=5)
        visible_customer_names = order_management_page.visible_customer_names(limit=5)

        assert visible_order_numbers
        assert all(visible_order_number == order_number for visible_order_number in visible_order_numbers)
        assert created_order_record.customer.customer_name in visible_customer_names

    # 用例名称：按客户/联系人查询时，应返回该客户名下的订单。
    @allure.title("Order list can be queried by customer name")
    @pytest.mark.order
    def test_order_query_by_customer_name(self, order_management_page, created_order_record: OrderRecord):
        customer_name = created_order_record.customer.customer_name

        order_management_page.open()
        order_management_page.query_by_customer_or_contact(customer_name)
        visible_customer_names = order_management_page.visible_customer_names(limit=5)
        visible_order_numbers = order_management_page.visible_order_numbers(limit=5)

        assert visible_customer_names
        assert all(visible_customer_name == customer_name for visible_customer_name in visible_customer_names)
        assert created_order_record.order_number in visible_order_numbers

    # 用例名称：按联系方式查询时，应返回目标订单。
    @allure.title("Order list can be queried by contact method")
    @pytest.mark.order
    def test_order_query_by_contact_method(self, order_management_page, created_order_record: OrderRecord):
        contact_tel = created_order_record.customer.contact_tel

        order_management_page.open()
        order_management_page.query_by_contact_method(contact_tel)
        visible_customer_names = order_management_page.visible_customer_names(limit=5)
        visible_order_numbers = order_management_page.visible_order_numbers(limit=5)

        assert order_management_page.contact_method_value() == contact_tel
        assert visible_order_numbers
        assert created_order_record.order_number in visible_order_numbers
        assert created_order_record.customer.customer_name in visible_customer_names

    # 用例名称：按出发地和目的地联合查询时，应返回目标行程订单。
    @allure.title("Order list can be queried by departure and destination")
    @pytest.mark.order
    def test_order_query_by_departure_and_destination(
        self,
        order_management_page,
        created_order_record: OrderRecord,
    ):
        order_management_page.open()
        order_management_page.query_by_route(
            departure_keywords=created_order_record.departure_search_terms,
            departure_option_fragments=created_order_record.departure_option_fragments,
            destination_keywords=created_order_record.destination_search_terms,
            destination_option_fragments=created_order_record.destination_option_fragments,
        )

        visible_order_numbers = order_management_page.visible_order_numbers(limit=5)
        visible_routes = order_management_page.visible_routes(limit=5)

        assert visible_order_numbers
        assert created_order_record.order_number in visible_order_numbers
        assert visible_routes
        assert all(
            any(fragment in route for fragment in created_order_record.departure_option_fragments)
            and any(fragment in route for fragment in created_order_record.destination_option_fragments)
            for route in visible_routes
        )

    # 用例名称：点击重置后，订单管理查询条件恢复为空，列表返回默认状态。
    @allure.title("Order query filters can be reset")
    @pytest.mark.order
    def test_order_query_filters_can_be_reset(self, order_management_page, created_order_record: OrderRecord):
        order_management_page.open()
        order_management_page.fill_order_number(created_order_record.order_number)
        order_management_page.fill_customer_or_contact(created_order_record.customer.customer_name)
        order_management_page.query()

        assert order_management_page.order_number_value() == created_order_record.order_number
        assert order_management_page.customer_or_contact_value() == created_order_record.customer.customer_name

        order_management_page.reset()

        assert order_management_page.order_number_value() == ""
        assert order_management_page.customer_or_contact_value() == ""
        assert order_management_page.contact_method_value() == ""
        assert order_management_page.is_on_order_management_page()
        assert order_management_page.result_card_count() > 0

    # 用例名称：切换到“沟通中”页签后，列表卡片的状态应全部为“沟通中”。
    @allure.title("Order in-progress tab filters records by status")
    @pytest.mark.order
    def test_order_in_progress_tab_filters_records(self, order_management_page):
        order_management_page.click_status_tab(3)
        visible_statuses = order_management_page.visible_statuses(limit=5)

        assert order_management_page.active_status_tab_name().startswith("沟通中")
        assert visible_statuses
        assert all(status == "沟通中" for status in visible_statuses)
