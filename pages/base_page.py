import allure
from playwright.sync_api import Locator, Page, expect


class BasePage:
    # 所有页面对象的公共基类，统一封装通用页面操作。
    def __init__(self, page: Page, environment: dict | None = None) -> None:
        self.page = page
        self.environment = environment or {}

    # 打开指定页面，并等待基础 DOM 加载完成。
    def goto(self, url: str) -> None:
        with allure.step(f"Navigate to: {url}"):
            self.page.goto(url, wait_until="domcontentloaded")

    # 点击元素，并在 Allure 报告中记录操作步骤。
    def click(self, locator: Locator, description: str) -> None:
        with allure.step(f"Click: {description}"):
            locator.click()

    # 向输入框写入内容，并在 Allure 报告中记录操作步骤。
    def fill(self, locator: Locator, value: str, description: str) -> None:
        with allure.step(f"Fill {description}: {value}"):
            locator.fill(value)

    # 等待元素可见，适合在关键交互前提高稳定性。
    def wait_visible(self, locator: Locator, description: str) -> None:
        with allure.step(f"Wait until visible: {description}"):
            expect(locator).to_be_visible()

    # 返回当前页面 URL，便于断言页面跳转结果。
    def current_url(self) -> str:
        return self.page.url
