from playwright.sync_api import Locator, Page


class SecurityOrderPageLocators:
    ITINERARY_NAME_LABEL = "\u822a\u6bb5\u540d\u79f0"
    CUSTOMER_OR_CONTACT_LABEL = "\u5ba2\u6237/\u8054\u7cfb\u4eba"
    SEARCH_TEXT = "\u641c\u7d22"
    SEARCH_RESULTS_TEXT = "\u641c\u7d22\u7ed3\u679c"
    ORDER_NUMBER_PREFIX = "\u8ba2\u5355\u53f7:"

    @staticmethod
    def page_shell(page: Page):
        return page.locator("#root")

    @staticmethod
    def _form_input_by_label(page: Page, label_text: str):
        return page.locator(
            (
                "xpath=//label[contains(normalize-space(),"
                f" '{label_text}')]/ancestor::div[contains(@class,'ant-form-item')]//input"
            )
        ).first

    @staticmethod
    def itinerary_name_input(page: Page):
        return SecurityOrderPageLocators._form_input_by_label(page, SecurityOrderPageLocators.ITINERARY_NAME_LABEL)

    @staticmethod
    def customer_or_contact_input(page: Page):
        return SecurityOrderPageLocators._form_input_by_label(
            page,
            SecurityOrderPageLocators.CUSTOMER_OR_CONTACT_LABEL,
        )

    @staticmethod
    def query_form(page: Page):
        return SecurityOrderPageLocators.customer_or_contact_input(page).locator("xpath=ancestor::form[1]").first

    @staticmethod
    def search_button(page: Page):
        return SecurityOrderPageLocators.query_form(page).locator("button.ant-btn.ant-btn-primary").first

    @staticmethod
    def search_result_drawer(page: Page):
        return (
            page.locator(".ant-drawer-content-wrapper:visible")
            .filter(has=page.locator(f"text={SecurityOrderPageLocators.SEARCH_RESULTS_TEXT}"))
            .first
        )

    @staticmethod
    def search_result_cards(page: Page):
        return SecurityOrderPageLocators.search_result_drawer(page).locator(".ant-card")

    @staticmethod
    def search_result_card(page: Page, order_number: str):
        drawer = SecurityOrderPageLocators.search_result_drawer(page)
        return drawer.locator(".ant-card").filter(
            has=drawer.locator(f"text={SecurityOrderPageLocators.ORDER_NUMBER_PREFIX}{order_number}")
        ).first

    @staticmethod
    def search_result_order_number(page: Page, order_number: str):
        return SecurityOrderPageLocators.search_result_drawer(page).locator(
            f"text={SecurityOrderPageLocators.ORDER_NUMBER_PREFIX}{order_number}"
        ).first

    @staticmethod
    def calendar_container(page: Page):
        return page.locator(".fc, .ant-picker-calendar, .rbc-calendar").first

    @staticmethod
    def visible_spinner(container: Locator):
        return container.locator(".ant-spin-spinning:visible")
