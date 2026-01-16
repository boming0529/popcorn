# 🍿 Project Popcorn

實驗性即時串流 Chatbot 系統，整合 RAG 知識庫檢索與 AI 安全圍欄 (Guardrails)。

## ✨ 特色

- ⚡ **即時串流響應** - 使用 SSE (Server-Sent Events) 實現打字機效果
- 🧠 **RAG 知識檢索** - PostgreSQL + pgvector 向量搜尋
- 🛡️ **AI 安全圍欄** - 輸入驗證防止 Prompt Injection 和惡意攻擊
- 🏗️ **Clean Architecture** - 高度解耦，易於維護和測試
- 📦 **Package by Feature** - 按功能組織代碼結構

## 🛠️ 技術棧

- **語言**: Python 3.12+
- **包管理**: uv
- **Web 框架**: FastAPI
- **資料庫**: PostgreSQL 15 + pgvector
- **AI 模型**: OpenRouter API (生成、Embedding、Guardrails 全部使用 OpenRouter)
- **前端**: Vanilla JavaScript (無框架)

## 🚀 快速開始

### 前置需求

- Python 3.12+
- uv (安裝: `curl -LsSf https://astral.sh/uv/install.sh | sh`)
- Docker & Docker Compose
- OpenRouter API Key (註冊: https://openrouter.ai/)

### 安裝步驟

1. **Clone 專案**
```bash
git clone <repository-url>
cd popcorn
```

2. **設定環境變數**
```bash
cp .env.example .env
# 編輯 .env 填入你的 OpenRouter API Key
# 只需要一個 API Key 就可以了！
```

3. **使用 Docker Compose 啟動**
```bash
docker-compose up -d
```

4. **或本地開發**
```bash
# 安裝依賴
uv pip install -e .

# 啟動資料庫 (需要 Docker)
docker-compose up -d postgres

# 初始化資料庫
python scripts/init_db.py

# 啟動應用
uvicorn src.main:app --reload
```

5. **訪問應用**
- 前端: http://localhost:8000
- API 文檔: http://localhost:8000/docs

## 📁 專案結構

```
popcorn/
├── src/
│   ├── main.py              # FastAPI 進入點
│   ├── shared/              # 共享核心層
│   │   ├── config/          # 設定管理
│   │   ├── infrastructure/  # 資料庫、API 客戶端
│   │   ├── domain/          # 通用實體、例外
│   │   └── utils/           # 工具函數
│   ├── features/
│   │   ├── chat/            # 聊天功能
│   │   └── knowledge/       # 知識庫管理
│   └── static/              # 前端檔案
├── scripts/                 # 工具腳本
├── docs/                    # 文檔
└── pyproject.toml          # 專案配置
```

## 🔌 API 端點

### Chat API
- `POST /api/chat/stream` - 串流聊天 (SSE)
- `POST /api/chat/message` - 標準聊天

### Knowledge API
- `POST /api/knowledge/upload` - 上傳文件到知識庫
- `GET /api/knowledge/search` - 搜尋知識庫

## 🧪 測試

```bash
# 執行測試
uv run pytest

# 執行特定測試
uv run pytest tests/features/chat/
```

## run 

```
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## 📝 License

MIT

## 👨‍💻 開發者

Project Popcorn Team 🍿


