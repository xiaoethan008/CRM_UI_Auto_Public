import allure
import pytest


@allure.feature("Login")
class TestLogin:
    # 用例名称：用户名和密码正确时，用户可以成功登录系统。
    @allure.title("Login succeeds with valid credentials")
    @pytest.mark.longin
    def test_login_success(self, login_page, environment):
        login_page.wait_until_ready()
        assert login_page.is_on_login_page()

        auth = environment["auth"]
        login_page.login(auth["username"], auth["password"])
        login_page.wait_for_login_success()

        assert login_page.is_logged_in()

    # 用例名称：登录表单必填项校验。
    # 覆盖场景：用户名为空、密码为空、用户名和密码都为空。
    @allure.title("Login form validates required fields")
    @pytest.mark.longin
    @pytest.mark.parametrize(
        ("username", "password", "expected_messages"),
        [
            # 用例名称：用户名为空时，页面提示“用户名是必填项！”。
            pytest.param("", "123456", ["用户名是必填项！"], id="username_required"),
            # 用例名称：密码为空时，页面提示“密码是必填项！”。
            pytest.param("admin", "", ["密码是必填项！"], id="password_required"),
            # 用例名称：用户名和密码都为空时，页面同时提示两个必填校验信息。
            pytest.param("", "", ["用户名是必填项！", "密码是必填项！"], id="both_required"),
        ],
    )
    def test_login_required_field_validation(self, login_page, username, password, expected_messages):
        login_page.login(username, password)
        login_page.wait_for_validation_messages(len(expected_messages))

        assert login_page.validation_messages() == expected_messages
        assert login_page.is_on_login_page()
        assert not login_page.is_logged_in()

    # 用例名称：登录失败场景校验。
    # 覆盖场景：密码错误、用户不存在。
    @allure.title("Login rejects invalid credentials")
    @pytest.mark.longin
    @pytest.mark.parametrize(
        ("username", "password", "expected_message"),
        [
            # 用例名称：用户名正确但密码错误时，页面提示“用户名或密码错误”。
            pytest.param("admin", "bad-pass-001", "用户名或密码错误", id="invalid_password"),
            # 用例名称：用户名不存在时，页面提示“用户不存在”。
            pytest.param("not_exists_user", "123456", "用户不存在", id="invalid_username"),
        ],
    )
    def test_login_rejects_invalid_credentials(self, login_page, username, password, expected_message):
        login_page.login(username, password)
        login_page.wait_for_login_error()

        assert login_page.login_error_message() == expected_message
        assert login_page.is_on_login_page()
        assert not login_page.is_logged_in()
