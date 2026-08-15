# 小智问答 API 部署指南

## 仓库说明

GitHub 仓库仅包含阶段三所需代码，**不包含**智控台、数字人等无关模块：

| 目录 | 说明 |
|------|------|
| `main/qa-api/` | FastAPI 独立 REST 服务（本阶段交付物） |
| `main/xiaozhi-server/` | ASR/LLM/TTS Provider 运行时依赖 |

**未纳入仓库（克隆后需自行准备）：**

| 项 | 说明 |
|----|------|
| `data/.config.yaml` | 含 LLM API Key，请从 `.config.yaml.example` 复制 |
| `models/.../model.pt` | FunASR 大模型权重，**语音输入**时需要下载 |
| `tmp/`、`*.log` | 运行时日志，本地自动生成 |

---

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

---

## 环境要求

| 项目 | 要求 |
|------|------|
| Python | **3.10**（推荐 conda 环境） |
| ffmpeg | TTS / 音频转换必需 |
| 内存 | 本地 ASR（FunASR）建议 ≥ 4GB |
| 网络 | 云端 LLM / TTS 需可访问对应 API |

---

## 从 GitHub 克隆并运行

### 1. 克隆仓库

```bash
git clone https://github.com/lzx5176/xiaozhi-qa-api.git
cd xiaozhi-qa-api
```

### 2. 安装依赖

```bash
cd main/xiaozhi-server
pip install -r requirements.txt
pip install -r ../qa-api/requirements.txt
```

### 3. 创建本地配置

```bash
# Linux / macOS
cp data/.config.yaml.example data/.config.yaml

# Windows PowerShell
Copy-Item data\.config.yaml.example data\.config.yaml
```

编辑 `main/xiaozhi-server/data/.config.yaml`，填入 LLM 的 `api_key`。

> ASR / TTS 未在 `.config.yaml` 中覆盖时，使用 `config.yaml` 默认值（FunASR + EdgeTTS）。

可选：编辑 `main/qa-api/config/qa_config.yaml` 覆盖 qa-api 专属项（如日志目录，默认 `qa-api/tmp/server.log`）。

### 4. 启动服务

```bash
cd ../qa-api
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

启动时 `bootstrap.py` 会自动将工作目录切换到 `xiaozhi-server`，**从 `qa-api` 目录直接启动即可**。

### 5. 验证是否成功

| 检查项 | 命令 / 地址 | 期望结果 |
|--------|-------------|----------|
| 服务入口 | http://localhost:8080/ | 返回 JSON，含 `docs`、`health` |
| 健康检查 | http://localhost:8080/health | `"status": "ok"` |
| 文本问答 | 见下方 curl | HTTP 200，含 `reply_text` |
| 日志 | `main/qa-api/tmp/server.log` | 有初始化与 LLM 日志 |

```bash
curl http://localhost:8080/health

curl -X POST http://localhost:8080/ask \
  -F "text=你好" \
  -F "output_format=text"
```

---

## 能力分级（克隆后能做什么）

| 能力 | 最低要求 |
|------|----------|
| **文本问答** | Python 依赖 + `.config.yaml` 中 LLM Key |
| **文本 → 语音回复** | 上述 + ffmpeg + EdgeTTS 可访问外网 |
| **语音 → 文本/语音** | 上述 + 下载 FunASR `model.pt` + 足够内存 |

FunASR 模型首次使用时会自动下载，也可按 xiaozhi-server 文档预先放到 `models/SenseVoiceSmall/`。

---

## 局域网 / 远程访问

| 访问方 | 地址 |
|--------|------|
| 本机 | `http://localhost:8080` |
| 同 WiFi 手机/其他设备 | `http://<电脑局域网IP>:8080`（需 `--host 0.0.0.0`） |

`/ask` 为 POST 接口，浏览器地址栏无法直接测试，请用 `/docs` 或 Postman。

---

## Docker 部署

在**仓库根目录**执行：

```bash
docker build -f main/qa-api/Dockerfile -t xiaozhi-qa-api .
docker run -p 8080:8080 \
  -v ./main/xiaozhi-server/data:/app/xiaozhi-server/data \
  -v ./main/xiaozhi-server/models:/app/xiaozhi-server/models \
  xiaozhi-qa-api
```

挂载 `data/` 以注入 `.config.yaml`；挂载 `models/` 以使用本地 ASR 模型。

---

## 目录结构

```
main/qa-api/
├── app/
│   ├── main.py               # FastAPI 入口
│   ├── bootstrap.py          # 路径与工作目录初始化
│   ├── config_loader.py      # 配置加载
│   ├── logging_setup.py      # 日志初始化
│   ├── xiaozhi_bridge.py     # xiaozhi-server 模块桥接
│   ├── routers/ask.py        # REST 路由
│   ├── services/qa_service.py
│   ├── session/manager.py
│   └── schemas/ask.py
├── config/qa_config.yaml
├── docs/                     # 本文档与 API.md
├── postman/
├── Dockerfile
└── requirements.txt
```

---

## 常见问题

### 1. 启动报找不到 xiaozhi-server

确保 `main/qa-api` 与 `main/xiaozhi-server` **并列**，未被移动或重命名。

### 2. 启动报「不支持的 TTS 类型: edge」

请使用最新代码（`bootstrap.py` 会自动 `chdir`）。旧版本可手动：

```bash
cd main/xiaozhi-server
uvicorn app.main:app --host 0.0.0.0 --port 8080 --app-dir ../qa-api
```

### 3. 找不到 data/.config.yaml

从 `data/.config.yaml.example` 复制并填写 API Key。该文件**不会**出现在 Git 仓库中。

### 4. POST /ask 返回 422

- 传 **语音** 时 ASR 未识别到文字 → 检查音频格式 / 是否已下载 FunASR 模型  
- Postman 中 `output_format` 必须是 **Text** 类型，值为 `text` / `audio` / `both`，**不要**选 File

### 5. ASR 初始化慢或内存不足

改用云端 ASR，或暂时只用文本接口（不传 `audio`）。

### 6. TTS 失败

确认已安装 ffmpeg：`ffmpeg -version`

### 7. LLM 401/403

检查 `data/.config.yaml` 中 API Key 是否正确、是否有余额。

### 8. 日志在哪里

业务日志：`main/qa-api/tmp/server.log`（由 `qa_config.yaml` 配置）  
HTTP 访问日志：仅在终端显示，不写入 `server.log`

---

## 与 ESP32 服务并行运行

qa-api（8080）与 xiaozhi-server WebSocket（8000）可同时运行，互不影响：

```bash
# 终端 1：ESP32 服务
cd main/xiaozhi-server && python app.py

# 终端 2：REST 问答服务
cd main/qa-api && uvicorn app.main:app --host 0.0.0.0 --port 8080
```
