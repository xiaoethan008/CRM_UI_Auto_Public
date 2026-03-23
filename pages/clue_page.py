import allure
import random
import time
from playwright.sync_api import Error, TimeoutError

from locators.clue_page_locators import CluePageLocators
from pages.base_page import BasePage


class CluePage(BasePage):
    def open(self) -> None:
        with allure.step("Open clue module"):
            clue_url = self.environment.get("base_url", "").replace("/user/login", "/clue")
            last_error: Error | TimeoutError | None = None
            for _ in range(3):
                try:
                    self.page.wait_for_load_state("domcontentloaded")
                    if clue_url:
                        self.page.goto(clue_url, wait_until="domcontentloaded")
                    if "#/pc/clue" not in self.page.url:
                        self.page.evaluate("() => { window.location.hash = '#/pc/clue'; }")
                    self.page.wait_for_function(
                        """
                        () => {
                            const hash = window.location.hash || '';
                            const hasContactInput = !!document.querySelector('#name');
                            return hash.includes('/pc/clue') && hasContactInput;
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
        CluePageLocators.page_shell(self.page).wait_for(state="visible", timeout=30000)
        CluePageLocators.contact_name_input(self.page).wait_for(state="visible", timeout=30000)
        CluePageLocators.query_button(self.page).wait_for(state="visible", timeout=30000)
        self.wait_visible(CluePageLocators.page_shell(self.page), "clue page shell")
        self.wait_visible(CluePageLocators.contact_name_input(self.page), "contact name input")
        self.wait_visible(CluePageLocators.query_button(self.page), "query button")
        self.page.wait_for_function(
            "() => document.querySelectorAll('.ant-tabs-tab').length >= 5",
            timeout=30000,
        )
        self.page.wait_for_function(
            "() => document.querySelectorAll('thead th').length >= 10",
            timeout=30000,
        )
        self.page.wait_for_function(
            """
            () => {
                const rows = Array.from(document.querySelectorAll('tbody tr'));
                return rows.some((row) => row.querySelectorAll('a').length >= 2);
            }
            """,
            timeout=30000,
        )

    def is_on_clue_page(self) -> bool:
        return "#/pc/clue" in self.current_url()

    def fill_contact_name(self, contact_name: str) -> None:
        self.fill(CluePageLocators.contact_name_input(self.page), contact_name, "contact name")

    def fill_update_by(self, update_by: str) -> None:
        self.fill(CluePageLocators.update_by_input(self.page), update_by, "update by")

    def open_office_dropdown(self) -> None:
        with allure.step("Open office filter dropdown"):
            CluePageLocators.office_search_input(self.page).click(force=True)
            self.page.wait_for_timeout(1000)

    def select_office_by_option_index(self, option_index: int) -> str:
        with allure.step(f"Select office option index: {option_index}"):
            self.open_office_dropdown()
            option = CluePageLocators.dropdown_options(self.page).nth(option_index)
            option_text = option.inner_text().strip()
            option.click(force=True)
            self.page.wait_for_timeout(1000)
            return option_text

    def open_source_dropdown(self) -> None:
        with allure.step("Open source filter dropdown"):
            # The source field is an Ant Cascader search input.
            self.page.evaluate(
                """
                () => {
                    const input = document.querySelector('#channelName');
                    const select = input ? input.closest('.ant-select') : null;
                    if (select) {
                        select.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                        select.click();
                    }
                }
                """
            )
            self.page.wait_for_timeout(1000)

    def query(self) -> None:
        self.click(CluePageLocators.query_button(self.page), "clue query button")
        self.wait_for_table_refresh()

    def reset(self) -> None:
        self.click(CluePageLocators.reset_button(self.page), "clue reset button")
        self.page.wait_for_timeout(1000)

    def query_by_contact_name(self, contact_name: str) -> None:
        with allure.step(f"Query clue list by contact name: {contact_name}"):
            self.fill_contact_name(contact_name)
            self.query()

    def query_by_contact_name_and_update_by(self, contact_name: str, update_by: str) -> None:
        with allure.step(f"Query clue list by contact name {contact_name} and update by {update_by}"):
            self.fill_contact_name(contact_name)
            self.fill_update_by(update_by)
            self.query()

    def query_by_office_option_index(self, option_index: int) -> str:
        office_name = self.select_office_by_option_index(option_index)
        self.query()
        return office_name

    def wait_for_table_refresh(self) -> None:
        self.page.wait_for_timeout(2000)

    def contact_name_value(self) -> str:
        return CluePageLocators.contact_name_input(self.page).input_value().strip()

    def status_tab_names(self) -> list[str]:
        tabs = CluePageLocators.status_tabs(self.page)
        return [tabs.nth(index).inner_text().strip() for index in range(tabs.count())]

    def active_status_tab_name(self) -> str:
        return CluePageLocators.active_status_tab(self.page).inner_text().strip()

    def click_status_tab(self, tab_index: int) -> None:
        with allure.step(f"Click clue status tab index: {tab_index}"):
            tab_name = CluePageLocators.status_tabs(self.page).nth(tab_index).inner_text().strip()
            CluePageLocators.status_tabs(self.page).nth(tab_index).click(force=True)
            self.page.wait_for_function(
                "(expected) => document.querySelector('.ant-tabs-tab-active')?.innerText?.trim() === expected",
                arg=tab_name,
                timeout=30000,
            )
            self.page.wait_for_timeout(2500)

    def wait_for_visible_statuses(self, expected_status: str, limit: int = 5) -> None:
        self.page.wait_for_function(
            """
            ([expectedStatus, expectedCount]) => {
                const rows = Array.from(document.querySelectorAll('tbody tr'));
                const statuses = [];
                for (const row of rows) {
                    const cells = Array.from(row.querySelectorAll('td')).map((cell) => (cell.innerText || '').trim());
                    if (cells.some(Boolean)) {
                        statuses.push(cells[8] || '');
                    }
                    if (statuses.length >= expectedCount) {
                        break;
                    }
                }
                return statuses.length > 0 && statuses.every((status) => status === expectedStatus);
            }
            """,
            arg=[expected_status, limit],
            timeout=30000,
        )

    def table_header_names(self) -> list[str]:
        headers = CluePageLocators.table_headers(self.page)
        return [headers.nth(index).inner_text().strip() for index in range(headers.count())]

    def non_empty_rows(self, limit: int | None = None) -> list[list[str]]:
        rows = CluePageLocators.table_rows(self.page)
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

    def visible_contact_names(self, limit: int | None = None) -> list[str]:
        return [row[0] for row in self.non_empty_rows(limit=limit)]

    def visible_statuses(self, limit: int | None = None) -> list[str]:
        return [row[8] for row in self.non_empty_rows(limit=limit)]

    def find_first_row_by_status(self, expected_status: str):
        rows = CluePageLocators.table_rows(self.page)
        for index in range(rows.count()):
            cells = rows.nth(index).locator("td").evaluate_all(
                "(els) => els.map(el => el.innerText.trim())"
            )
            if any(cells) and len(cells) > 8 and cells[8] == expected_status:
                return rows.nth(index), cells
        return None, None

    def find_first_row(self, *, contact_name: str | None = None, expected_status: str | None = None, update_by: str | None = None):
        rows = CluePageLocators.table_rows(self.page)
        for index in range(rows.count()):
            cells = rows.nth(index).locator("td").evaluate_all(
                "(els) => els.map(el => el.innerText.trim())"
            )
            if not any(cells) or len(cells) <= 11:
                continue
            if contact_name is not None and cells[0] != contact_name:
                continue
            if expected_status is not None and cells[8] != expected_status:
                continue
            if update_by is not None and cells[11] != update_by:
                continue
            return rows.nth(index), cells
        return None, None

    def first_data_row_action_names(self) -> list[str]:
        links = self.first_data_row_locator().locator("a")
        return [links.nth(index).inner_text().strip() for index in range(links.count())]

    def first_data_row_locator(self):
        self.page.wait_for_function(
            """
            () => {
                const rows = Array.from(document.querySelectorAll('tbody tr'));
                return rows.some((row) => row.querySelectorAll('a').length >= 2);
            }
            """,
            timeout=30000,
        )
        rows = CluePageLocators.table_rows(self.page)
        for index in range(rows.count()):
            action_links = rows.nth(index).locator("a")
            if action_links.count() >= 2:
                return rows.nth(index)
        raise AssertionError("No data row with action links was found on clue page")

    def first_data_row_cell_values(self) -> list[str]:
        return self.first_data_row_locator().locator("td").evaluate_all(
            "(els) => els.map(el => el.innerText.trim())"
        )

    def open_first_row_view(self) -> None:
        with allure.step("Open clue details drawer from first data row"):
            self.first_data_row_locator().locator("a").nth(1).click(force=True)
            CluePageLocators.first_drawer(self.page).wait_for(state="visible", timeout=30000)

    def open_first_row_edit(self) -> None:
        with allure.step("Open clue edit modal from first data row"):
            self.first_data_row_locator().locator("a").nth(0).click(force=True)
            CluePageLocators.first_modal(self.page).wait_for(state="visible", timeout=30000)

    def open_row_edit(self, row_locator) -> None:
        with allure.step("Open clue edit modal from selected row"):
            row_locator.locator("a").nth(0).click(force=True)
            CluePageLocators.first_modal(self.page).wait_for(state="visible", timeout=30000)

    def is_view_drawer_visible(self) -> bool:
        return CluePageLocators.first_drawer(self.page).count() > 0

    def view_drawer_text(self) -> str:
        return CluePageLocators.first_drawer(self.page).inner_text()

    def is_edit_modal_visible(self) -> bool:
        return CluePageLocators.first_modal(self.page).count() > 0

    def edit_modal_title(self) -> str:
        return CluePageLocators.modal_title(self.page).inner_text().strip()

    def confirm_edit_modal(self) -> None:
        with allure.step("Confirm clue edit modal"):
            for attempt in range(2):
                CluePageLocators.modal_primary_button(self.page).click(force=True)
                try:
                    CluePageLocators.first_modal(self.page).wait_for(state="hidden", timeout=15000)
                    self.wait_until_ready()
                    return
                except TimeoutError:
                    if attempt == 1:
                        raise

                    modal_text = CluePageLocators.first_modal(self.page).inner_text()
                    if "有效原因" in modal_text and "请选择" in modal_text:
                        raise AssertionError("Edit modal still requires a valid reason before confirmation")

                    self.page.wait_for_timeout(1000)

    def open_modal_select_by_id(self, select_id: str) -> None:
        with allure.step(f"Open modal select by id: {select_id}"):
            self.page.evaluate(
                """
                (expectedId) => {
                    const input = document.querySelector(`.ant-modal #${expectedId}`);
                    const select = input ? input.closest('.ant-select') : null;
                    const selector = select ? select.querySelector('.ant-select-selector') : null;
                    if (selector) {
                        selector.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                        selector.click();
                    }
                }
                """,
                select_id,
            )
            self.page.wait_for_timeout(1000)

    def open_modal_select_by_label(self, label_text: str) -> None:
        with allure.step(f"Open modal select by label: {label_text}"):
            opened = self.page.evaluate(
                """
                (expectedLabel) => {
                    const items = Array.from(document.querySelectorAll('.ant-modal .ant-form-item'));
                    const target = items.find((item) => {
                        const label = item.querySelector('.ant-form-item-label');
                        return label && (label.innerText || '').includes(expectedLabel);
                    });
                    const select = target ? target.querySelector('.ant-select') : null;
                    const selector = select ? select.querySelector('.ant-select-selector') : null;
                    if (!selector) {
                        return false;
                    }
                    selector.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                    selector.click();
                    return true;
                }
                """,
                label_text,
            )
            if not opened:
                raise AssertionError(f"Modal select with label '{label_text}' was not found")
            self.page.wait_for_timeout(1000)

    def choose_dropdown_option_by_text(self, option_text: str) -> None:
        with allure.step(f"Choose dropdown option by text: {option_text}"):
            clicked = self.page.evaluate(
                """
                (expectedOption) => {
                    const dropdowns = Array.from(document.querySelectorAll('.ant-select-dropdown'))
                        .filter((el) => !el.classList.contains('ant-select-dropdown-hidden'));
                    const options = dropdowns.flatMap((dropdown) =>
                        Array.from(dropdown.querySelectorAll('.ant-select-item-option'))
                    );
                    const target = options.find((option) => (option.innerText || '').trim() === expectedOption);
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
                raise AssertionError(f"Dropdown option '{option_text}' was not found")
            self.page.wait_for_timeout(1000)

    def choose_random_dropdown_option(self) -> str:
        option_texts = self.page.evaluate(
            """
            () => {
                const dropdowns = Array.from(document.querySelectorAll('.ant-select-dropdown'))
                    .filter((el) => !el.classList.contains('ant-select-dropdown-hidden'));
                return dropdowns
                    .flatMap((dropdown) => Array.from(dropdown.querySelectorAll('.ant-select-item-option')))
                    .map((option) => (option.innerText || '').trim())
                    .filter(Boolean);
            }
            """
        )
        if not option_texts:
            raise AssertionError("No dropdown options were found")
        selected_text = random.choice(option_texts)
        self.choose_dropdown_option_by_text(selected_text)
        return selected_text

    def set_modal_status_to_valid(self) -> None:
        with allure.step("Set clue status to valid in edit modal"):
            try:
                self.open_modal_select_by_label("状态")
            except AssertionError:
                self.open_modal_select_by_id("status")
            self.choose_dropdown_option_by_text("有效")

    def choose_random_valid_reason(self) -> str:
        with allure.step("Choose a random valid reason in edit modal"):
            try:
                self.page.wait_for_function(
                    """
                    () => {
                        const modalText = document.querySelector('.ant-modal')?.innerText || '';
                        return modalText.includes('有效原因');
                    }
                    """,
                    timeout=5000,
                )
                self.open_modal_select_by_label("有效原因")
                return self.choose_random_dropdown_option()
            except (AssertionError, TimeoutError):
                pass

            for candidate_id in ("effectiveReason", "validReason", "reason"):
                locator = self.page.locator(f".ant-modal #{candidate_id}")
                if locator.count():
                    self.open_modal_select_by_id(candidate_id)
                    return self.choose_random_dropdown_option()

            # Fallback: pick a select whose form label contains “原因”.
            opened = self.page.evaluate(
                """
                () => {
                    const items = Array.from(document.querySelectorAll('.ant-modal .ant-form-item'));
                    const target = items.find((item) => {
                        const label = item.querySelector('.ant-form-item-label');
                        const text = (label?.innerText || '').trim();
                        return text.includes('原因');
                    });
                    const select = target ? target.querySelector('.ant-select') : null;
                    const selector = select ? select.querySelector('.ant-select-selector') : null;
                    if (!selector) {
                        return false;
                    }
                    selector.dispatchEvent(new MouseEvent('mousedown', { bubbles: true }));
                    selector.click();
                    return true;
                }
                """
            )
            if opened:
                self.page.wait_for_timeout(1000)
                return self.choose_random_dropdown_option()

            raise AssertionError("Valid reason selector was not found in edit modal")

    def find_row_by_identity(self, reference_row: list[str]):
        rows = CluePageLocators.table_rows(self.page)
        for index in range(rows.count()):
            cells = rows.nth(index).locator("td").evaluate_all(
                "(els) => els.map(el => el.innerText.trim())"
            )
            if not any(cells):
                continue
            same_contact = len(cells) > 0 and len(reference_row) > 0 and cells[0] == reference_row[0]
            same_detail = len(cells) > 6 and len(reference_row) > 6 and cells[6] == reference_row[6]
            same_create_time = len(cells) > 13 and len(reference_row) > 13 and cells[13] == reference_row[13]
            if same_contact and same_detail and same_create_time:
                return rows.nth(index), cells
        return None, None

    def wait_for_row_status(self, reference_row: list[str], expected_status: str, timeout_seconds: int = 30):
        deadline = time.time() + timeout_seconds
        last_row = None
        while time.time() < deadline:
            self.query()
            _, matched_row = self.find_row_by_identity(reference_row)
            if matched_row is not None:
                last_row = matched_row
                if len(matched_row) > 8 and matched_row[8] == expected_status:
                    return matched_row
            self.page.wait_for_timeout(2000)
        raise AssertionError(
            f"Expected row status to become '{expected_status}', but last observed row was: {last_row}"
        )
