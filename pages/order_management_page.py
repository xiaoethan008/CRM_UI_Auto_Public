import re
from dataclasses import dataclass

import allure
from playwright.sync_api import Error, TimeoutError

from locators.order_management_page_locators import OrderManagementPageLocators
from pages.base_page import BasePage


@dataclass(frozen=True)
class OrderListCard:
    status: str
    order_number: str
    route: str
    customer_name: str
    customer_source: str
    passenger_count: str
    charter_type: str


class OrderManagementPage(BasePage):
    def open(self) -> None:
        with allure.step("Open order management module"):
            order_list_url = self.environment.get("base_url", "").replace("/user/login", "/order/list")
            last_error: Error | TimeoutError | None = None

            for _ in range(3):
                try:
                    self.page.wait_for_load_state("domcontentloaded")
                    if order_list_url:
                        self.page.goto(order_list_url, wait_until="domcontentloaded")
                    if "#/pc/order/list" not in self.page.url:
                        self.page.evaluate("() => { window.location.hash = '#/pc/order/list'; }")
                    self.page.wait_for_function(
                        """
                        () => {
                            const hash = window.location.hash || '';
                            const hasOrderNumberInput = !!document.querySelector('#dingdanNo');
                            const hasCustomerOrContactInput = !!document.querySelector('#contactName');
                            const hasContactMethodInput = !!document.querySelector('#contactMethod');
                            return hash.includes('/pc/order/list')
                                && hasOrderNumberInput
                                && hasCustomerOrContactInput
                                && hasContactMethodInput;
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
        OrderManagementPageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        OrderManagementPageLocators.order_number_input(self.page).wait_for(state="visible", timeout=30000)
        OrderManagementPageLocators.customer_or_contact_input(self.page).wait_for(state="visible", timeout=30000)
        OrderManagementPageLocators.contact_method_input(self.page).wait_for(state="visible", timeout=30000)
        OrderManagementPageLocators.query_button(self.page).wait_for(state="visible", timeout=30000)
        OrderManagementPageLocators.result_list_container(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(OrderManagementPageLocators.page_shell(self.page), "order management page shell")
        self.wait_visible(OrderManagementPageLocators.order_number_input(self.page), "order number input")
        self.wait_visible(OrderManagementPageLocators.customer_or_contact_input(self.page), "customer or contact input")
        self.wait_visible(OrderManagementPageLocators.contact_method_input(self.page), "contact method input")
        self.wait_visible(OrderManagementPageLocators.query_button(self.page), "order search button")
        self.page.wait_for_function(
            "() => document.querySelectorAll('.ant-tabs-nav .ant-tabs-tab').length >= 6",
            timeout=30000,
        )
        self.page.wait_for_function(
            "() => document.querySelectorAll('.ant-pro-list-container .ant-spin-container .ant-row > div').length > 0",
            timeout=30000,
        )
        self.page.wait_for_timeout(1500)

    def is_on_order_management_page(self) -> bool:
        return "#/pc/order/list" in self.current_url()

    def fill_order_number(self, order_number: str) -> None:
        self.fill(OrderManagementPageLocators.order_number_input(self.page), order_number, "order number")

    def fill_customer_or_contact(self, customer_or_contact: str) -> None:
        self.fill(
            OrderManagementPageLocators.customer_or_contact_input(self.page),
            customer_or_contact,
            "customer or contact",
        )

    def fill_contact_method(self, contact_method: str) -> None:
        self.fill(OrderManagementPageLocators.contact_method_input(self.page), contact_method, "contact method")

    def query(self) -> None:
        self.click(OrderManagementPageLocators.query_button(self.page), "order search button")
        self.wait_for_results_refresh()

    def reset(self) -> None:
        self.click(OrderManagementPageLocators.reset_button(self.page), "order reset button")
        self.page.wait_for_timeout(1000)

    def query_by_order_number(self, order_number: str) -> None:
        with allure.step(f"Query order list by order number: {order_number}"):
            self.fill_order_number(order_number)
            self.query()

    def query_by_customer_or_contact(self, customer_or_contact: str) -> None:
        with allure.step(f"Query order list by customer or contact: {customer_or_contact}"):
            self.fill_customer_or_contact(customer_or_contact)
            self.query()

    def query_by_contact_method(self, contact_method: str) -> None:
        with allure.step(f"Query order list by contact method: {contact_method}"):
            self.fill_contact_method(contact_method)
            self.query()

    def query_by_route(
        self,
        *,
        departure_keywords: tuple[str, ...],
        departure_option_fragments: tuple[str, ...],
        destination_keywords: tuple[str, ...],
        destination_option_fragments: tuple[str, ...],
    ) -> None:
        with allure.step("Query order list by departure and destination"):
            self.choose_first_matching_city(
                input_locator=OrderManagementPageLocators.departure_input(self.page),
                input_name="departure",
                keywords=departure_keywords,
                option_text_fragments=departure_option_fragments,
            )
            self.choose_first_matching_city(
                input_locator=OrderManagementPageLocators.destination_input(self.page),
                input_name="destination",
                keywords=destination_keywords,
                option_text_fragments=destination_option_fragments,
            )
            self.query()

    def choose_first_matching_city(
        self,
        *,
        input_locator,
        input_name: str,
        keywords: tuple[str, ...],
        option_text_fragments: tuple[str, ...],
    ) -> str:
        for keyword in keywords:
            option_text = self.choose_city_option(
                input_locator=input_locator,
                input_name=input_name,
                keyword=keyword,
                option_text_fragments=option_text_fragments,
                require_option=False,
            )
            if option_text:
                return option_text

        fallback_keyword = option_text_fragments[0] if option_text_fragments else keywords[0]
        return self.fill_city_keyword(
            input_locator=input_locator,
            input_name=input_name,
            keyword=fallback_keyword,
        )

    def choose_city_option(
        self,
        *,
        input_locator,
        input_name: str,
        keyword: str,
        option_text_fragments: tuple[str, ...],
        require_option: bool = True,
    ) -> str:
        with allure.step(f"Choose {input_name} filter option using keyword: {keyword}"):
            input_locator.wait_for(state="visible", timeout=30000)
            input_locator.scroll_into_view_if_needed()
            input_locator.click(force=True)
            self.page.wait_for_timeout(300)
            input_locator.fill("")
            input_locator.press_sequentially(keyword)

            try:
                OrderManagementPageLocators.visible_select_options(self.page).first.wait_for(
                    state="visible",
                    timeout=5000,
                )
                self.page.wait_for_timeout(500)
            except TimeoutError:
                if require_option:
                    raise AssertionError(f"No autocomplete options were shown for '{input_name}'")
                return ""

            options = OrderManagementPageLocators.visible_select_options(self.page)
            for index in range(options.count()):
                option = options.nth(index)
                option_text = option.inner_text().strip()
                if not any(fragment in option_text for fragment in option_text_fragments):
                    continue
                option.click(force=True)
                self.page.wait_for_timeout(800)
                return option_text

            if require_option:
                raise AssertionError(
                    f"No autocomplete option containing any of '{option_text_fragments}' was found for '{input_name}'"
                )
            return ""

    def fill_city_keyword(
        self,
        *,
        input_locator,
        input_name: str,
        keyword: str,
    ) -> str:
        with allure.step(f"Fill {input_name} filter keyword directly: {keyword}"):
            input_locator.wait_for(state="visible", timeout=30000)
            input_locator.scroll_into_view_if_needed()
            input_locator.click(force=True)
            self.page.wait_for_timeout(300)
            input_locator.fill("")
            input_locator.press_sequentially(keyword)
            self.page.wait_for_timeout(500)
            return keyword

    def wait_for_results_refresh(self) -> None:
        self.page.wait_for_function(
            """
            () => {
                const list = document.querySelector('.ant-pro-list-container');
                if (!list) {
                    return false;
                }
                const spinner = list.querySelector('.ant-spin-spinning');
                return !spinner;
            }
            """,
            timeout=30000,
        )
        self.page.wait_for_timeout(1500)

    def order_number_value(self) -> str:
        return OrderManagementPageLocators.order_number_input(self.page).input_value().strip()

    def customer_or_contact_value(self) -> str:
        return OrderManagementPageLocators.customer_or_contact_input(self.page).input_value().strip()

    def contact_method_value(self) -> str:
        return OrderManagementPageLocators.contact_method_input(self.page).input_value().strip()

    def status_tab_names(self) -> list[str]:
        tabs = OrderManagementPageLocators.status_tabs(self.page)
        return [tabs.nth(index).inner_text().strip() for index in range(tabs.count())]

    def active_status_tab_name(self) -> str:
        return OrderManagementPageLocators.active_status_tab(self.page).inner_text().strip()

    def click_status_tab(self, tab_index: int) -> None:
        with allure.step(f"Click order status tab index: {tab_index}"):
            tab_name = OrderManagementPageLocators.status_tabs(self.page).nth(tab_index).inner_text().strip()
            OrderManagementPageLocators.status_tabs(self.page).nth(tab_index).click(force=True)
            self.page.wait_for_function(
                "(expected) => document.querySelector('.ant-tabs-tab-active')?.innerText?.trim() === expected",
                arg=tab_name,
                timeout=30000,
            )
            self.wait_for_results_refresh()

    def result_cards(self, limit: int | None = None) -> list[OrderListCard]:
        cards = OrderManagementPageLocators.result_cards(self.page)
        collected_cards: list[OrderListCard] = []

        for index in range(cards.count()):
            lines = self._card_lines(cards.nth(index).inner_text())
            if not lines:
                continue

            collected_cards.append(self._build_card(lines))
            if limit is not None and len(collected_cards) >= limit:
                break

        return collected_cards

    def visible_order_numbers(self, limit: int | None = None) -> list[str]:
        return [card.order_number for card in self.result_cards(limit=limit) if card.order_number]

    def visible_customer_names(self, limit: int | None = None) -> list[str]:
        return [card.customer_name for card in self.result_cards(limit=limit) if card.customer_name]

    def visible_statuses(self, limit: int | None = None) -> list[str]:
        return [card.status for card in self.result_cards(limit=limit) if card.status]

    def visible_routes(self, limit: int | None = None) -> list[str]:
        return [card.route for card in self.result_cards(limit=limit) if card.route]

    def result_card_count(self) -> int:
        return len(self.result_cards())

    def _card_lines(self, card_text: str) -> list[str]:
        return [line.strip() for line in card_text.splitlines() if line.strip()]

    def _build_card(self, lines: list[str]) -> OrderListCard:
        order_number = ""
        for line in lines:
            match = re.search(r"订单号[:：]\s*(\d+)", line)
            if match:
                order_number = match.group(1)
                break

        return OrderListCard(
            status=lines[0] if lines else "",
            order_number=order_number,
            route=self._value_before_label(lines, "出发地-目的地"),
            customer_name=self._value_before_label(lines, "客户姓名"),
            customer_source=self._value_before_label(lines, "客户来源"),
            passenger_count=self._value_before_label(lines, "出行人数"),
            charter_type=self._value_before_label(lines, "包机类型"),
        )

    def _value_before_label(self, lines: list[str], label: str) -> str:
        for index, line in enumerate(lines):
            if line == label:
                return lines[index - 1] if index > 0 else ""
        return ""
