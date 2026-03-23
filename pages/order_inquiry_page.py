import re

import allure

from locators.order_inquiry_page_locators import OrderInquiryPageLocators
from pages.base_page import BasePage


class OrderInquiryPage(BasePage):
    def wait_until_ready(self, order_number: str) -> None:
        OrderInquiryPageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        OrderInquiryPageLocators.summary_bar(self.page).wait_for(state="visible", timeout=30000)
        OrderInquiryPageLocators.selected_counter(self.page).wait_for(state="visible", timeout=30000)
        OrderInquiryPageLocators.precision_search_button(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(OrderInquiryPageLocators.page_shell(self.page), "order inquiry page shell")
        self.wait_visible(OrderInquiryPageLocators.summary_bar(self.page), "order inquiry summary bar")
        self.wait_visible(OrderInquiryPageLocators.selected_counter(self.page), "selected supplier counter")
        self.page.wait_for_function(
            """
            (expectedOrderNumber) => {
                const hash = window.location.hash || '';
                const bodyText = document.body?.innerText || '';
                return hash.includes(`/pc/order/manage/1/${expectedOrderNumber}`)
                    && bodyText.includes('航空公司管理')
                    && bodyText.includes('发起询价');
            }
            """,
            arg=order_number,
            timeout=30000,
        )
        self.page.wait_for_timeout(1000)

    def is_on_inquiry_page(self, order_number: str) -> bool:
        return f"#/pc/order/manage/1/{order_number}" in self.current_url()

    def summary_text(self) -> str:
        return OrderInquiryPageLocators.summary_bar(self.page).inner_text().strip()

    def selected_counter_text(self) -> str:
        return OrderInquiryPageLocators.selected_counter(self.page).inner_text().strip()

    def selected_counter_numbers(self) -> tuple[int, int]:
        counter_text = self.selected_counter_text().replace("\xa0", " ")
        match = re.search(r"已选\s*(\d+)\s*家航司\s*(\d+)\s*架飞机", counter_text)
        if not match:
            raise AssertionError(f"Unable to parse selected counter text: {counter_text}")
        return int(match.group(1)), int(match.group(2))

    def page_text(self) -> str:
        return self.page.locator("body").inner_text()

    def expand_first_supplier(self) -> None:
        with allure.step("Expand the first supplier result group"):
            expand_icons = OrderInquiryPageLocators.supplier_expand_icons(self.page)
            if expand_icons.count() == 0:
                raise AssertionError("No expandable supplier result was found on inquiry page")

            expand_icons.first.click(force=True)
            self.page.wait_for_function(
                """
                () => {
                    const activeItem = document.querySelector('.ant-collapse-item.ant-collapse-item-active.ant-collapse-no-arrow');
                    return !!activeItem && activeItem.querySelectorAll('.ant-collapse-content input.ant-checkbox-input').length > 0;
                }
                """,
                timeout=30000,
            )

    def select_first_aircraft_from_first_supplier(self) -> None:
        with allure.step("Select the first aircraft under the first supplier"):
            self.expand_first_supplier()
            aircraft_checkboxes = OrderInquiryPageLocators.active_supplier_aircraft_checkboxes(self.page)
            if aircraft_checkboxes.count() == 0:
                raise AssertionError("Expanded supplier result does not contain selectable aircraft")

            aircraft_checkboxes.first.check(force=True)
            self.page.wait_for_function(
                """
                () => {
                    const text = document.querySelector('.shop')?.innerText || '';
                    return /已选\\s*1\\s*家航司\\s*1\\s*架飞机/.test(text);
                }
                """,
                timeout=30000,
            )

    def open_quote_drawer(self) -> None:
        with allure.step("Open quote drawer from selected aircraft"):
            _, selected_aircraft_count = self.selected_counter_numbers()
            if selected_aircraft_count <= 0:
                raise AssertionError("No aircraft is selected, quote drawer cannot be opened")

            OrderInquiryPageLocators.selected_counter(self.page).click(force=True)
            OrderInquiryPageLocators.quote_drawer(self.page).wait_for(state="visible", timeout=30000)

    def submit_quote(
        self,
        *,
        supplier_quote: str,
        public_note: str,
        internal_note: str,
    ) -> None:
        with allure.step(f"Submit quote for selected aircraft: {supplier_quote}"):
            self.open_quote_drawer()
            self.fill(
                OrderInquiryPageLocators.quote_price_input(self.page),
                supplier_quote,
                "supplier quote amount",
            )
            self.fill(
                OrderInquiryPageLocators.public_note_textarea(self.page),
                public_note,
                "public quote note",
            )
            self.fill(
                OrderInquiryPageLocators.internal_note_textarea(self.page),
                internal_note,
                "internal quote note",
            )
            self.click(OrderInquiryPageLocators.quote_confirm_button(self.page), "quote confirm button")
            OrderInquiryPageLocators.quote_drawer(self.page).wait_for(state="hidden", timeout=30000)
            OrderInquiryPageLocators.success_message(self.page).wait_for(state="visible", timeout=30000)
            self.page.wait_for_function(
                """
                () => {
                    const text = document.querySelector('.shop')?.innerText || '';
                    return /已选\\s*0\\s*家航司\\s*0\\s*架飞机/.test(text);
                }
                """,
                timeout=30000,
            )

    def ensure_opened_from_new_quote(self, order_number: str) -> None:
        with allure.step(f"Ensure inquiry page is opened for order: {order_number}"):
            self.wait_until_ready(order_number)
