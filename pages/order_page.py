import allure
import time
from datetime import date, timedelta

from playwright.sync_api import Error, Locator, TimeoutError

from locators.order_page_locators import OrderPageLocators
from pages.base_page import BasePage


class OrderPage(BasePage):
    CUSTOMER_INFO_TEXT = "\u5ba2\u6237\u4fe1\u606f"
    ITINERARY_INFO_TEXT = "\u884c\u7a0b\u4fe1\u606f"
    CUSTOMER_NAME_LABEL = "\u5ba2\u6237\u540d\u79f0"
    CONTACT_TEL_LABEL = "\u8054\u7cfb\u7535\u8bdd"
    CONTACT_EMAIL_LABEL = "\u90ae\u7bb1"
    SUCCESS_TEXTS = ("\u6210\u529f", "\u63d0\u4ea4", "\u9886\u53d6")
    POSSIBLE_DUPLICATE_ORDER_TEXT = "\u53ef\u80fd\u5b58\u5728\u76f8\u540c\u8ba2\u5355"
    CONTINUE_SUBMIT_ORDER_TEXTS = (
        "\u4ecd\u8981\u4e0b\u5355",
        "\u4ecd\u9700\u4e0b\u5355",
    )

    def open(self) -> None:
        with allure.step("Open order add module"):
            order_url = self.environment.get("base_url", "").replace("/user/login", "/order/add")
            last_error: Error | TimeoutError | None = None

            for _ in range(3):
                try:
                    self.page.wait_for_load_state("domcontentloaded")
                    if order_url:
                        self.page.goto(order_url, wait_until="domcontentloaded")
                    if "#/pc/order/add" not in self.page.url:
                        self.page.evaluate("() => { window.location.hash = '#/pc/order/add'; }")
                    self.page.wait_for_function(
                        """
                        () => {
                            const hash = window.location.hash || '';
                            const hasCustomerContactInput =
                                document.querySelectorAll('input.ant-input.ant-dropdown-trigger').length >= 1;
                            return hash.includes('/pc/order/add') && hasCustomerContactInput;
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
        OrderPageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        OrderPageLocators.customer_contact_search_input(self.page).wait_for(state="visible", timeout=30000)
        OrderPageLocators.submit_button(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(OrderPageLocators.page_shell(self.page), "order page shell")
        self.wait_visible(OrderPageLocators.customer_contact_search_input(self.page), "customer contact search input")
        self.wait_visible(OrderPageLocators.submit_button(self.page), "submit and claim button")
        self.page.wait_for_function(
            """
            ([customerInfoText, itineraryInfoText]) => {
                const bodyText = document.body?.innerText || '';
                return bodyText.includes(customerInfoText) && bodyText.includes(itineraryInfoText);
            }
            """,
            arg=[self.CUSTOMER_INFO_TEXT, self.ITINERARY_INFO_TEXT],
            timeout=30000,
        )
        self.page.wait_for_timeout(1500)

    def is_on_order_add_page(self) -> bool:
        return "#/pc/order/add" in self.current_url()

    def _field_container_by_label(self, label_text: str) -> Locator:
        return self.page.locator(
            ".ant-form-item",
            has=self.page.locator(".ant-form-item-label", has_text=label_text),
        ).first

    def _text_input_value_by_label(self, label_text: str) -> str:
        container = self._field_container_by_label(label_text)
        if container.count() == 0:
            raise AssertionError(f"Field with label '{label_text}' was not found")

        value = container.evaluate(
            """
            (node) => {
                const input = node.querySelector('input.ant-input, textarea.ant-input');
                return input ? (input.value || '') : '';
            }
            """
        )
        return value.strip()

    def _select_text_by_input_id(self, input_id: str) -> str:
        value = self.page.evaluate(
            """
            (expectedId) => {
                const input = document.querySelector(`input[id="${expectedId}"]`);
                const select = input ? input.closest('.ant-select') : null;
                if (!select) {
                    return '';
                }
                const selectionItem = select.querySelector('.ant-select-selection-item');
                const placeholder = select.querySelector('.ant-select-selection-placeholder');
                const text = selectionItem?.textContent || placeholder?.textContent || select.textContent || '';
                return text.trim();
            }
            """,
            input_id,
        )
        return value.strip()

    def customer_type_value(self) -> str:
        return self._select_text_by_input_id("customerType")

    def customer_source_value(self) -> str:
        return self._select_text_by_input_id("customerSource")

    def customer_name_value(self) -> str:
        value = self.page.evaluate(
            """
            () => {
                const disabledInputs = Array.from(document.querySelectorAll('input.ant-input.ant-input-disabled'));
                const target = disabledInputs.find((input) => !(input.placeholder || '').trim());
                return (target?.value || '').trim();
            }
            """
        )
        return value.strip()

    def contact_tel_value(self) -> str:
        value = self.page.evaluate(
            """
            () => {
                const disabledInputs = Array.from(document.querySelectorAll('input.ant-input.ant-input-disabled'));
                const target = disabledInputs.find((input) => {
                    const value = (input.value || '').trim();
                    return /\\d{3}\\*+\\d{4}/.test(value) || value.includes('+');
                });
                return (target?.value || '').trim();
            }
            """
        )
        return value.strip()

    def contact_email_value(self) -> str:
        value = self.page.evaluate(
            """
            () => {
                const input = document.querySelector('input[id="contactEmail"]');
                return (input?.value || '').trim();
            }
            """
        )
        return value.strip()

    def search_customer_contact(self, contact_name: str) -> None:
        with allure.step(f"Search customer contact on order page: {contact_name}"):
            search_input = OrderPageLocators.customer_contact_search_input(self.page)
            search_input.scroll_into_view_if_needed()
            search_input.click(force=True)
            search_input.fill("")
            search_input.press_sequentially(contact_name)
            self.page.wait_for_function(
                "() => document.querySelectorAll('.ant-dropdown-menu-item').length > 0",
                timeout=30000,
            )
            self.page.wait_for_timeout(500)

    def select_customer_contact(self, contact_name: str) -> str:
        with allure.step(f"Select customer contact from suggestions: {contact_name}"):
            self.search_customer_contact(contact_name)
            items = OrderPageLocators.customer_contact_dropdown_items(self.page)
            item_count = items.count()
            if item_count == 0:
                raise AssertionError(f"No customer contact suggestions were shown for '{contact_name}'")

            for index in range(item_count):
                item = items.nth(index)
                item_text = item.inner_text().strip()
                if contact_name not in item_text:
                    continue

                item.click(force=True)
                self._wait_for_customer_backfill()
                return item_text

            raise AssertionError(f"Customer contact suggestion containing '{contact_name}' was not found")

    def _wait_for_customer_backfill(self, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds

        while time.time() < deadline:
            customer_name = self.customer_name_value()
            contact_tel = self.contact_tel_value()
            contact_email = self.contact_email_value()
            if customer_name and (contact_tel or contact_email):
                return
            self.page.wait_for_timeout(1000)

        raise AssertionError("Customer info was not backfilled after selecting the customer contact")

    def _autocomplete_input(self, input_id: str) -> Locator:
        locator = OrderPageLocators.select_input(self.page, input_id)
        locator.wait_for(state="visible", timeout=30000)
        locator.scroll_into_view_if_needed()
        return locator

    def choose_autocomplete_option(
        self,
        *,
        input_id: str,
        keyword: str,
        option_text_fragments: tuple[str, ...] | None = None,
        require_option: bool = True,
    ) -> str:
        with allure.step(f"Choose autocomplete option for {input_id} using keyword: {keyword}"):
            input_locator = self._autocomplete_input(input_id)
            input_locator.click(force=True)
            self.page.wait_for_timeout(300)
            input_locator.fill("")
            input_locator.press_sequentially(keyword)
            try:
                OrderPageLocators.visible_select_options(self.page).first.wait_for(state="visible", timeout=5000)
                self.page.wait_for_timeout(500)
            except TimeoutError:
                if require_option:
                    raise AssertionError(f"No autocomplete options were shown for '{input_id}'")
                return ""

            options = OrderPageLocators.visible_select_options(self.page)
            option_count = options.count()
            for index in range(option_count):
                option_text = options.nth(index).inner_text().strip()
                if option_text_fragments is not None and not any(
                    fragment in option_text for fragment in option_text_fragments
                ):
                    continue
                options.nth(index).click(force=True)
                self.page.wait_for_timeout(800)
                return option_text

            if option_count == 0:
                if require_option:
                    raise AssertionError(f"No autocomplete options were shown for '{input_id}'")
                return ""

            if option_text_fragments is not None:
                if not require_option:
                    return ""
                raise AssertionError(
                    f"No autocomplete option containing any of '{option_text_fragments}' was found for '{input_id}'"
                )

            fallback_text = options.first.inner_text().strip()
            options.first.click(force=True)
            self.page.wait_for_timeout(800)
            return fallback_text

    def choose_first_matching_option(
        self,
        *,
        input_id: str,
        keywords: tuple[str, ...],
        option_text_fragments: tuple[str, ...],
        require_option: bool = True,
    ) -> str:
        for keyword in keywords:
            option_text = self.choose_autocomplete_option(
                input_id=input_id,
                keyword=keyword,
                option_text_fragments=option_text_fragments,
                require_option=False,
            )
            if option_text:
                return option_text

        if require_option:
            raise AssertionError(
                f"No autocomplete option containing any of '{option_text_fragments}' was found for '{input_id}'"
            )
        return ""

    def choose_travel_date(self, target_date: date) -> None:
        with allure.step(f"Choose travel date: {target_date.isoformat()}"):
            input_locator = OrderPageLocators.select_input(self.page, "yudingriqi_0")
            input_locator.click(force=True)
            OrderPageLocators.visible_picker_dropdown(self.page).first.wait_for(state="visible", timeout=30000)

            target_header = f"{target_date.year}\u5e74{target_date.month}\u6708"
            header = self.page.locator(
                ".ant-picker-dropdown:not(.ant-picker-dropdown-hidden) .ant-picker-header-view"
            ).first

            for _ in range(12):
                current_header = header.inner_text().strip()
                if current_header == target_header:
                    break
                self.page.locator(
                    ".ant-picker-dropdown:not(.ant-picker-dropdown-hidden) .ant-picker-header-next-btn"
                ).first.click(force=True)
                self.page.wait_for_timeout(300)
            else:
                raise AssertionError(f"Unable to navigate date picker to '{target_header}'")

            day_text = str(target_date.day)
            cells = self.page.locator(
                ".ant-picker-dropdown:not(.ant-picker-dropdown-hidden) "
                ".ant-picker-cell.ant-picker-cell-in-view .ant-picker-cell-inner"
            )
            for index in range(cells.count()):
                if cells.nth(index).inner_text().strip() != day_text:
                    continue
                cells.nth(index).click(force=True)
                self.page.wait_for_timeout(500)
                return

            raise AssertionError(f"Travel date day '{day_text}' was not found in current picker view")

    def choose_takeoff_time(self, hour: int, minute: int) -> None:
        with allure.step(f"Choose expected takeoff time: {hour:02d}:{minute:02d}"):
            input_locator = OrderPageLocators.select_input(self.page, "takeofftime_0")
            input_locator.click(force=True)
            OrderPageLocators.visible_picker_dropdown(self.page).first.wait_for(state="visible", timeout=30000)

            columns = self.page.locator(
                ".ant-picker-dropdown:not(.ant-picker-dropdown-hidden) .ant-picker-time-panel-column"
            )
            if columns.count() < 2:
                raise AssertionError("Time picker columns were not found")

            self._choose_time_cell(columns.nth(0), f"{hour:02d}")
            self._choose_time_cell(columns.nth(1), f"{minute:02d}")
            self.page.locator(
                ".ant-picker-dropdown:not(.ant-picker-dropdown-hidden) .ant-picker-ok button"
            ).first.click(force=True)
            self.page.wait_for_timeout(500)

    def _choose_time_cell(self, column: Locator, expected_text: str) -> None:
        cells = column.locator(".ant-picker-time-panel-cell")
        for index in range(cells.count()):
            cell = cells.nth(index)
            cell_text = cell.locator(".ant-picker-time-panel-cell-inner").inner_text().strip()
            if cell_text != expected_text:
                continue
            clicked = cell.evaluate(
                """
                (node) => {
                    node.scrollIntoView({ block: 'nearest' });
                    node.click();
                    return true;
                }
                """
            )
            if not clicked:
                cell.click(force=True)
            self.page.wait_for_timeout(300)
            return
        raise AssertionError(f"Time option '{expected_text}' was not found")

    def fill_trip_details(
        self,
        *,
        departure_keywords: tuple[str, ...] = ("北京", "beijing"),
        departure_option_fragments: tuple[str, ...] = ("\u5317\u4eac",),
        departure_airport_keywords: tuple[str, ...] = ("pek",),
        destination_keywords: tuple[str, ...] = ("上海", "shanghai"),
        destination_option_fragments: tuple[str, ...] = ("\u4e0a\u6d77",),
        destination_airport_keywords: tuple[str, ...] = ("sha",),
        departure_date: date | None = None,
        takeoff_hour: int = 10,
        takeoff_minute: int = 0,
        passenger_count: int = 2,
        customer_remark: str = "",
        internal_remark: str = "",
    ) -> dict[str, str]:
        departure_date = departure_date or (date.today() + timedelta(days=7))

        departure_text = self.choose_first_matching_option(
            input_id="chufadi_0",
            keywords=departure_keywords,
            option_text_fragments=departure_option_fragments,
        )
        destination_text = self.choose_first_matching_option(
            input_id="mudedi_0",
            keywords=destination_keywords,
            option_text_fragments=destination_option_fragments,
        )
        departure_airport_text = self.choose_first_available_airport(
            input_id="chufadijichang_0_id",
            airport_keywords=departure_airport_keywords,
        )
        destination_airport_text = self.choose_first_available_airport(
            input_id="mudedijichang_0_id",
            airport_keywords=destination_airport_keywords,
        )
        self.choose_travel_date(departure_date)
        self.choose_takeoff_time(takeoff_hour, takeoff_minute)
        self.fill(
            OrderPageLocators.passenger_count_input(self.page),
            str(passenger_count),
            "passenger count",
        )

        if customer_remark:
            self.fill(OrderPageLocators.customer_remark_textarea(self.page), customer_remark, "customer remark")
        if internal_remark:
            self.fill(
                OrderPageLocators.internal_remark_textarea(self.page),
                internal_remark,
                "internal remark",
            )

        return {
            "departure": departure_text,
            "departure_airport": departure_airport_text,
            "destination": destination_text,
            "destination_airport": destination_airport_text,
            "departure_date": departure_date.isoformat(),
            "takeoff_time": f"{takeoff_hour:02d}:{takeoff_minute:02d}",
            "passenger_count": str(passenger_count),
        }

    def choose_first_available_airport(self, *, input_id: str, airport_keywords: tuple[str, ...]) -> str:
        if not airport_keywords:
            return ""

        for airport_keyword in airport_keywords:
            airport_text = self.choose_autocomplete_option(
                input_id=input_id,
                keyword=airport_keyword,
                require_option=False,
            )
            if airport_text:
                return airport_text

        return ""

    def validation_errors(self) -> list[str]:
        errors = OrderPageLocators.validation_errors(self.page)
        return [
            errors.nth(index).inner_text().strip()
            for index in range(errors.count())
            if errors.nth(index).inner_text().strip()
        ]

    def _has_possible_duplicate_order_modal(self) -> bool:
        modal_text = self.page.evaluate(
            """
            () => Array.from(document.querySelectorAll('.ant-modal'))
                .map((node) => (node.textContent || '').trim())
                .filter(Boolean)
                .join(' | ')
            """
        )
        return self.POSSIBLE_DUPLICATE_ORDER_TEXT in modal_text

    def _confirm_continue_submit_order(self) -> None:
        for button_text in self.CONTINUE_SUBMIT_ORDER_TEXTS:
            continue_button = self.page.get_by_role("button", name=button_text)
            if continue_button.count() == 0:
                continue
            continue_button.first.click(force=True)
            self.page.wait_for_timeout(1000)
            return

        raise AssertionError("Duplicate-order modal was shown, but the continue-submit button was not found")

    def submit_order(self, timeout_seconds: int = 30) -> None:
        with allure.step("Submit order"):
            self.click(OrderPageLocators.submit_button(self.page), "submit and claim button")
            deadline = time.time() + timeout_seconds
            success_message_seen = False

            while time.time() < deadline:
                if self._has_possible_duplicate_order_modal():
                    self._confirm_continue_submit_order()

                current_url = self.current_url()
                if "#/pc/order/detail/" in current_url:
                    return
                if "#/pc/order/add" not in current_url:
                    return

                message_text = self.page.evaluate(
                    """
                    () => Array.from(document.querySelectorAll('.ant-message-notice'))
                        .map((node) => (node.textContent || '').trim())
                        .filter(Boolean)
                        .join(' | ')
                    """
                )
                if message_text and any(expected_text in message_text for expected_text in self.SUCCESS_TEXTS):
                    success_message_seen = True

                current_errors = self.validation_errors()
                if current_errors:
                    raise AssertionError(f"Order submission validation failed: {current_errors}")

                self.page.wait_for_timeout(1000)

            if success_message_seen:
                detail_deadline = time.time() + 20
                while time.time() < detail_deadline:
                    current_url = self.current_url()
                    if "#/pc/order/detail/" in current_url:
                        return
                    if "#/pc/order/add" not in current_url:
                        return
                    self.page.wait_for_timeout(1000)
                raise AssertionError("Order submission showed success, but did not redirect to order detail page")

            raise AssertionError("Order submission did not finish within the expected time")
