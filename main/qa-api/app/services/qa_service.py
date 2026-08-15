"""问答核心服务，复用 xiaozhi-server 的 ASR/LLM/TTS Provider。"""

from typing import Any

from loguru import logger

from app.session.manager import SessionManager
from app.utils.audio import audio_bytes_to_pcm, normalize_asr_text
from app.xiaozhi_bridge import Message, initialize_modules

TAG = __name__

DEFAULT_PROMPT = "你是一个 helpful 的语音助手，请用简洁清晰的中文回答用户问题。"


class QAService:
    def __init__(self, config: dict[str, Any]):
        self.config = config
        self.logger = logger
        self.asr = None

        modules = initialize_modules(
            logger,
            config,
            init_asr=False,
            init_llm=True,
            init_tts=True,
            init_memory=False,
            init_intent=False,
            init_vad=False,
        )
        self.llm = modules["llm"]
        self.tts = modules["tts"]

        prompt = config.get("prompt") or DEFAULT_PROMPT
        self.sessions = SessionManager(prompt)

        self.logger.bind(tag=TAG).info(
            "QAService 初始化完成 | LLM={} TTS={} (ASR 按需加载)",
            config["selected_module"].get("LLM"),
            config["selected_module"].get("TTS"),
        )

    def _ensure_asr(self):
        if self.asr is None:
            modules = initialize_modules(
                self.logger,
                self.config,
                init_asr=True,
                init_llm=False,
                init_tts=False,
            )
            self.asr = modules["asr"]
            self.logger.bind(tag=TAG).info(
                "ASR 按需加载完成 | ASR={}",
                self.config["selected_module"].get("ASR"),
            )
        return self.asr

    async def ask_text(self, text: str, session_id: str) -> str:
        dialogue = self.sessions.get_dialogue(session_id)
        dialogue.put(Message(role="user", content=text))

        llm_dialogue = dialogue.get_llm_dialogue_with_memory(None, {}, None)
        full_response = await self._collect_llm_response(session_id, llm_dialogue)

        dialogue.put(Message(role="assistant", content=full_response))
        return full_response

    async def ask_audio(
        self,
        audio_bytes: bytes,
        session_id: str,
        filename: str = "audio.wav",
    ) -> tuple[str, str]:
        pcm_bytes = audio_bytes_to_pcm(audio_bytes, filename)
        asr = self._ensure_asr()
        text, _ = await asr.speech_to_text_wrapper([pcm_bytes], session_id)
        input_text = normalize_asr_text(text)
        if not input_text:
            raise ValueError("语音识别失败，未识别到有效文本")
        reply = await self.ask_text(input_text, session_id)
        return input_text, reply

    async def synthesize(self, text: str) -> tuple[bytes, str]:
        audio_format = getattr(self.tts, "audio_file_type", "mp3")
        audio_bytes = await self.tts.text_to_speak(text, None)
        if not audio_bytes:
            raise RuntimeError("语音合成失败")
        return audio_bytes, audio_format

    async def _collect_llm_response(
        self, session_id: str, llm_dialogue: list
    ) -> str:
        full_response = ""
        try:
            for chunk in self.llm.response(session_id, llm_dialogue):
                content = (
                    chunk.get("content", "")
                    if isinstance(chunk, dict)
                    else chunk
                )
                if content:
                    full_response += content
        except Exception as e:
            self.logger.bind(tag=TAG).error(f"LLM 处理失败: {e}")
            return "抱歉，我在思考时遇到了一点问题。"
        return full_response.strip() or "抱歉，我没有生成有效回复。"
