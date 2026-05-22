<template>
  <div class="app">
    <div class="container">
      <header class="header">
        <h1>Nexus</h1>
        <p>智能文档问答系统 - 支持多AI模型</p>

        <div class="mode-selector">
          <ModeToggle 
            :current-mode="currentMode"
            @mode-change="switchMode"
          />
        </div>

        <div class="header-actions">
          <button class="theme-toggle-btn" @click="toggleTheme" :title="isDarkMode ? '切换到浅色模式' : '切换到深色模式'">
            {{ isDarkMode ? '🌙' : '☀️' }}
          </button>
          <button 
            class="task-btn"
            @click="showTaskModal = true"
            title="定时任务"
          >
            ⏰
          </button>
        </div>
      </header>

      <div class="main-content">
        <aside class="sidebar">
          <button class="new-chat-btn" @click="createNewSession">
            + 新建对话
          </button>

          <button
            v-if="currentMode === 'rag'"
            class="category-manage-btn"
            @click="showCategoryModal = true"
            title="管理文档分类"
          >
            📁 文档分类
          </button>

          <div v-if="currentMode === 'rag' && categories.length > 0" class="category-filter">
            <select v-model="queryCategoryId" class="category-select" @change="onCategoryChange">
              <option :value="null">所有分类</option>
              <option v-for="cat in categories" :key="cat.id" :value="cat.id">
                {{ cat.name }} ({{ cat.document_count }})
              </option>
            </select>
          </div>

          <button
            v-if="sessions.length > 0"
            class="clear-all-sessions-btn"
            @click="clearAllSessions"
            title="删除所有对话"
          >
            清空所有对话
          </button>

          <div class="sessions-list">
            <div v-if="sessions.length === 0" class="empty-state">
              <p>暂无对话记录</p>
            </div>

            <div
              v-for="session in sessions"
              :key="session.id"
              :class="['session-item', { active: session.id === currentSessionId }]"
              @click="switchSession(session.id)"
            >
              <div class="session-header">
                <span class="session-title">{{ session.title }}</span>
                <button class="delete-btn" @click.stop="deleteSession(session.id)">×</button>
              </div>
              <div class="session-meta">{{ session.message_count }}条消息</div>

              <div v-if="session.id === currentSessionId && currentMessages.length > 0" class="session-messages-preview">
                <div
                  v-for="(msg, idx) in currentMessages.slice(0, 3)"
                  :key="idx"
                  class="message-preview"
                  :class="msg.type"
                >
                  <span class="preview-label">{{ msg.type === 'user' ? 'Q' : 'A' }}:</span>
                  <span class="preview-text">{{ msg.content.substring(0, 40) }}...</span>
                </div>
                <div v-if="currentMessages.length > 3" class="more-messages">
                  还有 {{ currentMessages.length - 3 }} 条对话
                </div>
              </div>
            </div>
          </div>
        </aside>

        <section class="chat-section">
          <div class="chat-header">
            <div class="header-left">
              <h2>{{ currentSessionTitle }}</h2>
              <span v-if="currentSessionId && currentMessages.length > 0" class="context-indicator">
                上下文记忆: {{ currentMessages.length }} 轮
              </span>
            </div>
            <div class="header-actions">
              <button
                class="docs-toggle-btn"
                @click="showDocumentsModal = !showDocumentsModal"
                :class="{ active: showDocumentsModal }"
                title="查看已上传文档"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                  <polyline points="14 2 14 8 20 8"/>
                  <line x1="16" y1="13" x2="8" y2="13"/>
                  <line x1="16" y1="17" x2="8" y2="17"/>
                  <polyline points="10 9 9 9 8 9"/>
                </svg>
                <span v-if="documents.length > 0" class="docs-count">{{ documents.length }}</span>
              </button>
              <button
                v-if="currentSessionId && currentMessages.length > 0"
                class="clear-context-btn"
                @click="clearCurrentContext"
                title="清空当前对话上下文"
              >
                清空上下文
              </button>
            </div>
          </div>

          <div class="chat-messages" ref="chatMessages">
            <div v-if="currentMessages.length === 0" class="empty-state">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
              </svg>
              <h3>开始对话</h3>
              <p>上传文档后，向AI提问试试</p>
            </div>

            <div v-for="(message, index) in currentMessages" :key="index" :class="['message', message.type]">
              <div class="message-header">
                <span class="message-role">{{ message.type === 'user' ? '你' : 'AI' }}</span>
                <span class="message-time" v-if="message.timestamp">{{ formatTime(message.timestamp) }}</span>
                <span v-if="message.thought_process && message.thought_process.length > 0" class="thought-badge">
                  💭 {{ message.thought_process.length }}步推理
                </span>
              </div>
              
              <div v-if="message.thought_process && showThoughtProcess && message.thought_process.length > 0" class="thought-process">
                <div class="thought-header">🧠 思考过程</div>
                <div v-for="(thought, tIdx) in message.thought_process" :key="tIdx" class="thought-step">
                  <div class="thought-step-header">
                    <span class="step-number">步骤{{ thought.step }}</span>
                    <span :class="['step-type', thought.type]">{{ getThoughtTypeLabel(thought.type) }}</span>
                  </div>
                  <div class="thought-content">{{ thought.content }}</div>
                  <div v-if="thought.tool" class="thought-tool">🔧 工具: {{ thought.tool }}</div>
                  <div v-if="thought.result" class="thought-result">{{ truncate(thought.result, 150) }}</div>
                </div>
              </div>
              
              <div class="message-content">
                <div v-if="message.loading" class="loading">
                  <div class="spinner dark"></div>
                  <span>正在思考...</span>
                </div>
                <span v-else>{{ message.content }}</span>
              </div>
              <div v-if="message.sources && message.sources.length > 0" class="message sources">
                <span class="sources-label">来源:</span>
                <span v-for="source in message.sources" :key="source" class="source-tag">{{ source }}</span>
              </div>
              <div v-if="message.type === 'bot' && !message.loading" class="message-feedback">
                <button class="feedback-btn" @click="giveThumbsUp(message)" title="好">👍</button>
                <button class="feedback-btn" @click="giveThumbsDown(message)" title="不好">👎</button>
                <span v-if="message.feedback_given" class="feedback-given">已反馈</span>
              </div>
              <div v-if="message.validation && currentMode !== 'rag'" class="validation-info">
                <div v-if="message.validation.grade_result" class="grade-badge">
                  质量: {{ message.validation.grade_result.quality }}
                  ({{ (message.validation.grade_result.score * 100).toFixed(0) }}%)
                </div>
                <div v-if="message.validation.hallucination_result && message.validation.hallucination_result.has_hallucination" class="hallucination-warning">
                  ⚠️ 检测到可能的虚假信息
                </div>
                <div v-if="message.validation.was_corrected" class="correction-notice">
                  ✨ 已自动修正
                </div>
              </div>
            </div>
          </div>

          <div class="chat-input">
            <div v-if="pastedImages.length > 0" class="pasted-images-preview">
              <div v-for="(img, idx) in pastedImages" :key="idx" class="pasted-image-item">
                <img :src="img.preview" alt="粘贴的图片" />
                <button class="remove-pasted-image" @click="removePastedImage(idx)">×</button>
              </div>
            </div>
            
            <div class="input-row">
              <input
                type="text"
                v-model="query"
                placeholder="输入您的问题，或直接粘贴图片..."
                @keyup.enter="sendMessage"
                @paste="handlePaste"
                :disabled="isLoading"
                ref="chatInput"
              />
              <div class="input-actions">
                <button 
                  class="tool-btn voice-btn"
                  @mousedown="startVoiceRecording"
                  @mouseup="stopVoiceRecording"
                  @mouseleave="stopVoiceRecording"
                  :class="{ recording: isRecording }"
                  title="语音输入"
                >
                  {{ isRecording ? '🔴' : '🎤' }}
                </button>
                <select v-model="selectedProvider" @change="onProviderChange" class="provider-select">
                  <option v-for="p in providers" :key="p.name" :value="p.name">
                    {{ p.display_name }}
                  </option>
                </select>
                <select v-model="selectedModel" @change="handleModelChange" :disabled="!selectedProvider" class="model-select">
                  <option v-for="m in formattedModels" :key="m.value" :value="m.value">
                    {{ m.display }}
                  </option>
                </select>
                <button class="settings-btn" @click="showSettingsModal = true" title="API 设置">
                  ⚙️
                </button>
                <button class="send-btn" @click="sendMessage" :disabled="(!query.trim() && pastedImages.length === 0) || isLoading">
                  <span v-if="isLoading" class="loading">
                    <div class="spinner"></div>
                  </span>
                  <span v-else>{{ currentMode !== 'rag' ? '🚀' : '➤' }}</span>
                </button>
              </div>
            </div>
          </div>
        </section>

        <div v-if="showDocumentsModal" class="modal-overlay" @click="showDocumentsModal = false">
          <div class="documents-modal" @click.stop>
            <div class="modal-header">
              <h3>已上传文档</h3>
              <button class="modal-close-btn" @click="showDocumentsModal = false">×</button>
            </div>
            <div class="modal-content">
              <div v-if="documents.length === 0" class="empty-state small">
                <p>暂无文档，点击下方按钮上传</p>
              </div>
              <div v-else>
                <div class="document-search-box">
                  <input
                    type="text"
                    v-model="documentSearch"
                    placeholder="搜索文档..."
                  />
                  <span v-if="documentSearch" class="search-clear" @click="documentSearch = ''">×</span>
                </div>
                <div v-if="filteredDocuments.length === 0" class="empty-state small">
                  <p>没有找到匹配的文档</p>
                </div>
                <div v-else class="documents-grid">
                  <div v-for="doc in filteredDocuments" :key="doc" class="document-card">
                    <div class="document-icon">
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                        <polyline points="14 2 14 8 20 8"/>
                        <line x1="16" y1="13" x2="8" y2="13"/>
                        <line x1="16" y1="17" x2="8" y2="17"/>
                        <polyline points="10 9 9 9 8 9"/>
                      </svg>
                    </div>
                    <div class="document-info">
                      <span class="document-title">{{ doc }}</span>
                      <span class="document-actions">
                        <button class="doc-action-btn" @click="deleteDocument(doc)" title="删除文档">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M3 6h18"/>
                            <path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/>
                            <path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/>
                          </svg>
                        </button>
                      </span>
                    </div>
                  </div>
                </div>
                <div v-if="documentSearch && filteredDocuments.length > 0" class="search-result-count">
                  显示 {{ filteredDocuments.length }} / {{ documents.length }} 个文档
                </div>
              </div>
            </div>
            <div class="modal-footer">
              <input
                type="file"
                id="modal-file-input"
                ref="modalFileInput"
                @change="handleFileUpload"
                multiple
                accept=".pdf,.docx,.txt,.png,.jpg,.jpeg"
                style="display: none;"
              />
              <div v-if="uploadProgress" class="upload-progress">
                <div class="spinner"></div>
                <span>{{ uploadProgress }}</span>
              </div>
              <button class="upload-btn" @click="$refs.modalFileInput.click()" :disabled="isLoading">
                + 上传文档
              </button>
              <button class="cancel-btn" @click="showDocumentsModal = false">关闭</button>
            </div>
          </div>
        </div>

        <div v-if="showConfirmModal" class="modal-overlay" @click="handleConfirmCancel">
          <div class="confirm-modal" @click.stop>
            <div class="confirm-icon">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/>
                <path d="M8 15s1.5-2 4-2 4 2 4 2"/>
                <path d="M9 9h.01"/>
                <path d="M15 9h.01"/>
              </svg>
            </div>
            <div class="confirm-message">{{ confirmMessage }}</div>
            <div class="confirm-actions">
              <button class="confirm-btn cancel" @click="handleConfirmCancel">取消</button>
              <button class="confirm-btn ok" @click="handleConfirmOk">确定</button>
            </div>
          </div>
        </div>

        <div v-if="showCategoryModal" class="modal-overlay" @click="showCategoryModal = false">
          <div class="category-modal" @click.stop>
            <div class="modal-header">
              <h3>📁 文档分类管理</h3>
              <button class="modal-close-btn" @click="showCategoryModal = false">×</button>
            </div>
            <div class="modal-content">
              <div class="category-create-section">
                <h4>{{ editingCategory ? '编辑分类' : '创建新分类' }}</h4>
                <div class="form-group">
                  <label>分类名称 *</label>
                  <input
                    type="text"
                    v-model="categoryForm.name"
                    placeholder="例如：技术文档"
                  />
                </div>
                <div class="form-group">
                  <label>分类描述</label>
                  <input
                    type="text"
                    v-model="categoryForm.description"
                    placeholder="例如：代码和技术文档"
                  />
                </div>
                <div class="form-group">
                  <label>关键词（用逗号分隔）</label>
                  <input
                    type="text"
                    v-model="categoryForm.keywords"
                    placeholder="例如：Python, Java, API"
                  />
                </div>
                <div class="form-actions">
                  <button
                    v-if="editingCategory"
                    class="save-btn"
                    @click="updateCategory(editingCategory)"
                  >
                    保存修改
                  </button>
                  <button
                    v-else
                    class="save-btn"
                    @click="createCategory"
                  >
                    创建分类
                  </button>
                  <button
                    v-if="editingCategory"
                    class="cancel-edit-btn"
                    @click="editingCategory = null; categoryForm = { name: '', description: '', keywords: '' }"
                  >
                    取消编辑
                  </button>
                </div>
              </div>

              <div class="category-list-section">
                <h4>已创建的分类</h4>
                <div v-if="categories.length === 0" class="empty-state small">
                  <p>暂无分类</p>
                </div>
                <div v-else class="category-list">
                  <div
                    v-for="cat in categories"
                    :key="cat.id"
                    class="category-item"
                  >
                    <div class="category-info">
                      <div class="category-name">
                        📂 {{ cat.name }}
                        <span v-if="cat.description" class="category-desc">{{ cat.description }}</span>
                      </div>
                      <div class="category-keywords">
                        <span v-for="kw in cat.keywords" :key="kw" class="keyword-tag">{{ kw }}</span>
                      </div>
                      <div class="category-count">
                        {{ cat.document_count }} 个文档
                      </div>
                    </div>
                    <div class="category-actions">
                      <button class="edit-btn" @click="editCategory(cat)" title="编辑">
                        ✏️
                      </button>
                      <button class="delete-btn" @click="deleteCategory(cat.id)" title="删除">
                        🗑️
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              <div class="upload-with-category-section">
                <h4>上传文档到指定分类</h4>
                <select v-model="uploadCategoryId" class="category-select">
                  <option :value="null">不指定分类</option>
                  <option v-for="cat in categories" :key="cat.id" :value="cat.id">
                    {{ cat.name }}
                  </option>
                </select>
                <p style="font-size: 12px; color: #666; margin-top: 8px;">
                  在文档管理中上传文档时，将使用此分类
                </p>
              </div>
            </div>
          </div>
        </div>

        <div v-if="showSettingsModal" class="modal-overlay" @click="showSettingsModal = false">
          <div class="settings-modal" @click.stop>
            <div class="modal-header">
              <h3>API 设置</h3>
              <button class="modal-close-btn" @click="showSettingsModal = false">×</button>
            </div>
            <div class="settings-content">
              <div class="settings-tabs">
                <button 
                  :class="['settings-tab', { active: settingsMode === 'quick' }]"
                  @click="settingsMode = 'quick'"
                >
                  ⚡ 快速配置
                </button>
                <button 
                  v-for="provider in providers" 
                  :key="provider.name"
                  :class="['settings-tab', { active: settingsMode === 'provider' && settingsProvider === provider.name }]"
                  @click="settingsMode = 'provider'; selectSettingsProvider(provider.name)"
                >
                  {{ provider.display_name }}
                </button>
              </div>

              <div v-if="settingsMode === 'quick'" class="settings-form">
                <div class="quick-config-section">
                  <h4>⚡ 快速配置 - 输入API Key即可使用</h4>
                  <p style="color: #666; font-size: 13px; margin-bottom: 15px;">选择或输入模型，直接使用，无需复杂配置</p>
                  
                  <div class="form-group">
                    <label>选择API提供商</label>
                    <select v-model="quickProvider" class="quick-select">
                      <option value="openai">OpenAI</option>
                      <option value="deepseek">DeepSeek</option>
                      <option value="qwen">阿里千问</option>
                      <option value="zhipu">智谱AI</option>
                      <option value="kimi">Kimi</option>
                      <option value="yiwan">零一万物</option>
                      <option value="anthropic">Anthropic Claude</option>
                      <option value="google">Google Gemini</option>
                      <option value="minimax">Minimax</option>
                      <option value="doubao">百度文心</option>
                      <option value="spark">讯飞星火</option>
                    </select>
                  </div>

                  <div class="form-group">
                    <label>API Key</label>
                    <input 
                      type="password" 
                      v-model="quickApiKey" 
                      placeholder="请输入API Key"
                      class="quick-input"
                    />
                  </div>

                  <div v-if="quickAdditionalFields && quickAdditionalFields.length > 0" class="additional-fields">
                    <div v-for="field in quickAdditionalFields" :key="field.name" class="form-group">
                      <label>
                        {{ field.label }}
                        <span v-if="field.name === 'group_id'" style="color: #888; font-size: 12px;"> (最多64字符)</span>
                        <span v-if="field.name === 'secret_key' || field.name === 'app_id' || field.name === 'api_secret'" style="color: #888; font-size: 12px;"> (最多256字符)</span>
                      </label>
                      <input 
                        :type="field.type === 'password' ? 'password' : 'text'" 
                        v-model="quickAdditionalFieldValues[field.name]" 
                        :placeholder="`请输入${field.label}`"
                        :maxlength="field.name === 'group_id' ? 64 : (field.name === 'secret_key' || field.name === 'app_id' || field.name === 'api_secret' ? 256 : 512)"
                        class="quick-input"
                      />
                    </div>
                  </div>

                  <div class="form-group">
                    <label>模型名称</label>
                    <input 
                      type="text" 
                      v-model="quickModel" 
                      :placeholder="quickModelPlaceholder"
                      class="quick-input"
                    />
                    <small style="color: #888; font-size: 12px;">例如: gpt-4o, deepseek-chat, glm-4-flash</small>
                  </div>

                  <button class="save-btn" @click="doQuickConfig" :disabled="!quickApiKey || !quickModel">
                    🚀 开始使用
                  </button>
                </div>
              </div>

              <div v-if="settingsMode === 'provider' && settingsProvider" class="settings-form">
                <div class="config-status" :class="{ configured: isProviderConfigured(settingsProvider) }">
                  {{ isProviderConfigured(settingsProvider) ? '✓ 已配置' : '⚠️ 未配置' }}
                </div>

                <div class="form-group">
                  <label>{{ currentProviderConfig?.api_key_label || 'API Key' }}</label>
                  <input 
                    type="password" 
                    v-model="currentProviderSettings.api_key" 
                    :placeholder="`请输入 ${currentProviderConfig?.api_key_label || 'API Key'}`"
                  />
                </div>

                <div v-if="currentProviderConfig?.additional_fields" class="additional-fields">
                  <div v-for="field in currentProviderConfig.additional_fields" :key="field.name" class="form-group">
                    <label>
                      {{ field.label }}
                      <span v-if="field.name === 'group_id'" style="color: #888; font-size: 12px;"> (最多64字符)</span>
                      <span v-if="field.name === 'secret_key' || field.name === 'app_id' || field.name === 'api_secret'" style="color: #888; font-size: 12px;"> (最多256字符)</span>
                    </label>
                    <input 
                      type="text" 
                      v-model="currentProviderSettings[field.name]" 
                      :placeholder="`请输入 ${field.label}`"
                      :maxlength="field.name === 'group_id' ? 64 : (field.name === 'secret_key' || field.name === 'app_id' || field.name === 'api_secret' ? 256 : 512)"
                    />
                  </div>
                </div>

                <div class="form-group">
                  <label>自定义模型名称（可选）</label>
                  <input 
                    type="text" 
                    v-model="currentProviderSettings.custom_model" 
                    :placeholder="`例如: ${currentProviderConfig?.models?.[0] || 'gpt-4'}`"
                  />
                  <small style="color: #888; font-size: 12px;">如果不填，将使用默认模型</small>
                </div>

                <div class="form-actions">
                  <button class="save-btn" @click="saveProviderSettings">保存设置</button>
                  <button class="clear-btn" @click="clearProviderSettings" v-if="isProviderConfigured(settingsProvider)">清除配置</button>
                </div>
                
                <div style="margin-top: 20px; padding-top: 15px; border-top: 1px solid #ddd;">
                  <button class="env-config-btn" @click="loadFromEnv">📥 一键配置（从.env加载）</button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <TaskManager 
        v-if="showTaskModal"
        @close="showTaskModal = false"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import axios from 'axios'
import ModeToggle from './components/ModeToggle.vue'
import TaskManager from './components/TaskManager.vue'

const API_BASE_URL = 'http://127.0.0.1:8000/api'

const documents = ref([])
const uploadProgress = ref('')
const isDarkMode = ref(false)
const documentSearch = ref('')
const sessions = ref([])
const searchHistory = ref([])
const query = ref('')
const isLoading = ref(false)
const notification = ref(null)
const chatMessages = ref(null)
const fileInput = ref(null)
const currentSessionId = ref(null)
const currentMode = ref('rag')
const rightTab = ref('documents')
const showDocumentsModal = ref(false)
const showConfirmModal = ref(false)
const confirmMessage = ref('')
const confirmCallback = ref(null)
const showThoughtProcess = ref(true)
const messages = ref({
  'rag': [],
  'openclaw': []
})
const currentMessages = computed(() => messages.value[currentMode.value] || [])
const getCurrentMessages = () => {
  if (!messages.value[currentMode.value]) {
    messages.value[currentMode.value] = []
  }
  return messages.value[currentMode.value]
}
const dangerousMode = ref(false)

const showSettingsModal = ref(false)
const settingsMode = ref('quick')
const settingsProvider = ref('')
const currentProviderSettings = ref({})
const providerConfigs = ref({})

const quickProvider = ref('openai')
const quickApiKey = ref('')

const categories = ref([])
const selectedCategory = ref(null)
const showCategoryModal = ref(false)
const editingCategory = ref(null)
const categoryForm = ref({ name: '', description: '', keywords: '' })
const uploadCategoryId = ref(null)
const queryCategoryId = ref(null)
const matchedCategories = ref([])
const quickModel = ref('')

const showTaskModal = ref(false)

const pastedImages = ref([])
const isRecording = ref(false)
const recordingMediaRecorder = ref(null)
const recordingAudioChunks = ref([])

const quickModelPlaceholders = {
  openai: 'gpt-4o, gpt-4-turbo, gpt-3.5-turbo',
  deepseek: 'deepseek-chat, deepseek-coder',
  qwen: 'qwen-turbo, qwen-plus, qwen-max',
  zhipu: 'glm-4-flash, glm-4-plus, glm-4',
  kimi: 'moonshot-v1-8k, moonshot-v1-32k',
  yiwan: 'yi-large, yi-medium',
  anthropic: 'claude-3-5-sonnet-20241022, claude-3-haiku-20240307',
  google: 'gemini-1.5-pro, gemini-1.5-flash',
  minimax: 'MiniMax-M2.7, MiniMax-M2.5',
  doubao: 'doubao-pro-32k, doubao-lite-32k',
  spark: 'generalv3.5, generalv3'
}

const quickModelPlaceholder = computed(() => quickModelPlaceholders[quickProvider.value] || '输入模型名称')

const quickAdditionalFields = computed(() => {
  const providerConfig = providerConfigs.value[quickProvider.value]
  return providerConfig?.additional_fields || []
})

const quickAdditionalFieldValues = ref({})

const providers = ref([])
const availableModels = ref([])
const selectedProvider = ref('')
const selectedModel = ref('')

const currentModelDisplay = computed(() => {
  return selectedProvider.value && selectedModel.value
    ? `${selectedProvider.value.toUpperCase()} - ${selectedModel.value}`
    : '未选择模型'
})

const currentSessionTitle = computed(() => {
  if (!currentSessionId.value) return currentMode.value === 'rag' ? '文档问答' : 'AI助手'
  const current = sessions.value.find(s => s.id === currentSessionId.value)
  return current ? current.title : (currentMode.value === 'rag' ? '文档问答' : 'AI助手')
})

const currentProviderConfig = computed(() => {
  if (!settingsProvider.value || !providerConfigs.value[settingsProvider.value]) {
    return null
  }
  return providerConfigs.value[settingsProvider.value]
})

const isProviderConfigured = (provider) => {
  return providerConfigs.value[provider]?.is_configured || false
}

const filteredDocuments = computed(() => {
  if (!documentSearch.value.trim()) {
    return documents.value
  }
  const searchTerm = documentSearch.value.toLowerCase()
  return documents.value.filter(doc =>
    doc.toLowerCase().includes(searchTerm)
  )
})

const axiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000
})

const showNotification = (text, type = 'success') => {
  notification.value = { text, type }
  setTimeout(() => {
    notification.value = null
  }, 3000)
}

const confirmDelete = (message, callback) => {
  confirmMessage.value = message
  confirmCallback.value = callback
  showConfirmModal.value = true
}

const handleConfirmOk = () => {
  showConfirmModal.value = false
  if (confirmCallback.value) {
    confirmCallback.value()
    confirmCallback.value = null
  }
}

const handleConfirmCancel = () => {
  showConfirmModal.value = false
  confirmCallback.value = null
}

const toggleTheme = () => {
  isDarkMode.value = !isDarkMode.value
  document.body.classList.toggle('dark-mode', isDarkMode.value)
  localStorage.setItem('darkMode', isDarkMode.value ? 'true' : 'false')
}

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  return date.toLocaleString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

const getThoughtTypeLabel = (type) => {
  const labels = {
    'thought': '💭 思考',
    'action': '⚡ 行动',
    'observation': '👁️ 观察'
  }
  return labels[type] || type
}

const truncate = (str, length) => {
  if (!str) return ''
  return str.length > length ? str.substring(0, length) + '...' : str
}

const handleImageResponse = (data) => {
  if (data.success && data.answer) {
    query.value = ''
    const botMessage = {
      type: 'bot',
      content: data.answer,
      loading: false,
      sources: [],
      timestamp: new Date().toISOString(),
      isImageResponse: true
    }
    currentMessages.value.push(botMessage)
    showNotification('图片理解完成！', 'success')
  } else {
    showNotification(data.error || '图片理解失败', 'error')
  }
}

const handleVoiceRecognized = (text) => {
  query.value = text
  showNotification('语音识别成功，可以发送消息了', 'success')
}

const handlePaste = async (event) => {
  const items = event.clipboardData?.items
  if (!items) return

  for (const item of items) {
    if (item.type.startsWith('image/')) {
      event.preventDefault()
      const file = item.getAsFile()
      if (file) {
        const preview = URL.createObjectURL(file)
        pastedImages.value.push({
          file: file,
          preview: preview,
          name: `image_${Date.now()}.png`
        })
        showNotification('图片已粘贴，可以发送了', 'success')
      }
    }
  }
}

const removePastedImage = (index) => {
  const image = pastedImages.value[index]
  if (image && image.preview) {
    URL.revokeObjectURL(image.preview)
  }
  pastedImages.value.splice(index, 1)
}

const startVoiceRecording = async () => {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    recordingMediaRecorder.value = new MediaRecorder(stream)
    recordingAudioChunks.value = []

    recordingMediaRecorder.value.ondataavailable = (e) => {
      recordingAudioChunks.value.push(e.data)
    }

    recordingMediaRecorder.value.onstop = async () => {
      stream.getTracks().forEach(track => track.stop())
      await sendVoiceToServer()
    }

    recordingMediaRecorder.value.start()
    isRecording.value = true
  } catch (error) {
    console.error('无法访问麦克风:', error)
    showNotification('无法访问麦克风，请检查权限设置', 'error')
  }
}

const stopVoiceRecording = async () => {
  if (recordingMediaRecorder.value && isRecording.value) {
    recordingMediaRecorder.value.stop()
    isRecording.value = false
  }
}

const sendVoiceToServer = async () => {
  if (recordingAudioChunks.value.length === 0) return

  const audioBlob = new Blob(recordingAudioChunks.value, { type: 'audio/webm' })

  try {
    const formData = new FormData()
    formData.append('audio', audioBlob, 'recording.webm')

    const response = await fetch('http://127.0.0.1:8000/api/speech/recognize', {
      method: 'POST',
      body: formData
    })

    const data = await response.json()

    if (data.success) {
      query.value = data.text
      showNotification('语音识别成功，可以发送消息了', 'success')
    } else {
      showNotification(data.error || '语音识别失败', 'error')
    }
  } catch (error) {
    console.error('语音识别失败:', error)
    showNotification('语音识别服务不可用，请确保后端服务已启动', 'error')
  }
}

const fetchCurrentMode = async () => {
  try {
    const response = await axiosInstance.get('/mode/current')
    currentMode.value = response.data.mode
    dangerousMode.value = response.data.dangerous_mode
  } catch (error) {
    console.error('获取当前模式失败:', error)
  }
}

const switchMode = async (newMode) => {
  const oldMode = currentMode.value
  
  try {
    const response = await axiosInstance.post('/mode/switch', { mode: newMode })
    if (response.data.success) {
      if (oldMode) {
        messages.value[oldMode] = [...getCurrentMessages()]
      }
      
      currentMode.value = newMode
      currentSessionId.value = null
      
      if (messages.value[newMode] && messages.value[newMode].length > 0) {
        // 有保存的记录，无需操作
      } else {
        messages.value[newMode] = []
      }
      
      await fetchSessions()
      showNotification(`已切换到${newMode === 'rag' ? '文档问答' : 'AI助手'}模式`, 'success')
    } else {
      currentMode.value = oldMode
      showNotification('切换模式失败', 'error')
    }
  } catch (error) {
    console.error('切换模式失败:', error)
    currentMode.value = oldMode
    showNotification('切换模式失败: ' + (error.response?.data?.detail || error.message), 'error')
  }
}

const fetchDocuments = async () => {
  try {
    const response = await axiosInstance.get('/documents')
    documents.value = response.data.documents
  } catch (error) {
    console.error('获取文档列表失败:', error)
  }
}

const fetchSessions = async () => {
  try {
    const response = await axiosInstance.get('/sessions', {
      params: { mode: currentMode.value }
    })
    sessions.value = response.data
  } catch (error) {
    console.error('获取会话列表失败:', error)
  }
}

const fetchSearchHistory = async () => {
  try {
    const response = await axiosInstance.get('/history')
    searchHistory.value = response.data.items
  } catch (error) {
    console.error('获取搜索历史失败:', error)
  }
}

const defaultModels = {
  openai: ['gpt-4o', 'gpt-4-turbo', 'gpt-4', 'gpt-3.5-turbo'],
  anthropic: ['claude-3-5-sonnet-20241022', 'claude-3-opus-20240229', 'claude-3-sonnet-20240229', 'claude-3-haiku-20240307'],
  google: ['gemini-1.5-pro', 'gemini-1.5-flash', 'gemini-1.0-pro'],
  deepseek: ['deepseek-chat', 'deepseek-coder'],
  qwen: ['qwen-turbo', 'qwen-plus', 'qwen-max', 'qwen-max-longcontext'],
  minimax: ['MiniMax-M2.7', 'MiniMax-M2.7-highspeed', 'MiniMax-M2.5', 'MiniMax-M2.5-highspeed', 'MiniMax-M2.1', 'MiniMax-M2'],
  doubao: ['doubao-pro-32k', 'doubao-pro', 'doubao-lite-32k', 'doubao-lite'],
  spark: ['generalv3.5', 'generalv3', 'generalv2', 'general'],
  local: ['llama3', 'mistral', 'codellama', 'qwen2.5', 'phi3'],
  zhipu: ['glm-4', 'glm-4-flash', 'glm-4-plus', 'glm-3-turbo'],
  kimi: ['moonshot-v1-8k', 'moonshot-v1-32k', 'moonshot-v1-128k'],
  yiwan: ['yi-large', 'yi-medium', 'yi-small', 'yi-large-turbo']
}

const fetchModels = async () => {
  try {
    const response = await axiosInstance.get('/models')
    providers.value = response.data.providers
    const modelInfo = await axiosInstance.get('/model')
    selectedProvider.value = modelInfo.data.provider
    selectedModel.value = modelInfo.data.model
    availableModels.value = response.data.models[selectedProvider.value] || []
  } catch (error) {
    console.error('获取模型列表失败:', error)
    let errorMsg = '获取模型列表失败: '
    if (error.code === 'ERR_NETWORK' || error.message.includes('Network')) {
      errorMsg += '无法连接到后端服务，请确保后端已启动 (python main.py)'
    } else if (error.response) {
      errorMsg += `服务器错误: ${error.response.status}`
    } else {
      errorMsg += error.message || '请检查后端服务是否启动'
    }
    showNotification(errorMsg, 'error')
    providers.value = [
      { name: 'openai', display_name: 'OpenAI' },
      { name: 'anthropic', display_name: 'Anthropic Claude' },
      { name: 'google', display_name: 'Google Gemini' },
      { name: 'deepseek', display_name: 'DeepSeek' },
      { name: 'qwen', display_name: '阿里千问' },
      { name: 'minimax', display_name: 'Minimax' },
      { name: 'doubao', display_name: '百度文心' },
      { name: 'zhipu', display_name: '智谱AI' },
      { name: 'kimi', display_name: 'Kimi' },
      { name: 'yiwan', display_name: '零一万物' }
    ]
    availableModels.value = defaultModels[selectedProvider.value] || defaultModels.openai
  }
}

const onProviderChange = async () => {
  try {
    const response = await axiosInstance.get('/models')
    availableModels.value = response.data.models[selectedProvider.value] || []
    if (availableModels.value.length > 0) {
      selectedModel.value = availableModels.value[0]
      await onModelChange()
    }
  } catch (error) {
    console.error('获取模型列表失败:', error)
    availableModels.value = defaultModels[selectedProvider.value] || defaultModels.openai
    if (availableModels.value.length > 0) {
      selectedModel.value = availableModels.value[0]
      await onModelChange()
    }
  }
}

const formattedModels = computed(() => {
  const providerDisplayName = providers.value.find(p => p.name === selectedProvider.value)?.display_name || ''
  return availableModels.value.map(model => ({
    value: model,
    display: `${providerDisplayName}: ${model}`
  }))
})

const handleModelChange = (event) => {
  selectedModel.value = event.target.value
  onModelChange()
}

const onModelChange = async () => {
  try {
    await axiosInstance.post('/model', {
      provider: selectedProvider.value,
      model: selectedModel.value
    })
  } catch (error) {
    console.error('设置模型失败:', error)
    showNotification('模型切换失败', 'error')
  }
}

const loadSessionMessages = async (sessionId) => {
  try {
    const response = await axiosInstance.get(`/sessions/${sessionId}`)
    const loadedMessages = response.data.messages.map(m => ({
      type: m.role === 'user' ? 'user' : 'bot',
      content: m.content,
      sources: m.sources || [],
      timestamp: m.timestamp
    }))

    messages.value[currentMode.value] = loadedMessages
    await scrollToBottom()
  } catch (error) {
    console.error('加载会话消息失败:', error)
  }
}

const handleFileUpload = async (event) => {
  const files = event.target.files
  if (!files || files.length === 0) return

  isLoading.value = true
  uploadProgress.value = '正在处理文档...'

  for (let i = 0; i < files.length; i++) {
    const file = files[i]
    uploadProgress.value = `正在处理 ${file.name} (${i + 1}/${files.length})...`

    const formData = new FormData()
    formData.append('file', file)

    try {
      let url = '/upload'
      if (uploadCategoryId.value) {
        url += `?category_id=${uploadCategoryId.value}`
      }
      const response = await axiosInstance.post(url, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      showNotification(response.data.message)
      await fetchDocuments()
      await fetchCategories()
    } catch (error) {
      showNotification(error.response?.data?.detail || `上传 ${file.name} 失败`, 'error')
    }
  }

  uploadProgress.value = ''
  isLoading.value = false
  fileInput.value.value = ''
}

const sendMessage = async () => {
  if ((!query.value.trim() && pastedImages.value.length === 0) || isLoading.value) return

  const userMessage = query.value.trim()
  
  if (pastedImages.value.length > 0) {
    await sendImageMessage(userMessage)
  } else {
    getCurrentMessages().push({ type: 'user', content: userMessage, loading: false, sources: [], timestamp: new Date().toISOString() })
    
    if (currentMode.value !== 'rag') {
      await sendOpenClawMessage(userMessage)
    } else {
      await sendNormalMessage(userMessage)
    }
  }
}

const sendImageMessage = async (userMessage) => {
  const botMessage = { type: 'bot', content: '', loading: true, sources: [], timestamp: null }
  getCurrentMessages().push(botMessage)
  query.value = ''
  await scrollToBottom()
  isLoading.value = true

  const formData = new FormData()
  formData.append('query', userMessage || '请描述这张图片')
  
  for (const img of pastedImages.value) {
    formData.append('images', img.file, img.name)
  }

  for (let i = 0; i < pastedImages.value.length; i++) {
    URL.revokeObjectURL(pastedImages.value[i].preview)
  }
  pastedImages.value = []

  try {
    const response = await fetch(`${API_BASE_URL}/vision/query`, {
      method: 'POST',
      body: formData
    })

    const data = await response.json()

    if (data.success) {
      botMessage.content = data.answer
      botMessage.loading = false
      botMessage.timestamp = new Date().toISOString()
      showNotification('图片理解完成！', 'success')
    } else {
      botMessage.content = data.error || '图片理解失败'
      botMessage.loading = false
      botMessage.timestamp = new Date().toISOString()
    }
  } catch (error) {
    console.error('图片理解失败:', error)
    botMessage.content = '图片理解服务不可用，请确保后端服务已启动'
    botMessage.loading = false
    botMessage.timestamp = new Date().toISOString()
  }

  isLoading.value = false
  await scrollToBottom()
}

const sendNormalMessage = async (userMessage) => {
  const botMessage = { type: 'bot', content: '', loading: true, sources: [], timestamp: null }
  getCurrentMessages().push(botMessage)
  query.value = ''
  await scrollToBottom()
  isLoading.value = true

  const maxRetries = 3
  let retries = 0

  while (retries < maxRetries) {
    try {
      const response = await fetch(`${API_BASE_URL}/query/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: userMessage,
          n_results: 10,
          session_id: currentSessionId.value,
          category_id: queryCategoryId.value
        })
      })

      const reader = response.body.getReader()
      const decoder = new TextDecoder()

      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop()

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))

              if (data.type === 'content') {
                botMessage.content += data.content
                await scrollToBottom()
              } else if (data.type === 'final') {
                botMessage.sources = data.sources || []
                botMessage.loading = false
                botMessage.timestamp = new Date().toISOString()
                currentSessionId.value = data.session_id
              } else if (data.type === 'error') {
                botMessage.content = data.content
                botMessage.loading = false
                botMessage.timestamp = new Date().toISOString()
              }
            } catch (parseError) {
              console.error('解析SSE数据失败:', parseError)
            }
          }
        }
      }

      await fetchSessions()
      await fetchSearchHistory()
      break

    } catch (error) {
      retries++

      if (retries >= maxRetries) {
        botMessage.content = `发生错误（已重试${maxRetries}次）：${error.message}`
        botMessage.loading = false
        botMessage.timestamp = new Date().toISOString()
      } else {
        showNotification(`网络不稳定，正在重试 (${retries}/${maxRetries})...`, 'warning')
        await new Promise(resolve => setTimeout(resolve, 1000 * retries))
      }
    }
  }

  isLoading.value = false
  await scrollToBottom()
}

const sendAgenticMessage = async (userMessage) => {
  const botMessage = {
    type: 'bot',
    content: '',
    loading: true,
    sources: [],
    timestamp: null,
    thought_process: []
  }
  getCurrentMessages().push(botMessage)
  query.value = ''
  await scrollToBottom()
  isLoading.value = true

  try {
    const response = await axiosInstance.post('/query/agentic', {
      query: userMessage,
      n_results: 10,
      session_id: currentSessionId.value
    })

    if (response.data.answer) {
      botMessage.content = response.data.answer
    }
    if (response.data.thought_process) {
      botMessage.thought_process = response.data.thought_process
    }
    if (response.data.validation) {
      botMessage.validation = response.data.validation
    }
    botMessage.sources = response.data.sources || []
    botMessage.loading = false
    botMessage.timestamp = new Date().toISOString()
    currentSessionId.value = response.data.session_id

    showNotification(`AI助手完成！使用了${response.data.steps_used || 0}步推理`, 'success')

    await fetchSessions()
    await fetchSearchHistory()
  } catch (error) {
    console.error('AI助手失败:', error)
    botMessage.content = `AI助手执行失败：${error.response?.data?.detail || error.message}`
    botMessage.loading = false
    botMessage.timestamp = new Date().toISOString()
  }

  isLoading.value = false
  await scrollToBottom()
}

const sendOpenClawMessage = async (userMessage) => {
  const botMessage = {
    type: 'bot',
    content: '',
    loading: true,
    sources: [],
    timestamp: null,
    thought_process: []
  }
  getCurrentMessages().push(botMessage)
  query.value = ''
  await scrollToBottom()
  isLoading.value = true

  try {
    const response = await axiosInstance.post('/openclaw/query', {
      query: userMessage,
      dangerous_mode: dangerousMode.value
    })

    if (response.data.success) {
      botMessage.content = response.data.answer || 'AI助手没有返回答案'
      
      if (response.data.thought) {
        try {
          const thoughtData = typeof response.data.thought === 'string' 
            ? JSON.parse(response.data.thought) 
            : response.data.thought
          
          botMessage.thought_process = [{
            step: 1,
            type: 'thought',
            content: thoughtData.reasoning || 'AI助手正在思考...',
            tool: thoughtData.action_type || 'none'
          }]
        } catch (e) {
          botMessage.thought_process = [{
            step: 1,
            type: 'thought',
            content: response.data.thought || 'AI助手正在思考...',
            tool: 'none'
          }]
        }
      }
      
      showNotification('AI助手回答完成', 'success')
    } else {
      botMessage.content = 'AI助手执行失败：未知错误'
    }
  } catch (error) {
    console.error('OpenClaw AI助手失败:', error)
    botMessage.content = `AI助手执行失败：${error.response?.data?.detail || error.message}`
  }

  botMessage.loading = false
  botMessage.timestamp = new Date().toISOString()
  isLoading.value = false
  await scrollToBottom()
}

const giveThumbsUp = async (message) => {
  if (message.feedback_given) return
  
  try {
    await axiosInstance.post('/agentic/feedback', {
      query: message.thought_process?.[0]?.content || '',
      answer: message.content,
      feedback_type: 'thumbs_up'
    })
    message.feedback_given = true
    showNotification('感谢您的反馈！👍', 'success')
  } catch (error) {
    console.error('反馈失败:', error)
    showNotification('反馈失败', 'error')
  }
}

const giveThumbsDown = async (message) => {
  if (message.feedback_given) return
  
  try {
    await axiosInstance.post('/agentic/feedback', {
      query: message.thought_process?.[0]?.content || '',
      answer: message.content,
      feedback_type: 'thumbs_down'
    })
    message.feedback_given = true
    showNotification('感谢您的反馈！👎', 'success')
  } catch (error) {
    console.error('反馈失败:', error)
    showNotification('反馈失败', 'error')
  }
}

const deleteDocument = async (fileName) => {
  confirmDelete(`确定要删除文档 "${fileName}" 吗？`, async () => {
    try {
      await axiosInstance.delete(`/documents/${encodeURIComponent(fileName)}`)
      await fetchDocuments()
      showNotification('文档删除成功')
    } catch (error) {
      showNotification('删除失败', 'error')
    }
  })
}

const clearAllDocuments = async () => {
  confirmDelete('确定要清空所有文档吗？', async () => {
    try {
      await axiosInstance.delete('/documents/all')
      documents.value = []
      messages.value[currentMode.value] = []
      showNotification('所有文档已清空')
    } catch (error) {
      showNotification('清空失败', 'error')
    }
  })
}

const createNewSession = async () => {
  try {
    const response = await axiosInstance.post('/sessions', {
      title: `${currentMode.value === 'rag' ? '文档问答' : 'AI助手'} ${new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })}`,
      provider: selectedProvider.value,
      model: selectedModel.value,
      mode: currentMode.value
    })

    currentSessionId.value = response.data.id
    messages.value[currentMode.value] = []
    await fetchSessions()
  } catch (error) {
    showNotification('创建会话失败', 'error')
  }
}

const switchSession = async (sessionId) => {
  if (sessionId === currentSessionId.value) return

  try {
    await axiosInstance.post('/sessions/switch', { session_id: sessionId })
    currentSessionId.value = sessionId
    await loadSessionMessages(sessionId)
  } catch (error) {
    showNotification('切换会话失败', 'error')
  }
}

const deleteSession = async (sessionId) => {
  confirmDelete('确定要删除这个会话吗？', async () => {
    try {
      await axiosInstance.delete(`/sessions/${sessionId}`)
      if (sessionId === currentSessionId.value) {
        currentSessionId.value = null
        messages.value[currentMode.value] = []
      }
      await fetchSessions()
      showNotification('会话删除成功')
    } catch (error) {
      showNotification('删除会话失败', 'error')
    }
  })
}

const clearAllSessions = async () => {
  confirmDelete('确定要删除所有对话吗？此操作不可恢复！', async () => {
    try {
      await axiosInstance.delete('/sessions/all')
      currentSessionId.value = null
      messages.value[currentMode.value] = []
      await fetchSessions()
      showNotification('所有对话已删除')
    } catch (error) {
      showNotification('删除失败', 'error')
    }
  })
}

const clearCurrentContext = async () => {
  const sessionId = currentSessionId.value
  if (!sessionId) return
  confirmDelete('确定要清空当前对话的上下文吗？', async () => {
    try {
      await axiosInstance.delete(`/sessions/${sessionId}/context`)
      messages.value[currentMode.value] = []
      showNotification('上下文已清空')
    } catch (error) {
      showNotification('清空失败', 'error')
    }
  })
}

const useHistoryItem = (item) => {
  query.value = item.query
}

const clearHistory = async () => {
  if (!confirm('确定要清空搜索历史吗？')) return

  try {
    await axiosInstance.delete('/history/all')
    searchHistory.value = []
    showNotification('搜索历史已清空')
  } catch (error) {
    showNotification('清空失败', 'error')
  }
}

const fetchProviderConfigs = async () => {
  try {
    const response = await axiosInstance.get('/api-keys')
    providerConfigs.value = response.data.configs || {}
  } catch (error) {
    console.error('Failed to fetch provider configs:', error)
  }
}

const selectSettingsProvider = async (provider) => {
  settingsProvider.value = provider
  currentProviderSettings.value = {}
  
  try {
    const response = await axiosInstance.get(`/api-keys/${provider}`)
    providerConfigs.value[provider] = response.data
    
    const savedConfig = providerConfigs.value[provider] || {}
    const loadedConfig = {}
    
    if (savedConfig.api_key && savedConfig.api_key.includes('*')) {
      loadedConfig.api_key = savedConfig.api_key
    }
    
    if (savedConfig.additional_fields) {
      for (const field of savedConfig.additional_fields) {
        const fieldName = field.name
        if (savedConfig[fieldName]) {
          loadedConfig[fieldName] = savedConfig[fieldName]
        }
      }
    }
    currentProviderSettings.value = loadedConfig
  } catch (error) {
    console.error('Failed to fetch provider config:', error)
  }
}

const fetchCategories = async () => {
  try {
    const response = await axiosInstance.get('/categories')
    categories.value = response.data || []
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  }
}

const createCategory = async () => {
  if (!categoryForm.value.name.trim()) {
    showNotification('请输入分类名称', 'error')
    return
  }

  try {
    const keywords = categoryForm.value.keywords
      .split(',')
      .map(k => k.trim())
      .filter(k => k.length > 0)

    await axiosInstance.post('/categories', {
      name: categoryForm.value.name.trim(),
      description: categoryForm.value.description.trim(),
      keywords: keywords
    })

    showNotification('分类创建成功')
    await fetchCategories()
    categoryForm.value = { name: '', description: '', keywords: '' }
    editingCategory.value = null
  } catch (error) {
    showNotification('创建分类失败', 'error')
  }
}

const updateCategory = async (categoryId) => {
  if (!categoryForm.value.name.trim()) {
    showNotification('请输入分类名称', 'error')
    return
  }

  try {
    const keywords = categoryForm.value.keywords
      .split(',')
      .map(k => k.trim())
      .filter(k => k.length > 0)

    await axiosInstance.put(`/categories/${categoryId}`, {
      name: categoryForm.value.name.trim(),
      description: categoryForm.value.description.trim(),
      keywords: keywords
    })

    showNotification('分类更新成功')
    await fetchCategories()
    categoryForm.value = { name: '', description: '', keywords: '' }
    editingCategory.value = null
  } catch (error) {
    showNotification('更新分类失败', 'error')
  }
}

const deleteCategory = async (categoryId) => {
  confirmDelete('确定要删除该分类吗？该分类下的所有文档也会被删除。', async () => {
    try {
      await axiosInstance.delete(`/categories/${categoryId}`)
      showNotification('分类删除成功')
      await fetchCategories()

      if (uploadCategoryId.value === categoryId) {
        uploadCategoryId.value = null
      }
      if (queryCategoryId.value === categoryId) {
        queryCategoryId.value = null
      }
      if (selectedCategory.value === categoryId) {
        selectedCategory.value = null
      }
    } catch (error) {
      showNotification('删除分类失败', 'error')
    }
  })
}

const editCategory = (category) => {
  editingCategory.value = category.id
  categoryForm.value = {
    name: category.name,
    description: category.description,
    keywords: category.keywords.join(', ')
  }
}

const matchCategories = async (query) => {
  if (!query.trim()) {
    matchedCategories.value = []
    return
  }

  try {
    const response = await axiosInstance.get('/categories/match', {
      params: { query: query, top_k: 3 }
    })
    matchedCategories.value = response.data || []
  } catch (error) {
    console.error('Failed to match categories:', error)
  }
}

const onCategoryChange = () => {
  if (queryCategoryId.value) {
    const cat = categories.value.find(c => c.id === queryCategoryId.value)
    if (cat) {
      showNotification(`已切换到【${cat.name}】分类`, 'success')
    }
  } else {
    showNotification('已切换到所有分类', 'success')
  }
}

const saveProviderSettings = async () => {
  if (!settingsProvider.value) return
  
  try {
    const additionalFields = {}
    const providerConfig = providerConfigs.value[settingsProvider.value]
    
    if (providerConfig?.additional_fields) {
      for (const field of providerConfig.additional_fields) {
        const fieldValue = currentProviderSettings.value[field.name]
        if (fieldValue) {
          if (field.name === 'group_id') {
            additionalFields[field.name] = fieldValue.trim().slice(0, 64)
          } else if (field.name === 'secret_key' || field.name === 'app_id' || field.name === 'api_secret') {
            additionalFields[field.name] = fieldValue.trim().slice(0, 256)
          } else {
            additionalFields[field.name] = fieldValue.trim()
          }
        }
      }
    }
    
    const apiKey = currentProviderSettings.value.api_key?.trim()
    
    await axiosInstance.post('/api-keys', {
      provider: settingsProvider.value,
      api_key: apiKey || null,
      additional_fields: Object.keys(additionalFields).length > 0 ? additionalFields : null
    })
    
    showNotification('✅ 设置保存成功')
    await fetchProviderConfigs()
  } catch (error) {
    console.error('保存设置失败:', error)
    const errorMsg = error.response?.data?.detail || '保存失败'
    showNotification(errorMsg, 'error')
  }
}

const clearProviderSettings = async () => {
  if (!settingsProvider.value) return
  
  if (!confirm('确定要清除这个提供商的配置吗？')) return
  
  try {
    await axiosInstance.delete(`/api-keys/${settingsProvider.value}`)
    currentProviderSettings.value = {}
    showNotification('配置已清除')
    await fetchProviderConfigs()
  } catch (error) {
    showNotification('清除失败', 'error')
  }
}

const doQuickConfig = async () => {
  console.log('doQuickConfig called')
  console.log('quickApiKey:', quickApiKey.value)
  console.log('quickModel:', quickModel.value)
  console.log('quickProvider:', quickProvider.value)
  
  if (!quickApiKey.value || !quickModel.value) {
    showNotification('请填写API Key和模型名称', 'error')
    return
  }
  
  try {
    isLoading.value = true
    console.log('Sending request to /quick-config')
    
    const processedAdditionalFields = {}
    for (const [key, value] of Object.entries(quickAdditionalFieldValues.value)) {
      if (value) {
        if (key === 'group_id') {
          processedAdditionalFields[key] = value.trim().slice(0, 64)
        } else if (key === 'secret_key' || key === 'app_id' || key === 'api_secret') {
          processedAdditionalFields[key] = value.trim().slice(0, 256)
        } else {
          processedAdditionalFields[key] = value.trim()
        }
      }
    }
    
    const response = await axiosInstance.post('/quick-config', {
      provider: quickProvider.value,
      api_key: quickApiKey.value.trim(),
      model: quickModel.value.trim(),
      additional_fields: Object.keys(processedAdditionalFields).length > 0 ? processedAdditionalFields : null
    })
    console.log('Response:', response.data)
    
    if (response.data.success) {
      selectedProvider.value = response.data.provider
      selectedModel.value = response.data.model
      
      showSettingsModal.value = false
      showNotification(`✅ 配置成功！正在使用 ${response.data.display_name}`)
      
      await fetchModels()
    }
  } catch (error) {
    console.error('快速配置失败:', error)
    console.error('Error response:', error.response)
    const errorMsg = error.response?.data?.detail || '配置失败，请检查API Key和模型名称'
    showNotification(errorMsg, 'error')
  } finally {
    isLoading.value = false
  }
}

const loadFromEnv = async () => {
  try {
    const response = await axiosInstance.post('/env-config')
    if (response.data.saved_count > 0) {
      showNotification(`已从.env文件加载 ${response.data.saved_count} 个API配置`)
    } else {
      showNotification('未在.env文件中找到有效的API配置，请手动填写')
    }
    await fetchProviderConfigs()
  } catch (error) {
    console.error('加载.env配置失败:', error)
    showNotification('加载失败，请确保.env文件存在且配置正确', 'error')
  }
}

const scrollToBottom = async () => {
  await nextTick()
  if (chatMessages.value) {
    chatMessages.value.scrollTop = chatMessages.value.scrollHeight
  }
}

watch(currentMessages, () => {
  scrollToBottom()
}, { deep: true })

onMounted(async () => {
  window.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
      const activeElement = document.activeElement
      if (activeElement && activeElement.tagName === 'INPUT' && activeElement.placeholder === '输入您的问题...') {
        e.preventDefault()
        sendMessage()
      }
    }
  })

  const savedDarkMode = localStorage.getItem('darkMode')
  if (savedDarkMode === 'true') {
    isDarkMode.value = true
    document.body.classList.add('dark-mode')
  }

  await fetchCurrentMode()
  await fetchModels()
  await fetchDocuments()
  await fetchSessions()
  await fetchSearchHistory()
  await fetchProviderConfigs()
  await fetchCategories()

  if (sessions.value.length > 0) {
    const sessionId = sessions.value[0].id
    currentSessionId.value = sessionId
    await loadSessionMessages(sessionId)
  }
})

watch(showSettingsModal, async (newVal) => {
  if (newVal && providers.value.length > 0 && !settingsProvider.value) {
    await selectSettingsProvider(providers.value[0].name)
  }
})
</script>

