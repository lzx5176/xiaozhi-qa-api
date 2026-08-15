# 小智问答 API 接口文档

## 概述

小智问答 API 是基于 FastAPI 的独立 REST 服务，从 `xiaozhi-server` 解耦 ASR、LLM、TTS 核心能力，提供标准 HTTP 接口。

**Base URL**: `http://<host>:8080`

| 场景 | 示例 |
|------|------|
| 本机 | `http://localhost:8080` |
| 局域网设备 | `http://192.168.x.x:8080` |

**在线文档**: `http://<host>:8080/docs`（Swagger UI）

**Postman 集合**: [postman/qa-api.postman_collection.json](../postman/qa-api.postman_collection.json)

---

## GET /

服务入口，返回基本信息与常用链接。

### 响应 200

```json
{
  "name": "小智问答 API",
  "version": "1.0.0",
  "docs": "/docs",
  "health": "/health"
}
```

---

## GET /health

服务健康检查。

### 响应 200

```json
{
  "status": "ok",
  "asr": "FunASR",
  "llm": "AliLLM",
  "tts": "EdgeTTS"
}
```

---

## POST /ask

文本或语音问答，支持多轮对话。

### 请求

- **Content-Type**: `multipart/form-data`（**不是** JSON）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `text` | string | 二选一 | 文本输入 |
| `audio` | file | 二选一 | 语音文件（WAV/MP3/OGG 等，推荐 16kHz mono WAV） |
| `session_id` | string | 否 | 会话 ID；不传则自动生成 |
| `output_format` | enum | 否 | `text`（默认）/ `audio` / `both` |

#### `output_format` 说明

| 值 | 输入 | 响应 |
|----|------|------|
| `text` | text 或 audio | 仅 `reply_text` |
| `audio` | text 或 audio | 仅 `audio_base64`（文本仍会在服务端生成） |
| `both` | text 或 audio | `reply_text` + `audio_base64` |

> **文本进、语音出**：填 `text` + `output_format=both` 即可，**不需要**上传任何 File 到 `output_format` 字段。

### 响应 200

```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "input_text": "今天天气怎么样",
  "reply_text": "我无法获取实时天气，建议你查看天气应用。",
  "audio_base64": null,
  "audio_format": null
}
```

当 `output_format` 为 `audio` 或 `both` 时，`audio_base64` 为 MP3 等格式的 Base64 编码，`audio_format` 为 `mp3` 等。

### 错误码

| 状态码 | 说明 |
|--------|------|
| 400 | 参数错误（未提供输入、text 与 audio 同时提供、text 为空等） |
| 422 | 语音识别失败（`detail`: 未识别到有效文本），或请求体格式不符合 form-data |
| 500 | LLM/TTS 等服务端处理失败 |
| 503 | 服务尚未就绪 |

### curl 示例

```bash
# 纯文本
curl -X POST http://localhost:8080/ask \
  -F "text=你好" \
  -F "output_format=text"

# 文本输入 + 语音回复
curl -X POST http://localhost:8080/ask \
  -F "text=用一句话说晚安" \
  -F "output_format=both"

# 语音输入 + 语音输出
curl -X POST http://localhost:8080/ask \
  -F "audio=@sample.wav" \
  -F "output_format=both"

# 多轮对话
curl -X POST http://localhost:8080/ask \
  -F "text=我刚才问了什么" \
  -F "session_id=<上一次返回的 session_id>"
```

### Postman 配置要点

1. Body 选 **form-data**
2. `text` → 类型 **Text**
3. `output_format` → 类型 **Text**，填 `text` / `both` / `audio`（**不要**选 File）
4. `audio` → 类型 **File**（仅语音输入时需要）
5. 手机访问时 `base_url` 用电脑局域网 IP，不要用 `localhost`

---

## GET /session/{session_id}

获取指定会话的全部对话历史。

### 查询参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `include_system` | bool | 否 | 是否包含 system 提示词，默认 `false` |

### 响应 200

```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "messages": [
    {"role": "user", "content": "你好"},
    {"role": "assistant", "content": "你好！有什么可以帮你的？"}
  ]
}
```

### 错误码

| 状态码 | 说明 |
|--------|------|
| 404 | 会话不存在（该 session_id 从未调用过 `/ask`） |

---

## DELETE /session/{session_id}

清除指定会话的对话历史。

### 响应 200

```json
{
  "message": "会话已清除",
  "session_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

---

## 音频格式建议

| 项目 | 推荐值 |
|------|--------|
| 格式 | WAV / MP3 / OGG |
| 采样率 | 16kHz（服务会自动转换） |
| 声道 | 单声道 |
| 位深 | 16-bit |

---

## 与 xiaozhi-server 的关系

| 服务 | 端口 | 协议 | 用途 |
|------|------|------|------|
| qa-api | 8080 | REST | 文本/语音问答（本服务） |
| xiaozhi-server | 8000 | WebSocket | ESP32 实时语音交互 |
| xiaozhi-server | 8003 | HTTP | OTA / 视觉分析 |

两者共用 `xiaozhi-server/data/.config.yaml` 中的 LLM/ASR/TTS 配置。部署说明见 [DEPLOYMENT.md](DEPLOYMENT.md)。
