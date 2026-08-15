# 小智问答 API 部署指南

## 系统架构

```mermaid
flowchart TB
    subgraph clients [客户端]
        Postman[Postman / curl]
        WebApp[Web / 移动端]
    end

    subgraph qa_api [qa-api :8080]
        FastAPI[FastAPI]
        QAService[QAService]
    end

    subgraph providers [复用 xiaozhi-server Provider]
        ASR[ASR]
        LLM[LLM]
        TTS[TTS]
    end

    subgraph config [配置]
        YAML[config.yaml + data/.config.yaml]
    end

    Postman --> FastAPI
    WebApp --> FastAPI
    FastAPI --> QAService
    QAService --> ASR
    QAService --> LLM
    QAService --> TTS
    YAML --> QAService
```

## 环境要求

| 项目 | 要求 |
|------|------|
| Python | 3.10 |
| ffmpeg | TTS/音频转换必需 |
| 内存 | 本地 ASR（FunASR）建议 ≥ 4GB |
| 网络 | 云端 LLM/TTS 需可访问对应 API |

## 本地部署

### 1. 安装依赖

```bash
cd main/xiaozhi-server
pip install -r requirements.txt

cd ../qa-api
pip install -r requirements.txt
```

### 2. 配置

编辑 `main/xiaozhi-server/data/.config.yaml`，至少配置 LLM：

```yaml
selected_module:
  LLM: AliLLM

LLM:
  AliLLM:
    type: openai
    base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
    model_name: qwen-flash
    api_key: <你的 API Key>

prompt: |
  你是一个 helpful 的助手。
```

ASR/TTS 未覆盖时使用 `config.yaml` 默认值（FunASR + EdgeTTS）。

可选：编辑 `main/qa-api/config/qa_config.yaml` 覆盖 qa-api 专属配置（含日志目录，默认写入 `qa-api/tmp/server.log`）。

### 3. 启动

```bash
cd main/qa-api
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

启动时会自动将工作目录切换到 `xiaozhi-server`（加载 Provider 所需），因此从 `qa-api` 目录直接启动即可。

验证：

```bash
curl http://localhost:8080/
curl http://localhost:8080/health
curl -X POST http://localhost:8080/ask -F "text=你好"
```

## Docker 部署

在项目根目录执行：

```bash
docker build -f main/qa-api/Dockerfile -t xiaozhi-qa-api .
docker run -p 8080:8080 \
  -v ./main/xiaozhi-server/data:/app/xiaozhi-server/data \
  -v ./main/xiaozhi-server/models:/app/xiaozhi-server/models \
  xiaozhi-qa-api
```

## 目录结构

```
main/qa-api/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── bootstrap.py         # 路径初始化
│   ├── config_loader.py     # 配置加载
│   ├── routers/ask.py       # /ask 路由
│   ├── services/qa_service.py # 核心问答逻辑
│   ├── session/manager.py   # 会话管理
│   └── schemas/ask.py       # 请求/响应模型
├── config/qa_config.yaml
├── docs/
├── postman/
├── Dockerfile
└── requirements.txt
```

## 常见问题

### 1. 启动报找不到 xiaozhi-server

确保目录结构为 `main/qa-api` 与 `main/xiaozhi-server` 并列。

### 2. 启动报「不支持的 TTS 类型: edge」

通常是工作目录不正确。请更新到最新代码（`bootstrap.py` 会自动切换 cwd），或手动从 `xiaozhi-server` 目录启动：

```bash
cd main/xiaozhi-server
uvicorn app.main:app --host 0.0.0.0 --port 8080 --app-dir ../qa-api
```

### 3. ASR 初始化慢或内存不足

可在 `data/.config.yaml` 改用云端 ASR，或暂时只用文本接口（不传 `audio`）。

### 4. TTS 失败

确认已安装 ffmpeg：`ffmpeg -version`

### 5. LLM 401/403

检查 `data/.config.yaml` 中 API Key 是否正确。

## 与 ESP32 服务并行运行

qa-api（8080）与 xiaozhi-server WebSocket（8000）可同时运行，互不影响：

```bash
# 终端 1：ESP32 服务
cd main/xiaozhi-server && python app.py

# 终端 2：REST 问答服务
cd main/qa-api && uvicorn app.main:app --host 0.0.0.0 --port 8080
```
