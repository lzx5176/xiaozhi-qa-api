from enum import Enum

from pydantic import BaseModel, Field


class OutputFormat(str, Enum):
    text = "text"
    audio = "audio"
    both = "both"


class AskResponse(BaseModel):
    session_id: str = Field(..., description="会话 ID，多轮对话时回传")
    input_text: str = Field(..., description="用户输入文本（语音会先转写）")
    reply_text: str = Field(..., description="AI 回复文本")
    audio_base64: str | None = Field(None, description="语音回复 Base64 编码")
    audio_format: str | None = Field(None, description="语音格式，如 mp3")


class HealthResponse(BaseModel):
    status: str
    asr: str | None = None
    llm: str | None = None
    tts: str | None = None


class RootResponse(BaseModel):
    name: str
    version: str
    docs: str = Field(..., description="Swagger 文档地址")
    health: str = Field(..., description="健康检查地址")


class MessageItem(BaseModel):
    role: str = Field(..., description="消息角色：user / assistant / system")
    content: str = Field(..., description="消息内容")


class SessionResponse(BaseModel):
    session_id: str
    messages: list[MessageItem] = Field(..., description="会话消息列表")


class ErrorResponse(BaseModel):
    detail: str
