import re
import time
from decimal import Decimal, InvalidOperation

import allure
from playwright.sync_api import Error, TimeoutError

from locators.order_detail_page_locators import OrderDetailPageLocators
from pages.base_page import BasePage
from pages.order_inquiry_page import OrderInquiryPage


class OrderDetailPage(BasePage):
    ORDER_DETAIL_HASH = "#/pc/order/detail/"
    ADD_PAYMENT_INTENTION_TEXT = "\u6dfb\u52a0\u652f\u4ed8\u610f\u5411"
    MODIFY_PAYMENT_INTENTION_TEXT = "\u4fee\u6539\u652f\u4ed8\u610f\u5411"
    NEW_QUOTE_TEXT = "\u65b0\u589e\u62a5\u4ef7"
    MANUAL_SALES_QUOTE_TEXT = "\u624b\u52a8\u5f55\u5165\u62a5\u4ef7"
    SAVE_SALES_QUOTE_TEXT = "\u4fdd\u5b58\u62a5\u4ef7"
    PREVIEW_CONFIRM_QUOTE_TEXT = "\u9884\u89c8\u5e76\u786e\u8ba4\u62a5\u4ef7"
    CONFIRM_QUOTE_TEXT = "\u786e\u8ba4\u62a5\u4ef7"
    CONFIRM_SCHEME_TEXT = "\u786e\u8ba4\u65b9\u6848"
    ENTER_GUARANTEE_TEXT = "\u8fdb\u5165\u4fdd\u969c"
    CUSTOMER_CONFIRMED_STATUS_TEXT = "\u5ba2\u6237\u5df2\u786e\u8ba4\u65b9\u6848\uff0c\u53ef\u8ddf\u8fdb\u5ba2\u6237\u540e\u7eed\u73af\u8282"
    GUARANTEE_STATUS_TEXT = "\u884c\u7a0b\u4fdd\u969c\u4e2d"
    ENTER_GUARANTEE_CONFIRM_TEXT = "\u8bf7\u786e\u8ba4\u8ba2\u5355\u8fdb\u5165\u4fdd\u969c\u5e76\u5f55\u5165\u5408\u540c\u91d1\u989d"
    PAYMENT_INFO_TEXT = "\u652f\u4ed8\u4fe1\u606f"
    PAYMENT_INTENTION_TEXT = "\u652f\u4ed8\u610f\u5411"
    AIRLINE_INQUIRY_PROGRESS_TEXT = "\u4f9b\u5e94\u5546\u8be2\u4ef7\u8fdb\u5ea6"
    PRICING_TEXT = "\u6838\u4ef7"
    QUOTE_SHEET_TEXT = "\u62a5\u4ef7\u5355"

    def open(self, *, order_number: str, detail_url: str = "") -> None:
        with allure.step(f"Open order detail page: {order_number}"):
            target_url = self._build_detail_url(order_number, detail_url)
            last_error: Error | TimeoutError | None = None

            for _ in range(3):
                try:
                    self.page.wait_for_load_state("domcontentloaded")
                    self.page.goto(target_url, wait_until="domcontentloaded")
                    if f"/pc/order/detail/{order_number}" not in self.page.url:
                        self.page.evaluate(
                            "(expectedOrderNumber) => { window.location.hash = `#/pc/order/detail/${expectedOrderNumber}`; }",
                            order_number,
                        )
                    self.page.wait_for_function(
                        """
                        (expectedOrderNumber) => {
                            const hash = window.location.hash || '';
                            const bodyText = document.body?.innerText || '';
                            const hasPaymentButton =
                                Array.from(document.querySelectorAll('button'))
                                    .some((button) => (button.innerText || '').includes('支付意向'));
                            return hash.includes(`/pc/order/detail/${expectedOrderNumber}`)
                                && hasPaymentButton
                                && bodyText.includes('支付信息');
                        }
                        """,
                        arg=order_number,
                        timeout=30000,
                    )
                    last_error = None
                    break
                except (Error, TimeoutError) as error:
                    last_error = error
                    self.page.wait_for_timeout(1500)

            if last_error is not None:
                raise last_error

            self.wait_until_ready(order_number)

    def wait_until_ready(self, order_number: str) -> None:
        OrderDetailPageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(OrderDetailPageLocators.page_shell(self.page), "order detail page shell")
        self.page.wait_for_function(
            """
            (expectedOrderNumber) => {
                const hash = window.location.hash || '';
                const bodyText = document.body?.innerText || '';
                return hash.includes(`/pc/order/detail/${expectedOrderNumber}`)
                    && bodyText.includes('支付信息')
                    && bodyText.includes('报价单');
            }
            """,
            arg=order_number,
            timeout=30000,
        )
        self.page.wait_for_timeout(1000)

    def is_on_order_detail_page(self, order_number: str) -> bool:
        return f"#/pc/order/detail/{order_number}" in self.current_url()

    def _build_detail_url(self, order_number: str, detail_url: str) -> str:
        if f"/order/detail/{order_number}" in detail_url:
            return detail_url
        return self.environment.get("base_url", "").replace("/user/login", f"/order/detail/{order_number}")

    def _open_modal_select_by_input_id(self, input_id: str) -> None:
        input_locator = OrderDetailPageLocators.payment_modal(self.page).locator(f'input[id="{input_id}"]')
        input_locator.wait_for(state="visible", timeout=30000)
        input_locator.click(force=True)
        self.page.wait_for_timeout(500)

    def _choose_visible_option_containing_text(self, text_fragment: str) -> str:
        clicked_text = self.page.evaluate(
            """
            (expectedText) => {
                const optionSelectors = [
                    '.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option',
                    '.ant-select-dropdown:not(.ant-select-dropdown-hidden) [role="option"]',
                ];
                const options = optionSelectors.flatMap((selector) => Array.from(document.querySelectorAll(selector)));
                const target = options.find((option) => (option.textContent || '').includes(expectedText));
                if (!target) {
                    return '';
                }
                target.click();
                return (target.textContent || '').trim();
            }
            """,
            text_fragment,
        )
        if clicked_text:
            self.page.wait_for_timeout(500)
            return clicked_text

        options = OrderDetailPageLocators.visible_select_options(self.page)
        options.first.wait_for(state="visible", timeout=30000)
        for index in range(options.count()):
            option = options.nth(index)
            option_text = option.inner_text().strip()
            if text_fragment not in option_text:
                continue
            option.click(force=True)
            self.page.wait_for_timeout(500)
            return option_text
        raise AssertionError(f"Dropdown option containing '{text_fragment}' was not found")

    def open_add_payment_intention_modal(self) -> None:
        with allure.step("Open add payment intention modal"):
            button = OrderDetailPageLocators.add_payment_intention_button(self.page)
            button.wait_for(state="visible", timeout=30000)
            button.scroll_into_view_if_needed()
            button.click(force=True)
            OrderDetailPageLocators.payment_modal(self.page).wait_for(state="visible", timeout=30000)

    def add_payment_intention(
        self,
        *,
        contract_number: str,
        settlement_currency_fragment: str,
        payment_method_fragment: str,
        payment_amount: str,
    ) -> None:
        with allure.step(f"Add payment intention: {contract_number}"):
            self.open_add_payment_intention_modal()
            self.fill(
                OrderDetailPageLocators.contract_number_input(self.page),
                contract_number,
                "payment intention contract number",
            )
            self._open_modal_select_by_input_id("settlementCurrency")
            self._choose_visible_option_containing_text(settlement_currency_fragment)
            self._open_modal_select_by_input_id("paymentMethod")
            self._choose_visible_option_containing_text(payment_method_fragment)
            self.fill(
                OrderDetailPageLocators.payment_amount_input(self.page),
                payment_amount,
                "payment intention amount",
            )
            self.click(
                OrderDetailPageLocators.payment_modal_primary_button(self.page),
                "payment intention confirm button",
            )
            OrderDetailPageLocators.payment_modal(self.page).wait_for(state="hidden", timeout=30000)
            self._wait_for_payment_intention_saved(contract_number)

    def _wait_for_payment_intention_saved(self, contract_number: str, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if contract_number in self.page_text():
                return
            self.page.wait_for_timeout(1000)
        raise AssertionError(f"Payment intention '{contract_number}' was not shown on order detail page")

    def payment_section_text(self) -> str:
        card = self.page.locator(".ant-card", has_text=self.PAYMENT_INFO_TEXT).first
        if card.count() > 0:
            return card.inner_text().strip()
        return self.page_text()

    def page_text(self) -> str:
        return self.page.locator("body").inner_text()

    def refresh_inquiry_list(self) -> None:
        with allure.step("Refresh supplier inquiry list on order detail page"):
            button = OrderDetailPageLocators.refresh_inquiry_list_button(self.page)
            button.wait_for(state="visible", timeout=30000)
            button.click(force=True)
            self.page.wait_for_timeout(3000)

    def has_payment_intention_record(
        self,
        *,
        contract_number: str,
        settlement_currency_fragment: str,
        payment_method_fragment: str,
        payment_amount: str,
    ) -> bool:
        section_text = self.payment_section_text()
        formatted_amount = self._format_amount(payment_amount)
        return (
            contract_number in section_text
            and settlement_currency_fragment in section_text
            and payment_method_fragment in section_text
            and formatted_amount in section_text
            and "\u5f85\u652f\u4ed8" in section_text
        )

    def _format_amount(self, payment_amount: str) -> str:
        try:
            return f"{Decimal(payment_amount):,.2f}"
        except (InvalidOperation, ValueError):
            return payment_amount

    def _format_quote_amount(self, quote_amount: str) -> str:
        try:
            normalized = Decimal(quote_amount)
            return f"{normalized:,}".replace(".00", "")
        except (InvalidOperation, ValueError):
            return quote_amount

    def has_supplier_quote_record(
        self,
        *,
        supplier_quote: str,
        internal_note: str,
        public_note: str,
    ) -> bool:
        detail_text = self.page_text()
        formatted_quote = self._format_quote_amount(supplier_quote)
        return (
            any(candidate in detail_text for candidate in {supplier_quote, formatted_quote})
            and internal_note in detail_text
            and public_note in detail_text
        )

    def pricing_section_text(self) -> str:
        card = OrderDetailPageLocators.pricing_card(self.page)
        if card.count() > 0:
            return card.inner_text().strip()
        return self.page_text()

    def _find_pricing_row(
        self,
        *,
        supplier_quote: str,
        internal_note: str,
        public_note: str,
    ):
        rows = OrderDetailPageLocators.pricing_table_rows(self.page)
        formatted_supplier_quote = self._format_quote_amount(supplier_quote)
        quote_matched_rows = []
        detail_rows = []

        for index in range(rows.count()):
            row = rows.nth(index)
            row_text = row.inner_text().strip()
            row_class = row.get_attribute("class") or ""
            if "ant-table-row-level-1" in row_class:
                detail_rows.append(row)
            if not row_text:
                continue
            if all(candidate not in row_text for candidate in {supplier_quote, formatted_supplier_quote}):
                continue
            quote_matched_rows.append(row)
            if internal_note not in row_text or public_note not in row_text:
                continue
            return row

        if len(quote_matched_rows) == 1:
            return quote_matched_rows[0]
        if len(detail_rows) == 1:
            return detail_rows[0]

        raise AssertionError("Pricing row matching the supplier quote and notes was not found")

    def open_manual_sales_quote_editor(self) -> None:
        with allure.step("Open manual sales quote editor in pricing module"):
            button = OrderDetailPageLocators.manual_sales_quote_button(self.page)
            button.wait_for(state="visible", timeout=30000)
            button.scroll_into_view_if_needed()
            button.click(force=True)
            OrderDetailPageLocators.save_sales_quote_button(self.page).wait_for(state="visible", timeout=30000)

    def has_sales_quote_record(
        self,
        *,
        supplier_quote: str,
        sales_quote: str,
        internal_note: str,
        public_note: str,
    ) -> bool:
        pricing_text = self.pricing_section_text()
        formatted_supplier_quote = self._format_quote_amount(supplier_quote)
        formatted_sales_quote = self._format_quote_amount(sales_quote)
        return (
            any(candidate in pricing_text for candidate in {supplier_quote, formatted_supplier_quote})
            and any(candidate in pricing_text for candidate in {sales_quote, formatted_sales_quote})
            and internal_note in pricing_text
            and public_note in pricing_text
        )

    def has_manual_sales_quote_button(self) -> bool:
        button = OrderDetailPageLocators.manual_sales_quote_button(self.page)
        try:
            return button.count() > 0 and button.is_visible()
        except Error:
            return False

    def quote_sheet_text(self) -> str:
        card = self.page.locator(".ant-card", has_text=self.QUOTE_SHEET_TEXT).first
        if card.count() > 0:
            return card.inner_text().strip()
        return self.page_text()

    def has_confirmed_quote_sheet_record(
        self,
        *,
        supplier_quote: str,
        sales_quote: str,
        internal_note: str,
        public_note: str,
    ) -> bool:
        quote_sheet_text = self.quote_sheet_text()
        formatted_supplier_quote = self._format_quote_amount(supplier_quote)
        formatted_sales_quote = self._format_quote_amount(sales_quote)
        return (
            any(candidate in quote_sheet_text for candidate in {supplier_quote, formatted_supplier_quote})
            and any(candidate in quote_sheet_text for candidate in {sales_quote, formatted_sales_quote})
            and internal_note in quote_sheet_text
            and public_note in quote_sheet_text
        )

    def has_customer_confirmed_status(self) -> bool:
        return self.CUSTOMER_CONFIRMED_STATUS_TEXT in self.page_text()

    def has_guarantee_status(self) -> bool:
        return self.GUARANTEE_STATUS_TEXT in self.page_text()

    def has_enter_guarantee_button(self) -> bool:
        return self.ENTER_GUARANTEE_TEXT in self.page_text()

    def wait_for_confirmed_quote_sheet_record(
        self,
        *,
        supplier_quote: str,
        sales_quote: str,
        internal_note: str,
        public_note: str,
        timeout_seconds: int = 30,
    ) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_confirmed_quote_sheet_record(
                supplier_quote=supplier_quote,
                sales_quote=sales_quote,
                internal_note=internal_note,
                public_note=public_note,
            ):
                return
            self.page.wait_for_timeout(1000)
        raise AssertionError("Confirmed quote record was not shown in quote sheet in time")

    def wait_for_customer_confirmed_status(self, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_customer_confirmed_status():
                return
            self.page.wait_for_timeout(1000)
        raise AssertionError("Customer confirmed status was not shown on order detail page in time")

    def wait_for_enter_guarantee_button(self, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_enter_guarantee_button():
                return
            self.page.wait_for_timeout(1000)
        raise AssertionError("Enter guarantee button was not shown on order detail page in time")

    def wait_for_guarantee_status(self, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_guarantee_status():
                return
            self.page.wait_for_timeout(1000)
        raise AssertionError("Guarantee status was not shown on order detail page in time")

    def wait_for_sales_quote_record(
        self,
        *,
        supplier_quote: str,
        sales_quote: str,
        internal_note: str,
        public_note: str,
        timeout_seconds: int = 30,
    ) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_sales_quote_record(
                supplier_quote=supplier_quote,
                sales_quote=sales_quote,
                internal_note=internal_note,
                public_note=public_note,
            ):
                return
            self.page.wait_for_timeout(1000)
        raise AssertionError("Sales quote record was not shown in pricing module in time")

    def wait_for_pricing_quote_row(
        self,
        *,
        supplier_quote: str,
        internal_note: str,
        public_note: str,
        timeout_seconds: int = 60,
    ) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            try:
                self._find_pricing_row(
                    supplier_quote=supplier_quote,
                    internal_note=internal_note,
                    public_note=public_note,
                )
                return
            except AssertionError:
                self.refresh_inquiry_list()
                self.page.wait_for_timeout(3000)
        raise AssertionError("Pricing quote row was not shown in pricing module in time")

    def add_sales_quote_in_pricing(
        self,
        *,
        supplier_quote: str,
        sales_quote: str,
        internal_note: str,
        public_note: str,
    ) -> None:
        with allure.step(f"Add sales quote in pricing module: {sales_quote}"):
            self.wait_for_pricing_quote_row(
                supplier_quote=supplier_quote,
                internal_note=internal_note,
                public_note=public_note,
            )
            self.open_manual_sales_quote_editor()
            pricing_row = self._find_pricing_row(
                supplier_quote=supplier_quote,
                internal_note=internal_note,
                public_note=public_note,
            )
            sales_quote_input = OrderDetailPageLocators.sales_quote_input_in_row(pricing_row)
            sales_quote_input.wait_for(state="visible", timeout=30000)
            self.fill(sales_quote_input, sales_quote, "sales quote amount")
            self.click(OrderDetailPageLocators.save_sales_quote_button(self.page), "save sales quote button")
            OrderDetailPageLocators.manual_sales_quote_button(self.page).wait_for(state="visible", timeout=30000)
            self.wait_for_sales_quote_record(
                supplier_quote=supplier_quote,
                sales_quote=sales_quote,
                internal_note=internal_note,
                public_note=public_note,
            )

    def select_quote_in_pricing(self) -> None:
        with allure.step("Select quote row in pricing module"):
            self.refresh_inquiry_list()
            checkbox_labels = OrderDetailPageLocators.pricing_row_checkbox_labels(self.page)
            if checkbox_labels.count() == 0:
                raise AssertionError("No selectable pricing quote row was found")
            checkbox_labels.last.click(force=True)
            self.page.wait_for_function(
                """
                () => {
                    const card = Array.from(document.querySelectorAll('.ant-card')).find(
                        (node) => (node.innerText || '').includes('核价')
                    );
                    const text = card?.innerText || '';
                    return text.includes('已选中1家航司，1个飞机报价');
                }
                """,
                timeout=30000,
            )

    def preview_and_confirm_quote_in_pricing(
        self,
        *,
        supplier_quote: str,
        sales_quote: str,
        internal_note: str,
        public_note: str,
    ) -> None:
        with allure.step("Preview and confirm quote in pricing module"):
            self.select_quote_in_pricing()
            preview_button = OrderDetailPageLocators.preview_confirm_quote_button(self.page)
            preview_button.wait_for(state="visible", timeout=30000)
            preview_button.click(force=True)
            OrderDetailPageLocators.preview_quote_modal(self.page).wait_for(state="visible", timeout=30000)
            self.click(
                OrderDetailPageLocators.preview_quote_confirm_button(self.page),
                "preview quote confirm button",
            )
            OrderDetailPageLocators.preview_quote_modal(self.page).wait_for(state="hidden", timeout=30000)
            self.wait_for_confirmed_quote_sheet_record(
                supplier_quote=supplier_quote,
                sales_quote=sales_quote,
                internal_note=internal_note,
                public_note=public_note,
            )

    def confirm_quote_scheme_in_quote_sheet(self) -> None:
        with allure.step("Confirm quote scheme in quote sheet"):
            confirm_action = self.page.locator(f"text={self.CONFIRM_SCHEME_TEXT}").first
            confirm_action.wait_for(state="visible", timeout=30000)
            confirm_action.scroll_into_view_if_needed()
            confirm_action.click(force=True)
            self.wait_for_enter_guarantee_button()

    def enter_guarantee(
        self,
        *,
        order_number: str,
        detail_url: str = "",
    ) -> None:
        with allure.step("Enter guarantee from order detail page"):
            button = OrderDetailPageLocators.enter_guarantee_button(self.page)
            button.wait_for(state="visible", timeout=30000)
            button.scroll_into_view_if_needed()
            button.click(force=True)
            modal = OrderDetailPageLocators.enter_guarantee_modal(self.page)
            modal.wait_for(state="visible", timeout=30000)
            if self.ENTER_GUARANTEE_CONFIRM_TEXT not in modal.inner_text():
                raise AssertionError("Enter guarantee confirmation modal was not shown as expected")
            self.click(
                OrderDetailPageLocators.enter_guarantee_confirm_button(self.page),
                "enter guarantee confirm button",
            )
            modal.wait_for(state="hidden", timeout=30000)
            self.open(order_number=order_number, detail_url=detail_url)
            deadline = time.time() + 30
            while time.time() < deadline:
                if self.has_guarantee_status() or not self.has_enter_guarantee_button():
                    return
                self.page.wait_for_timeout(1000)
            raise AssertionError("Order detail page did not finish entering guarantee in time")

    def wait_for_supplier_quote_record(
        self,
        *,
        supplier_quote: str,
        internal_note: str,
        public_note: str,
        timeout_seconds: int = 30,
    ) -> None:
        self.refresh_inquiry_list()
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_supplier_quote_record(
                supplier_quote=supplier_quote,
                internal_note=internal_note,
                public_note=public_note,
            ):
                return
            self.page.wait_for_timeout(1000)
        raise AssertionError("Supplier quote record was not shown on order detail page in time")

    def open_new_quote_entry(self, order_number: str) -> OrderInquiryPage:
        with allure.step(f"Open new quote entry for order: {order_number}"):
            button = OrderDetailPageLocators.new_quote_button(self.page)
            button.wait_for(state="visible", timeout=30000)
            button.scroll_into_view_if_needed()
            button.click(force=True)
            inquiry_page = OrderInquiryPage(self.page, self.environment)
            inquiry_page.ensure_opened_from_new_quote(order_number)
            return inquiry_page
