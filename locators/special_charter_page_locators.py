from playwright.sync_api import Page


class SpecialCharterPageLocators:
    PAGE_HASH = "#/pc/price"
    PAGE_TITLE_TEXT = "特惠包机"
    SEARCH_BUTTON_TEXT = "搜索"
    RESET_BUTTON_TEXT = "重置"
    NEW_BUTTON_TEXT = "新增特惠包机"
    EXPORT_BUTTON_TEXT = "导出"
    MODAL_TITLE_TEXT = "新增特惠包机"
    SUCCESS_TEXT = "成功"

    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def registration_input(page: Page):
        return page.locator('input[id="registrationNo"]').first

    @staticmethod
    def airline_input(page: Page):
        return page.locator('input[id="gongyingshangname"]').first

    @staticmethod
    def search_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-primary", has_text="搜").first

    @staticmethod
    def reset_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-default", has_text="重").first

    @staticmethod
    def new_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-primary", has_text=SpecialCharterPageLocators.NEW_BUTTON_TEXT).last

    @staticmethod
    def export_button(page: Page):
        return page.locator("button.ant-btn.ant-btn-default", has_text=SpecialCharterPageLocators.EXPORT_BUTTON_TEXT).first

    @staticmethod
    def modal(page: Page):
        return page.locator(".ant-modal:visible").filter(has_text=SpecialCharterPageLocators.MODAL_TITLE_TEXT).first

    @staticmethod
    def modal_title(page: Page):
        return SpecialCharterPageLocators.modal(page).locator(".ant-modal-title")

    @staticmethod
    def modal_close_button(page: Page):
        return SpecialCharterPageLocators.modal(page).locator(".ant-modal-close")

    @staticmethod
    def modal_confirm_button(page: Page):
        return SpecialCharterPageLocators.modal(page).locator("button.ant-btn.ant-btn-primary", has_text="确").first

    @staticmethod
    def modal_cancel_button(page: Page):
        return SpecialCharterPageLocators.modal(page).locator("button.ant-btn.ant-btn-default", has_text="取").first

    @staticmethod
    def success_notices(page: Page):
        return page.locator(".ant-message-notice")

    @staticmethod
    def result_rows(page: Page):
        return page.locator(".ant-table-tbody > tr.ant-table-row")

    @staticmethod
    def result_row_cells(page: Page, row_index: int):
        return SpecialCharterPageLocators.result_rows(page).nth(row_index).locator("td")

    @staticmethod
    def result_row_action_links(page: Page, row_index: int):
        return SpecialCharterPageLocators.result_row_cells(page, row_index).nth(13).locator("a")

    @staticmethod
    def delete_confirm_popover(page: Page):
        return page.locator(".ant-popover.ant-popconfirm:visible").first

    @staticmethod
    def delete_confirm_button(page: Page):
        return SpecialCharterPageLocators.delete_confirm_popover(page).locator(
            "button.ant-btn.ant-btn-primary",
            has_text="确",
        ).first

    @staticmethod
    def delete_cancel_button(page: Page):
        return SpecialCharterPageLocators.delete_confirm_popover(page).locator(
            "button.ant-btn.ant-btn-default",
            has_text="取",
        ).first
