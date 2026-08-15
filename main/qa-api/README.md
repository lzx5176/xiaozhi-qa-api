# 小智问答 API

独立 REST 问答服务，复用 `xiaozhi-server` 的 ASR / LLM / TTS Provider。

## 快速启动

```bash
# 1. 安装依赖
cd main/xiaozhi-server
pip install -r requirements.txt
pip install -r ../qa-api/requirements.txt

# 2. 确认 xiaozhi-server 配置
#    编辑 data/.config.yaml（LLM API Key 等）

# 3. 启动服务（在 qa-api 或 xiaozhi-server 目录均可）
cd ../qa-api
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

- 服务入口：http://localhost:8080/
- Swagger 文档：http://localhost:8080/docs
- 健康检查：http://localhost:8080/health

## 接口概览

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 服务入口 |
| GET | `/health` | 健康检查 |
| POST | `/ask` | 文本/语音问答 |
| GET | `/session/{session_id}` | 获取会话历史 |
| DELETE | `/session/{session_id}` | 清除会话 |

## 示例

```bash
# 文本问答
curl -X POST http://localhost:8080/ask \
  -F "text=你好，介绍一下你自己" \
  -F "output_format=text"

# 语音问答 + 语音回复
curl -X POST http://localhost:8080/ask \
  -F "audio=@test.wav" \
  -F "output_format=both"

# 获取会话历史
curl http://localhost:8080/session/<session_id>
```

Postman 示例集合见 [postman/qa-api.postman_collection.json](postman/qa-api.postman_collection.json)。

更多说明见 [docs/API.md](docs/API.md) 和 [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)。
