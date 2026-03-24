# CRM UI Automation Baseline

This repository is a starter template for Playwright + pytest + Allure UI automation projects.

## Project Layout

```text
project_root/
|-- AGENTS.md
|-- README.md
|-- pytest.ini
|-- requirements.txt
|-- conftest.py
|-- run_allure_report.ps1
|-- config/
|   |-- environments.py
|-- framework/
|   |-- __init__.py
|   |-- database.py
|   |-- reporting.py
|-- locators/
|   |-- login_page_locators.py
|-- pages/
|   |-- base_page.py
|   |-- login_page.py
|-- tests/
|   |-- test_smoke.py
|-- screenshots/
|   |-- failed/
|-- allure-results/
|-- allure-report/
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```powershell
pip install -r .\requirements.txt
playwright install
```

3. Copy `.env.example` to `.env`.
4. Fill in the target URL and credentials in `.env`.

## Runtime Settings

- `TEST_ENV`: environment key, defaults to `test`
- `HEADLESS`: `true` or `false`, defaults to `false`
- `SLOW_MO`: browser slow motion in milliseconds, defaults to `0`
- `CRM_<ENV>_BASE_URL`: login page URL for the active environment
- `CRM_<ENV>_USERNAME`: login username for the active environment
- `CRM_<ENV>_PASSWORD`: login password for the active environment
- `CRM_<ENV>_DB_HOST`, `CRM_<ENV>_DB_PORT`, `CRM_<ENV>_DB_NAME`, `CRM_<ENV>_DB_USERNAME`, `CRM_<ENV>_DB_PASSWORD`: optional database settings

For `TEST_ENV=test`, the variables are `CRM_TEST_BASE_URL`, `CRM_TEST_USERNAME`, and `CRM_TEST_PASSWORD`.
The config also accepts generic fallbacks such as `CRM_BASE_URL`, `CRM_USERNAME`, and `CRM_PASSWORD`.

The project now auto-loads repository-local `.env` and `.env.local` files.
Shell environment variables still win if you want to override a value temporarily.

Example `.env`:

```dotenv
TEST_ENV=test
CRM_TEST_BASE_URL=https://dev.yiyuehk.com/pc/#/pc/user/login
CRM_TEST_USERNAME=your-username
CRM_TEST_PASSWORD=your-password
```

Example temporary PowerShell override:

```powershell
$env:CRM_TEST_USERNAME = "debug-user"
$env:CRM_TEST_PASSWORD = "debug-password"
```

## Commands

Run tests:

```powershell
pytest
```

Run tests with repository-local Playwright browsers:

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = (Resolve-Path .\vendor\ms-playwright)
pytest
```

Run tests in headless mode:

```powershell
$env:HEADLESS="true"
pytest
```

Generate a fresh Allure report:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_allure_report.ps1
```

## Offline Installation

This repository can be prepared as an offline-installable bundle.

Build the local offline bundle from an existing machine that already has the dependencies:

```powershell
.\.venv\Scripts\python.exe .\scripts\build_offline_bundle.py
```

Install on another machine without internet access:

```powershell
powershell -ExecutionPolicy Bypass -File .\install_offline.ps1
```

After offline installation, point Playwright to the repository-local browser cache:

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = (Resolve-Path .\vendor\ms-playwright)
pytest
```

## Notes

- `conftest.py` owns pytest wiring, Playwright lifecycle, Allure metadata, and failure screenshots.
- `framework/database.py` contains only generic database helpers.
- Tests should focus on business scenario flow and assertions.
- Page objects should own reusable UI interactions.
