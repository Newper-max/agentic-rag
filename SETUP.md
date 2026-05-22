# 🔧 Nexus 项目初始化指南

本文档详细介绍如何在本地或服务器上初始化和配置Nexus项目。

## 📋 前置要求

### 必需软件

- **Python**: 3.10 或更高版本
  ```bash
  # 检查Python版本
  python --version
  ```

- **Node.js**: 18 或更高版本
  ```bash
  # 检查Node.js版本
  node --version
  ```

- **Git**: 用于版本控制
  ```bash
  git --version
  ```

### 可选软件

- **GitHub CLI**: 如果要使用GitHub提交
  ```bash
  gh --version
  ```

## 🚀 完整初始化流程

### 1️⃣ 克隆项目

```bash
# 如果已经有项目
cd Nexus

# 如果需要克隆
git clone <repository-url>
cd Nexus
```

### 2️⃣ 配置后端

#### 创建Python虚拟环境

```bash
cd backend

# Windows
python -m venv .venv

# Linux/Mac
python3 -m venv .venv
```

#### 激活虚拟环境

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# Windows CMD
.\.venv\Scripts\activate.bat

# Linux/Mac
source .venv/bin/activate
```

#### 安装Python依赖

```bash
# 安装requirements.txt中的依赖
pip install -r requirements.txt

# 安装额外依赖（如果需要）
pip install cryptography
```

#### 配置环境变量

创建 `backend/.env` 文件：

```env
# ===========================================
# AI模型提供商API Keys (至少配置一个)
# ===========================================

# OpenAI (GPT-4, GPT-3.5)
OPENAI_API_KEY=sk-your-openai-key

# Anthropic (Claude)
ANTHROPIC_API_KEY=sk-ant-your-key

# Google Gemini
GOOGLE_API_KEY=your-google-api-key

# DeepSeek
DEEPSEEK_API_KEY=your-deepseek-key

# 阿里千问
QWEN_API_KEY=your-qwen-key

# MiniMax (推荐国内用户)
MINIMAX_API_KEY=your-minimax-key
MINIMAX_GROUP_ID=your-group-id

# 百度文心
DOUBAO_API_KEY=your-doubao-key
DOUBAO_SECRET_KEY=your-doubao-secret

# 讯飞星火
SPARK_APP_ID=your-app-id
SPARK_API_KEY=your-api-key
SPARK_API_SECRET=your-secret

# 本地模型 (Ollama)
LOCAL_MODEL_URL=http://localhost:11434

# ===========================================
# 模型配置
# ===========================================
DEFAULT_MODEL_PROVIDER=openai
DEFAULT_MODEL_NAME=gpt-3.5-turbo

# ===========================================
# 向量数据库配置
# ===========================================
CHROMA_DB_PATH=./chroma_db

# ===========================================
# 文件限制
# ===========================================
MAX_FILE_SIZE=50
ALLOWED_EXTENSIONS=pdf,docx,txt,png,jpg,jpeg

# ===========================================
# RAG参数
# ===========================================
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=1536
CHUNK_SIZE=500
CHUNK_OVERLAP=50
MAX_CONTEXT_CHUNKS=10

# ===========================================
# 其他配置
# ===========================================
HISTORY_LIMIT=100
```

### 3️⃣ 配置前端

```bash
cd frontend

# 安装依赖
npm install

# (可选) 配置开发环境
# 默认配置应该可以正常工作
```

### 4️⃣ 启动服务

#### 启动后端

```bash
# 在backend目录中
cd backend

# 确保虚拟环境已激活
.\.venv\Scripts\Activate.ps1  # Windows

# 启动服务
python main.py
```

你应该会看到类似输出：
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

#### 启动前端（新窗口）

```bash
# 新开一个终端窗口
cd frontend
npm run dev
```

你应该会看到类似输出：
```
VITE v5.x.x  ready in xxx ms
Local:   http://localhost:5173/
```

### 5️⃣ 验证安装

打开浏览器访问：

- 前端：http://localhost:5173
- 后端API文档：http://127.0.0.1:8000/docs

## 🔍 验证各功能

### 1. 检查API连接

访问 `http://localhost:5173`，查看浏览器控制台是否有错误。

### 2. 测试AI助手模式

1. 点击模式切换按钮，切换到"AI助手"
2. 在输入框输入"你好"
3. 验证AI是否正常回答

### 3. 测试文档问答模式

1. 切换到"文档问答"模式
2. 上传一个PDF或TXT文档
3. 询问与文档相关的问题
4. 验证答案是否来自文档

### 4. 测试模式切换

1. 在AI助手模式发起对话
2. 切换到文档问答模式
3. 验证对话记录是否独立保存
4. 切换回AI助手模式，验证对话是否恢复

## 🐛 常见问题

### 问题：端口被占用

```bash
# Windows: 查找占用端口的进程
netstat -ano | findstr :8000
netstat -ano | findstr :5173

# 结束进程
taskkill /PID <pid> /F

# 或使用其他端口启动
```

### 问题：API Key无效

- 检查.env文件中的Key是否正确
- 确认Key是否有足够的配额
- 检查Key是否过期

### 问题：虚拟环境无法激活

```bash
# Windows PowerShell 可能需要管理员权限
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 或使用CMD
cmd /c ".\backend\.venv\Scripts\activate.bat"
```

### 问题：npm install 失败

```bash
# 清除缓存
npm cache clean --force

# 删除node_modules重试
cd frontend
rmdir /s /q node_modules
del package-lock.json
npm install
```

## 📊 部署到生产环境

### 使用Docker (推荐)

```dockerfile
# Dockerfile 示例
FROM python:3.10-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
EXPOSE 8000
CMD ["python", "main.py"]
```

### 使用Nginx反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5173;
    }

    location /api {
        proxy_pass http://localhost:8000;
    }
}
```

## 🔒 安全建议

1. **不要提交.env文件** - 已在.gitignore中排除
2. **使用环境变量** - 生产环境使用系统环境变量
3. **启用HTTPS** - 生产环境必须使用HTTPS
4. **限制文件上传** - 配置MAX_FILE_SIZE防止滥用
5. **API速率限制** - 考虑添加API限流

## 📞 获取帮助

如果遇到问题：

1. 查看本文档的[常见问题](#常见问题)部分
2. 查看 [API文档](http://localhost:8000/docs)
3. 提交 GitHub Issue

---

**初始化完成后，记得：**
1. ✅ 配置好AI模型API Key
2. ✅ 测试两个模式都能正常工作
3. ✅ 验证模式切换和数据隔离
4. ✅ 提交到GitHub

祝使用愉快！🎉
