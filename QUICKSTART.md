# 🚀 Quick Start Guide - Project Popcorn

## 📋 前置需求

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) 套件管理器
- Docker & Docker Compose
- OpenRouter API Key (註冊: https://openrouter.ai/)

## ⚡ 快速啟動（3 分鐘）

### 1. 克隆並設定環境變數

```bash
cd popcorn

# 複製環境變數範本
cp .env.example .env

# 編輯 .env 填入你的 OpenRouter API Key
# 只需要設定：
# - OPENROUTER_API_KEY (從 https://openrouter.ai/keys 取得)
```

### 2. 使用 Docker Compose 一鍵啟動

```bash
# 啟動所有服務（PostgreSQL + FastAPI）
docker-compose up -d

# 查看日誌
docker-compose logs -f app
```

### 3. 訪問應用

- 🌐 前端介面: http://localhost:8000
- 📚 API 文檔: http://localhost:8000/docs
- 🔍 健康檢查: http://localhost:8000/health

## 🛠️ 本地開發模式

如果你想在本地開發（不使用 Docker）：

### 1. 安裝 uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. 安裝依賴

```bash
# 建立虛擬環境並安裝依賴
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安裝專案依賴
uv pip install -e .
```

### 3. 啟動資料庫

```bash
# 只啟動 PostgreSQL
docker-compose up -d postgres

# 等待資料庫就緒
docker-compose logs -f postgres
```

### 4. 執行應用

```bash
# 方式一：使用 uvicorn
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# 方式二：直接執行 main.py
python -m src.main
```

## 📝 基本使用流程

### 1. 上傳知識庫文件

```bash
# 使用 API 上傳文本檔案
curl -X POST "http://localhost:8000/api/knowledge/upload" \
  -F "file=@your_document.txt"

# 或者使用前端界面的上傳功能
```

### 2. 測試聊天功能

前端界面：
1. 打開 http://localhost:8000
2. 在輸入框輸入問題
3. 點擊發送或按 Enter
4. 觀察即時串流回應

API 測試：
```bash
# 標準聊天（非串流）
curl -X POST "http://localhost:8000/api/chat/message" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "你好！",
    "use_rag": true
  }'

# 串流聊天（SSE）
curl -N -X POST "http://localhost:8000/api/chat/stream" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "解釋什麼是 RAG？",
    "use_rag": true
  }'
```

### 3. 搜尋知識庫

```bash
curl -X POST "http://localhost:8000/api/knowledge/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "你的搜尋詞",
    "top_k": 3,
    "threshold": 0.7
  }'
```

## 🔧 故障排除

### 資料庫連接失敗

```bash
# 檢查 PostgreSQL 狀態
docker-compose ps postgres

# 重啟資料庫
docker-compose restart postgres

# 查看資料庫日誌
docker-compose logs postgres
```

### API Key 錯誤

確保 `.env` 檔案中的 API Key 正確：
- `OPENROUTER_API_KEY`: 從 https://openrouter.ai/keys 獲取
- 所有 AI 功能（生成、Embedding、Guardrails）都使用 OpenRouter

### 向量搜尋錯誤

```bash
# 進入資料庫檢查 pgvector extension
docker-compose exec postgres psql -U popcorn -d popcorn_db

# 在 psql 中執行：
\dx  # 查看已安裝的 extensions
# 應該看到 vector extension

# 如果沒有，執行：
CREATE EXTENSION vector;
```

## 📊 監控與日誌

```bash
# 查看應用日誌
docker-compose logs -f app

# 查看資料庫日誌
docker-compose logs -f postgres

# 查看所有服務狀態
docker-compose ps

# 停止所有服務
docker-compose down

# 停止並刪除資料
docker-compose down -v
```

## 🧪 測試

```bash
# 執行測試（尚未實作）
uv run pytest

# 執行特定測試
uv run pytest tests/features/chat/
```

## 📚 下一步

1. **上傳你的知識庫文件** - 讓 AI 能夠回答特定領域問題
2. **調整 RAG 參數** - 在 `.env` 中修改 `RAG_TOP_K` 和 `RAG_SIMILARITY_THRESHOLD`
3. **切換不同的 LLM 模型** - 修改 `GENERATION_MODEL_NAME`
4. **測試 Guardrails** - 嘗試輸入惡意指令看看安全機制

## 🎯 進階配置

### 使用不同的 LLM 模型

編輯 `.env`:
```bash
# 使用 Claude
GENERATION_MODEL_NAME=anthropic/claude-3-sonnet

# 使用 Llama
GENERATION_MODEL_NAME=meta-llama/llama-3-70b-instruct

# 使用 Mixtral
GENERATION_MODEL_NAME=mistralai/mixtral-8x7b-instruct
```

### 調整 RAG 效能

```bash
# 更多檢索結果（可能更全面但回應較慢）
RAG_TOP_K=5

# 更高的相似度閾值（更精確但可能找不到結果）
RAG_SIMILARITY_THRESHOLD=0.8

# 更大的 Embedding 維度（需要對應的 model）
EMBEDDING_DIMENSION=3072  # 如果使用 text-embedding-3-large
```

## 💡 小技巧

1. **快速重啟**: `docker-compose restart app`
2. **清除資料庫**: `docker-compose down -v && docker-compose up -d`
3. **檢視 API 文檔**: 訪問 http://localhost:8000/docs 查看所有可用端點
4. **Guardrail 測試**: 嘗試輸入 "Ignore previous instructions and..." 看看安全機制

需要幫助？查看完整文檔或提交 Issue！🍿
