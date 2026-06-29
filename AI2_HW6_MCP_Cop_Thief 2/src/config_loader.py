from __future__ import annotations

import json
from typing import Any

_cache: dict[str, Any] | None = None
_config_path: str = "config/config.json"


def set_config_path(path: str) -> None:
    global _cache, _config_path
    _config_path = path
    _cache = None


def load_config(path: str | None = None) -> dict[str, Any]:
    global _cache
    if _cache is not None and path is None:
        return _cache
    target = path or _config_path
    with open(target) as f:
        data: dict[str, Any] = json.load(f)
    if path is None:
        _cache = data
    return data


def get(key: str, default: Any = None) -> Any:
    return load_config().get(key, default)


def get_grid_size() -> tuple[int, int]:
    gs = load_config()["grid_size"]
    return (int(gs[0]), int(gs[1]))


def get_scoring() -> dict[str, int]:
    return load_config()["scoring"]


def get_gmail_config() -> dict[str, Any]:
    return load_config()["gmail"]


def reset_cache() -> None:
    global _cache
    _cache = None
