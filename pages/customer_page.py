import allure
import time
from playwright.sync_api import Error, TimeoutError

from locators.customer_page_locators import CustomerPageLocators
from pages.base_page import BasePage


class CustomerPage(BasePage):
    def open(self) -> None:
        with allure.step("Open customer module"):
            customer_url = self.environment.get("base_url", "").replace("/user/login", "/members")
            last_error: Error | TimeoutError | None = None

            for _ in range(3):
                try:
                    self.page.wait_for_load_state("domcontentloaded")
                    if customer_url:
                        self.page.goto(customer_url, wait_until="domcontentloaded")
                    if "#/pc/members" not in self.page.url:
                        self.page.evaluate("() => { window.location.hash = '#/pc/members'; }")
                    self.page.wait_for_function(
                        """
                        () => {
                            const hash = window.location.hash || '';
                            const hasCustomerInput = !!document.querySelector('#customerName');
                            return hash.includes('/pc/members') && hasCustomerInput;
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
        CustomerPageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        CustomerPageLocators.customer_name_input(self.page).wait_for(state="visible", timeout=30000)
        CustomerPageLocators.query_button(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(CustomerPageLocators.page_shell(self.page), "customer page shell")
        self.wait_visible(CustomerPageLocators.customer_name_input(self.page), "customer name input")
        self.wait_visible(CustomerPageLocators.query_button(self.page), "customer query button")
        self.page.wait_for_function(
            "() => document.querySelectorAll('.ant-tabs-tab').length >= 3",
            timeout=30000,
        )
        self.page.wait_for_function(
            "() => document.querySelectorAll('thead th').length >= 10",
            timeout=30000,
        )
        self.page.wait_for_timeout(2000)

    def is_on_customer_page(self) -> bool:
        return "#/pc/members" in self.current_url()

    def fill_customer_name(self, customer_name: str) -> None:
        self.fill(CustomerPageLocators.customer_name_input(self.page), customer_name, "customer name")

    def fill_company_name(self, company_name: str) -> None:
        self.fill(CustomerPageLocators.company_name_input(self.page), company_name, "company name")

    def query(self) -> None:
        self.click(CustomerPageLocators.query_button(self.page), "customer query button")
        self.wait_for_table_refresh()

    def reset(self) -> None:
        self.click(CustomerPageLocators.reset_button(self.page), "customer reset button")
        self.page.wait_for_timeout(1000)

    def query_by_customer_name(self, customer_name: str) -> None:
        with allure.step(f"Query customer list by customer name: {customer_name}"):
            self.fill_customer_name(customer_name)
            self.query()

    def query_by_company_name(self, company_name: str) -> None:
        with allure.step(f"Query customer list by company name: {company_name}"):
            self.fill_company_name(company_name)
            self.query()

    def wait_for_table_refresh(self) -> None:
        self.page.wait_for_timeout(2000)

    def customer_name_value(self) -> str:
        return CustomerPageLocators.customer_name_input(self.page).input_value().strip()

    def company_name_value(self) -> str:
        return CustomerPageLocators.company_name_input(self.page).input_value().strip()

    def customer_tab_names(self) -> list[str]:
        tabs = CustomerPageLocators.customer_tabs(self.page)
        return [tabs.nth(index).inner_text().strip() for index in range(tabs.count())]

    def active_customer_tab_name(self) -> str:
        return CustomerPageLocators.active_customer_tab(self.page).inner_text().strip()

    def click_customer_tab(self, tab_index: int) -> None:
        with allure.step(f"Click customer tab index: {tab_index}"):
            tab_name = CustomerPageLocators.customer_tabs(self.page).nth(tab_index).inner_text().strip()
            CustomerPageLocators.customer_tabs(self.page).nth(tab_index).click(force=True)
            self.page.wait_for_function(
                "(expected) => document.querySelector('.ant-tabs-tab-active')?.innerText?.trim() === expected",
                arg=tab_name,
                timeout=30000,
            )
            self.page.wait_for_timeout(2500)

    def table_header_names(self) -> list[str]:
        headers = CustomerPageLocators.table_headers(self.page)
        return [headers.nth(index).inner_text().strip() for index in range(headers.count())]

    def non_empty_rows(self, limit: int | None = None) -> list[list[str]]:
        rows = CustomerPageLocators.table_rows(self.page)
        collected_rows: list[list[str]] = []

        for index in range(rows.count()):
            cells = rows.nth(index).locator("td").evaluate_all(
                "(els) => els.map(el => el.innerText.trim())"
            )
            if any(cells):
                collected_rows.append(cells)
            if limit is not None and len(collected_rows) >= limit:
                break

        return collected_rows

    def visible_customer_names(self, limit: int | None = None) -> list[str]:
        return [row[0] for row in self.non_empty_rows(limit=limit)]

    def visible_company_names(self, limit: int | None = None) -> list[str]:
        return [row[3] for row in self.non_empty_rows(limit=limit)]

    def find_first_row(self, *, customer_name: str | None = None):
        rows = CustomerPageLocators.table_rows(self.page)
        for index in range(rows.count()):
            cells = rows.nth(index).locator("td").evaluate_all(
                "(els) => els.map(el => el.innerText.trim())"
            )
            if not any(cells):
                continue
            if customer_name is not None and cells[0] != customer_name:
                continue
            return rows.nth(index), cells
        return None, None

    def first_data_row_locator(self):
        row_locator, _ = self.find_first_row()
        if row_locator is None:
            raise AssertionError("No data row was found on customer page")
        return row_locator

    def first_data_row_cell_values(self) -> list[str]:
        return self.first_data_row_locator().locator("td").evaluate_all(
            "(els) => els.map(el => el.innerText.trim())"
        )

    def open_create_modal(self) -> None:
        with allure.step("Open create customer modal"):
            self.click(CustomerPageLocators.new_button(self.page), "customer new button")
            CustomerPageLocators.first_modal(self.page).wait_for(state="visible", timeout=30000)

    def is_create_modal_visible(self) -> bool:
        return CustomerPageLocators.first_modal(self.page).count() > 0

    def modal_title(self) -> str:
        return CustomerPageLocators.modal_title(self.page).inner_text().strip()

    def modal_text(self) -> str:
        return CustomerPageLocators.first_modal(self.page).inner_text().strip()

    def close_modal(self) -> None:
        with allure.step("Close current customer modal"):
            self.click(CustomerPageLocators.modal_close_button(self.page), "customer modal close button")
            CustomerPageLocators.first_modal(self.page).wait_for(state="hidden", timeout=30000)

    def open_row_contact_modal(self, row_locator) -> None:
        with allure.step("Open customer contact info modal from selected row"):
            row_locator.locator('[aria-label="user"]').click(force=True)
            CustomerPageLocators.first_modal(self.page).wait_for(state="visible", timeout=30000)

    def open_first_row_contact_modal(self) -> None:
        self.open_row_contact_modal(self.first_data_row_locator())

    def open_row_detail(self, row_locator) -> None:
        with allure.step("Open customer detail page from selected row"):
            row_locator.locator('[aria-label="eye"]').click(force=True)
            self.page.wait_for_function(
                "() => window.location.hash.includes('/pc/members/detail/')",
                timeout=30000,
            )
            self.page.wait_for_timeout(2000)

    def open_first_row_detail(self) -> None:
        self.open_row_detail(self.first_data_row_locator())

    def is_on_customer_detail_page(self) -> bool:
        return "#/pc/members/detail/" in self.current_url()

    def customer_detail_tab_names(self) -> list[str]:
        tabs = CustomerPageLocators.customer_detail_tabs(self.page)
        return [tabs.nth(index).inner_text().strip() for index in range(tabs.count())]

    def detail_page_text(self) -> str:
        return self.page.locator("body").inner_text()

    def fill_create_customer_name(self, customer_name: str) -> None:
        self.fill(self.page.locator(".ant-modal #customerName"), customer_name, "create customer name")

    def fill_create_contact_tel(self, contact_tel: str) -> None:
        self.fill(self.page.locator(".ant-modal #contactTel"), contact_tel, "create contact tel")

    def fill_create_contact_email(self, contact_email: str) -> None:
        self.fill(self.page.locator(".ant-modal #contactEmail"), contact_email, "create contact email")

    def open_modal_select_by_id(self, select_id: str) -> None:
        with allure.step(f"Open customer modal select by id: {select_id}"):
            opened = self.page.evaluate(
                """
                (expectedId) => {
                    const input = document.querySelector(`.ant-modal #${expectedId}`);
                    const select = input ? input.closest('.ant-select') : null;
                    const selector = select ? select.querySelector('.ant-select-selector') : null;
                    if (!selector) {
                        return false;
                    }
                    selector.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                    selector.click();
                    return true;
                }
                """,
                select_id,
            )
            if not opened:
                raise AssertionError(f"Modal select with id '{select_id}' was not found")
            self.page.wait_for_timeout(1000)

    def choose_dropdown_option_by_text(self, option_text: str) -> None:
        with allure.step(f"Choose customer dropdown option by text: {option_text}"):
            option = self.page.locator(
                f'.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option[title="{option_text}"]'
            )
            if option.count() == 0:
                raise AssertionError(f"Dropdown option '{option_text}' was not found")
            option.first.click(force=True)
            self.page.wait_for_timeout(500)

    def choose_dropdown_option_containing_text(self, text_fragment: str) -> None:
        with allure.step(f"Choose customer dropdown option containing: {text_fragment}"):
            clicked = self.page.evaluate(
                """
                (expectedText) => {
                    const options = Array.from(
                        document.querySelectorAll(
                            '.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option'
                        )
                    );
                    const target = options.find((option) => {
                        const text = option.getAttribute('title') || option.innerText || '';
                        return text.includes(expectedText);
                    });
                    if (!target) {
                        return false;
                    }
                    target.click();
                    return true;
                }
                """,
                text_fragment,
            )
            if not clicked:
                raise AssertionError(f"Dropdown option containing '{text_fragment}' was not found")
            self.page.wait_for_timeout(500)

    def choose_cascader_item_by_text(self, option_text: str) -> None:
        with allure.step(f"Choose customer cascader option by text: {option_text}"):
            option = self.page.locator(
                f'.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-cascader-menu-item[title="{option_text}"]'
            )
            if option.count() == 0:
                raise AssertionError(f"Cascader option '{option_text}' was not found")
            clicked = self.page.evaluate(
                """
                (expectedText) => {
                    const options = Array.from(
                        document.querySelectorAll(
                            '.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-cascader-menu-item'
                        )
                    );
                    const target = options.find((item) => (item.getAttribute('title') || '').includes(expectedText));
                    if (!target) {
                        return false;
                    }
                    target.click();
                    return true;
                }
                """,
                option_text,
            )
            if not clicked:
                option.first.click(force=True)
            self.page.wait_for_timeout(500)

    def confirm_modal(self) -> None:
        with allure.step("Confirm customer modal"):
            self.click(CustomerPageLocators.modal_primary_button(self.page), "customer modal confirm button")
            CustomerPageLocators.first_modal(self.page).wait_for(state="hidden", timeout=30000)

    def create_customer(
        self,
        *,
        customer_name: str,
        contact_tel: str,
        contact_email: str,
        tel_code_fragment: str = "(+86)",
        customer_source: str = "热线电话",
    ) -> None:
        with allure.step(f"Create new customer: {customer_name}"):
            self.open_create_modal()
            self.fill_create_customer_name(customer_name)
            self.open_modal_select_by_id("telCode")
            self.choose_dropdown_option_containing_text(tel_code_fragment)
            self.fill_create_contact_tel(contact_tel)
            self.fill_create_contact_email(contact_email)
            self.open_modal_select_by_id("customerSource")
            self.choose_cascader_item_by_text(customer_source)
            self.confirm_modal()

    def wait_for_customer_in_list(self, customer_name: str, timeout_seconds: int = 30) -> list[str]:
        deadline = time.time() + timeout_seconds
        last_seen_rows: list[list[str]] = []

        while time.time() < deadline:
            self.query_by_customer_name(customer_name)
            rows = self.non_empty_rows(limit=5)
            last_seen_rows = rows
            for row in rows:
                if row[0] == customer_name:
                    return row
            self.page.wait_for_timeout(2000)

        raise AssertionError(
            f"Expected customer '{customer_name}' to appear in list, but last rows were: {last_seen_rows}"
        )
