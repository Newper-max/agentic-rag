# 🎯 Nexus - 智能双模问答系统

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Vue](https://img.shields.io/badge/Vue-3.4-green.svg)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-teal.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

*强大的智能文档问答与AI助手双模系统*

**[English](README_EN.md)** | **[快速开始](#快速开始)** | **[功能介绍](#核心功能)** | **[配置指南](#配置)** | **[开发文档](#开发指南)**

</div>

---

## ✨ 核心特性

🎯 **双模式系统**
- 📚 **文档问答模式 (RAG)**：基于上传文档的智能检索与回答
- 🤖 **AI助手模式 (OpenClaw)**：独立AI助手，支持工具调用和系统操作
- 🔄 **模式完全独立**：会话、聊天记录、上下文互不干扰

🔮 **多模态支持**
- 📄 文档理解（PDF、DOCX、TXT）
- 🖼️ 图片理解与分析
- 🎤 语音识别与合成

🤖 **多模型支持**
- 支持国内外12+主流AI模型提供商
- OpenAI、Claude、Gemini、DeepSeek、Qwen、MiniMax、文心、通义千问等

📊 **企业级功能**
- 会话管理与历史记录
- 文档分类管理
- 使用量统计与成本追踪
- 定时任务自动化

---

## 🚀 快速开始

### 环境要求

- **Python**: 3.10+
- **Node.js**: 18+
- **AI模型API Key**（至少需要一个）

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd Nexus
```

### 2. 配置后端

```bash
cd backend
```

创建或编辑 `.env` 文件：

```env
# 至少配置一个AI模型提供商的API Key
MINIMAX_API_KEY=your-minimax-api-key

# 设置默认模型提供商
DEFAULT_MODEL_PROVIDER=minimax
DEFAULT_MODEL_NAME=MiniMax-M2.7

# 向量数据库配置
CHROMA_DB_PATH=./chroma_db
```

### 3. 启动后端服务

```bash
# 使用项目自带的虚拟环境
.\backend\.venv\Scripts\python.exe main.py

# 或激活虚拟环境后运行
.\backend\.venv\Scripts\activate
python main.py
```

后端将在 `http://127.0.0.1:8000` 启动

### 4. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端将在 `http://localhost:5173` 启动

### 5. 开始使用

打开浏览器访问 `http://localhost:5173`

---

## 🎯 核心功能

### 📚 文档问答模式 (RAG)

**特点**：
- 基于上传文档进行智能检索与回答
- 所有回答都来自您的文档
- 支持多文档联合查询
- 显示答案来源

**使用流程**：
1. 上传文档（PDF、DOCX、TXT、图片）
2. 输入问题
3. AI基于文档内容进行回答

**API端点**：
- `POST /api/query` - 文档问答
- `POST /api/query/stream` - 流式回答

### 🤖 AI助手模式 (OpenClaw)

**特点**：
- 独立AI助手，不依赖文档
- 支持系统工具调用
- 支持文件读写操作
- 支持命令执行（危险模式）
- 思考过程可视化

**使用流程**：
1. 切换到AI助手模式
2. 直接提问或下达指令
3. AI根据问题类型决定是否需要使用工具

**API端点**：
- `POST /api/openclaw/query` - AI助手查询

### 🔄 双模式隔离机制

**完全独立**：
- ✅ 会话记录独立：AI助手会话不会出现在文档问答中
- ✅ 聊天记录独立：切换模式保留各自的对话历史
- ✅ 上下文独立：各自维护独立的上下文记忆
- ✅ 会话列表独立：侧边栏显示对应模式的会话

---

## 📖 使用指南

### 模式切换

点击顶部的模式切换按钮：
- 🤖 **AI助手**：独立AI对话，可执行系统操作
- 📚 **文档问答**：基于上传文档的智能问答

切换时：
- 自动保存当前模式的对话
- 自动加载目标模式的对话历史
- 两个模式完全独立运行

### 文档管理

**上传文档**：
1. 点击文档图标 📄
2. 点击"上传文档"
3. 选择文件（支持PDF、DOCX、TXT、图片）

**文档分类**：
1. 点击"文档分类"按钮
2. 创建分类并设置关键词
3. 上传时选择目标分类

### 高级功能

**图片理解**：
- 粘贴图片到输入框
- 可选添加问题描述
- AI分析图片内容

**语音输入**：
- 按住麦克风按钮 🎤
- 说出问题
- 松开按钮自动识别

**定时任务**：
- 点击 ⏰ 按钮
- 创建自动化任务
- 设置执行频率

---

## ⚙️ 配置

### AI模型提供商配置

在 `backend/.env` 中配置API Key：

```env
# OpenAI
OPENAI_API_KEY=your-openai-api-key

# Anthropic (Claude)
ANTHROPIC_API_KEY=your-anthropic-api-key

# Google Gemini
GOOGLE_API_KEY=your-google-api-key

# DeepSeek
DEEPSEEK_API_KEY=your-deepseek-api-key

# 阿里千问
QWEN_API_KEY=your-qwen-api-key

# MiniMax
MINIMAX_API_KEY=your-minimax-api-key

# 百度文心
DOUBAO_API_KEY=your-doubao-api-key

# 讯飞星火
SPARK_APP_ID=your-app-id
SPARK_API_KEY=your-api-key
SPARK_API_SECRET=your-secret

# 本地模型 (Ollama)
LOCAL_MODEL_URL=http://localhost:11434

# 智谱AI
ZHIPU_API_KEY=your-zhipu-api-key

# Kimi
KIMI_API_KEY=your-kimi-api-key

# 零一万物
YIWAN_API_KEY=your-yiwan-api-key
```

### 系统配置

```env
# 默认模型配置
DEFAULT_MODEL_PROVIDER=minimax
DEFAULT_MODEL_NAME=MiniMax-M2.7

# 向量数据库
CHROMA_DB_PATH=./chroma_db

# 文件限制
MAX_FILE_SIZE=50
ALLOWED_EXTENSIONS=pdf,docx,txt,png,jpg,jpeg

# RAG参数
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=1536
CHUNK_SIZE=500
CHUNK_OVERLAP=50
MAX_CONTEXT_CHUNKS=10
```

---

## 🛠️ API文档

### 模式切换

```bash
# 获取当前模式
GET /api/mode/current

# 切换模式
POST /api/mode/switch
{
  "mode": "rag"  // 或 "openclaw"
}
```

### 会话管理

```bash
# 获取会话列表（按模式过滤）
GET /api/sessions?mode=rag
GET /api/sessions?mode=openclaw

# 创建会话
POST /api/sessions
{
  "title": "会话标题",
  "mode": "rag"  // 或 "openclaw"
}

# 切换会话
POST /api/sessions/switch
{
  "session_id": "session-id"
}
```

### 文档问答

```bash
POST /api/query
{
  "query": "问题内容",
  "n_results": 10,
  "session_id": "可选"
}
```

### AI助手

```bash
POST /api/openclaw/query
{
  "query": "问题内容",
  "dangerous_mode": false
}
```

### 文档管理

```bash
# 上传文档
POST /api/upload
Content-Type: multipart/form-data
file: <文件>

# 获取文档列表
GET /api/documents

# 删除文档
DELETE /api/documents/{file_name}

# 删除所有文档
DELETE /api/documents/all
```

完整API文档请访问：`http://localhost:8000/docs`

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                      前端 (Vue 3 + Vite)                    │
│                   http://localhost:5173                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     后端 (FastAPI)                          │
│                   http://127.0.0.1:8000                      │
│  ┌─────────────────────────────────────────────────────┐  │
│  │ API Routes:                                         │  │
│  │   • /api/query (文档问答)                           │  │
│  │   • /api/openclaw/query (AI助手)                    │  │
│  │   • /api/upload (文档上传)                          │  │
│  │   • /api/mode/* (模式切换)                          │  │
│  │   • /api/sessions/* (会话管理)                      │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
    ┌──────────┐       ┌──────────┐       ┌──────────┐
    │  Chroma   │       │   LLM    │       │   工具    │
    │ (向量存储) │       │ (AI模型)  │       │ (系统操作) │
    └──────────┘       └──────────┘       └──────────┘
```

---

## 📁 项目结构

```
Nexus/
├── backend/
│   ├── api/
│   │   ├── routes.py           # 主路由
│   │   ├── schemas.py          # 数据模型
│   │   └── modes.py           # 模式切换
│   ├── services/
│   │   ├── llm_providers.py    # LLM提供商
│   │   ├── retrieval_engine.py  # RAG引擎
│   │   ├── session_manager.py   # 会话管理
│   │   └── ...
│   ├── agent/
│   │   ├── base_agent.py       # Agent基类
│   │   └── react_engine.py     # ReAct引擎
│   ├── openclaw_agent.py       # OpenClaw Agent
│   ├── mode_router.py          # 模式路由
│   ├── main.py                 # 入口
│   ├── config.py               # 配置
│   └── .env                    # 环境变量
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ModeToggle.vue     # 模式切换
│   │   │   ├── ImageUploader.vue   # 图片上传
│   │   │   ├── VoiceInput.vue      # 语音输入
│   │   │   └── TaskManager.vue     # 任务管理
│   │   ├── App.vue                # 主应用
│   │   ├── main.js                # 入口
│   │   └── style.css              # 样式
│   ├── package.json
│   └── vite.config.js
│
├── docs/                       # 文档
├── .gitignore
├── README.md
└── LICENSE
```

---

## 🔧 开发指南

### 添加新的AI提供商

1. 在 `backend/services/llm_providers.py` 中添加新类：

```python
class NewProvider(BaseLLMProvider):
    def __init__(self, api_key, model="default"):
        super().__init__("newprovider", model)
        # 初始化逻辑

    def generate(self, prompt, context, **kwargs):
        # 实现生成逻辑
        pass

    def generate_with_history(self, query, context, chat_history, system_prompt, **kwargs):
        # 实现带历史的生成
        pass
```

2. 在 `LLMProviderFactory.get_provider()` 中注册：

```python
elif provider_name == "newprovider":
    cls._providers[key] = NewProvider(model=model)
```

3. 在 `backend/config.py` 的 `MODEL_CONFIG` 中添加配置

### 添加新工具

1. 在 `backend/agent/tools/` 中创建工具
2. 在 `ToolRegistry` 中注册工具
3. 在 Agent 的工具映射中使用

---

## 🐛 常见问题

### Q: AI助手无法回答
**A**: 检查API Key配置，确保使用的是有效的Key

### Q: 文档问答找不到答案
**A**: 
- 确认文档已上传成功
- 尝试使用更精确的关键词
- 检查文档格式是否支持

### Q: 切换模式后对话丢失
**A**: 这是正常行为，两个模式的对话是独立存储的。切换回原模式后对话记录会恢复。

### Q: 如何查看使用量统计
**A**: 访问 `GET /api/usage/stats` 端点

---

## 📜 许可证

本项目采用 [MIT 许可证](LICENSE)

---

## 🙏 致谢

- [Vue.js](https://vuejs.org/) - 前端框架
- [FastAPI](https://fastapi.tiangolo.com/) - 后端框架
- [Chroma](https://www.trychroma.com/) - 向量数据库
- [LangChain](https://www.langchain.com/) - LLM应用框架

---

<div align="center">

**Made with ❤️ by Nexus Team**

**版本**: 2.0.0  
**更新日期**: 2026年5月22日

</div>
