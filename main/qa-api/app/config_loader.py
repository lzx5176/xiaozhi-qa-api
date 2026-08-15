"""加载 xiaozhi-server 配置，并合并 qa-api 本地覆盖项。"""

import os
from typing import Any

import yaml

from app.bootstrap import setup_xiaozhi_path


def _read_yaml(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data or {}


def _merge_configs(default: dict, override: dict) -> dict:
    if not isinstance(default, dict) or not isinstance(override, dict):
        return override
    merged = dict(default)
    for key, value in override.items():
        if (
            key in merged
            and isinstance(merged[key], dict)
            and isinstance(value, dict)
        ):
            merged[key] = _merge_configs(merged[key], value)
        else:
            merged[key] = value
    return merged


async def load_qa_config() -> dict[str, Any]:
    xiaozhi_root = setup_xiaozhi_path()

    from config.config_loader import ensure_directories, merge_configs

    default_config = _read_yaml(os.path.join(xiaozhi_root, "config.yaml"))
    custom_config = _read_yaml(os.path.join(xiaozhi_root, "data", ".config.yaml"))

    qa_api_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    qa_override = _read_yaml(os.path.join(qa_api_root, "config", "qa_config.yaml"))

    if custom_config.get("manager-api", {}).get("url"):
        from config.config_loader import get_config_from_api_async

        config = await get_config_from_api_async(custom_config)
    else:
        config = merge_configs(default_config, custom_config)

    config = _merge_configs(config, qa_override)
    ensure_directories(config)
    return config
