from playwright.sync_api import Page


class OrderInquiryPageLocators:
    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def summary_bar(page: Page):
        return page.locator(".bulu-massage").first

    @staticmethod
    def selected_counter(page: Page):
        return page.locator(".shop").first

    @staticmethod
    def precision_search_button(page: Page):
        return page.locator(".ant-collapse-content-box button.ant-btn-primary").first

    @staticmethod
    def supplier_expand_icons(page: Page):
        return page.locator("span.anticon-down-circle")

    @staticmethod
    def active_supplier_item(page: Page):
        return page.locator(".ant-collapse-item.ant-collapse-item-active.ant-collapse-no-arrow").first

    @staticmethod
    def active_supplier_aircraft_checkboxes(page: Page):
        return OrderInquiryPageLocators.active_supplier_item(page).locator(
            ".ant-collapse-content input.ant-checkbox-input"
        )

    @staticmethod
    def quote_drawer(page: Page):
        return page.locator(".ant-drawer-content-wrapper:visible").first

    @staticmethod
    def quote_drawer_content(page: Page):
        return OrderInquiryPageLocators.quote_drawer(page).locator(".ant-drawer-content").first

    @staticmethod
    def quote_price_input(page: Page):
        return OrderInquiryPageLocators.quote_drawer_content(page).locator(
            'input[id="gongyingshangbaojianofee"]'
        )

    @staticmethod
    def public_note_textarea(page: Page):
        return OrderInquiryPageLocators.quote_drawer_content(page).locator('textarea[id="publicNote"]')

    @staticmethod
    def internal_note_textarea(page: Page):
        return OrderInquiryPageLocators.quote_drawer_content(page).locator('textarea[id="planeRemark"]')

    @staticmethod
    def quote_confirm_button(page: Page):
        return OrderInquiryPageLocators.quote_drawer_content(page).locator("button.ant-btn-primary").first

    @staticmethod
    def success_message(page: Page):
        return page.locator(".ant-message-notice", has_text="新增成功").first
