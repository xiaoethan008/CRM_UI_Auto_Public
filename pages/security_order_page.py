import time

import allure
from playwright.sync_api import Error, TimeoutError

from locators.security_order_page_locators import SecurityOrderPageLocators
from pages.base_page import BasePage


class SecurityOrderPage(BasePage):
    SECURITY_LIST_HASH = "#/pc/order/securityList"
    SECURITY_ORDER_TEXT = "\u4fdd\u969c\u8ba2\u5355"

    def open(self) -> None:
        with allure.step("Open security order module"):
            security_list_url = self.environment.get("base_url", "").replace("/user/login", "/order/securityList")
            last_error: Error | TimeoutError | None = None

            for _ in range(3):
                try:
                    self.page.wait_for_load_state("domcontentloaded")
                    if security_list_url:
                        self.page.goto(security_list_url, wait_until="domcontentloaded")
                    if self.SECURITY_LIST_HASH not in self.page.url:
                        # 部分场景下直接跳转后 hash 没有更新，这里主动补一次前端路由切换。
                        self.page.evaluate("() => { window.location.hash = '#/pc/order/securityList'; }")
                    self.page.wait_for_function(
                        """
                        () => {
                            const hash = window.location.hash || '';
                            const itineraryInput = Array.from(document.querySelectorAll('input')).some(
                                (input) => (input.getAttribute('placeholder') || '').includes('航段名称')
                            );
                            const customerOrContactInput = !!document.querySelector('input[id="contactName"]');
                            const searchButton = Array.from(document.querySelectorAll('button')).some(
                                (button) => ((button.innerText || '').replace(/\\s+/g, '')).includes('搜索')
                            );
                            return hash.includes('/pc/order/securityList')
                                && itineraryInput
                                && customerOrContactInput
                                && searchButton;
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
        SecurityOrderPageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        SecurityOrderPageLocators.itinerary_name_input(self.page).wait_for(state="visible", timeout=30000)
        SecurityOrderPageLocators.customer_or_contact_input(self.page).wait_for(state="visible", timeout=30000)
        SecurityOrderPageLocators.search_button(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(SecurityOrderPageLocators.page_shell(self.page), "security order page shell")
        self.wait_visible(SecurityOrderPageLocators.itinerary_name_input(self.page), "itinerary name input")
        self.wait_visible(SecurityOrderPageLocators.customer_or_contact_input(self.page), "customer or contact input")
        self.wait_visible(SecurityOrderPageLocators.search_button(self.page), "security order search button")
        self.page.wait_for_timeout(1000)

    def is_on_security_order_page(self) -> bool:
        return self.SECURITY_LIST_HASH in self.current_url()

    def fill_itinerary_name(self, itinerary_name: str) -> None:
        self.fill(SecurityOrderPageLocators.itinerary_name_input(self.page), itinerary_name, "itinerary name")

    def fill_customer_or_contact(self, customer_or_contact: str) -> None:
        self.fill(
            SecurityOrderPageLocators.customer_or_contact_input(self.page),
            customer_or_contact,
            "customer or contact",
        )

    def search(self) -> None:
        self.click(SecurityOrderPageLocators.search_button(self.page), "security order search button")
        self.page.wait_for_timeout(1000)

    def search_by_itinerary_and_customer_or_contact(
        self,
        *,
        itinerary_name: str,
        customer_or_contact: str,
    ) -> None:
        with allure.step(
            f"Search security order by itinerary '{itinerary_name}' and customer/contact '{customer_or_contact}'"
        ):
            self.fill_itinerary_name(itinerary_name)
            self.fill_customer_or_contact(customer_or_contact)
            self.search()

    def has_search_result_drawer(self) -> bool:
        drawer = SecurityOrderPageLocators.search_result_drawer(self.page)
        try:
            return drawer.count() > 0 and drawer.is_visible()
        except Error:
            return False

    def search_result_card_count(self) -> int:
        if not self.has_search_result_drawer():
            return 0
        return SecurityOrderPageLocators.search_result_cards(self.page).count()

    def search_results_text(self) -> str:
        if not self.has_search_result_drawer():
            return ""
        return SecurityOrderPageLocators.search_result_drawer(self.page).inner_text().strip()

    def has_search_result(self, order_number: str) -> bool:
        if not self.has_search_result_drawer():
            return False
        result = SecurityOrderPageLocators.search_result_order_number(self.page, order_number)
        try:
            return result.count() > 0 and result.is_visible()
        except Error:
            return False

    def wait_for_search_result(self, order_number: str, timeout_seconds: int = 15) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_search_result(order_number):
                return
            self.page.wait_for_timeout(500)
        raise AssertionError(f"Security order search result for order '{order_number}' was not shown in time")

    def wait_for_no_search_results(self, timeout_seconds: int = 15) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if not self.has_search_result_drawer():
                # 搜索抽屉可能比结果卡片渲染得更慢，先等抽屉出现再判断空态。
                self.page.wait_for_timeout(500)
                continue
            if self.search_result_card_count() == 0:
                return
            self.page.wait_for_timeout(500)
        if not self.has_search_result_drawer():
            return
        raise AssertionError("Security order search still showed result cards when no result was expected")

    def open_search_result(self, order_number: str) -> None:
        with allure.step(f"Open security order search result: {order_number}"):
            result_card = SecurityOrderPageLocators.search_result_card(self.page, order_number)
            if result_card.count() == 0:
                result_card = SecurityOrderPageLocators.search_result_order_number(self.page, order_number)
            result_card.wait_for(state="visible", timeout=30000)
            result_card.scroll_into_view_if_needed()
            result_card.click(force=True)

    def wait_for_order_detail_entry(self, order_number: str, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            current_url = self.current_url()
            body_text = self.page.locator("body").inner_text()
            if self.SECURITY_LIST_HASH not in current_url and order_number in current_url:
                return
            if self.SECURITY_LIST_HASH not in current_url and order_number in body_text:
                return
            self.page.wait_for_timeout(500)
        raise AssertionError(f"Security order result did not open a detail page for order '{order_number}' in time")
