"""将上传的音频文件转换为 ASR 所需的 16kHz mono PCM。"""

import os
from io import BytesIO

from pydub import AudioSegment


def audio_bytes_to_pcm(audio_bytes: bytes, filename: str = "audio.wav") -> bytes:
    ext = os.path.splitext(filename)[1].lstrip(".") or "wav"
    audio = AudioSegment.from_file(
        BytesIO(audio_bytes),
        format=ext,
        parameters=["-nostdin"],
    )
    audio = audio.set_channels(1).set_frame_rate(16000).set_sample_width(2)
    return audio.raw_data


def normalize_asr_text(text) -> str:
    if text is None:
        return ""
    if isinstance(text, dict):
        return (text.get("content") or "").strip()
    return str(text).strip()
