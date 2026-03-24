import time

import allure
from playwright.sync_api import Error, TimeoutError

from locators.security_order_detail_page_locators import SecurityOrderDetailPageLocators
from pages.base_page import BasePage


class SecurityOrderDetailPage(BasePage):
    SECURITY_DETAIL_HASH = "#/pc/order/securityDetail"
    SECURITY_DETAIL_TEXT = "保障详情"
    GUARANTEE_NODE_TEXT = "保障节点"

    def open(self, *, order_number: str, itinerary_id: str, detail_url: str = "") -> None:
        with allure.step(f"Open security order detail page: {order_number}/{itinerary_id}"):
            target_url = self._build_detail_url(order_number=order_number, itinerary_id=itinerary_id, detail_url=detail_url)
            last_error: Error | TimeoutError | AssertionError | None = None

            for _ in range(3):
                try:
                    self.page.wait_for_load_state("domcontentloaded")
                    self.page.goto(target_url, wait_until="domcontentloaded")
                    self.page.wait_for_timeout(3000)
                    if "/pc/order/securityDetail" not in self.current_url():
                        # 现网偶发跳转后仍停留在旧页面，这里保留重试来兜底。
                        last_error = AssertionError(
                            f"Security detail url was not reached after navigation: {self.current_url()}"
                        )
                        self.page.wait_for_timeout(1500)
                        continue
                    last_error = None
                    break
                except (Error, TimeoutError) as error:
                    last_error = error
                    self.page.wait_for_timeout(1500)

            if last_error is not None:
                raise last_error

            self.wait_until_ready()

    def wait_until_ready(self) -> None:
        SecurityOrderDetailPageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(SecurityOrderDetailPageLocators.page_shell(self.page), "security order detail page shell")
        deadline = time.time() + 30
        last_url = ""
        last_body_text = ""
        while time.time() < deadline:
            try:
                last_url = self.current_url()
                last_body_text = self.page.locator("body").inner_text()
                if (
                    "/pc/order/securityDetail" in last_url
                    and (
                        self.SECURITY_DETAIL_TEXT in last_body_text
                        or self.GUARANTEE_NODE_TEXT in last_body_text
                    )
                ):
                    # 详情页是前端异步拼装，命中关键文案后再给一个短暂缓冲，减少后续节点未挂载的问题。
                    self.page.wait_for_timeout(1500)
                    return
            except Error:
                pass
            self.page.wait_for_timeout(500)
        raise AssertionError(
            "Security order detail page did not become ready in time. "
            f"url={last_url!r}, body_excerpt={last_body_text[:200]!r}"
        )

    def is_on_security_order_detail_page(self, order_number: str) -> bool:
        current_url = self.current_url()
        return self.SECURITY_DETAIL_HASH in current_url and f"id={order_number}" in current_url

    def _build_detail_url(self, *, order_number: str, itinerary_id: str, detail_url: str) -> str:
        if "/order/securityDetail" in detail_url:
            return detail_url
        return self.environment.get("base_url", "").replace(
            "/user/login",
            f"/order/securityDetail?id={order_number}&xingchengId={itinerary_id}",
        )

    def page_text(self) -> str:
        app_root = self.page.locator("#root")
        if app_root.count() > 0:
            return app_root.inner_text()
        return self.page.locator("body").inner_text()

    def open_choose_passenger_drawer(self) -> None:
        with allure.step("Open choose passenger drawer"):
            button = SecurityOrderDetailPageLocators.choose_passenger_button(self.page)
            button.wait_for(state="visible", timeout=30000)
            button.scroll_into_view_if_needed()
            button.click(force=True)
            SecurityOrderDetailPageLocators.choose_passenger_drawer(self.page).wait_for(state="visible", timeout=30000)

    def open_add_passenger_modal(self) -> None:
        with allure.step("Open add passenger modal from choose passenger drawer"):
            self.open_choose_passenger_drawer()
            add_button = SecurityOrderDetailPageLocators.choose_passenger_drawer_add_button(self.page)
            add_button.wait_for(state="visible", timeout=30000)
            add_button.click(force=True)
            SecurityOrderDetailPageLocators.add_passenger_modal(self.page).wait_for(state="visible", timeout=30000)

    def has_passenger_name(self, passenger_name: str) -> bool:
        cell = SecurityOrderDetailPageLocators.passenger_name_cell(self.page, passenger_name)
        try:
            return cell.count() > 0 and cell.is_visible()
        except Error:
            return False

    def wait_for_passenger_name(self, passenger_name: str, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_passenger_name(passenger_name):
                return
            self.page.wait_for_timeout(500)
        raise AssertionError(f"Passenger '{passenger_name}' was not shown on security order detail page in time")

    def add_passenger(
        self,
        *,
        passenger_name: str,
        country: str,
        birth_date: str,
        passenger_remark: str = "",
        gender: str = SecurityOrderDetailPageLocators.MALE_TEXT,
        is_main_guest: str = SecurityOrderDetailPageLocators.NO_TEXT,
    ) -> None:
        with allure.step(f"Add passenger on security order detail page: {passenger_name}"):
            self.open_add_passenger_modal()
            self.fill(SecurityOrderDetailPageLocators.passenger_name_input(self.page), passenger_name, "passenger name")
            self.click(SecurityOrderDetailPageLocators.gender_radio(self.page, gender), f"gender radio {gender}")
            self.fill(SecurityOrderDetailPageLocators.country_input(self.page), country, "passenger country")
            self.fill(SecurityOrderDetailPageLocators.birth_input(self.page), birth_date, "passenger birth date")
            if passenger_remark:
                self.fill(
                    SecurityOrderDetailPageLocators.passenger_remark_input(self.page),
                    passenger_remark,
                    "passenger remark",
                )
            self.click(
                SecurityOrderDetailPageLocators.main_guest_radio(self.page, is_main_guest),
                f"main guest radio {is_main_guest}",
            )
            self.click(SecurityOrderDetailPageLocators.add_passenger_action(self.page), "add passenger action")
            self.click(
                SecurityOrderDetailPageLocators.add_passenger_confirm_button(self.page),
                "add passenger confirm button",
            )
            SecurityOrderDetailPageLocators.add_passenger_modal(self.page).wait_for(state="hidden", timeout=30000)
            drawer = SecurityOrderDetailPageLocators.choose_passenger_drawer(self.page)
            drawer.wait_for(state="visible", timeout=30000)
            self.page.wait_for_timeout(1000)
            passenger_option = SecurityOrderDetailPageLocators.choose_passenger_drawer_passenger_option(
                self.page,
                passenger_name,
            )
            if passenger_option.count() > 0:
                passenger_option.scroll_into_view_if_needed()
                passenger_option.click(force=True)
            self.click(
                SecurityOrderDetailPageLocators.choose_passenger_drawer_confirm_button(self.page),
                "choose passenger drawer confirm button",
            )
            drawer.wait_for(state="hidden", timeout=30000)
            self.wait_for_passenger_name(passenger_name)

    def _open_section_modal(
        self,
        *,
        node_locator,
        section_header_locator,
        add_button_locator,
        edit_action_locator,
        modal_locator,
        modal_title_locator,
        step_name: str,
    ) -> None:
        with allure.step(step_name):
            node_locator.wait_for(state="visible", timeout=30000)
            node_locator.scroll_into_view_if_needed()
            node_locator.click(force=True)
            self.page.mouse.wheel(0, 2200)
            self.page.wait_for_timeout(1000)
            section_header_locator.wait_for(state="visible", timeout=30000)
            section_header_locator.scroll_into_view_if_needed()
            expected_modal_title = SecurityOrderDetailPageLocators.MODAL_ADD_TITLE_TEXT
            if add_button_locator.count() > 0:
                # 首次维护通常展示“添加”，已有记录时则退化为走编辑入口。
                add_button_locator.wait_for(state="visible", timeout=5000)
                add_button_locator.scroll_into_view_if_needed()
                add_button_locator.click(force=True)
            else:
                expected_modal_title = SecurityOrderDetailPageLocators.MODAL_EDIT_TITLE_TEXT
                edit_action_locator.wait_for(state="visible", timeout=30000)
                edit_action_locator.scroll_into_view_if_needed()
                edit_action_locator.click(force=True)

            modal_locator.wait_for(state="visible", timeout=30000)
            modal_title = modal_title_locator.inner_text().strip()
            if expected_modal_title not in modal_title:
                raise AssertionError(
                    f"Unexpected modal title for {step_name}. expected={expected_modal_title!r}, actual={modal_title!r}"
                )

    def open_issue_itinerary_modal(self) -> None:
        self._open_section_modal(
            node_locator=SecurityOrderDetailPageLocators.issue_itinerary_button(self.page),
            section_header_locator=SecurityOrderDetailPageLocators.issue_itinerary_section_header(self.page),
            add_button_locator=SecurityOrderDetailPageLocators.issue_itinerary_section_add_button(self.page),
            edit_action_locator=SecurityOrderDetailPageLocators.issue_itinerary_edit_action(self.page),
            modal_locator=SecurityOrderDetailPageLocators.issue_itinerary_modal(self.page),
            modal_title_locator=SecurityOrderDetailPageLocators.issue_itinerary_modal_title(self.page),
            step_name="Open issue itinerary modal",
        )

    def open_meal_sheet_modal(self) -> None:
        self._open_section_modal(
            node_locator=SecurityOrderDetailPageLocators.meal_sheet_button(self.page),
            section_header_locator=SecurityOrderDetailPageLocators.meal_sheet_section_header(self.page),
            add_button_locator=SecurityOrderDetailPageLocators.meal_sheet_section_add_button(self.page),
            edit_action_locator=SecurityOrderDetailPageLocators.meal_sheet_edit_action(self.page),
            modal_locator=SecurityOrderDetailPageLocators.meal_sheet_modal(self.page),
            modal_title_locator=SecurityOrderDetailPageLocators.meal_sheet_modal_title(self.page),
            step_name="Open meal sheet modal",
        )

    def open_meal_sheet_section(self) -> None:
        node = SecurityOrderDetailPageLocators.meal_sheet_button(self.page)
        node.wait_for(state="visible", timeout=30000)
        node.scroll_into_view_if_needed()
        node.click(force=True)
        self.page.mouse.wheel(0, 2200)
        self.page.wait_for_timeout(1000)

    def close_issue_itinerary_modal(self) -> None:
        modal = SecurityOrderDetailPageLocators.issue_itinerary_modal(self.page)
        if modal.count() > 0 and modal.is_visible():
            SecurityOrderDetailPageLocators.issue_itinerary_modal_close_button(self.page).click(force=True)
            try:
                modal.wait_for(state="hidden", timeout=5000)
            except TimeoutError:
                pass

    def close_meal_sheet_modal(self) -> None:
        modal = SecurityOrderDetailPageLocators.meal_sheet_modal(self.page)
        if modal.count() > 0 and modal.is_visible():
            SecurityOrderDetailPageLocators.meal_sheet_modal_close_button(self.page).click(force=True)
            try:
                modal.wait_for(state="hidden", timeout=5000)
            except TimeoutError:
                pass

    def issue_itinerary_modal_tab_names(self) -> list[str]:
        tabs = SecurityOrderDetailPageLocators.issue_itinerary_modal_tabs(self.page)
        return [
            tabs.nth(index).inner_text().strip()
            for index in range(tabs.count())
            if tabs.nth(index).inner_text().strip()
        ]

    def active_issue_itinerary_modal_tab_name(self) -> str:
        tabs = SecurityOrderDetailPageLocators.issue_itinerary_modal_tabs(self.page)
        for index in range(tabs.count()):
            tab = tabs.nth(index)
            try:
                style_value = tab.get_attribute("style") or ""
                if "rgb(24, 144, 255)" in style_value:
                    return tab.inner_text().strip()
            except Error:
                continue
        return ""

    def has_issue_itinerary_modal_tab(self, tab_name: str) -> bool:
        tab = SecurityOrderDetailPageLocators.issue_itinerary_modal_tab(self.page, tab_name)
        try:
            return tab.count() > 0 and tab.is_visible()
        except Error:
            return False

    def wait_for_issue_itinerary_modal_tabs(
        self,
        expected_tabs: tuple[str, ...] = SecurityOrderDetailPageLocators.ISSUE_ITINERARY_MODAL_TABS,
        timeout_seconds: int = 30,
    ) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            tab_names = self.issue_itinerary_modal_tab_names()
            if all(tab_name in tab_names for tab_name in expected_tabs):
                return
            self.page.wait_for_timeout(500)
        raise AssertionError(
            "Issue itinerary modal tabs were not all shown in time. "
            f"expected={expected_tabs!r}, actual={self.issue_itinerary_modal_tab_names()!r}"
        )

    def open_issue_itinerary_modal_tab(self, tab_name: str, timeout_seconds: int = 15) -> None:
        with allure.step(f"Open issue itinerary modal tab: {tab_name}"):
            tabs = SecurityOrderDetailPageLocators.issue_itinerary_modal_tabs(self.page)
            target_index = -1
            for index in range(tabs.count()):
                if tabs.nth(index).inner_text().strip() == tab_name:
                    target_index = index
                    break
            if target_index < 0:
                raise AssertionError(f"Issue itinerary modal tab was not found: {tab_name}")

            target_tab = SecurityOrderDetailPageLocators.issue_itinerary_modal_tab_by_index(self.page, target_index)
            target_tab.scroll_into_view_if_needed()
            box = target_tab.bounding_box()
            if not box:
                raise AssertionError(f"Issue itinerary modal tab had no clickable box: {tab_name}")
            self.page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)

            deadline = time.time() + timeout_seconds
            while time.time() < deadline:
                active_tab = self.active_issue_itinerary_modal_tab_name()
                if active_tab == tab_name:
                    return
                self.page.wait_for_timeout(300)
            raise AssertionError(
                "Issue itinerary modal tab did not become active in time. "
                f"expected={tab_name!r}, actual={self.active_issue_itinerary_modal_tab_name()!r}"
            )

    def has_issue_itinerary_crew_fields(self) -> bool:
        modal_text = SecurityOrderDetailPageLocators.issue_itinerary_modal(self.page).inner_text()
        expected_fragments = ("机长", "副驾驶", "乘务员", "机务工程师", "服务航班")
        return all(fragment in modal_text for fragment in expected_fragments)

    def has_issue_itinerary_airport_fields(self) -> bool:
        modal_text = SecurityOrderDetailPageLocators.issue_itinerary_modal(self.page).inner_text()
        expected_fragments = ("机场信息", "候机楼", "地址", "英文地址", "天气", "位置地图")
        return all(fragment in modal_text for fragment in expected_fragments)

    def is_issue_itinerary_airport_display_disabled(self) -> bool:
        switch = SecurityOrderDetailPageLocators.issue_itinerary_airport_display_switch(self.page)
        try:
            if switch.count() == 0:
                return True
            return (switch.get_attribute("aria-checked") or "").lower() == "false"
        except (Error, TimeoutError):
            return True

    def issue_itinerary_terminal_has_no_data_message(self) -> bool:
        notices = SecurityOrderDetailPageLocators.page_message_notice(self.page)
        for index in range(notices.count()):
            try:
                if SecurityOrderDetailPageLocators.NO_TERMINAL_DATA_TEXT in notices.nth(index).inner_text():
                    return True
            except Error:
                continue
        return False

    def skip_airport_info_maintenance_if_terminal_data_missing(self) -> bool:
        with allure.step("Skip airport info maintenance when no terminal data is available"):
            self.open_issue_itinerary_modal_tab(SecurityOrderDetailPageLocators.AIRPORT_INFO_TAB_TEXT)
            terminal_inputs = SecurityOrderDetailPageLocators.issue_itinerary_airport_terminal_inputs(self.page)
            no_terminal_data = False

            for index in range(terminal_inputs.count()):
                terminal_input = terminal_inputs.nth(index)
                terminal_input.scroll_into_view_if_needed()
                terminal_input.click(force=True)
                self.page.wait_for_timeout(1000)
                if self.issue_itinerary_terminal_has_no_data_message():
                    # 只要任一机场的候机楼没有维护数据，就走“关闭机场信息并下一步”的跳过分支。
                    no_terminal_data = True
                    break

            if not no_terminal_data:
                return False

            switch = SecurityOrderDetailPageLocators.issue_itinerary_airport_display_switch(self.page)
            if (switch.get_attribute("aria-checked") or "").lower() != "false":
                switch.click(force=True)
                self.page.wait_for_timeout(500)

            self.click(
                SecurityOrderDetailPageLocators.issue_itinerary_modal_next_button(self.page),
                "issue itinerary next button",
            )
            self.page.wait_for_timeout(1000)
            return self.is_issue_itinerary_airport_display_disabled()

    def itinerary_section_text(self) -> str:
        section = SecurityOrderDetailPageLocators.itinerary_sheet_section(self.page)
        if section.count() > 0:
            return section.inner_text().strip()
        return self.page_text()

    def has_itinerary_record(self, flight_number: str) -> bool:
        return flight_number in self.itinerary_section_text()

    def wait_for_itinerary_record(self, flight_number: str, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_itinerary_record(flight_number):
                return
            self.page.wait_for_timeout(500)
        raise AssertionError(f"Itinerary record '{flight_number}' was not shown on security order detail page in time")

    def meal_sheet_section_text(self) -> str:
        # 页面刷新后模块可能回到折叠态，先重新点亮“出具餐单”节点再截取对应区块文本。
        self.open_meal_sheet_section()
        page_text = self.page_text()
        section_start = page_text.rfind(SecurityOrderDetailPageLocators.MEAL_SHEET_TEXT)
        if section_start < 0:
            return page_text
        section_end = page_text.find("完 成", section_start)
        if section_end < 0:
            return page_text[section_start:].strip()
        return page_text[section_start:section_end].strip()

    def has_meal_sheet_record(self) -> bool:
        section_text = self.meal_sheet_section_text()
        return "暂无数据" not in section_text and "餐单" in section_text

    def wait_for_meal_sheet_record(self, timeout_seconds: int = 30) -> None:
        deadline = time.time() + timeout_seconds
        while time.time() < deadline:
            if self.has_meal_sheet_record():
                return
            self.page.wait_for_timeout(500)
        raise AssertionError("Meal sheet record was not shown on security order detail page in time")

    def has_issue_itinerary_flight_info_form(self) -> bool:
        modal = SecurityOrderDetailPageLocators.issue_itinerary_modal(self.page)
        if modal.count() == 0 or not modal.is_visible():
            return False
        try:
            return modal.get_by_text(SecurityOrderDetailPageLocators.FLIGHT_NUMBER_LABEL, exact=False).count() > 0
        except Error:
            return False

    def save_issue_itinerary_from_open_modal(
        self,
        *,
        flight_number: str,
        arrival_time: str,
        flight_duration: str,
    ) -> None:
        self.fill(SecurityOrderDetailPageLocators.flight_number_input(self.page), flight_number, "flight number")
        self.fill(SecurityOrderDetailPageLocators.arrival_time_input(self.page), arrival_time, "arrival time")
        self.fill(SecurityOrderDetailPageLocators.flight_duration_input(self.page), flight_duration, "flight duration")
        self.click(
            SecurityOrderDetailPageLocators.issue_itinerary_save_button(self.page),
            "issue itinerary save button",
        )
        modal = SecurityOrderDetailPageLocators.issue_itinerary_modal(self.page)
        self.page.wait_for_timeout(3000)
        try:
            if modal.count() > 0 and modal.is_visible():
                SecurityOrderDetailPageLocators.issue_itinerary_modal_close_button(self.page).click(force=True)
                try:
                    modal.wait_for(state="hidden", timeout=5000)
                except TimeoutError:
                    pass
        except (Error, TimeoutError) as error:
            validation_text = ""
            try:
                validation_text = self.page.locator(".ant-form-item-explain-error:visible").all_inner_texts()
                validation_text = " | ".join(text.strip() for text in validation_text if text.strip())
            except Error:
                validation_text = ""
            raise AssertionError(
                "Issue itinerary modal could not be closed after save. "
                f"validation_messages={validation_text!r}"
            ) from error
        self.page.reload(wait_until="domcontentloaded")
        self.wait_until_ready()
        self.wait_for_itinerary_record(flight_number)

    def save_meal_sheet_from_open_modal(
        self,
        *,
        meal_category: str,
        restaurant_name: str,
        dish_category: str,
        meal_content: str,
    ) -> None:
        SecurityOrderDetailPageLocators.meal_sheet_itinerary_input(self.page).wait_for(state="visible", timeout=30000)
        self.fill(SecurityOrderDetailPageLocators.meal_sheet_category_input(self.page), meal_category, "meal category")
        self.fill(
            SecurityOrderDetailPageLocators.meal_sheet_restaurant_input(self.page),
            restaurant_name,
            "meal restaurant",
        )
        self.fill(
            SecurityOrderDetailPageLocators.meal_sheet_dish_category_input(self.page),
            dish_category,
            "meal dish category",
        )
        self.fill(SecurityOrderDetailPageLocators.meal_sheet_content_textarea(self.page), meal_content, "meal content")
        self.click(SecurityOrderDetailPageLocators.meal_sheet_save_button(self.page), "meal sheet save button")
        modal = SecurityOrderDetailPageLocators.meal_sheet_modal(self.page)
        deadline = time.time() + 15
        while time.time() < deadline:
            try:
                if modal.count() == 0 or modal.is_hidden():
                    break
            except Error:
                break
            if SecurityOrderDetailPageLocators.page_message_notice(self.page).count() > 0:
                # 这个弹窗保存后有时先弹全局提示，再异步关闭弹窗，因此两种信号都接受。
                break
            self.page.wait_for_timeout(500)
        self.page.wait_for_timeout(1000)
        self.page.reload(wait_until="domcontentloaded")
        self.wait_until_ready()
        self.wait_for_meal_sheet_record()

    def issue_itinerary(
        self,
        *,
        flight_number: str,
        arrival_time: str,
        flight_duration: str,
    ) -> None:
        with allure.step(f"Issue itinerary on security order detail page: {flight_number}"):
            self.open_issue_itinerary_modal()
            self.save_issue_itinerary_from_open_modal(
                flight_number=flight_number,
                arrival_time=arrival_time,
                flight_duration=flight_duration,
            )

    def complete_meal_sheet(
        self,
        *,
        meal_category: str,
        restaurant_name: str,
        dish_category: str,
        meal_content: str,
    ) -> None:
        with allure.step(f"Complete meal sheet on security order detail page: {meal_category}"):
            self.open_meal_sheet_modal()
            self.save_meal_sheet_from_open_modal(
                meal_category=meal_category,
                restaurant_name=restaurant_name,
                dish_category=dish_category,
                meal_content=meal_content,
            )
