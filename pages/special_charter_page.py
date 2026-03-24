import time
from datetime import date, timedelta

import allure
from playwright.sync_api import Error, Locator, TimeoutError

from locators.special_charter_page_locators import SpecialCharterPageLocators
from pages.base_page import BasePage


class SpecialCharterPage(BasePage):
    PAGE_TITLE_TEXT = SpecialCharterPageLocators.PAGE_TITLE_TEXT
    MODAL_FIELD_IDS = {
        "出发地": "chufadi",
        "出发机场": "depAirportId",
        "目的地": "mudidi",
        "降落机场": "arrAirportId",
        "航空公司": "gongyingshangname",
        "执飞飞机": "feijiId",
        "航班日期": "hangbanriqi",
        "特惠价": "price",
        "市场价格": "shichangjia",
    }

    def open(self) -> None:
        with allure.step("Open special charter module"):
            special_charter_url = self.environment.get("base_url", "").replace("/user/login", "/price/")
            last_error: Error | TimeoutError | None = None

            for _ in range(3):
                try:
                    self.page.wait_for_load_state("domcontentloaded")
                    if special_charter_url:
                        self.page.goto(special_charter_url, wait_until="domcontentloaded")
                    if SpecialCharterPageLocators.PAGE_HASH not in self.page.url:
                        self.page.evaluate("() => { window.location.hash = '#/pc/price/'; }")
                    self.page.wait_for_function(
                        """
                        () => {
                            const hash = window.location.hash || '';
                            const hasRegistrationInput = !!document.querySelector('input[id="registrationNo"]');
                            const hasSupplierInput = !!document.querySelector('input[id="gongyingshangname"]');
                            const buttonCount = document.querySelectorAll('button.ant-btn').length;
                            return hash.includes('/pc/price')
                                && hasRegistrationInput
                                && hasSupplierInput
                                && buttonCount >= 4;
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
        SpecialCharterPageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        SpecialCharterPageLocators.search_button(self.page).wait_for(state="visible", timeout=30000)
        SpecialCharterPageLocators.new_button(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(SpecialCharterPageLocators.page_shell(self.page), "special charter page shell")
        self.wait_visible(SpecialCharterPageLocators.search_button(self.page), "special charter search button")
        self.wait_visible(SpecialCharterPageLocators.new_button(self.page), "new special charter button")
        self.page.wait_for_timeout(1000)

    def is_on_special_charter_page(self) -> bool:
        return SpecialCharterPageLocators.PAGE_HASH in self.current_url()

    def page_text(self) -> str:
        root = SpecialCharterPageLocators.page_shell(self.page)
        if root.count() > 0:
            return root.inner_text()
        return self.page.locator("body").inner_text()

    def _digits_only(self, value: str) -> str:
        return "".join(character for character in value if character.isdigit())

    def registration_number_value(self) -> str:
        return SpecialCharterPageLocators.registration_input(self.page).input_value().strip()

    def airline_value(self) -> str:
        return SpecialCharterPageLocators.airline_input(self.page).input_value().strip()

    def fill_registration_number(self, registration_number: str) -> None:
        self.fill(
            SpecialCharterPageLocators.registration_input(self.page),
            registration_number,
            "special charter registration number",
        )

    def query(self) -> None:
        self.click(SpecialCharterPageLocators.search_button(self.page), "special charter search button")
        self.page.wait_for_timeout(1000)

    def reset(self) -> None:
        self.click(SpecialCharterPageLocators.reset_button(self.page), "special charter reset button")
        self.page.wait_for_timeout(1000)

    def query_by_registration_number(self, registration_number: str) -> None:
        with allure.step(f"Query special charter by registration number: {registration_number}"):
            self.fill_registration_number(registration_number)
            self.query()

    def toolbar_button_texts(self) -> list[str]:
        return [
            SpecialCharterPageLocators.new_button(self.page).inner_text().strip(),
            SpecialCharterPageLocators.export_button(self.page).inner_text().strip(),
        ]

    def result_row_count(self) -> int:
        rows = SpecialCharterPageLocators.result_rows(self.page)
        count = 0
        for index in range(rows.count()):
            row_text = rows.nth(index).inner_text().strip()
            if not row_text or "暂无数据" in row_text:
                continue
            count += 1
        return count

    def row_values(self, row_index: int) -> dict[str, str]:
        cells = SpecialCharterPageLocators.result_row_cells(self.page, row_index)
        values = [cells.nth(index).inner_text().strip() for index in range(cells.count())]
        if len(values) < 8:
            raise AssertionError(f"Special charter result row had too few cells: {values!r}")

        return {
            "departure": values[1],
            "destination": values[2],
            "flight_date": values[3],
            "aircraft_model": values[4],
            "registration_number": values[5],
            "seat_count": values[6],
            "airline": values[7],
            "price": values[8] if len(values) > 8 else "",
            "status": values[9] if len(values) > 9 else "",
            "raw": " | ".join(values),
        }

    def first_result_row(self) -> dict[str, str]:
        if self.result_row_count() == 0:
            raise AssertionError("Special charter page did not show any result rows")
        return self.row_values(0)

    def visible_registration_numbers(self, limit: int = 5) -> list[str]:
        registrations: list[str] = []
        rows = SpecialCharterPageLocators.result_rows(self.page)

        for index in range(rows.count()):
            if len(registrations) >= limit:
                break
            row_text = rows.nth(index).inner_text().strip()
            if not row_text or "暂无数据" in row_text:
                continue
            registrations.append(self.row_values(index)["registration_number"])

        return registrations

    def wait_for_registration_result(self, registration_number: str, timeout_seconds: int = 15) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            visible_registration_numbers = self.visible_registration_numbers(limit=5)
            if visible_registration_numbers and all(
                visible_registration_number == registration_number
                for visible_registration_number in visible_registration_numbers
            ):
                return
            self.page.wait_for_timeout(500)
        raise AssertionError(
            "Special charter search did not return the expected registration number in time. "
            f"expected={registration_number!r}, actual={self.visible_registration_numbers(limit=5)!r}"
        )

    def open_create_modal(self) -> None:
        with allure.step("Open special charter create modal"):
            self.click(SpecialCharterPageLocators.new_button(self.page), "new special charter button")
            SpecialCharterPageLocators.modal(self.page).wait_for(state="visible", timeout=30000)
            modal_title = SpecialCharterPageLocators.modal_title(self.page).inner_text().strip()
            if SpecialCharterPageLocators.MODAL_TITLE_TEXT not in modal_title:
                raise AssertionError(f"Unexpected special charter modal title: {modal_title!r}")

    def is_create_modal_visible(self) -> bool:
        modal = SpecialCharterPageLocators.modal(self.page)
        try:
            return modal.count() > 0 and modal.is_visible()
        except Error:
            return False

    def _modal_input_by_label(self, label_text: str) -> Locator:
        field_id = self.MODAL_FIELD_IDS.get(label_text)
        if not field_id:
            raise AssertionError(f"Special charter modal input id was not configured for field: {label_text}")
        input_locator = SpecialCharterPageLocators.modal(self.page).locator(f'input[id="{field_id}"]').first
        input_locator.wait_for(state="visible", timeout=30000)
        return input_locator

    def _modal_select_container_by_label(self, label_text: str) -> Locator:
        field_id = self.MODAL_FIELD_IDS.get(label_text)
        if not field_id:
            raise AssertionError(f"Special charter modal select id was not configured for field: {label_text}")
        container = (
            SpecialCharterPageLocators.modal(self.page)
            .locator(f'input[id="{field_id}"]')
            .first.locator("xpath=ancestor::div[contains(@class,'ant-select')][1]")
        )
        container.wait_for(state="visible", timeout=30000)
        return container

    def _choose_first_visible_option(self) -> str:
        options = self.page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option")
        options.first.wait_for(state="visible", timeout=10000)
        option_text = options.first.inner_text().strip()
        options.first.click(force=True)
        self.page.wait_for_timeout(500)
        return option_text

    def _choose_modal_autocomplete_option(self, label_text: str, keyword: str) -> str:
        input_locator = self._modal_input_by_label(label_text)
        input_locator.click(force=True)
        input_locator.fill("")
        input_locator.press_sequentially(keyword)
        return self._choose_first_visible_option()

    def _choose_first_matching_modal_autocomplete_option(self, label_text: str, keywords: tuple[str, ...]) -> str:
        last_error: AssertionError | None = None
        for keyword in keywords:
            try:
                return self._choose_modal_autocomplete_option(label_text, keyword)
            except (AssertionError, TimeoutError) as error:
                last_error = AssertionError(str(error))
                self.page.wait_for_timeout(500)
        raise last_error or AssertionError(f"No autocomplete option was found for field: {label_text}")

    def _choose_modal_select_first_option(self, label_text: str) -> str:
        container = self._modal_select_container_by_label(label_text)
        container.click(force=True)
        return self._choose_first_visible_option()

    def _choose_modal_radio(self, option_text: str) -> None:
        radio = SpecialCharterPageLocators.modal(self.page).locator(
            ".ant-radio-wrapper",
            has_text=option_text,
        ).first
        radio.click(force=True)
        self.page.wait_for_timeout(300)

    def _modal_range_picker(self) -> Locator:
        picker = SpecialCharterPageLocators.modal(self.page).locator(".ant-picker-range").first
        picker.wait_for(state="visible", timeout=30000)
        return picker

    def _choose_modal_date_range(self, start_date: date, end_date: date) -> None:
        picker = self._modal_range_picker()
        picker.click(force=True)
        dropdown = self.page.locator(".ant-picker-dropdown:not(.ant-picker-dropdown-hidden)").first
        dropdown.wait_for(state="visible", timeout=30000)

        target_header = f"{start_date.year}年{start_date.month}月"
        header = dropdown.locator(".ant-picker-header-view").first
        for _ in range(12):
            if header.inner_text().strip() == target_header:
                break
            dropdown.locator(".ant-picker-header-next-btn").first.click(force=True)
            self.page.wait_for_timeout(300)

        dropdown.locator(f'td[title="{start_date.isoformat()}"] .ant-picker-cell-inner').first.click(force=True)
        self.page.wait_for_timeout(300)
        dropdown.locator(f'td[title="{end_date.isoformat()}"] .ant-picker-cell-inner').first.click(force=True)
        self.page.wait_for_timeout(500)

    def _success_notice_text(self) -> str:
        notices = SpecialCharterPageLocators.success_notices(self.page)
        texts = []
        for index in range(notices.count()):
            text = notices.nth(index).inner_text().strip()
            if text:
                texts.append(text)
        return " | ".join(texts)

    def fill_special_price(self, price: str) -> None:
        self.fill(self._modal_input_by_label("特惠价"), price, "special charter special price")

    def fill_market_price(self, price: str) -> None:
        market_price_input = self._modal_input_by_label("市场价格")
        if market_price_input.is_disabled():
            return
        self.fill(market_price_input, price, "special charter market price")

    def save_create_modal(self) -> None:
        self.click(SpecialCharterPageLocators.modal_confirm_button(self.page), "special charter modal confirm button")
        modal = SpecialCharterPageLocators.modal(self.page)
        deadline = time.time() + 20
        while time.time() < deadline:
            notice_text = self._success_notice_text()
            try:
                if modal.count() == 0 or modal.is_hidden():
                    return
            except Error:
                return
            if SpecialCharterPageLocators.SUCCESS_TEXT in notice_text:
                self.page.wait_for_timeout(1000)
                return
            self.page.wait_for_timeout(500)
        raise AssertionError("Special charter create modal did not close or show a success notice in time")

    def wait_for_created_first_row(
        self,
        *,
        departure_fragment: str,
        destination_fragment: str,
        price_text: str,
        status_text: str,
        timeout_seconds: int = 30,
    ) -> dict[str, str]:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            self.page.reload(wait_until="domcontentloaded")
            self.wait_until_ready()
            first_row = self.first_result_row()
            if (
                departure_fragment in first_row["departure"]
                and destination_fragment in first_row["destination"]
                and self._digits_only(price_text) in self._digits_only(first_row["price"])
                and status_text in first_row["status"]
            ):
                return first_row
            self.page.wait_for_timeout(1000)
        raise AssertionError(
            "Created special charter record was not shown at the top of the list in time. "
            f"expected departure={departure_fragment!r}, destination={destination_fragment!r}, "
            f"price={price_text!r}, status={status_text!r}, actual={self.first_result_row()!r}"
        )

    def _row_contains_price(self, row_index: int, price_text: str) -> bool:
        row_values = self.row_values(row_index)
        return self._digits_only(price_text) in self._digits_only(row_values["price"])

    def wait_until_price_row_removed(self, price_text: str, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            self.page.reload(wait_until="domcontentloaded")
            self.wait_until_ready()
            if self.result_row_count() == 0:
                return
            if not any(
                self._row_contains_price(index, price_text)
                for index in range(min(self.result_row_count(), 10))
            ):
                return
            self.page.wait_for_timeout(1000)
        raise AssertionError(f"Special charter row with price '{price_text}' was not removed in time")

    def delete_first_row(self, price_text: str) -> None:
        with allure.step(f"Delete created special charter row: {price_text}"):
            self.page.reload(wait_until="domcontentloaded")
            self.wait_until_ready()
            first_row = self.first_result_row()
            if self._digits_only(price_text) not in self._digits_only(first_row["price"]):
                raise AssertionError(
                    "The first special charter row did not match the created record before delete. "
                    f"expected_price={price_text!r}, actual_row={first_row!r}"
                )

            delete_action = SpecialCharterPageLocators.result_row_action_links(self.page, 0).nth(2)
            delete_action.scroll_into_view_if_needed()
            delete_action.evaluate("(node) => node.click()")
            SpecialCharterPageLocators.delete_confirm_popover(self.page).wait_for(state="visible", timeout=10000)
            self.click(
                SpecialCharterPageLocators.delete_confirm_button(self.page),
                "special charter delete confirm button",
            )
            self.wait_until_price_row_removed(price_text)

    def create_special_charter(
        self,
        *,
        departure_keywords: tuple[str, ...] = ("上海", "北京", "武汉"),
        destination_keywords: tuple[str, ...] = ("北京", "东京", "桂林"),
        airline_keywords: tuple[str, ...] = ("航空", "Air"),
        departure_date: date | None = None,
        end_date: date | None = None,
        special_price: str,
        market_price: str,
        status_text: str = "下架",
    ) -> dict[str, str]:
        departure_date = departure_date or (date.today() + timedelta(days=7))
        end_date = end_date or (departure_date + timedelta(days=1))

        with allure.step("Create special charter record"):
            self.open_create_modal()
            departure_text = self._choose_first_matching_modal_autocomplete_option("出发地", departure_keywords)
            self._choose_modal_select_first_option("出发机场")
            destination_text = self._choose_first_matching_modal_autocomplete_option("目的地", destination_keywords)
            self._choose_modal_select_first_option("降落机场")
            airline_text = self._choose_first_matching_modal_autocomplete_option("航空公司", airline_keywords)
            aircraft_text = self._choose_modal_select_first_option("执飞飞机")
            self._choose_modal_date_range(departure_date, end_date)
            self.fill_special_price(special_price)
            self.fill_market_price(market_price)
            self._choose_modal_radio(status_text)
            self.save_create_modal()

            first_row = self.wait_for_created_first_row(
                departure_fragment=departure_keywords[0],
                destination_fragment=destination_keywords[0],
                price_text=special_price,
                status_text=status_text,
            )

            return {
                "departure": departure_text,
                "destination": destination_text,
                "airline": airline_text,
                "aircraft": aircraft_text,
                "special_price": special_price,
                "market_price": market_price,
                "status": status_text,
                "first_row": first_row["raw"],
            }
