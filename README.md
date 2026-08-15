# 小智问答 API（阶段三）

独立 REST 问答服务，从 xiaozhi-esp32 WebSocket 链路中解耦，复用 `xiaozhi-server` 的 ASR / LLM / TTS 能力。

## 目录结构

```
main/
├── qa-api/              # FastAPI 独立服务（本阶段交付物）
└── xiaozhi-server/      # Provider 运行时依赖（配置 + ASR/LLM/TTS）
```

## 快速启动

```bash
# 1. 安装依赖
cd main/xiaozhi-server
pip install -r requirements.txt
pip install -r ../qa-api/requirements.txt

# 2. 配置 LLM（复制示例并编辑，勿提交密钥）
#    cp main/xiaozhi-server/data/.config.yaml.example main/xiaozhi-server/data/.config.yaml

# 3. 启动 qa-api
cd ../qa-api
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

- 服务入口：http://localhost:8080/
- API 文档：http://localhost:8080/docs

## 文档

- [API 接口说明](main/qa-api/docs/API.md)
- [部署指南（含架构图）](main/qa-api/docs/DEPLOYMENT.md)
- [Postman 示例](main/qa-api/postman/qa-api.postman_collection.json)

## 主要接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 服务入口 |
| GET | `/health` | 健康检查 |
| POST | `/ask` | 文本/语音问答 |
| GET | `/session/{id}` | 获取会话历史 |
| DELETE | `/session/{id}` | 清除会话 |
