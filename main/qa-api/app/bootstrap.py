"""将 xiaozhi-server 加入 Python 路径，以便复用 ASR/TTS/LLM Provider。"""

import os
import sys


def setup_xiaozhi_path() -> str:
    qa_api_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    xiaozhi_server_root = os.path.normpath(
        os.path.join(qa_api_root, "..", "xiaozhi-server")
    )
    if not os.path.isdir(xiaozhi_server_root):
        raise RuntimeError(
            f"找不到 xiaozhi-server 目录: {xiaozhi_server_root}"
        )
    if xiaozhi_server_root not in sys.path:
        sys.path.insert(0, xiaozhi_server_root)
    # Provider 工厂用相对路径查找模块，需以 xiaozhi-server 为工作目录
    os.chdir(xiaozhi_server_root)
    return xiaozhi_server_root
