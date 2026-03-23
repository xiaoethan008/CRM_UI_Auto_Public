# Repository Guidelines

This repository is the baseline for new UI automation projects.

## Structure

- `config/`: environment-specific settings
- `framework/`: reusable infrastructure helpers
- `locators/`: page and feature locator constants
- `pages/`: Page Object classes only
- `tests/`: pytest test cases only
- `screenshots/failed/`: failure screenshots
- `allure-results/`, `allure-report/`: generated Allure artifacts

## Conventions

- Keep selectors in `locators/`, not inside tests.
- Keep UI flows in `pages/`, not inside tests.
- Keep generic helpers in `framework/`.
- Prefer semantic Playwright locators and scope to a dialog, form, card, or module before interacting.
- Avoid coordinate-based interactions and brittle global locators.

## Execution

- Run tests with `pytest`.
- Run the report workflow with:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_allure_report.ps1
```

## Environment

- Default environment is `test`.
- Switch with `TEST_ENV=test` or `TEST_ENV=prod`.
- Headless mode can be controlled with `HEADLESS=true`.
- Slow motion can be controlled with `SLOW_MO`, in milliseconds.
