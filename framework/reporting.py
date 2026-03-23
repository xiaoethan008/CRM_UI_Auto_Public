from pathlib import Path
import re

import allure


def sanitize_filename(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def attach_screenshot(page, name: str = "screenshot") -> bytes:
    screenshot_bytes = page.screenshot(full_page=True)
    allure.attach(screenshot_bytes, name=name, attachment_type=allure.attachment_type.PNG)
    return screenshot_bytes


def write_environment_properties(allure_results_dir: Path, values: dict) -> Path:
    allure_results_dir.mkdir(parents=True, exist_ok=True)
    target = allure_results_dir / "environment.properties"
    lines = [f"{key}={value}" for key, value in values.items()]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target
