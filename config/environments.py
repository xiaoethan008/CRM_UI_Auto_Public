import os
from copy import deepcopy


def _read_env_value(env_name: str, key: str, default: str = "") -> str:
    env_key = env_name.upper()
    candidates = (
        f"CRM_{env_key}_{key}",
        f"CRM_{key}",
    )
    for candidate in candidates:
        value = os.getenv(candidate)
        if value is not None:
            return value.strip()
    return default


def _read_env_int(env_name: str, key: str, default: int) -> int:
    value = _read_env_value(env_name, key, str(default))
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


ENVIRONMENTS = {
    "test": {
        "name": "test",
        "base_url": "",
        "auth": {
            "username": "",
            "password": "",
        },
        "database": {
            "host": "",
            "port": 3306,
            "db_name": "",
            "username": "",
            "password": "",
        },
    },
    "prod": {
        "name": "prod",
        "base_url": "",
        "auth": {
            "username": "",
            "password": "",
        },
        "database": {
            "host": "",
            "port": 3306,
            "db_name": "",
            "username": "",
            "password": "",
        },
    },
}


def get_environment() -> dict:
    env_name = os.getenv("TEST_ENV", "test").strip().lower()
    if env_name not in ENVIRONMENTS:
        supported = ", ".join(sorted(ENVIRONMENTS))
        raise ValueError(f"Unsupported TEST_ENV '{env_name}'. Expected one of: {supported}")

    environment = deepcopy(ENVIRONMENTS[env_name])
    environment["base_url"] = _read_env_value(env_name, "BASE_URL", environment["base_url"])

    auth = environment["auth"]
    auth["username"] = _read_env_value(env_name, "USERNAME", auth["username"])
    auth["password"] = _read_env_value(env_name, "PASSWORD", auth["password"])

    database = environment["database"]
    database["host"] = _read_env_value(env_name, "DB_HOST", database["host"])
    database["port"] = _read_env_int(env_name, "DB_PORT", database["port"])
    database["db_name"] = _read_env_value(env_name, "DB_NAME", database["db_name"])
    database["username"] = _read_env_value(env_name, "DB_USERNAME", database["username"])
    database["password"] = _read_env_value(env_name, "DB_PASSWORD", database["password"])

    return environment
