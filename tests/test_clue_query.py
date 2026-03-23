import allure
import pytest


@allure.feature("Clue")
class TestClueQuery:
    # 用例名称：登录后可以成功打开线索页面，并看到查询区、页签和列表表头。
    @allure.title("Clue page opens successfully after login")
    @pytest.mark.clue
    def test_clue_page_open_successfully(self, clue_page):
        assert clue_page.is_on_clue_page()
        assert clue_page.status_tab_names() == ["全部", "初始化", "锁定", "有效", "无效"]
        assert clue_page.first_data_row_action_names() == ["修改", "查看"]
        assert "联系人" in clue_page.table_header_names()
        assert "状态" in clue_page.table_header_names()
        assert "操作" in clue_page.table_header_names()

    # 用例名称：按联系人查询时，列表结果应只返回匹配的线索数据。
    @allure.title("Clue list can be queried by contact name")
    @pytest.mark.clue
    def test_clue_query_by_contact_name(self, clue_page):
        clue_page.query_by_contact_name("Codex Tester")

        visible_contacts = clue_page.visible_contact_names(limit=5)

        assert visible_contacts
        assert all(contact == "Codex Tester" for contact in visible_contacts)

    # 用例名称：点击重置后，查询条件恢复为空，列表返回默认状态。
    @allure.title("Clue query filters can be reset")
    @pytest.mark.clue
    def test_clue_query_filters_can_be_reset(self, clue_page):
        clue_page.query_by_contact_name("Codex Tester")
        assert clue_page.contact_name_value() == "Codex Tester"

        clue_page.reset()

        assert clue_page.contact_name_value() == ""
        assert clue_page.is_on_clue_page()
        assert clue_page.visible_contact_names(limit=3)

    # 用例名称：切换到“初始化”页签后，列表状态列展示的都是“初始化”。
    @allure.title("Clue init tab shows init-status records")
    @pytest.mark.clue
    def test_clue_init_tab_filters_records(self, clue_page):
        clue_page.click_status_tab(1)
        clue_page.wait_for_visible_statuses("初始化")

        visible_statuses = clue_page.visible_statuses(limit=5)

        assert clue_page.active_status_tab_name() == "初始化"
        assert visible_statuses
        assert all(status == "初始化" for status in visible_statuses)
