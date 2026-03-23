from playwright.sync_api import Page


class OrderPageLocators:
    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def customer_contact_search_inputs(page: Page):
        return page.locator('input.ant-input.ant-dropdown-trigger')

    @staticmethod
    def customer_contact_search_input(page: Page):
        return OrderPageLocators.customer_contact_search_inputs(page).first

    @staticmethod
    def temporary_contact_search_input(page: Page):
        return OrderPageLocators.customer_contact_search_inputs(page).nth(1)

    @staticmethod
    def customer_contact_dropdown_items(page: Page):
        return page.locator(".ant-dropdown-menu-item")

    @staticmethod
    def select_input(page: Page, input_id: str):
        return page.locator(f'input[id="{input_id}"]')

    @staticmethod
    def visible_select_options(page: Page):
        return page.locator(
            ".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option"
        )

    @staticmethod
    def visible_picker_dropdown(page: Page):
        return page.locator(".ant-picker-dropdown:not(.ant-picker-dropdown-hidden)")

    @staticmethod
    def passenger_count_input(page: Page):
        return page.locator('input[id="chuxingrenshu"]')

    @staticmethod
    def customer_remark_textarea(page: Page):
        return page.locator('textarea[id="beizhu"]')

    @staticmethod
    def internal_remark_textarea(page: Page):
        return page.locator('textarea[id="xiaoshouToHejiaBeizhu"]')

    @staticmethod
    def submit_button(page: Page):
        return page.get_by_role("button", name="提交并领取")

    @staticmethod
    def reset_button(page: Page):
        return page.get_by_role("button", name="重置")

    @staticmethod
    def validation_errors(page: Page):
        return page.locator(".ant-form-item-explain-error")
