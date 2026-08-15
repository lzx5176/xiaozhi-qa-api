"""延迟加载 xiaozhi-server 模块，避免 import 时过早初始化 logger。"""

from typing import Any, Callable

from core.utils.dialogue import Dialogue, Message

_initialize_modules: Callable[..., dict[str, Any]] | None = None


def initialize_modules(*args: Any, **kwargs: Any) -> dict[str, Any]:
    global _initialize_modules
    if _initialize_modules is None:
        from core.utils.modules_initialize import initialize_modules as _fn

        _initialize_modules = _fn
    return _initialize_modules(*args, **kwargs)


__all__ = ["Dialogue", "Message", "initialize_modules"]
