import allure
import pytest


TARGET_CONTACT = "Codex Tester"
TARGET_MODIFIER = "管理员"


@allure.feature("Clue")
class TestClueActions:
    # 用例名称：按所属办公室筛选时，列表结果应只返回该办公室的线索数据。
    @allure.title("Clue list can be filtered by office")
    @pytest.mark.clue
    def test_clue_filter_by_office(self, clue_page):
        selected_office = clue_page.query_by_office_option_index(0)

        visible_rows = clue_page.non_empty_rows(limit=5)

        assert visible_rows
        assert all(row[12] == selected_office for row in visible_rows)

    # 用例名称：点击查看后，线索详情抽屉成功打开，并展示该条线索的关键信息。
    @allure.title("Clue details drawer opens from list row")
    @pytest.mark.clue
    def test_clue_view_drawer_opens(self, clue_page):
        first_row = clue_page.first_data_row_cell_values()

        clue_page.open_first_row_view()

        drawer_text = clue_page.view_drawer_text()

        assert clue_page.is_view_drawer_visible()
        assert first_row[0] in drawer_text
        assert first_row[10] in drawer_text
        assert first_row[12] in drawer_text

    # 用例名称：点击修改后，Codex Tester 线索的编辑弹窗成功打开。
    @allure.title("Clue edit modal opens for Codex Tester row")
    @pytest.mark.clue
    def test_clue_edit_modal_opens(self, clue_page):
        target_row_locator, _ = clue_page.find_first_row(contact_name=TARGET_CONTACT)
        if target_row_locator is None:
            pytest.skip("当前列表中没有联系人为 Codex Tester 的线索，跳过该用例。")

        clue_page.open_row_edit(target_row_locator)

        assert clue_page.is_edit_modal_visible()
        assert clue_page.edit_modal_title() == "修改"

    # 用例名称：找到状态为“初始化”且联系人为 Codex Tester 的线索，点击修改并确认后，返回列表检查状态变为“锁定”。
    # 如果当前列表中没有符合条件的线索，则跳过该用例。
    @allure.title("Init Codex Tester clue becomes locked after edit confirmation")
    @pytest.mark.clue
    def test_init_clue_becomes_locked_after_edit_confirm(self, clue_page):
        target_row_locator, target_row = clue_page.find_first_row(
            contact_name=TARGET_CONTACT,
            expected_status="初始化",
        )
        if target_row_locator is None or target_row is None:
            pytest.skip("当前线索列表中没有联系人为 Codex Tester 且状态为“初始化”的线索，跳过该用例。")

        clue_page.open_row_edit(target_row_locator)
        assert clue_page.is_edit_modal_visible()

        clue_page.confirm_edit_modal()

        matched_row = clue_page.wait_for_row_status(target_row, "锁定")

        assert matched_row is not None
        assert matched_row[8] == "锁定"

    # 用例名称：查询列表中联系人为 Codex Tester、状态为“锁定”且修改人为“管理员”的线索，修改后将状态更新为“有效”，并随机选择一个有效原因。
    # 如果当前列表中没有符合条件的线索，则跳过该用例。
    @allure.title("Locked Codex Tester clue becomes valid with random valid reason")
    @pytest.mark.clue
    def test_locked_clue_becomes_valid_with_random_reason(self, clue_page):
        clue_page.query_by_contact_name_and_update_by(TARGET_CONTACT, TARGET_MODIFIER)
        clue_page.click_status_tab(2)

        target_row_locator, target_row = clue_page.find_first_row(
            contact_name=TARGET_CONTACT,
            expected_status="锁定",
            update_by=TARGET_MODIFIER,
        )
        if target_row_locator is None or target_row is None:
            pytest.skip("当前线索列表中没有联系人为 Codex Tester、状态为“锁定”且修改人为“管理员”的线索，跳过该用例。")

        clue_page.open_row_edit(target_row_locator)
        assert clue_page.is_edit_modal_visible()

        clue_page.set_modal_status_to_valid()
        selected_reason = clue_page.choose_random_valid_reason()
        clue_page.confirm_edit_modal()
        clue_page.click_status_tab(3)

        matched_row = clue_page.wait_for_row_status(target_row, "有效")

        assert selected_reason
        assert matched_row is not None
        assert matched_row[8] == "有效"
