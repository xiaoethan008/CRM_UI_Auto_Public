import allure
import pytest

from framework.business_records import CustomerRecord


@allure.feature("Customer")
class TestCustomerActions:
    # 用例名称：点击新建按钮后，成功打开“创建客户”弹窗。
    @allure.title("Create customer modal opens from new button")
    @pytest.mark.customer
    def test_create_customer_modal_opens(self, customer_page):
        customer_page.open_create_modal()

        assert customer_page.is_create_modal_visible()
        assert customer_page.modal_title() == "创建客户"

    # 用例名称：点击操作列中的联系人图标后，成功打开客户联系人信息弹窗。
    @allure.title("Customer contact info modal opens from user icon")
    @pytest.mark.customer
    def test_customer_contact_modal_opens_from_user_icon(self, customer_page):
        customer_page.query_by_customer_name("Codex Customer")
        target_row_locator, target_row = customer_page.find_first_row()
        if target_row_locator is None or target_row is None:
            pytest.skip("当前客户列表中没有可用于联系人弹窗校验的数据，跳过该用例。")

        customer_page.open_row_contact_modal(target_row_locator)

        modal_text = customer_page.modal_text()

        assert customer_page.is_create_modal_visible()
        assert target_row[0] in customer_page.modal_title()
        assert target_row[5] in modal_text

    # 用例名称：点击操作列中的查看图标后，成功跳转到客户详情页并展示详情页签。
    @allure.title("Customer detail page opens from eye icon")
    @pytest.mark.customer
    def test_customer_detail_page_opens_from_eye_icon(self, customer_page):
        customer_page.query_by_customer_name("Codex Customer")
        target_row_locator, target_row = customer_page.find_first_row()
        if target_row_locator is None or target_row is None:
            pytest.skip("当前客户列表中没有可用于详情页校验的数据，跳过该用例。")

        customer_page.open_row_detail(target_row_locator)

        detail_text = customer_page.detail_page_text()

        assert customer_page.is_on_customer_detail_page()
        assert target_row[0] in detail_text
        assert customer_page.customer_detail_tab_names() == ["基本信息", "包机倾向", "出行要求", "发放", "兑换"]

    # 用例名称：新建客户后，返回客户列表按客户名查询，可以查询到刚创建的客户。
    @allure.title("Customer can be created and queried from list")
    @pytest.mark.customer
    def test_customer_can_be_created_and_queried(self, created_customer_record: CustomerRecord):
        matched_row = created_customer_record.matched_row

        assert matched_row[0] == created_customer_record.customer_name
        assert matched_row[2] == created_customer_record.customer_source
