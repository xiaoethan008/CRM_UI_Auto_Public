import re

from playwright.sync_api import Page


class SecurityOrderDetailPageLocators:
    PASSENGER_LIST_TEXT = "提供乘客名单"
    CHOOSE_PASSENGER_TEXT = "选择乘客"
    ADD_PASSENGER_TEXT = "添加乘客"
    ISSUE_ITINERARY_TEXT = "出具行程单"
    MEAL_SHEET_TEXT = "出具餐单"
    ITINERARY_SHEET_TEXT = "行程单"
    MEAL_RECORD_TEXT = "餐单"
    FLIGHT_INFO_TEXT = "航班信息"
    CREW_INFO_TAB_TEXT = "机组信息"
    AIRPORT_INFO_TAB_TEXT = "机场信息"
    AIRPORT_AGENT_TAB_TEXT = "机场代理"
    AIRCRAFT_INFO_TAB_TEXT = "机型信息"
    PASSENGER_INFO_TAB_TEXT = "乘客信息"
    WARM_TIPS_TAB_TEXT = "温馨提示"
    SECTION_ADD_TEXT = "添 加"
    SAVE_WITH_SPACES_TEXT = "保 存"
    EDIT_TEXT = "编辑"
    CONFIRM_TEXT = "确定"
    ADD_TEXT = "添加"
    NEXT_TEXT = "下一步"
    SAVE_SUCCESS_TEXT = "保存成功"
    PASSENGER_NAME_LABEL = "乘客姓名"
    COUNTRY_LABEL = "国籍"
    BIRTH_LABEL = "生日"
    PASSENGER_REMARK_LABEL = "乘客备注"
    FLIGHT_NUMBER_LABEL = "航班号"
    ARRIVAL_TIME_LABEL = "到达时间"
    FLIGHT_DURATION_LABEL = "飞行时间"
    DISPLAY_AIRPORT_INFO_TEXT = "显示机场信息"
    TERMINAL_LABEL = "候机楼"
    NO_TERMINAL_DATA_TEXT = "暂无候机楼数据"
    SAVE_TEXT = "保存"
    MODAL_ADD_TITLE_TEXT = "添加"
    MODAL_EDIT_TITLE_TEXT = "编辑"
    YES_TEXT = "是"
    NO_TEXT = "否"
    MALE_TEXT = "男"
    FEMALE_TEXT = "女"
    ISSUE_ITINERARY_MODAL_TABS = (
        FLIGHT_INFO_TEXT,
        CREW_INFO_TAB_TEXT,
        AIRPORT_INFO_TAB_TEXT,
        AIRPORT_AGENT_TAB_TEXT,
        AIRCRAFT_INFO_TAB_TEXT,
        PASSENGER_INFO_TAB_TEXT,
        WARM_TIPS_TAB_TEXT,
    )

    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def choose_passenger_button(page: Page):
        return page.get_by_text(SecurityOrderDetailPageLocators.CHOOSE_PASSENGER_TEXT).first

    @staticmethod
    def passenger_list_section(page: Page):
        return page.locator(
            ".ant-card, .ant-table-wrapper, div",
            has_text=SecurityOrderDetailPageLocators.PASSENGER_LIST_TEXT,
        ).first

    @staticmethod
    def issue_itinerary_button(page: Page):
        return page.get_by_text(SecurityOrderDetailPageLocators.ISSUE_ITINERARY_TEXT).first

    @staticmethod
    def meal_sheet_button(page: Page):
        return page.get_by_text(SecurityOrderDetailPageLocators.MEAL_SHEET_TEXT).first

    @staticmethod
    def issue_itinerary_section_header(page: Page):
        return page.locator(
            (
                "xpath=(//*[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.ISSUE_ITINERARY_TEXT}"
                "'])[last()]"
            )
        ).first

    @staticmethod
    def meal_sheet_section_header(page: Page):
        return page.locator(
            (
                "xpath=(//*[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.MEAL_SHEET_TEXT}"
                "'])[last()]"
            )
        ).first

    @staticmethod
    def issue_itinerary_section_add_button(page: Page):
        return page.locator(
            (
                "xpath=(//*[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.ISSUE_ITINERARY_TEXT}"
                "'])[last()]/following::button[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.ADD_TEXT}"
                "' or normalize-space()='"
                f"{SecurityOrderDetailPageLocators.SECTION_ADD_TEXT}"
                "'][1]"
            )
        ).first

    @staticmethod
    def meal_sheet_section_add_button(page: Page):
        return page.locator(
            (
                "xpath=(//*[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.MEAL_SHEET_TEXT}"
                "'])[last()]/following::button[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.ADD_TEXT}"
                "' or normalize-space()='"
                f"{SecurityOrderDetailPageLocators.SECTION_ADD_TEXT}"
                "'][1]"
            )
        ).first

    @staticmethod
    def issue_itinerary_edit_action(page: Page):
        return page.locator(
            (
                "xpath=(//*[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.ISSUE_ITINERARY_TEXT}"
                "'])[last()]/following::*[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.EDIT_TEXT}"
                "'][1]"
            )
        ).first

    @staticmethod
    def meal_sheet_edit_action(page: Page):
        return page.locator(
            (
                "xpath=(//*[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.MEAL_SHEET_TEXT}"
                "'])[last()]/following::*[normalize-space()='"
                f"{SecurityOrderDetailPageLocators.EDIT_TEXT}"
                "'][1]"
            )
        ).first

    @staticmethod
    def itinerary_sheet_section(page: Page):
        return page.locator(
            ".ant-card, .ant-table-wrapper, div",
            has_text=SecurityOrderDetailPageLocators.ISSUE_ITINERARY_TEXT,
        ).first

    @staticmethod
    def meal_sheet_section(page: Page):
        return page.locator(
            ".ant-card, .ant-table-wrapper, div",
            has_text=SecurityOrderDetailPageLocators.MEAL_SHEET_TEXT,
        ).first

    @staticmethod
    def choose_passenger_drawer(page: Page):
        return (
            page.locator(".ant-drawer-content-wrapper:visible")
            .filter(has=page.locator(f"text={SecurityOrderDetailPageLocators.CHOOSE_PASSENGER_TEXT}"))
            .first
        )

    @staticmethod
    def choose_passenger_drawer_add_button(page: Page):
        return SecurityOrderDetailPageLocators.choose_passenger_drawer(page).locator(
            "button.ant-btn",
            has_text=SecurityOrderDetailPageLocators.ADD_TEXT,
        ).first

    @staticmethod
    def choose_passenger_drawer_confirm_button(page: Page):
        return SecurityOrderDetailPageLocators.choose_passenger_drawer(page).locator(
            "button.ant-btn-primary",
            has_text=SecurityOrderDetailPageLocators.CONFIRM_TEXT,
        ).first

    @staticmethod
    def choose_passenger_drawer_passenger_option(page: Page, passenger_name: str):
        return SecurityOrderDetailPageLocators.choose_passenger_drawer(page).locator(f"text={passenger_name}").first

    @staticmethod
    def add_passenger_modal(page: Page):
        return page.locator(".ant-modal:visible").filter(
            has=page.locator(f"text={SecurityOrderDetailPageLocators.ADD_PASSENGER_TEXT}")
        ).first

    @staticmethod
    def issue_itinerary_modal(page: Page):
        return page.locator(".ant-modal:visible").filter(
            has=page.locator(f"text={SecurityOrderDetailPageLocators.FLIGHT_INFO_TEXT}")
        ).first

    @staticmethod
    def meal_sheet_modal(page: Page):
        return page.locator(".ant-modal:visible").filter(
            has=page.locator("text=餐单信息")
        ).first

    @staticmethod
    def meal_sheet_modal_title(page: Page):
        return SecurityOrderDetailPageLocators.meal_sheet_modal(page).locator(".ant-modal-title").first

    @staticmethod
    def meal_sheet_modal_close_button(page: Page):
        return SecurityOrderDetailPageLocators.meal_sheet_modal(page).locator("button.ant-modal-close").first

    @staticmethod
    def issue_itinerary_modal_title(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator(".ant-modal-title").first

    @staticmethod
    def issue_itinerary_modal_close_button(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator("button.ant-modal-close").first

    @staticmethod
    def issue_itinerary_modal_tab_bar(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator(".ant-card-body > div").first

    @staticmethod
    def issue_itinerary_modal_tabs(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal_tab_bar(page).locator(":scope > div")

    @staticmethod
    def issue_itinerary_modal_tab(page: Page, tab_name: str):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal_tabs(page).filter(has_text=tab_name).first

    @staticmethod
    def issue_itinerary_modal_tab_by_index(page: Page, index: int):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal_tabs(page).nth(index)

    @staticmethod
    def issue_itinerary_modal_crew_section(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator("text=机长").first

    @staticmethod
    def issue_itinerary_modal_airport_section(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator("text=候机楼").first

    @staticmethod
    def issue_itinerary_airport_display_switch(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator("button[role='switch']").first

    @staticmethod
    def issue_itinerary_airport_terminal_inputs(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator("input[id*='houjilouName']")

    @staticmethod
    def issue_itinerary_modal_next_button(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator(
            "button.ant-btn-primary",
            has_text=SecurityOrderDetailPageLocators.NEXT_TEXT,
        ).first

    @staticmethod
    def page_message_notice(page: Page):
        return page.locator(".ant-message-notice-content")

    @staticmethod
    def meal_sheet_itinerary_input(page: Page):
        return SecurityOrderDetailPageLocators.meal_sheet_modal(page).locator("#basic_xingcheng")

    @staticmethod
    def meal_sheet_category_input(page: Page):
        return SecurityOrderDetailPageLocators.meal_sheet_modal(page).locator("#basic_leibie")

    @staticmethod
    def meal_sheet_restaurant_input(page: Page):
        return SecurityOrderDetailPageLocators.meal_sheet_modal(page).locator("#basic_canting")

    @staticmethod
    def meal_sheet_dish_category_input(page: Page):
        return SecurityOrderDetailPageLocators.meal_sheet_modal(page).locator("#basic_canpinList_0_leibie")

    @staticmethod
    def meal_sheet_content_textarea(page: Page):
        return SecurityOrderDetailPageLocators.meal_sheet_modal(page).locator("textarea").first

    @staticmethod
    def meal_sheet_save_button(page: Page):
        return SecurityOrderDetailPageLocators.meal_sheet_modal(page).locator(
            "button.ant-btn-primary",
            has_text=re.compile(r"\u4fdd\s*\u5b58"),
        ).first

    @staticmethod
    def _modal_input_by_label(page: Page, label_text: str):
        modal = SecurityOrderDetailPageLocators.add_passenger_modal(page)
        return modal.locator(
            (
                "xpath=.//label[contains(normalize-space(),"
                f" '{label_text}')]/ancestor::div[contains(@class,'ant-form-item')]//input"
            )
        ).first

    @staticmethod
    def _issue_itinerary_input_by_label(page: Page, label_text: str):
        modal = SecurityOrderDetailPageLocators.issue_itinerary_modal(page)
        return modal.locator(
            (
                "xpath=.//label[contains(normalize-space(),"
                f" '{label_text}')]/ancestor::div[contains(@class,'ant-form-item')]//input"
            )
        ).first

    @staticmethod
    def passenger_name_input(page: Page):
        return SecurityOrderDetailPageLocators._modal_input_by_label(
            page,
            SecurityOrderDetailPageLocators.PASSENGER_NAME_LABEL,
        )

    @staticmethod
    def country_input(page: Page):
        return SecurityOrderDetailPageLocators._modal_input_by_label(
            page,
            SecurityOrderDetailPageLocators.COUNTRY_LABEL,
        )

    @staticmethod
    def birth_input(page: Page):
        return SecurityOrderDetailPageLocators._modal_input_by_label(
            page,
            SecurityOrderDetailPageLocators.BIRTH_LABEL,
        )

    @staticmethod
    def passenger_remark_input(page: Page):
        modal = SecurityOrderDetailPageLocators.add_passenger_modal(page)
        return modal.locator("textarea").first

    @staticmethod
    def gender_radio(page: Page, label_text: str):
        return SecurityOrderDetailPageLocators.add_passenger_modal(page).locator(
            "label.ant-radio-wrapper",
            has_text=label_text,
        ).first

    @staticmethod
    def main_guest_radio(page: Page, label_text: str):
        modal = SecurityOrderDetailPageLocators.add_passenger_modal(page)
        return modal.locator("label.ant-radio-wrapper", has_text=label_text).last

    @staticmethod
    def add_passenger_action(page: Page):
        return SecurityOrderDetailPageLocators.add_passenger_modal(page).get_by_text(
            SecurityOrderDetailPageLocators.ADD_TEXT,
            exact=True,
        ).first

    @staticmethod
    def add_passenger_confirm_button(page: Page):
        return SecurityOrderDetailPageLocators.add_passenger_modal(page).locator(
            "button.ant-btn-primary",
            has_text=SecurityOrderDetailPageLocators.CONFIRM_TEXT,
        ).first

    @staticmethod
    def passenger_name_cell(page: Page, passenger_name: str):
        return page.locator("text=" + passenger_name).first

    @staticmethod
    def flight_number_input(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator("input").nth(0)

    @staticmethod
    def arrival_time_input(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator('input[placeholder="hh:mm"]').nth(1)

    @staticmethod
    def flight_duration_input(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator('input[placeholder="xxHxxM"]').first

    @staticmethod
    def issue_itinerary_add_button(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator(
            "button.ant-btn-primary",
            has_text=SecurityOrderDetailPageLocators.ADD_TEXT,
        ).first

    @staticmethod
    def issue_itinerary_save_button(page: Page):
        return SecurityOrderDetailPageLocators.issue_itinerary_modal(page).locator(
            "button.ant-btn-primary",
            has_text=re.compile(r"\u4fdd\s*\u5b58"),
        ).first

    @staticmethod
    def flight_number_cell(page: Page, flight_number: str):
        return page.locator("text=" + flight_number).first
