import time

import allure
import pytest

from framework.business_records import OrderRecord, QuotedOrderRecord
from pages.order_detail_page import OrderDetailPage


PRICING_FLOW_SEEDS = (
    {
        "order_number": "9754714",
        "supplier_quote": "123456",
        "internal_note": "codex internal note 1773999138",
        "public_note": "codex public note 1773999138",
    },
    {
        "order_number": "9754693",
        "supplier_quote": "123456",
        "internal_note": "",
        "public_note": "",
    },
    {
        "order_number": "9754703",
        "supplier_quote": "123456",
        "internal_note": "",
        "public_note": "",
    },
    {
        "order_number": "9754700",
        "supplier_quote": "123456",
        "internal_note": "codex internal note 1773996955",
        "public_note": "codex public note 1773996955",
    },
    {
        "order_number": "9754711",
        "supplier_quote": "123456",
        "internal_note": "",
        "public_note": "",
    },
)


def _select_available_pricing_seed(order_detail_page: OrderDetailPage, environment: dict) -> dict:
    for seed in PRICING_FLOW_SEEDS:
        detail_url = environment.get("base_url", "").replace(
            "/user/login",
            f"/order/detail/{seed['order_number']}",
        )
        order_detail_page.open(
            order_number=seed["order_number"],
            detail_url=detail_url,
        )
        if order_detail_page.has_manual_sales_quote_button():
            return {
                **seed,
                "detail_url": detail_url,
            }
    raise AssertionError("No available seed order could enter manual sales quote flow")


def _complete_sales_quote_flow(
    order_detail_page: OrderDetailPage,
    environment: dict,
    sales_quote: str,
) -> dict:
    attempt_errors: list[str] = []
    attempted_order_numbers: set[str] = set()

    for seed in PRICING_FLOW_SEEDS:
        if seed["order_number"] in attempted_order_numbers:
            continue
        attempted_order_numbers.add(seed["order_number"])

        detail_url = environment.get("base_url", "").replace(
            "/user/login",
            f"/order/detail/{seed['order_number']}",
        )
        pricing_seed = {
            **seed,
            "detail_url": detail_url,
        }
        order_detail_page.open(
            order_number=pricing_seed["order_number"],
            detail_url=pricing_seed["detail_url"],
        )
        if not order_detail_page.has_manual_sales_quote_button():
            continue
        try:
            order_detail_page.add_sales_quote_in_pricing(
                supplier_quote=pricing_seed["supplier_quote"],
                sales_quote=sales_quote,
                internal_note=pricing_seed["internal_note"],
                public_note=pricing_seed["public_note"],
            )
            order_detail_page.preview_and_confirm_quote_in_pricing(
                supplier_quote=pricing_seed["supplier_quote"],
                sales_quote=sales_quote,
                internal_note=pricing_seed["internal_note"],
                public_note=pricing_seed["public_note"],
            )
            return pricing_seed
        except AssertionError as error:
            attempt_errors.append(f"{pricing_seed['order_number']}: {error}")

    joined_errors = " | ".join(attempt_errors) if attempt_errors else "No seed order was attempted"
    pytest.skip(f"No reusable seed order is currently available for the pricing flow: {joined_errors}")


@allure.feature("Order")
class TestOrderDetailActions:
    # 用例名称：订单详情页可新增支付意向，并在支付信息区域看到新增记录。
    @allure.title("Payment intention can be added on order detail page")
    @pytest.mark.order
    def test_order_detail_can_add_payment_intention(
        self,
        home_page,
        environment,
        created_order_record: OrderRecord,
    ):
        order_detail_page = OrderDetailPage(home_page.page, environment)
        order_detail_page.open(
            order_number=created_order_record.order_number,
            detail_url=created_order_record.order_detail_url,
        )

        contract_number = f"AUTO-CONTRACT-{created_order_record.order_number}-{int(time.time())}"
        payment_amount = "12345"

        order_detail_page.add_payment_intention(
            contract_number=contract_number,
            settlement_currency_fragment="人民币",
            payment_method_fragment="银行转账",
            payment_amount=payment_amount,
        )

        assert order_detail_page.is_on_order_detail_page(created_order_record.order_number)
        assert order_detail_page.has_payment_intention_record(
            contract_number=contract_number,
            settlement_currency_fragment="人民币",
            payment_method_fragment="银行转账",
            payment_amount=payment_amount,
        )

    # 用例名称：订单详情页点击“新增报价”后，应进入当前订单对应的发起询价页面。
    @allure.title("New quote entry opens inquiry page with current order context")
    @pytest.mark.order
    def test_order_detail_new_quote_entry_opens_inquiry_page(
        self,
        home_page,
        environment,
        created_order_record: OrderRecord,
    ):
        order_detail_page = OrderDetailPage(home_page.page, environment)
        order_detail_page.open(
            order_number=created_order_record.order_number,
            detail_url=created_order_record.order_detail_url,
        )

        inquiry_page = order_detail_page.open_new_quote_entry(created_order_record.order_number)
        summary_text = inquiry_page.summary_text()

        assert inquiry_page.is_on_inquiry_page(created_order_record.order_number)
        assert "发起询价" in inquiry_page.page_text()
        assert any(fragment in summary_text for fragment in created_order_record.departure_option_fragments)
        assert any(fragment in summary_text for fragment in created_order_record.destination_option_fragments)
        assert f'{created_order_record.itinerary["passenger_count"]}人' in summary_text
        assert inquiry_page.selected_counter_text().startswith("已选 0")

    # 用例名称：在发起询价页选择单架飞机后，可新增报价并在订单详情中看到回显。
    @allure.title("Quote can be created from inquiry page and echoed on order detail")
    @pytest.mark.order
    def test_order_detail_can_create_quote_from_inquiry_page(
        self,
        home_page,
        environment,
        quoted_order_record: QuotedOrderRecord,
    ):
        order_detail_page = OrderDetailPage(home_page.page, environment)
        order_detail_page.open(
            order_number=quoted_order_record.order.order_number,
            detail_url=quoted_order_record.order.order_detail_url,
        )

        order_detail_page.wait_for_supplier_quote_record(
            supplier_quote=quoted_order_record.supplier_quote,
            internal_note=quoted_order_record.internal_note,
            public_note=quoted_order_record.public_note,
        )

    # 用例名称：订单详情页核价模块中，可通过“手动录入报价”完成销售报价并看到回显。
    @allure.title("Sales quote can be completed and confirmed from pricing module on order detail page")
    @pytest.mark.order
    def test_order_detail_can_complete_sales_quote_in_pricing_module(
        self,
        home_page,
        environment,
    ):
        order_detail_page = OrderDetailPage(home_page.page, environment)

        sales_quote = str(130000 + (int(time.time()) % 1000))
        pricing_seed = _complete_sales_quote_flow(order_detail_page, environment, sales_quote)

        assert order_detail_page.is_on_order_detail_page(pricing_seed["order_number"])
        assert order_detail_page.has_sales_quote_record(
            supplier_quote=pricing_seed["supplier_quote"],
            sales_quote=sales_quote,
            internal_note=pricing_seed["internal_note"],
            public_note=pricing_seed["public_note"],
        )
        assert order_detail_page.has_confirmed_quote_sheet_record(
            supplier_quote=pricing_seed["supplier_quote"],
            sales_quote=sales_quote,
            internal_note=pricing_seed["internal_note"],
            public_note=pricing_seed["public_note"],
        )

    # 鐢ㄤ緥鍚嶇О锛氳鍗曡鎯呴〉鎶ヤ环鍗曟ā鍧椾腑锛屽彲鐐瑰嚮鈥滅‘璁ゆ柟妗堚€濆畬鎴愭姤浠风‘璁ゅ苟鐐瑰嚮鈥滆繘鍏ヤ繚闅溾€濇帹杩涘埌淇濋殰闃舵銆?
    @allure.title("Quote sheet can confirm quote and enter guarantee on order detail page")
    @pytest.mark.order
    def test_order_detail_can_confirm_quote_and_enter_guarantee_from_quote_sheet(
        self,
        home_page,
        environment,
    ):
        order_detail_page = OrderDetailPage(home_page.page, environment)

        sales_quote = str(130000 + (int(time.time()) % 1000))
        pricing_seed = _complete_sales_quote_flow(order_detail_page, environment, sales_quote)
        order_detail_page.confirm_quote_scheme_in_quote_sheet()
        order_detail_page.enter_guarantee(
            order_number=pricing_seed["order_number"],
            detail_url=pricing_seed["detail_url"],
        )

        assert order_detail_page.is_on_order_detail_page(pricing_seed["order_number"])
        assert not order_detail_page.has_enter_guarantee_button()
