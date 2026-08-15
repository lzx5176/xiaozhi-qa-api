"""qa-api 日志初始化：在合并 qa_config 后再配置 loguru。"""

from typing import Any


def prepare_xiaozhi_runtime(config: dict[str, Any]) -> None:
    """预置 xiaozhi-server 运行时状态，避免在 uvicorn 事件循环内触发 asyncio.run。"""
    import config.settings as settings_module
    from core.utils.cache.manager import CacheType, cache_manager

    cache_manager.set(CacheType.CONFIG, "main_config", config)
    settings_module.config_file_valid = True


def init_qa_logging(config: dict[str, Any]) -> None:
    import config.logger as log_module

    prepare_xiaozhi_runtime(config)
    log_module._logger_initialized = False
    log_module.setup_logging(config)
