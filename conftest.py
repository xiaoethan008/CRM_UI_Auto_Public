import os
import re
import time
from collections.abc import Iterator
from datetime import date, timedelta
from pathlib import Path

import allure
import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, TimeoutError, sync_playwright

from config.environments import get_environment
from config.order_city_config import build_random_city_pairs, resolve_order_route_seed
from framework.business_records import CustomerRecord, OrderRecord, QuotedOrderRecord
from framework.reporting import attach_screenshot, sanitize_filename, write_environment_properties
from pages.airport_management_page import AirportManagementPage
from pages.clue_page import CluePage
from pages.customer_page import CustomerPage
from pages.login_page import LoginPage
from pages.order_detail_page import OrderDetailPage
from pages.order_management_page import OrderManagementPage
from pages.order_page import OrderPage
from pages.special_charter_page import SpecialCharterPage


PROJECT_ROOT = Path(__file__).resolve().parent
SCREENSHOT_DIR = PROJECT_ROOT / "screenshots" / "failed"
ALLURE_RESULTS_DIR = PROJECT_ROOT / "allure-results"
DEFAULT_VIEWPORT = {"width": 1920, "height": 1080}
DEFAULT_NAVIGATION_TIMEOUT = 60000
DEFAULT_ACTION_TIMEOUT = 30000
DEFAULT_CUSTOMER_SOURCE = "热线电话"
DEFAULT_ORDER_ROUTE_ATTEMPTS = 8


def _read_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _read_int(value: str | None, default: int = 0) -> int:
    if value is None:
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def pytest_configure(config: pytest.Config) -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    ALLURE_RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    environment = get_environment()
    write_environment_properties(
        ALLURE_RESULTS_DIR,
        {
            "test_env": environment["name"],
            "base_url": environment["base_url"],
            "headless": str(_read_bool(os.getenv("HEADLESS"), False)).lower(),
            "slow_mo": str(_read_int(os.getenv("SLOW_MO"), 0)),
            "viewport": f'{DEFAULT_VIEWPORT["width"]}x{DEFAULT_VIEWPORT["height"]}',
            "navigation_timeout": str(DEFAULT_NAVIGATION_TIMEOUT),
            "action_timeout": str(DEFAULT_ACTION_TIMEOUT),
        },
    )


@pytest.fixture(scope="session")
def runtime_settings() -> dict:
    # 运行参数统一从环境变量读取，避免每个 fixture 各自解析一遍。
    return {
        "headless": _read_bool(os.getenv("HEADLESS"), False),
        "slow_mo": _read_int(os.getenv("SLOW_MO"), 0),
        "viewport": DEFAULT_VIEWPORT,
        "navigation_timeout": DEFAULT_NAVIGATION_TIMEOUT,
        "action_timeout": DEFAULT_ACTION_TIMEOUT,
    }


@pytest.fixture(scope="session")
def environment() -> dict:
    return get_environment()


@pytest.fixture(scope="session")
def playwright_instance() -> Iterator[Playwright]:
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright, runtime_settings: dict) -> Iterator[Browser]:
    browser = playwright_instance.chromium.launch(
        headless=runtime_settings["headless"],
        slow_mo=runtime_settings["slow_mo"],
    )
    yield browser
    browser.close()


@pytest.fixture
def context(browser: Browser, runtime_settings: dict) -> Iterator[BrowserContext]:
    context = browser.new_context(viewport=runtime_settings["viewport"])
    context.set_default_navigation_timeout(runtime_settings["navigation_timeout"])
    context.set_default_timeout(runtime_settings["action_timeout"])
    yield context
    context.close()


@pytest.fixture
def page(context: BrowserContext) -> Iterator[Page]:
    page = context.new_page()
    yield page
    page.close()


@pytest.fixture
def login_page(page: Page, environment: dict) -> LoginPage:
    page.goto(environment["base_url"], wait_until="domcontentloaded")
    return LoginPage(page, environment)


@pytest.fixture
def home_page(login_page: LoginPage, environment: dict) -> LoginPage:
    # 登录偶发超时时重试一次，减少环境波动带来的误报。
    auth = environment.get("auth", {})
    for attempt in range(2):
        login_page.login(
            username=auth.get("username", ""),
            password=auth.get("password", ""),
        )
        try:
            login_page.wait_for_login_success()
            return login_page
        except TimeoutError:
            if attempt == 1:
                raise
            login_page.goto(environment["base_url"])

    return login_page


@pytest.fixture
def clue_page(home_page: LoginPage, environment: dict) -> CluePage:
    clue_page = CluePage(home_page.page, environment)
    clue_page.open()
    return clue_page


@pytest.fixture
def customer_page(home_page: LoginPage, environment: dict) -> CustomerPage:
    customer_page = CustomerPage(home_page.page, environment)
    customer_page.open()
    return customer_page


@pytest.fixture
def airport_management_page(home_page: LoginPage, environment: dict) -> AirportManagementPage:
    airport_management_page = AirportManagementPage(home_page.page, environment)
    airport_management_page.open()
    return airport_management_page


@pytest.fixture
def order_page(home_page: LoginPage, environment: dict) -> OrderPage:
    order_page = OrderPage(home_page.page, environment)
    order_page.open()
    return order_page


@pytest.fixture
def created_customer_record(home_page: LoginPage, environment: dict) -> CustomerRecord:
    # 共享建客数据，供客户管理和下单场景复用，避免在测试里重复写准备步骤。
    customer_page = CustomerPage(home_page.page, environment)
    customer_page.open()

    suffix = str(int(time.time() * 1000))[-8:]
    customer_name = f"Codex Auto Customer {suffix}"
    contact_tel = f"135{suffix}"
    contact_email = f"codex.auto.{suffix}@example.com"
    customer_source = DEFAULT_CUSTOMER_SOURCE

    customer_page.create_customer(
        customer_name=customer_name,
        contact_tel=contact_tel,
        contact_email=contact_email,
        customer_source=customer_source,
    )
    matched_row = customer_page.wait_for_customer_in_list(customer_name)

    # 返回给测试最常用的字段，避免每条用例再自己从列表列位里解析。
    return CustomerRecord(
        customer_name=customer_name,
        contact_name=matched_row[5],
        contact_tel=contact_tel,
        contact_email=contact_email,
        customer_source=customer_source,
        matched_row=tuple(matched_row),
    )


@pytest.fixture
def order_management_page(home_page: LoginPage, environment: dict) -> OrderManagementPage:
    order_management_page = OrderManagementPage(home_page.page, environment)
    order_management_page.open()
    return order_management_page


@pytest.fixture
def special_charter_page(home_page: LoginPage, environment: dict) -> SpecialCharterPage:
    special_charter_page = SpecialCharterPage(home_page.page, environment)
    special_charter_page.open()
    return special_charter_page


@pytest.fixture
def created_order_record(
    home_page: LoginPage,
    environment: dict,
    created_customer_record: CustomerRecord,
) -> OrderRecord:
    # 统一创建一条可查询订单，供订单管理页的搜索和筛选场景复用。
    order_page = OrderPage(home_page.page, environment)
    order_page.open()

    contact_name = created_customer_record.contact_name
    customer_name = created_customer_record.customer_name
    suffix = customer_name.rsplit(" ", 1)[-1]
    order_page.select_customer_contact(contact_name)

    route_seed = resolve_order_route_seed()
    route_candidates = build_random_city_pairs(
        pair_count=DEFAULT_ORDER_ROUTE_ATTEMPTS,
        seed=route_seed,
    )

    itinerary: dict[str, str] | None = None
    selected_departure_city = None
    selected_destination_city = None
    last_route_error: AssertionError | None = None

    for attempt_index, (departure_city, destination_city) in enumerate(route_candidates, start=1):
        try:
            itinerary = order_page.fill_trip_details(
                departure_keywords=departure_city.search_terms,
                departure_option_fragments=departure_city.option_fragments,
                departure_airport_keywords=departure_city.airport_keywords,
                destination_keywords=destination_city.search_terms,
                destination_option_fragments=destination_city.option_fragments,
                destination_airport_keywords=destination_city.airport_keywords,
                departure_date=date.today() + timedelta(days=7),
                takeoff_hour=10,
                takeoff_minute=0,
                passenger_count=2,
                customer_remark=f"fixture customer remark {suffix}",
                internal_remark=f"fixture internal remark {suffix}",
            )
            selected_departure_city = departure_city
            selected_destination_city = destination_city
            break
        except AssertionError as error:
            last_route_error = error
            if attempt_index == len(route_candidates):
                raise

            order_page.open()
            order_page.select_customer_contact(contact_name)

    if itinerary is None or selected_departure_city is None or selected_destination_city is None:
        raise AssertionError(f"Failed to create order with available routes: {last_route_error}")

    order_page.submit_order()

    order_number = ""
    order_detail_url = order_page.current_url()
    lookup_deadline = time.time() + 30

    while time.time() < lookup_deadline:
        order_detail_url = order_page.current_url()
        order_number_match = re.search(r"/order/detail/(\d+)", order_detail_url)
        if order_number_match:
            order_number = order_number_match.group(1)
            break

        order_management_page = OrderManagementPage(home_page.page, environment)
        order_management_page.open()
        order_management_page.query_by_customer_or_contact(customer_name)
        visible_order_numbers = order_management_page.visible_order_numbers(limit=3)
        if visible_order_numbers:
            order_number = visible_order_numbers[0]
            break

        order_management_page.open()
        order_management_page.fill_contact_method(created_customer_record.contact_tel)
        order_management_page.query()
        visible_order_numbers = order_management_page.visible_order_numbers(limit=3)
        if visible_order_numbers:
            order_number = visible_order_numbers[0]
            break

        home_page.page.wait_for_timeout(2000)

    if not order_number:
        raise AssertionError(
            f"Unable to locate created order in order detail or order management list for customer: {customer_name}"
        )

    return OrderRecord(
        customer=created_customer_record,
        order_number=order_number,
        order_detail_url=order_detail_url,
        departure_city=selected_departure_city.display_name,
        destination_city=selected_destination_city.display_name,
        departure_search_terms=selected_departure_city.search_terms,
        destination_search_terms=selected_destination_city.search_terms,
        departure_option_fragments=selected_departure_city.option_fragments,
        destination_option_fragments=selected_destination_city.option_fragments,
        itinerary=itinerary,
    )


@pytest.fixture
def quoted_order_record(
    home_page: LoginPage,
    environment: dict,
    created_order_record: OrderRecord,
) -> QuotedOrderRecord:
    order_detail_page = OrderDetailPage(home_page.page, environment)
    order_detail_page.open(
        order_number=created_order_record.order_number,
        detail_url=created_order_record.order_detail_url,
    )

    inquiry_page = order_detail_page.open_new_quote_entry(created_order_record.order_number)
    inquiry_page.select_first_aircraft_from_first_supplier()
    supplier_count, aircraft_count = inquiry_page.selected_counter_numbers()
    if supplier_count != 1 or aircraft_count != 1:
        raise AssertionError(
            f"Expected 1 supplier and 1 aircraft before quote, got {supplier_count} supplier(s) and {aircraft_count} aircraft"
        )

    unique_suffix = str(int(time.time()))
    supplier_quote = "123456"
    public_note = f"codex public note {unique_suffix}"
    internal_note = f"codex internal note {unique_suffix}"
    inquiry_page.submit_quote(
        supplier_quote=supplier_quote,
        public_note=public_note,
        internal_note=internal_note,
    )

    order_detail_page.open(
        order_number=created_order_record.order_number,
        detail_url=created_order_record.order_detail_url,
    )
    order_detail_page.wait_for_supplier_quote_record(
        supplier_quote=supplier_quote,
        internal_note=internal_note,
        public_note=public_note,
    )

    return QuotedOrderRecord(
        order=created_order_record,
        supplier_quote=supplier_quote,
        public_note=public_note,
        internal_note=internal_note,
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or report.passed:
        return

    funcargs = getattr(item, "funcargs", {})
    page = funcargs.get("page")
    if not page:
        return

    file_name = f"{sanitize_filename(item.nodeid)}.png"
    screenshot_path = SCREENSHOT_DIR / file_name
    page.screenshot(path=str(screenshot_path), full_page=True)
    attach_screenshot(page, name="failure-screenshot")
    allure.attach(str(screenshot_path), name="screenshot-path", attachment_type=allure.attachment_type.TEXT)
