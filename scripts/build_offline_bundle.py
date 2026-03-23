from __future__ import annotations

import base64
import csv
import hashlib
import importlib.metadata as metadata
import os
import shutil
import zipfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
WHEEL_DIR = PROJECT_ROOT / "vendor" / "wheels"
BROWSER_SOURCE_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
BROWSER_TARGET_DIR = PROJECT_ROOT / "vendor" / "ms-playwright"

OFFLINE_DISTRIBUTIONS = [
    "allure-pytest",
    "allure-python-commons",
    "attrs",
    "certifi",
    "charset-normalizer",
    "colorama",
    "exceptiongroup",
    "greenlet",
    "idna",
    "iniconfig",
    "packaging",
    "playwright",
    "pluggy",
    "pyee",
    "Pygments",
    "PyMySQL",
    "pytest",
    "requests",
    "tomli",
    "typing-extensions",
    "urllib3",
]


def normalize_dist_name(value: str) -> str:
    return value.replace("-", "_")


def hash_bytes(content: bytes) -> str:
    digest = hashlib.sha256(content).digest()
    return "sha256=" + base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def read_wheel_tags(wheel_text: str) -> list[str]:
    tags = []
    for line in wheel_text.splitlines():
        if line.startswith("Tag:"):
            tags.append(line.split(":", 1)[1].strip())
    if not tags:
        raise ValueError("No Tag entries found in WHEEL metadata")
    return tags


def build_filename_tag(wheel_tags: list[str]) -> str:
    python_tags: list[str] = []
    abi_tags: list[str] = []
    platform_tags: list[str] = []

    for tag in wheel_tags:
        python_tag, abi_tag, platform_tag = tag.split("-")
        if python_tag not in python_tags:
            python_tags.append(python_tag)
        if abi_tag not in abi_tags:
            abi_tags.append(abi_tag)
        if platform_tag not in platform_tags:
            platform_tags.append(platform_tag)

    return f"{'.'.join(python_tags)}-{'.'.join(abi_tags)}-{'.'.join(platform_tags)}"


def build_wheel(distribution_name: str) -> Path:
    dist = metadata.distribution(distribution_name)
    source_root = Path(dist.locate_file(""))
    dist_info_path = source_root / dist._path.name  # type: ignore[attr-defined]
    wheel_text = (dist_info_path / "WHEEL").read_text(encoding="utf-8")
    wheel_tags = read_wheel_tags(wheel_text)

    filename_tag = build_filename_tag(wheel_tags)
    wheel_name = f"{normalize_dist_name(dist.metadata['Name'])}-{dist.version}-{filename_tag}.whl"
    target_path = WHEEL_DIR / wheel_name

    record_path = dist_info_path / "RECORD"
    record_rows: list[list[str]] = []

    with zipfile.ZipFile(target_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        with record_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.reader(fh)
            for row in reader:
                if not row:
                    continue

                relative_path = row[0].replace("\\", "/")
                if relative_path.endswith("/RECORD") or relative_path.endswith(".pyc"):
                    continue
                if relative_path.startswith("../"):
                    continue

                file_path = source_root / relative_path
                if not file_path.exists() or not file_path.is_file():
                    continue

                content = file_path.read_bytes()
                zf.writestr(relative_path, content)
                record_rows.append([relative_path, hash_bytes(content), str(len(content))])

        record_entry = f"{dist_info_path.name}/RECORD"
        record_buffer = []
        for row in record_rows:
            record_buffer.append(",".join(row))
        record_buffer.append(f"{record_entry},,")
        record_content = ("\n".join(record_buffer) + "\n").encode("utf-8")
        zf.writestr(record_entry, record_content)

    return target_path


def sync_browser_cache() -> None:
    if not BROWSER_SOURCE_DIR.exists():
        print(f"Skipping browser cache copy because the source does not exist: {BROWSER_SOURCE_DIR}")
        return

    if BROWSER_TARGET_DIR.exists():
        shutil.rmtree(BROWSER_TARGET_DIR)

    shutil.copytree(
        BROWSER_SOURCE_DIR,
        BROWSER_TARGET_DIR,
        ignore=shutil.ignore_patterns(".links", ".settings", "firefox-*", "webkit-*"),
    )
    print(f"Copied Playwright browser cache to: {BROWSER_TARGET_DIR}")


def main() -> None:
    WHEEL_DIR.mkdir(parents=True, exist_ok=True)

    built_paths = []
    for name in OFFLINE_DISTRIBUTIONS:
        built_paths.append(build_wheel(name))

    sync_browser_cache()

    print("Built offline wheel bundle:")
    for path in built_paths:
        print(f" - {path}")


if __name__ == "__main__":
    main()
