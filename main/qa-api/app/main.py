"""小智问答 REST API 服务入口。"""

import app  # noqa: F401  # 初始化 xiaozhi-server 路径

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config_loader import load_qa_config
from app.logging_setup import init_qa_logging
from app.routers import ask
from app.schemas.ask import HealthResponse, RootResponse

if TYPE_CHECKING:
    from app.services.qa_service import QAService

qa_service: "QAService | None" = None
_app_config: dict | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global qa_service, _app_config
    from app.services.qa_service import QAService

    _app_config = await load_qa_config()
    init_qa_logging(_app_config)
    qa_service = QAService(_app_config)
    yield
    qa_service = None
    _app_config = None


app = FastAPI(
    title="小智问答 API",
    description="独立 REST 问答服务，支持文本/语音输入与文本/语音输出。",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ask.router)


@app.get("/", response_model=RootResponse, tags=["系统"])
async def root():
    return RootResponse(
        name="小智问答 API",
        version="1.0.0",
        docs="/docs",
        health="/health",
    )


@app.get("/health", response_model=HealthResponse, tags=["系统"])
async def health():
    selected = (_app_config or {}).get("selected_module", {})
    return HealthResponse(
        status="ok" if qa_service else "initializing",
        asr=selected.get("ASR"),
        llm=selected.get("LLM"),
        tts=selected.get("TTS"),
    )
