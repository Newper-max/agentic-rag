# Nexus 双模式智能助手 - 升级方案

## 🎯 项目目标

将 Nexus 打造成一个**双模式智能助手**：

### 🤖 模式一：OpenClaw 模式（AI 助手）
- **定位**：功能强大的 AI 助手，有系统级权限
- **能力**：
  - 文件系统操作（读取、写入、删除、重命名）
  - 命令执行（运行终端命令）
  - 代码执行和调试
  - 系统信息查询
  - 网络搜索（可选）
  - 文档处理和生成
- **特点**：高权限、需要信任，可以操作系统文件

### 📚 模式二：RAG 模式（文档问答）
- **定位**：纯文档问答助手，仅基于上传的文档回答
- **能力**：
  - 文档上传和解析
  - 语义检索
  - 答案生成（必须基于文档）
  - 多文档综合分析
- **特点**：安全隔离，只读模式，无法执行系统操作

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────┐
│                    Nexus 前端                        │
│  ┌──────────────────────────────────────────────┐   │
│  │           🔀 模式切换按钮 (可爱动画)           │   │
│  └──────────────────────────────────────────────┘   │
│                                                      │
│  ┌────────────────┐     ┌────────────────┐        │
│  │  OpenClaw 模式  │ ←→  │   RAG 模式      │        │
│  │   (AI 助手)     │     │  (文档问答)     │        │
│  │  🔧 系统工具    │     │  📄 文档管理    │        │
│  │  💻 命令执行    │     │  🔍 智能检索    │        │
│  └────────────────┘     └────────────────┘        │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│                    Nexus 后端                        │
│  ┌──────────────────────────────────────────────┐   │
│  │           Mode Router (模式路由)               │   │
│  │  根据当前模式选择处理引擎                      │   │
│  └──────────────────────────────────────────────┘   │
│                    ↓              ↓                  │
│  ┌────────────────────┐ ┌────────────────────┐    │
│  │  OpenClaw Engine   │ │    RAG Engine      │    │
│  │  (系统操作引擎)      │ │   (文档问答引擎)    │    │
│  └────────────────────┘ └────────────────────┘    │
│  ┌──────────────────────────────────────────────┐   │
│  │         Shared Tools (共享工具)               │   │
│  │  - LLM Provider Factory                      │   │
│  │  - Session Manager                           │   │
│  │  - API Key Manager                           │   │
│  └──────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## 🎨 前端设计

### 1. 可爱模式切换按钮

```vue
<!-- components/ModeToggle.vue -->
<template>
  <div class="mode-toggle-container">
    <button 
      class="mode-toggle-btn"
      @click="toggleMode"
      :class="{ 'is-rag-mode': isRAGMode }"
      :title="isRAGMode ? '切换到 OpenClaw 模式' : '切换到 RAG 模式'"
    >
      <div class="toggle-track">
        <!-- OpenClaw 侧 -->
        <div class="toggle-option openclaw-side">
          <span class="option-icon">🤖</span>
          <span class="option-label">AI助手</span>
        </div>
        
        <!-- 滑块 -->
        <div class="toggle-thumb" :class="{ 'slide-right': isRAGMode }">
          <div class="thumb-inner">
            <span v-if="!isRAGMode">🤖</span>
            <span v-else>📚</span>
          </div>
        </div>
        
        <!-- RAG 侧 -->
        <div class="toggle-option rag-side">
          <span class="option-icon">📚</span>
          <span class="option-label">文档问答</span>
        </div>
      </div>
      
      <!-- 装饰动画 -->
      <div class="toggle-particles">
        <span v-for="n in 5" :key="n" class="particle">✨</span>
      </div>
    </button>
    
    <!-- 模式提示 -->
    <div class="mode-indicator" v-if="showIndicator">
      <transition name="fade">
        <div :key="currentModeName" class="indicator-content">
          {{ modeDescriptions[currentMode] }}
        </div>
      </transition>
    </div>
  </div>
</template>

<style scoped>
.mode-toggle-container {
  position: relative;
  display: inline-block;
}

.mode-toggle-btn {
  position: relative;
  padding: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 50px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.mode-toggle-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.mode-toggle-btn:active {
  transform: scale(0.95);
}

.toggle-track {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: white;
  border-radius: 40px;
  position: relative;
}

.toggle-option {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  transition: all 0.3s ease;
  z-index: 1;
}

.option-icon {
  font-size: 1.2rem;
}

.option-label {
  font-size: 0.85rem;
  font-weight: 600;
  color: #666;
  white-space: nowrap;
}

.openclaw-side .option-label {
  color: #667eea;
}

.rag-side .option-label {
  color: #764ba2;
}

.toggle-thumb {
  position: absolute;
  top: 8px;
  left: 8px;
  width: calc(50% - 12px);
  height: calc(100% - 16px);
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 30px;
  transition: all 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55);
  z-index: 0;
}

.toggle-thumb.slide-right {
  transform: translateX(100%);
}

.thumb-inner {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.3rem;
  animation: bounce 0.3s ease;
}

@keyframes bounce {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.2); }
}

.toggle-particles {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  pointer-events: none;
}

.particle {
  position: absolute;
  font-size: 0.8rem;
  animation: float 2s ease-in-out infinite;
  opacity: 0;
}

.particle:nth-child(1) { animation-delay: 0s; }
.particle:nth-child(2) { animation-delay: 0.3s; }
.particle:nth-child(3) { animation-delay: 0.6s; }
.particle:nth-child(4) { animation-delay: 0.9s; }
.particle:nth-child(5) { animation-delay: 1.2s; }

@keyframes float {
  0% {
    opacity: 0;
    transform: translateY(0) scale(0);
  }
  50% {
    opacity: 1;
    transform: translateY(-20px) scale(1);
  }
  100% {
    opacity: 0;
    transform: translateY(-40px) scale(0);
  }
}

.mode-indicator {
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  margin-top: 12px;
  text-align: center;
}

.indicator-content {
  padding: 8px 16px;
  background: white;
  border-radius: 20px;
  font-size: 0.85rem;
  color: #666;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  white-space: nowrap;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
```

### 2. OpenClaw 模式界面

```vue
<!-- components/OpenClawMode.vue -->
<template>
  <div class="openclaw-mode" :class="{ 'dark-mode': isDarkMode }">
    <!-- 模式标识 -->
    <div class="mode-header">
      <div class="mode-badge">
        <span class="badge-icon">🤖</span>
        <span class="badge-text">OpenClaw 模式</span>
      </div>
      <div class="mode-description">
        强大的 AI 助手，可以帮助你操作系统文件、运行命令等
      </div>
    </div>
    
    <!-- 工具栏 -->
    <div class="toolbar">
      <button 
        class="tool-btn"
        @click="showToolPanel = !showToolPanel"
        title="可用工具"
      >
        🛠️ 工具
      </button>
      
      <button 
        class="tool-btn"
        @click="showCommandHistory"
        title="命令历史"
      >
        📋 历史
      </button>
      
      <button 
        class="tool-btn warning"
        @click="confirmDangerousAction"
        title="危险操作"
      >
        ⚠️ 高级
      </button>
    </div>
    
    <!-- 工具面板 -->
    <transition name="slide">
      <div v-if="showToolPanel" class="tool-panel">
        <h3>可用工具</h3>
        
        <div class="tool-category">
          <h4>📁 文件系统</h4>
          <div class="tool-list">
            <button class="tool-item" @click="useTool('read_file')">
              📄 读取文件
            </button>
            <button class="tool-item" @click="useTool('write_file')">
              ✏️ 写入文件
            </button>
            <button class="tool-item" @click="useTool('list_directory')">
              📂 列出目录
            </button>
            <button class="tool-item" @click="useTool('search_files')">
              🔍 搜索文件
            </button>
          </div>
        </div>
        
        <div class="tool-category">
          <h4>💻 系统操作</h4>
          <div class="tool-list">
            <button class="tool-item" @click="useTool('run_command')">
              ▶️ 运行命令
            </button>
            <button class="tool-item" @click="useTool('system_info')">
              ℹ️ 系统信息
            </button>
            <button class="tool-item" @click="useTool('process_list')">
              📊 进程列表
            </button>
          </div>
        </div>
        
        <div class="tool-category">
          <h4>🌐 网络</h4>
          <div class="tool-list">
            <button class="tool-item" @click="useTool('web_search')">
              🔎 网络搜索
            </button>
            <button class="tool-item" @click="useTool('fetch_url')">
              📡 获取网页
            </button>
          </div>
        </div>
      </div>
    </transition>
    
    <!-- 危险操作确认 -->
    <div v-if="showDangerConfirm" class="danger-confirm-modal">
      <div class="modal-content">
        <h3>⚠️ 危险操作确认</h3>
        <p>您即将执行高风险操作，这可能会：</p>
        <ul>
          <li>修改或删除系统文件</li>
          <li>执行任意系统命令</li>
          <li>影响系统稳定性</li>
        </ul>
        <p class="warning-text">请确保您完全信任 AI 的操作建议</p>
        
        <div class="modal-actions">
          <button class="btn-cancel" @click="showDangerConfirm = false">
            取消
          </button>
          <button class="btn-confirm" @click="enableDangerousMode">
            我理解风险，继续
          </button>
        </div>
      </div>
    </div>
    
    <!-- 对话区域 -->
    <div class="chat-container">
      <div class="messages">
        <div 
          v-for="(msg, index) in messages" 
          :key="index"
          :class="['message', msg.type]"
        >
          <div class="message-header">
            <span class="role">{{ msg.type === 'user' ? '你' : 'AI' }}</span>
            <span v-if="msg.tool_calls" class="tool-indicator">
              🛠️ {{ msg.tool_calls.length }} 个工具调用
            </span>
          </div>
          
          <div class="message-content" v-html="renderMarkdown(msg.content)"></div>
          
          <!-- 工具调用详情 -->
          <div v-if="msg.tool_calls && expandedTools.includes(index)" class="tool-details">
            <div 
              v-for="(tool, tIdx) in msg.tool_calls"
              :key="tIdx"
              class="tool-call"
            >
              <div class="tool-header">
                <span class="tool-name">{{ tool.name }}</span>
                <span class="tool-status" :class="tool.status">
                  {{ tool.status }}
                </span>
              </div>
              <div class="tool-args">
                <strong>参数：</strong>
                <code>{{ JSON.stringify(tool.arguments, null, 2) }}</code>
              </div>
              <div v-if="tool.result" class="tool-result">
                <strong>结果：</strong>
                <pre>{{ tool.result }}</pre>
              </div>
            </div>
          </div>
          
          <button 
            v-if="msg.tool_calls"
            class="expand-tools-btn"
            @click="toggleToolExpansion(index)"
          >
            {{ expandedTools.includes(index) ? '收起工具详情' : '查看工具详情' }}
          </button>
        </div>
      </div>
      
      <!-- 输入区域 -->
      <div class="input-area">
        <textarea
          v-model="inputMessage"
          placeholder="输入你的问题或指令..."
          @keydown.enter.exact.prevent="sendMessage"
          rows="3"
        ></textarea>
        
        <div class="input-actions">
          <button 
            class="send-btn"
            @click="sendMessage"
            :disabled="!inputMessage.trim() || isLoading"
          >
            {{ isLoading ? '处理中...' : '发送' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'OpenClawMode',
  
  data() {
    return {
      showToolPanel: false,
      showDangerConfirm: false,
      expandedTools: [],
      inputMessage: '',
      messages: [],
      isLoading: false,
      dangerousModeEnabled: false
    }
  },
  
  methods: {
    toggleMode() {
      this.$emit('mode-change', 'rag')
    },
    
    useTool(toolName) {
      this.inputMessage = `[使用工具: ${toolName}] `
      this.showToolPanel = false
    },
    
    sendMessage() {
      if (!this.inputMessage.trim()) return
      
      this.messages.push({
        type: 'user',
        content: this.inputMessage
      })
      
      // TODO: 调用 API
      this.inputMessage = ''
    },
    
    toggleToolExpansion(index) {
      const idx = this.expandedTools.indexOf(index)
      if (idx > -1) {
        this.expandedTools.splice(idx, 1)
      } else {
        this.expandedTools.push(index)
      }
    },
    
    renderMarkdown(content) {
      // 简单的 Markdown 渲染
      return content
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
        .replace(/\n/g, '<br>')
    }
  }
}
</script>

<style scoped>
.openclaw-mode {
  padding: 20px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.mode-header {
  text-align: center;
  padding: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  color: white;
  margin-bottom: 20px;
}

.mode-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  margin-bottom: 12px;
}

.badge-icon {
  font-size: 1.5rem;
}

.mode-description {
  font-size: 0.9rem;
  opacity: 0.9;
}

.toolbar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.tool-btn {
  padding: 10px 20px;
  background: white;
  border: 2px solid #667eea;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s;
}

.tool-btn:hover {
  background: #667eea;
  color: white;
}

.tool-btn.warning {
  border-color: #f59e0b;
  color: #f59e0b;
}

.tool-btn.warning:hover {
  background: #f59e0b;
  color: white;
}

.tool-panel {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.tool-category {
  margin-bottom: 20px;
}

.tool-category h4 {
  margin-bottom: 12px;
  color: #333;
}

.tool-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 8px;
}

.tool-item {
  padding: 10px;
  background: #f8f9fa;
  border: 1px solid #e9ecef;
  border-radius: 6px;
  cursor: pointer;
  text-align: left;
  transition: all 0.2s;
}

.tool-item:hover {
  background: #667eea;
  color: white;
  border-color: #667eea;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 12px;
  overflow: hidden;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.message {
  margin-bottom: 20px;
  padding: 15px;
  border-radius: 8px;
}

.message.user {
  background: #f0f0ff;
  margin-left: 20%;
}

.message.assistant {
  background: #f8f9fa;
  margin-right: 20%;
}

.message-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
  font-weight: 600;
}

.tool-indicator {
  font-size: 0.85rem;
  color: #667eea;
  background: rgba(102, 126, 234, 0.1);
  padding: 2px 8px;
  border-radius: 10px;
}

.message-content {
  line-height: 1.6;
}

.input-area {
  padding: 20px;
  border-top: 1px solid #e9ecef;
}

.input-area textarea {
  width: 100%;
  padding: 12px;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  resize: none;
  font-size: 1rem;
  font-family: inherit;
}

.input-area textarea:focus {
  outline: none;
  border-color: #667eea;
}

.input-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}

.send-btn {
  padding: 10px 30px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
}

.send-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.danger-confirm-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: 30px;
  border-radius: 12px;
  max-width: 500px;
}

.modal-actions {
  display: flex;
  gap: 12px;
  margin-top: 20px;
}

.btn-cancel,
.btn-confirm {
  flex: 1;
  padding: 12px;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
}

.btn-cancel {
  background: #e9ecef;
  color: #666;
}

.btn-confirm {
  background: #dc3545;
  color: white;
}
</style>
```

### 3. RAG 模式界面

```vue
<!-- components/RAGMode.vue -->
<template>
  <div class="rag-mode" :class="{ 'dark-mode': isDarkMode }">
    <!-- 模式标识 -->
    <div class="mode-header">
      <div class="mode-badge">
        <span class="badge-icon">📚</span>
        <span class="badge-text">RAG 模式</span>
      </div>
      <div class="mode-description">
        基于文档的智能问答，所有回答都来自您上传的文档
      </div>
    </div>
    
    <!-- 文档管理 -->
    <div class="document-panel">
      <div class="panel-header">
        <h3>📄 文档库</h3>
        <div class="panel-actions">
          <button class="upload-btn" @click="triggerFileUpload">
            + 上传文档
          </button>
          <input
            type="file"
            ref="fileInput"
            @change="handleFileUpload"
            multiple
            accept=".pdf,.docx,.txt,.md"
            style="display: none"
          />
        </div>
      </div>
      
      <div class="document-stats">
        <div class="stat-item">
          <span class="stat-value">{{ documents.length }}</span>
          <span class="stat-label">文档数</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ totalChunks }}</span>
          <span class="stat-label">文本块</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ documentSize }}</span>
          <span class="stat-label">总大小</span>
        </div>
      </div>
      
      <!-- 文档列表 -->
      <div class="document-list">
        <div 
          v-for="doc in documents"
          :key="doc.id"
          class="document-item"
        >
          <div class="doc-icon">📄</div>
          <div class="doc-info">
            <div class="doc-name">{{ doc.filename }}</div>
            <div class="doc-meta">
              {{ doc.chunks }} 块 | {{ doc.size }}
            </div>
          </div>
          <button 
            class="doc-delete"
            @click="deleteDocument(doc.id)"
            title="删除文档"
          >
            🗑️
          </button>
        </div>
        
        <div v-if="documents.length === 0" class="empty-state">
          <p>还没有上传文档</p>
          <p class="hint">上传文档后，AI 将基于这些文档回答问题</p>
        </div>
      </div>
    </div>
    
    <!-- 检索设置 -->
    <div class="retrieval-settings">
      <h4>🔍 检索设置</h4>
      
      <div class="setting-item">
        <label>检索策略</label>
        <select v-model="retrievalConfig.strategy">
          <option value="hybrid">混合检索</option>
          <option value="semantic">语义检索</option>
          <option value="keyword">关键词检索</option>
        </select>
      </div>
      
      <div class="setting-item">
        <label>返回结果数</label>
        <input
          type="range"
          v-model="retrievalConfig.topK"
          min="1"
          max="20"
        />
        <span>{{ retrievalConfig.topK }}</span>
      </div>
      
      <div class="setting-item">
        <label>相似度阈值</label>
        <input
          type="range"
          v-model="retrievalConfig.threshold"
          min="0"
          max="1"
          step="0.1"
        />
        <span>{{ retrievalConfig.threshold }}</span>
      </div>
    </div>
    
    <!-- 对话区域 -->
    <div class="chat-container">
      <div class="messages">
        <div 
          v-for="(msg, index) in messages"
          :key="index"
          :class="['message', msg.type]"
        >
          <div class="message-header">
            <span class="role">{{ msg.type === 'user' ? '你' : 'AI' }}</span>
          </div>
          
          <div class="message-content">
            {{ msg.content }}
          </div>
          
          <!-- 来源文档 -->
          <div v-if="msg.sources && msg.sources.length > 0" class="sources">
            <div class="sources-header">
              <span>📚 参考文档</span>
            </div>
            <div class="sources-list">
              <div 
                v-for="source in msg.sources"
                :key="source.doc_id"
                class="source-item"
                @click="showSourcePreview(source)"
              >
                <span class="source-name">{{ source.filename }}</span>
                <span class="source-score">
                  相似度: {{ (source.score * 100).toFixed(1) }}%
                </span>
              </div>
            </div>
          </div>
          
          <!-- 检索到的文本块 -->
          <div v-if="msg.retrievedChunks" class="retrieved-chunks">
            <button 
              class="toggle-chunks"
              @click="toggleChunks(index)"
            >
              {{ expandedChunks.includes(index) ? '收起' : '查看' }} 
              检索到的文本 ({{ msg.retrievedChunks.length }})
            </button>
            
            <div v-if="expandedChunks.includes(index)" class="chunks-list">
              <div 
                v-for="(chunk, cIdx) in msg.retrievedChunks"
                :key="cIdx"
                class="chunk-item"
              >
                <div class="chunk-header">
                  <span>块 {{ cIdx + 1 }}</span>
                  <span class="chunk-score">
                    {{ (chunk.score * 100).toFixed(1) }}%
                  </span>
                </div>
                <div class="chunk-content">
                  {{ chunk.text }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 输入区域 -->
      <div class="input-area">
        <div class="input-wrapper">
          <input
            type="text"
            v-model="inputMessage"
            placeholder="基于文档提问..."
            @keyup.enter="sendMessage"
            :disabled="isLoading || documents.length === 0"
          />
          
          <button 
            class="send-btn"
            @click="sendMessage"
            :disabled="!inputMessage.trim() || isLoading || documents.length === 0"
          >
            {{ isLoading ? '检索中...' : '发送' }}
          </button>
        </div>
        
        <div v-if="documents.length === 0" class="warning-message">
          ⚠️ 请先上传文档才能提问
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'RAGMode',
  
  data() {
    return {
      documents: [],
      inputMessage: '',
      messages: [],
      isLoading: false,
      expandedChunks: [],
      retrievalConfig: {
        strategy: 'hybrid',
        topK: 5,
        threshold: 0.5
      }
    }
  },
  
  computed: {
    totalChunks() {
      return this.documents.reduce((sum, doc) => sum + doc.chunks, 0)
    },
    
    documentSize() {
      const bytes = this.documents.reduce((sum, doc) => sum + doc.size, 0)
      if (bytes < 1024) return bytes + ' B'
      if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
      return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
    }
  },
  
  methods: {
    toggleMode() {
      this.$emit('mode-change', 'openclaw')
    },
    
    triggerFileUpload() {
      this.$refs.fileInput.click()
    },
    
    async handleFileUpload(event) {
      const files = event.target.files
      for (const file of files) {
        // TODO: 上传文件到后端
        console.log('Uploading:', file.name)
      }
    },
    
    async deleteDocument(docId) {
      // TODO: 删除文档
      console.log('Deleting:', docId)
    },
    
    sendMessage() {
      if (!this.inputMessage.trim()) return
      
      this.messages.push({
        type: 'user',
        content: this.inputMessage
      })
      
      // TODO: 调用 RAG API
      this.inputMessage = ''
    },
    
    toggleChunks(index) {
      const idx = this.expandedChunks.indexOf(index)
      if (idx > -1) {
        this.expandedChunks.splice(idx, 1)
      } else {
        this.expandedChunks.push(index)
      }
    },
    
    showSourcePreview(source) {
      // TODO: 显示文档预览
      console.log('Show preview:', source)
    }
  }
}
</script>

<style scoped>
.rag-mode {
  padding: 20px;
  height: 100%;
  display: grid;
  grid-template-columns: 1fr 2fr;
  grid-template-rows: auto 1fr;
  gap: 20px;
}

.mode-header {
  grid-column: 1 / -1;
  text-align: center;
  padding: 20px;
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  border-radius: 12px;
  color: white;
}

.mode-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  margin-bottom: 12px;
}

.document-panel {
  background: white;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  flex-direction: column;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.upload-btn {
  padding: 8px 16px;
  background: #10b981;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
}

.upload-btn:hover {
  background: #059669;
}

.document-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}

.stat-item {
  text-align: center;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
}

.stat-value {
  display: block;
  font-size: 1.5rem;
  font-weight: 700;
  color: #10b981;
}

.stat-label {
  font-size: 0.85rem;
  color: #666;
}

.document-list {
  flex: 1;
  overflow-y: auto;
}

.document-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  margin-bottom: 8px;
}

.doc-icon {
  font-size: 1.5rem;
}

.doc-info {
  flex: 1;
}

.doc-name {
  font-weight: 600;
  margin-bottom: 4px;
}

.doc-meta {
  font-size: 0.85rem;
  color: #666;
}

.doc-delete {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 1.2rem;
  opacity: 0.5;
  transition: opacity 0.2s;
}

.doc-delete:hover {
  opacity: 1;
}

.retrieval-settings {
  background: white;
  border-radius: 12px;
  padding: 20px;
}

.setting-item {
  margin-bottom: 16px;
}

.setting-item label {
  display: block;
  font-weight: 600;
  margin-bottom: 8px;
}

.setting-item select,
.setting-item input[type="range"] {
  width: 100%;
}

.chat-container {
  grid-row: 3;
  grid-column: 2;
  background: white;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.warning-message {
  text-align: center;
  padding: 10px;
  background: #fff3cd;
  color: #856404;
  font-size: 0.9rem;
}

.sources {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #e9ecef;
}

.sources-header {
  font-weight: 600;
  margin-bottom: 8px;
  color: #10b981;
}

.source-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f0fdf4;
  border-radius: 6px;
  margin-bottom: 6px;
  cursor: pointer;
  transition: background 0.2s;
}

.source-item:hover {
  background: #d1fae5;
}

.source-score {
  font-size: 0.85rem;
  color: #666;
}

.retrieved-chunks {
  margin-top: 12px;
}

.toggle-chunks {
  background: none;
  border: 1px solid #10b981;
  color: #10b981;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.85rem;
}

.chunk-item {
  margin-top: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
}

.chunk-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-weight: 600;
  font-size: 0.85rem;
}

.chunk-score {
  color: #10b981;
}
</style>
```

---

## 🔧 后端设计

### 1. 模式路由

```python
# backend/mode_router.py
from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass

class Mode(Enum):
    OPENCLAW = "openclaw"  # AI 助手模式
    RAG = "rag"           # 文档问答模式

@dataclass
class ModeConfig:
    mode: Mode
    enable_tools: bool = False
    enable_file_system: bool = False
    enable_command_execution: bool = False
    allowed_directories: list = None
    dangerous_mode: bool = False

class ModeRouter:
    """模式路由器"""
    
    def __init__(self):
        self.current_mode = Mode.RAG  # 默认 RAG 模式
        self.mode_configs = {
            Mode.OPENCLAW: ModeConfig(
                mode=Mode.OPENCLAW,
                enable_tools=True,
                enable_file_system=True,
                enable_command_execution=False,  # 需要确认
                dangerous_mode=False
            ),
            Mode.RAG: ModeConfig(
                mode=Mode.RAG,
                enable_tools=False,
                enable_file_system=False,
                enable_command_execution=False,
                dangerous_mode=False
            )
        }
        
    def switch_mode(self, mode: Mode):
        """切换模式"""
        if mode in self.mode_configs:
            self.current_mode = mode
            return True
        return False
        
    def get_current_config(self) -> ModeConfig:
        """获取当前模式配置"""
        return self.mode_configs[self.current_mode]
        
    def enable_dangerous_mode(self, enabled: bool = True):
        """启用/禁用危险模式"""
        if self.current_mode == Mode.OPENCLAW:
            config = self.mode_configs[Mode.OPENCLAW]
            config.dangerous_mode = enabled
            config.enable_command_execution = enabled
            return True
        return False
        
    async def route_request(
        self, 
        query: str, 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """根据当前模式路由请求"""
        
        config = self.get_current_config()
        
        if config.mode == Mode.RAG:
            # RAG 模式：只能使用文档检索
            return await self._handle_rag_mode(query, context)
        else:
            # OpenClaw 模式：可以使用所有工具
            return await self._handle_openclaw_mode(query, context)
            
    async def _handle_rag_mode(
        self, 
        query: str, 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """处理 RAG 模式"""
        # 实现 RAG 逻辑
        pass
        
    async def _handle_openclaw_mode(
        self, 
        query: str, 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """处理 OpenClaw 模式"""
        # 实现 OpenClaw 逻辑
        pass
```

### 2. OpenClaw 系统工具

```python
# backend/tools/system_tools.py
import os
import subprocess
import json
from typing import Dict, Any, List, Optional
from pathlib import Path

class SystemTools:
    """系统操作工具集"""
    
    def __init__(self, allowed_dirs: List[str] = None):
        self.allowed_dirs = allowed_dirs or [
            os.getcwd(),
            os.path.expanduser("~/Documents"),
            os.path.expanduser("~/Desktop")
        ]
        
    def _check_path_safety(self, path: str) -> bool:
        """检查路径安全性"""
        abs_path = os.path.abspath(path)
        return any(
            abs_path.startswith(allowed) 
            for allowed in self.allowed_dirs
        )
        
    # === 文件系统工具 ===
    
    async def read_file(self, path: str, lines: int = None) -> Dict[str, Any]:
        """读取文件"""
        if not self._check_path_safety(path):
            return {
                "success": False,
                "error": "路径不在允许范围内"
            }
            
        try:
            with open(path, 'r', encoding='utf-8') as f:
                if lines:
                    content = ''.join(f.readlines()[:lines])
                else:
                    content = f.read()
                    
            return {
                "success": True,
                "content": content,
                "path": path,
                "size": os.path.getsize(path)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
            
    async def write_file(
        self, 
        path: str, 
        content: str, 
        append: bool = False
    ) -> Dict[str, Any]:
        """写入文件"""
        if not self._check_path_safety(path):
            return {
                "success": False,
                "error": "路径不在允许范围内"
            }
            
        try:
            mode = 'a' if append else 'w'
            with open(path, mode, encoding='utf-8') as f:
                f.write(content)
                
            return {
                "success": True,
                "path": path,
                "bytes_written": len(content.encode('utf-8'))
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
            
    async def list_directory(self, path: str = ".") -> Dict[str, Any]:
        """列出目录内容"""
        if not self._check_path_safety(path):
            return {
                "success": False,
                "error": "路径不在允许范围内"
            }
            
        try:
            entries = []
            for entry in os.listdir(path):
                full_path = os.path.join(path, entry)
                stat = os.stat(full_path)
                entries.append({
                    "name": entry,
                    "type": "directory" if os.path.isdir(full_path) else "file",
                    "size": stat.st_size,
                    "modified": stat.st_mtime
                })
                
            return {
                "success": True,
                "path": path,
                "entries": entries
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
            
    async def search_files(
        self, 
        directory: str, 
        pattern: str,
        file_types: List[str] = None
    ) -> Dict[str, Any]:
        """搜索文件"""
        if not self._check_path_safety(directory):
            return {
                "success": False,
                "error": "路径不在允许范围内"
            }
            
        try:
            matches = []
            for root, dirs, files in os.walk(directory):
                for file in files:
                    if pattern.lower() in file.lower():
                        if file_types:
                            if any(file.endswith(ft) for ft in file_types):
                                matches.append(os.path.join(root, file))
                        else:
                            matches.append(os.path.join(root, file))
                            
            return {
                "success": True,
                "matches": matches,
                "count": len(matches)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
            
    # === 系统操作工具 ===
    
    async def run_command(
        self, 
        command: str, 
        cwd: str = None,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """执行命令"""
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                "success": result.returncode == 0,
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "命令执行超时"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
            
    async def get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        import platform
        import psutil
        
        return {
            "success": True,
            "system": {
                "platform": platform.system(),
                "platform_version": platform.version(),
                "architecture": platform.machine(),
                "processor": platform.processor(),
                "python_version": platform.python_version()
            },
            "cpu": {
                "physical_cores": psutil.cpu_count(logical=False),
                "logical_cores": psutil.cpu_count(logical=True),
                "usage": psutil.cpu_percent(interval=1)
            },
            "memory": {
                "total": psutil.virtual_memory().total,
                "available": psutil.virtual_memory().available,
                "percent": psutil.virtual_memory().percent
            },
            "disk": {
                "total": psutil.disk_usage('/').total,
                "used": psutil.disk_usage('/').used,
                "free": psutil.disk_usage('/').free,
                "percent": psutil.disk_usage('/').percent
            }
        }
        
    async def list_processes(self, limit: int = 20) -> Dict[str, Any]:
        """列出进程"""
        import psutil
        
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
                
        processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
        
        return {
            "success": True,
            "processes": processes[:limit]
        }
        
    # === 网络工具 ===
    
    async def web_search(self, query: str, limit: int = 5) -> Dict[str, Any]:
        """网络搜索"""
        # TODO: 集成搜索引擎 API
        return {
            "success": False,
            "error": "网络搜索功能待实现"
        }
        
    async def fetch_url(self, url: str) -> Dict[str, Any]:
        """获取网页内容"""
        try:
            import httpx
            
            response = httpx.get(url, timeout=10)
            
            return {
                "success": True,
                "status_code": response.status_code,
                "content": response.text[:5000],  # 限制长度
                "headers": dict(response.headers)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
```

### 3. OpenClaw Agent

```python
# backend/openclaw_agent.py
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

from agent.base_agent import BaseAgent, AgentState, AgentStatus
from tools.system_tools import SystemTools

class OpenClawAgent(BaseAgent):
    """OpenClaw AI 助手 Agent"""
    
    def __init__(
        self, 
        llm_provider,
        system_tools: SystemTools = None,
        dangerous_mode: bool = False
    ):
        super().__init__("OpenClaw", llm_provider.provider_name, llm_provider.model_name)
        self.llm = llm_provider
        self.system_tools = system_tools or SystemTools()
        self.dangerous_mode = dangerous_mode
        
    async def think(self, user_input: str, context: str = "") -> str:
        """思考阶段：分析输入，决定是否需要使用工具"""
        
        system_prompt = """你是一个功能强大的 AI 助手，名叫 OpenClaw。

你的能力：
1. 读取、写入、搜索文件
2. 执行系统命令
3. 获取系统信息
4. 执行代码
5. 回答各种问题

当用户提出问题时，请判断：
1. 问题是否需要执行操作？（如读取文件、运行命令）
2. 如果需要，应该使用什么工具？
3. 操作是否有风险？

请用 JSON 格式返回你的思考结果：
{
    "needs_action": true/false,
    "action_type": "read_file/write_file/run_command/...",
    "action_args": {...},
    "reasoning": "为什么这样做"
}

如果没有需要执行的操作，返回：
{
    "needs_action": false,
    "reasoning": "为什么可以直接回答"
}"""
        
        response = await self.llm.generate_with_history(
            query=user_input,
            context=context,
            chat_history="",
            system_prompt=system_prompt
        )
        
        self.state.add_thought_record("thought", response)
        self.increment_step()
        
        return response
        
    async def act(self, thought: str) -> Dict[str, Any]:
        """行动阶段：执行工具调用"""
        
        import json
        
        try:
            # 解析思考结果
            thought_data = json.loads(thought)
            
            if not thought_data.get("needs_action"):
                return {
                    "tool": "none",
                    "action": "direct_answer",
                    "result": None
                }
                
            action_type = thought_data.get("action_type")
            action_args = thought_data.get("action_args", {})
            
            # 检查危险操作
            if not self.dangerous_mode and action_type in ["run_command", "delete_file"]:
                return {
                    "tool": action_type,
                    "action": "blocked",
                    "result": f"危险操作已被阻止。如需执行，请在设置中启用危险模式。"
                }
                
            # 执行工具
            tool_result = await self._execute_tool(action_type, action_args)
            
            self.state.tool_results[action_type] = tool_result
            self.state.add_thought_record(
                "action",
                f"执行 {action_type}",
                {"result": tool_result}
            )
            
            return {
                "tool": action_type,
                "action": "executed",
                "result": tool_result
            }
            
        except json.JSONDecodeError:
            return {
                "tool": "none",
                "action": "parse_error",
                "result": "无法解析思考结果"
            }
            
    async def _execute_tool(self, tool_name: str, args: Dict[str, Any]) -> Any:
        """执行工具"""
        
        tool_map = {
            "read_file": self.system_tools.read_file,
            "write_file": self.system_tools.write_file,
            "list_directory": self.system_tools.list_directory,
            "search_files": self.system_tools.search_files,
            "run_command": self.system_tools.run_command,
            "get_system_info": self.system_tools.get_system_info,
            "list_processes": self.system_tools.list_processes,
            "web_search": self.system_tools.web_search,
            "fetch_url": self.system_tools.fetch_url
        }
        
        tool_func = tool_map.get(tool_name)
        
        if tool_func:
            return await tool_func(**args)
        else:
            return {
                "success": False,
                "error": f"未知工具: {tool_name}"
            }
            
    async def observe(self, action_result: Any) -> str:
        """观察阶段：分析行动结果"""
        
        if not action_result:
            return "没有获得任何结果"
            
        result_str = str(action_result)
        
        if isinstance(action_result, dict):
            if not action_result.get("success", True):
                return f"操作失败：{action_result.get('error', '未知错误')}"
                
        self.state.add_thought_record("observation", result_str)
        
        return result_str
        
    async def generate_final_answer(
        self, 
        original_query: str,
        context: str = ""
    ) -> str:
        """生成最终答案"""
        
        # 收集所有工具执行结果
        tool_results = []
        for tool_name, result in self.state.tool_results.items():
            tool_results.append(f"【{tool_name}】\n{result}")
            
        full_context = context + "\n\n" + "\n\n".join(tool_results)
        
        system_prompt = """你是一个智能助手，擅长综合信息和回答问题。

请基于用户的原始问题和工具执行结果，给出清晰、准确的回答。

回答要求：
1. 直接回答用户的问题
2. 如果执行了操作，说明操作结果
3. 如果操作失败，说明原因和解决方案
4. 保持回答简洁、有条理

格式建议：
- 使用列表展示多项目
- 使用代码块展示代码或输出
- 重要信息加粗"""
        
        answer = await self.llm.generate_with_history(
            query=f"用户问题：{original_query}\n\n工具执行结果：\n{full_context}",
            context="",
            chat_history="",
            system_prompt=system_prompt
        )
        
        return answer
```

### 4. API 路由扩展

```python
# backend/api/modes.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from mode_router import ModeRouter, Mode
from openclaw_agent import OpenClawAgent
from agentic_rag_engine import AgenticRAGAgent
from services.llm_providers import LLMProviderFactory

router = APIRouter()
mode_router = ModeRouter()

class ModeSwitchRequest(BaseModel):
    mode: str  # "openclaw" or "rag"
    
class ModeConfigRequest(BaseModel):
    enable_dangerous_mode: bool = False
    allowed_directories: list = None

@router.post("/mode/switch")
async def switch_mode(request: ModeSwitchRequest):
    """切换模式"""
    try:
        mode = Mode(request.mode)
        success = mode_router.switch_mode(mode)
        
        if success:
            return {
                "success": True,
                "message": f"已切换到 {mode.value} 模式",
                "mode": mode.value
            }
        else:
            raise HTTPException(status_code=400, detail="无效的模式")
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的模式")

@router.get("/mode/current")
async def get_current_mode():
    """获取当前模式"""
    config = mode_router.get_current_config()
    return {
        "mode": config.mode.value,
        "enable_tools": config.enable_tools,
        "enable_file_system": config.enable_file_system,
        "enable_command_execution": config.enable_command_execution,
        "dangerous_mode": config.dangerous_mode
    }

@router.post("/mode/config")
async def configure_mode(request: ModeConfigRequest):
    """配置当前模式"""
    if request.enable_dangerous_mode:
        success = mode_router.enable_dangerous_mode(True)
        if success:
            return {
                "success": True,
                "message": "危险模式已启用"
            }
        else:
            raise HTTPException(status_code=400, detail="危险模式只能在 OpenClaw 模式下启用")
    else:
        mode_router.enable_dangerous_mode(False)
        return {
            "success": True,
            "message": "危险模式已禁用"
        }

@router.post("/openclaw/query")
async def openclaw_query(
    query: str,
    dangerous_mode: bool = False
):
    """OpenClaw 模式查询"""
    if mode_router.current_mode != Mode.OPENCLAW:
        raise HTTPException(status_code=400, detail="当前不是 OpenClaw 模式")
        
    # 创建 Agent
    provider = LLMProviderFactory.get_provider("openai")
    agent = OpenClawAgent(provider, dangerous_mode=dangerous_mode)
    
    # 执行推理
    thought = await agent.think(query)
    action_result = await agent.act(thought)
    observation = await agent.observe(action_result.get("result"))
    answer = await agent.generate_final_answer(query)
    
    return {
        "answer": answer,
        "thought_process": agent.get_thought_process(),
        "tool_results": agent.state.tool_results
    }

@router.post("/rag/query")
async def rag_query(
    query: str,
    session_id: Optional[str] = None
):
    """RAG 模式查询"""
    if mode_router.current_mode != Mode.RAG:
        raise HTTPException(status_code=400, detail="当前不是 RAG 模式")
        
    # 实现 RAG 查询逻辑
    # ... (复用现有的 RAG 逻辑)
```

---

## 📋 实施计划

### 第一阶段：基础架构（1-2天）
1. ✅ 创建模式路由系统
2. ✅ 实现模式切换 API
3. ✅ 创建模式切换按钮组件
4. ✅ 基础界面布局

### 第二阶段：OpenClaw 模式（2-3天）
1. ✅ 实现系统工具集
2. ✅ 创建 OpenClaw Agent
3. ✅ 构建工具面板 UI
4. ✅ 实现危险操作确认机制

### 第三阶段：RAG 模式（1-2天）
1. ✅ 文档管理面板
2. ✅ 检索设置面板
3. ✅ 来源展示组件
4. ✅ 文本块查看器

### 第四阶段：整合和优化（1-2天）
1. ✅ 两种模式的平滑切换
2. ✅ 会话状态管理
3. ✅ 错误处理和提示
4. ✅ 响应式设计优化

---

## 🎯 关键功能点

### 1. 安全隔离
- **RAG 模式**：完全隔离，无法访问文件系统
- **OpenClaw 模式**：受限访问，可配置允许目录
- **危险模式**：需要二次确认

### 2. 工具权限
```python
# RAG 模式可用工具
RAG_TOOLS = ["vector_search", "keyword_search", "answer_grader"]

# OpenClaw 模式可用工具
OPENCLAW_TOOLS = RAG_TOOLS + [
    "read_file", "write_file", "list_directory",
    "search_files", "run_command", "get_system_info"
]
```

### 3. 可爱切换按钮特性
- 🎨 渐变背景
- ✨ 粒子动画
- 🔄 平滑过渡
- 💫 弹性动效
- 📝 模式说明提示

---

## 🚀 使用流程

### 1. 启动应用
- 默认进入 RAG 模式
- 显示模式切换按钮

### 2. RAG 模式使用
- 上传文档
- 基于文档提问
- 查看来源和检索结果

### 3. 切换到 OpenClaw 模式
- 点击可爱切换按钮
- 按钮动画切换
- 界面平滑过渡

### 4. OpenClaw 模式使用
- 直接对话
- 查看可用工具
- 执行系统操作
- 如需危险操作，启用危险模式

### 5. 切换回 RAG 模式
- 再次点击切换按钮
- 恢复文档问答功能

---

## 📦 依赖项

```txt
# 新增依赖
psutil==5.9.8  # 系统信息
httpx==0.26.0  # HTTP 客户端
```

---

## ⚠️ 注意事项

1. **安全第一**：OpenClaw 模式的危险操作必须有确认机制
2. **路径限制**：文件操作只能在允许的目录下进行
3. **超时控制**：命令执行需要设置超时
4. **错误处理**：所有操作都需要完善的错误处理
5. **用户体验**：切换动画要流畅，说明要清晰

---

这个方案是否满足你的需求？我们可以根据你的具体要求进行调整和优化！ 🎉
