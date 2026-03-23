import allure
import pytest


@allure.feature("Customer")
class TestCustomerQuery:
    # 用例名称：登录后可以成功打开客户管理页面，并看到查询区、页签和列表表头。
    @allure.title("Customer page opens successfully after login")
    @pytest.mark.customer
    def test_customer_page_open_successfully(self, customer_page):
        assert customer_page.is_on_customer_page()
        assert customer_page.customer_tab_names() == ["全部客户", "未成交客户", "成交客户"]
        assert "客户名" in customer_page.table_header_names()
        assert "客户公司名" in customer_page.table_header_names()
        assert "客户等级" in customer_page.table_header_names()
        assert "联系人姓名" in customer_page.table_header_names()
        assert "操作" in customer_page.table_header_names()

    # 用例名称：按客户名查询时，列表结果应只返回匹配的客户数据。
    @allure.title("Customer list can be queried by customer name")
    @pytest.mark.customer
    def test_customer_query_by_customer_name(self, customer_page):
        customer_page.query_by_customer_name("Codex Customer")

        visible_customer_names = customer_page.visible_customer_names(limit=5)

        assert visible_customer_names
        assert all("Codex Customer" in customer_name for customer_name in visible_customer_names)

    # 用例名称：按客户公司名查询时，列表结果应只返回匹配的客户公司数据。
    @allure.title("Customer list can be queried by company name")
    @pytest.mark.customer
    def test_customer_query_by_company_name(self, customer_page):
        customer_page.query_by_company_name("Codex Company")

        visible_company_names = customer_page.visible_company_names(limit=5)

        assert visible_company_names
        assert all("Codex Company" in company_name for company_name in visible_company_names)

    # 用例名称：点击重置后，客户管理查询条件恢复为空，列表返回默认状态。
    @allure.title("Customer query filters can be reset")
    @pytest.mark.customer
    def test_customer_query_filters_can_be_reset(self, customer_page):
        customer_page.fill_customer_name("Codex Customer")
        customer_page.fill_company_name("Codex Company")
        customer_page.query()

        assert customer_page.customer_name_value() == "Codex Customer"
        assert customer_page.company_name_value() == "Codex Company"

        customer_page.reset()

        assert customer_page.customer_name_value() == ""
        assert customer_page.company_name_value() == ""
        assert customer_page.is_on_customer_page()
        assert customer_page.visible_customer_names(limit=3)

    # 用例名称：切换到“未成交客户”页签后，当前激活页签应正确切换，列表仍可正常展示数据。
    @allure.title("Customer unclosed tab can be switched successfully")
    @pytest.mark.customer
    def test_customer_unclosed_tab_can_be_switched(self, customer_page):
        customer_page.click_customer_tab(1)

        visible_rows = customer_page.non_empty_rows(limit=3)

        assert customer_page.active_customer_tab_name() == "未成交客户"
        assert visible_rows
