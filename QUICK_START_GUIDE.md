# Nexus 项目 - 快速参考指南

> 📅 更新日期：2026年5月21日
> 📊 版本：v2.0

---

## 🚀 快速启动

### 1. 启动后端
```bash
cd backend
python main.py
```

### 2. 启动前端
```bash
cd frontend
npm run dev
```

### 3. 访问应用
打开浏览器访问：http://localhost:5173

---

## 🎯 新功能使用指南

### ⏰ 定时任务

1. **打开任务管理**：点击顶部导航栏的 ⏰ 按钮
2. **创建任务**：
   - 点击 "+ 新建任务"
   - 填写任务名称和提醒内容
   - 选择任务类型和执行频率
   - 点击 "创建任务"
3. **管理任务**：
   - ▶️/⏸️ 启用/暂停
   - ✏️ 编辑
   - 🗑️ 删除
   - ▶️ 立即执行

### 🖼️ 图片理解

1. **上传图片**：点击输入区域的 🖼️ 按钮
2. **选择图片**：点击上传区域选择图片文件
3. **输入问题**：在输入框中输入关于图片的问题
4. **获取答案**：点击发送，等待 AI 分析

### 🎤 语音输入

1. **打开语音输入**：点击输入区域的 🎤 按钮
2. **开始录音**：按住麦克风按钮
3. **结束录音**：松开按钮
4. **发送消息**：语音识别结果自动填入输入框，点击发送

---

## 📁 项目结构

### 后端
```
backend/
├── api/                    # API 路由
│   ├── routes.py          # 主路由
│   ├── vision_routes.py   # 视觉 API
│   ├── usage_routes.py    # 使用量 API
│   └── task_routes.py     # 任务 API
├── models/                 # 数据模型
│   └── scheduled_task.py  # 任务模型
├── services/              # 服务层
│   ├── task_manager.py    # 任务管理
│   ├── usage_tracker.py   # 使用量追踪
│   ├── vision_detector.py # 视觉检测
│   └── image_processor.py # 图片处理
└── main.py               # 应用入口
```

### 前端
```
frontend/src/
├── components/           # Vue 组件
│   ├── ModeToggle.vue    # 模式切换
│   ├── ImageUploader.vue # 图片上传
│   ├── VoiceInput.vue    # 语音输入
│   └── TaskManager.vue   # 任务管理
├── App.vue              # 主应用
└── style.css           # 样式文件
```

---

## 🔧 常用命令

### 安装依赖
```bash
# 后端
cd backend
pip install -r requirements.txt
pip install cryptography

# 前端
cd frontend
npm install
```

### 构建项目
```bash
# 前端构建
cd frontend
npm run build
```

### 运行测试
```bash
# 后端测试
cd backend
python -m pytest
```

---

## 📊 API 端点速查

### 任务管理
| 方法 | 端点 | 描述 |
|------|------|------|
| POST | /api/tasks/ | 创建任务 |
| GET | /api/tasks/ | 列表任务 |
| GET | /api/tasks/{id} | 获取任务 |
| PUT | /api/tasks/{id} | 更新任务 |
| DELETE | /api/tasks/{id} | 删除任务 |
| POST | /api/tasks/{id}/toggle | 切换状态 |
| POST | /api/tasks/{id}/run | 立即执行 |

### 视觉和语音
| 方法 | 端点 | 描述 |
|------|------|------|
| POST | /api/vision/query | 图片理解 |
| GET | /api/vision/capabilities | 视觉能力 |
| POST | /api/speech/recognize | 语音识别 |
| POST | /api/speech/synthesize | 语音合成 |

### 使用统计
| 方法 | 端点 | 描述 |
|------|------|------|
| GET | /api/usage/stats | 使用统计 |
| POST | /api/usage/record | 记录使用 |
| GET | /api/usage/pricing | 定价信息 |

---

## 🐛 常见问题

### Q: 图片理解不工作
**A**: 确保使用支持的模型（GPT-4V、Claude Vision、Gemini）

### Q: 语音识别失败
**A**: 检查麦克风权限和 OpenAI API Key

### Q: 任务不执行
**A**: 检查任务是否启用，查看后端日志

### Q: 如何查看使用量统计？
**A**: 访问 `GET /api/usage/stats` 端点

---

## 📝 配置文件

### 环境变量 (.env)
```
# 后端
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
GOOGLE_API_KEY=your-google-key
DEEPSEEK_API_KEY=your-deepseek-key
```

### 存储路径
- 任务数据：`backend/data/tasks.json`
- 使用量记录：`backend/data/usage_records.json`

---

## 🎨 自定义配置

### 修改主题
在 `App.vue` 中调用 `toggleTheme()` 方法

### 修改模型
通过设置界面选择不同的 AI 模型提供商

### 调整参数
编辑 `backend/config.py` 修改系统配置

---

## 📚 相关文档

- [项目计划书](./NEXUS_COMPLETE_PROJECT_PLAN.md)
- [升级报告](./PROJECT_UPGRADE_REPORT.md)
- [升级总结](./UPGRADE_SUMMARY.md)
- [实施总结](./IMPLEMENTATION_SUMMARY.md)

---

**版本**: 2.0
**更新日期**: 2026-05-21
