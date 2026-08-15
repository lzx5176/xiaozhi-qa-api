"""多轮对话会话管理。"""

from app.xiaozhi_bridge import Dialogue, Message


class SessionManager:
    def __init__(self, default_prompt: str):
        self._default_prompt = default_prompt
        self._sessions: dict[str, Dialogue] = {}

    def get_dialogue(self, session_id: str) -> Dialogue:
        if session_id not in self._sessions:
            dialogue = Dialogue()
            dialogue.update_system_message(self._default_prompt)
            self._sessions[session_id] = dialogue
        return self._sessions[session_id]

    def clear(self, session_id: str) -> bool:
        return self._sessions.pop(session_id, None) is not None

    def get_history(
        self, session_id: str, include_system: bool = False
    ) -> list[dict[str, str]] | None:
        dialogue = self._sessions.get(session_id)
        if dialogue is None:
            return None

        messages: list[dict[str, str]] = []
        for msg in dialogue.dialogue:
            if msg.is_temporary:
                continue
            if msg.role == "system" and not include_system:
                continue
            if msg.role in ("user", "assistant", "system") and msg.content is not None:
                messages.append({"role": msg.role, "content": msg.content})
        return messages

    def reset(self, session_id: str) -> None:
        if session_id in self._sessions:
            dialogue = Dialogue()
            dialogue.update_system_message(self._default_prompt)
            self._sessions[session_id] = dialogue
