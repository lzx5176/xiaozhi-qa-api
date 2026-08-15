import base64
import uuid

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.schemas.ask import AskResponse, MessageItem, OutputFormat, SessionResponse

router = APIRouter()


def _get_qa_service():
    from app.main import qa_service

    if qa_service is None:
        raise HTTPException(status_code=503, detail="问答服务尚未就绪")
    return qa_service


@router.post(
    "/ask",
    response_model=AskResponse,
    summary="文本/语音问答",
    description=(
        "支持文本或语音输入，返回文本或语音回复。"
        "text 与 audio 二选一；通过 session_id 维持多轮对话。"
    ),
)
async def ask(
    text: str | None = Form(None, description="文本输入"),
    audio: UploadFile | None = File(None, description="语音文件（WAV/MP3/OGG 等）"),
    session_id: str | None = Form(None, description="会话 ID"),
    output_format: OutputFormat = Form(
        OutputFormat.text, description="输出格式：text / audio / both"
    ),
):
    service = _get_qa_service()
    session_id = session_id or str(uuid.uuid4())

    if text and audio:
        raise HTTPException(status_code=400, detail="text 与 audio 不能同时提供")
    if not text and not audio:
        raise HTTPException(status_code=400, detail="请提供 text 或 audio 之一")

    try:
        if text:
            input_text = text.strip()
            if not input_text:
                raise HTTPException(status_code=400, detail="text 不能为空")
            reply_text = await service.ask_text(input_text, session_id)
        else:
            audio_bytes = await audio.read()
            if not audio_bytes:
                raise HTTPException(status_code=400, detail="音频文件为空")
            input_text, reply_text = await service.ask_audio(
                audio_bytes, session_id, audio.filename or "audio.wav"
            )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"问答处理失败: {e}") from e

    response = AskResponse(
        session_id=session_id,
        input_text=input_text,
        reply_text=reply_text,
    )

    if output_format in (OutputFormat.audio, OutputFormat.both):
        try:
            audio_bytes, audio_format = await service.synthesize(reply_text)
            response.audio_base64 = base64.b64encode(audio_bytes).decode("ascii")
            response.audio_format = audio_format
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"语音合成失败: {e}") from e

    return response


@router.get(
    "/session/{session_id}",
    response_model=SessionResponse,
    summary="获取会话历史",
    description="返回指定 session_id 的全部对话内容（默认不含 system 提示词）。",
)
async def get_session(session_id: str, include_system: bool = False):
    service = _get_qa_service()
    history = service.sessions.get_history(
        session_id, include_system=include_system
    )
    if history is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return SessionResponse(
        session_id=session_id,
        messages=[MessageItem(**item) for item in history],
    )


@router.delete(
    "/session/{session_id}",
    summary="清除会话",
    description="删除指定 session_id 的对话历史。",
)
async def clear_session(session_id: str):
    service = _get_qa_service()
    cleared = service.sessions.clear(session_id)
    if not cleared:
        raise HTTPException(status_code=404, detail="会话不存在")
    return {"message": "会话已清除", "session_id": session_id}
