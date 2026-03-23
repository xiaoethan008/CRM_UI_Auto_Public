from playwright.sync_api import Page


class OrderDetailPageLocators:
    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def add_payment_intention_button(page: Page):
        return page.locator("button.ant-btn", has_text="\u6dfb\u52a0\u652f\u4ed8\u610f\u5411").first

    @staticmethod
    def modify_payment_intention_button(page: Page):
        return page.locator("button.ant-btn", has_text="\u4fee\u6539\u652f\u4ed8\u610f\u5411").first

    @staticmethod
    def new_quote_button(page: Page):
        return page.locator("button.ant-btn", has_text="\u65b0\u589e\u62a5\u4ef7").first

    @staticmethod
    def launch_inquiry_button(page: Page):
        return page.locator("button.ant-btn", has_text="\u53d1\u8d77\u8be2\u4ef7").first

    @staticmethod
    def refresh_inquiry_list_button(page: Page):
        return page.locator("button.ant-btn", has_text="\u5237\u65b0\u8be2\u4ef7\u5217\u8868").first

    @staticmethod
    def pricing_card(page: Page):
        return page.locator(".ant-card", has_text="\u6838\u4ef7").first

    @staticmethod
    def quote_sheet_card(page: Page):
        return page.locator(".ant-card", has_text="\u62a5\u4ef7\u5355").first

    @staticmethod
    def manual_sales_quote_button(page: Page):
        return OrderDetailPageLocators.pricing_card(page).locator(
            "button.ant-btn",
            has_text="\u624b\u52a8\u5f55\u5165\u62a5\u4ef7",
        ).first

    @staticmethod
    def save_sales_quote_button(page: Page):
        return OrderDetailPageLocators.pricing_card(page).locator(
            "button.ant-btn",
            has_text="\u4fdd\u5b58\u62a5\u4ef7",
        ).first

    @staticmethod
    def preview_confirm_quote_button(page: Page):
        return OrderDetailPageLocators.pricing_card(page).locator(
            "button.ant-btn",
            has_text="\u9884\u89c8\u5e76\u786e\u8ba4\u62a5\u4ef7",
        ).first

    @staticmethod
    def quote_sheet_confirm_scheme_action(page: Page):
        return OrderDetailPageLocators.quote_sheet_card(page).locator("text=\u786e\u8ba4\u65b9\u6848").first

    @staticmethod
    def enter_guarantee_button(page: Page):
        return page.locator("button.ant-btn", has_text="\u8fdb\u5165\u4fdd\u969c").first

    @staticmethod
    def enter_guarantee_modal(page: Page):
        return page.locator(".ant-modal:visible").first

    @staticmethod
    def enter_guarantee_confirm_button(page: Page):
        return OrderDetailPageLocators.enter_guarantee_modal(page).locator("button.ant-btn-primary").first

    @staticmethod
    def pricing_table_rows(page: Page):
        return OrderDetailPageLocators.pricing_card(page).locator("tbody tr.ant-table-row")

    @staticmethod
    def pricing_row_checkboxes(page: Page):
        return OrderDetailPageLocators.pricing_card(page).locator("tbody input.ant-checkbox-input:not([disabled])")

    @staticmethod
    def pricing_row_checkbox_labels(page: Page):
        return OrderDetailPageLocators.pricing_card(page).locator("tbody label.ant-checkbox-wrapper")

    @staticmethod
    def sales_quote_input_in_row(row):
        return row.locator('input[type="number"]').first

    @staticmethod
    def sales_quote_currency_select_in_row(row):
        return row.locator(".ant-select").first

    @staticmethod
    def payment_modal(page: Page):
        return page.locator(".ant-modal:visible").first

    @staticmethod
    def preview_quote_modal(page: Page):
        return page.locator(".ant-modal:visible").first

    @staticmethod
    def preview_quote_confirm_button(page: Page):
        return OrderDetailPageLocators.preview_quote_modal(page).locator(
            "button.ant-btn",
            has_text="\u786e\u8ba4\u62a5\u4ef7",
        ).first

    @staticmethod
    def contract_number_input(page: Page):
        return OrderDetailPageLocators.payment_modal(page).locator('input[id="contractNumber"]')

    @staticmethod
    def settlement_currency_input(page: Page):
        return OrderDetailPageLocators.payment_modal(page).locator('input[id="settlementCurrency"]')

    @staticmethod
    def payment_method_input(page: Page):
        return OrderDetailPageLocators.payment_modal(page).locator('input[id="paymentMethod"]')

    @staticmethod
    def payment_amount_input(page: Page):
        return OrderDetailPageLocators.payment_modal(page).locator('input[id="paymentAmount"]')

    @staticmethod
    def payment_modal_primary_button(page: Page):
        return OrderDetailPageLocators.payment_modal(page).locator("button.ant-btn-primary").first

    @staticmethod
    def visible_select_options(page: Page):
        return page.locator(
            ".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option"
        )
