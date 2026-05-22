# Nexus 项目功能完善计划书

## 📋 目录
1. [项目现状分析](#项目现状分析)
2. [API 配置功能完善](#api-配置功能完善)
3. [功能增强建议](#功能增强建议)
4. [实施计划](#实施计划)

---

## 📊 项目现状分析

### ✅ 已实现功能
- 多 AI 模型支持（OpenAI、DeepSeek、阿里千问等）
- 文档上传和检索（RAG 功能）
- 会话管理
- 文档分类
- 快速配置和专业配置两种模式
- 主题切换

### ⚠️ 待改进功能
- API Key 验证
- 配置管理（导入/导出）
- 使用统计
- 错误处理
- 模型推荐

---

## 🔧 API 配置功能完善

### 问题诊断

#### 1. **缺少 API 连接测试**
**现状**：用户输入 API Key 后直接保存，无法确认是否有效
**问题**：
- 无效的 API Key 导致后续请求失败
- 用户不知道是 Key 问题还是网络问题
- 失败后排查困难

**改进方案**：
```python
# backend/api/routes.py
@router.post("/api-keys/{provider}/test")
async def test_api_connection(provider: str):
    """测试 API 连接"""
    try:
        # 1. 获取配置的 API Key
        api_key = api_key_manager.get_api_key(provider)
        if not api_key:
            return {"success": False, "error": "API Key 未配置"}
        
        # 2. 创建临时客户端测试
        test_client = create_test_client(provider, api_key)
        
        # 3. 发送测试请求
        result = await test_client.test_connection()
        
        # 4. 返回测试结果
        return {
            "success": result["status"],
            "message": result.get("message", ""),
            "models": result.get("available_models", []),
            "quota": result.get("quota_info", {})
        }
    except AuthenticationError:
        return {"success": False, "error": "API Key 无效或已过期"}
    except RateLimitError:
        return {"success": False, "error": "请求频率超限，请稍后重试"}
    except NetworkError:
        return {"success": False, "error": "网络连接失败，请检查网络"}
    except Exception as e:
        return {"success": False, "error": f"测试失败: {str(e)}"}
```

**前端实现**：
```vue
<template>
  <div class="form-group">
    <label>API Key</label>
    <div class="api-key-input">
      <input 
        type="password" 
        v-model="currentProviderSettings.api_key"
        placeholder="请输入 API Key"
      />
      <button 
        class="test-btn"
        @click="testApiConnection"
        :disabled="testing"
      >
        {{ testing ? '测试中...' : '测试连接' }}
      </button>
    </div>
    
    <!-- 测试结果展示 -->
    <div v-if="testResult" :class="['test-result', testResult.success ? 'success' : 'error']">
      <div v-if="testResult.success">
        <span class="icon">✅</span>
        <span>连接成功！</span>
        <div v-if="testResult.quota" class="quota-info">
          余额: {{ testResult.quota.remaining }} / {{ testResult.quota.total }}
        </div>
        <div v-if="testResult.models" class="models-list">
          可用模型: {{ testResult.models.slice(0, 5).join(', ') }}...
        </div>
      </div>
      <div v-else>
        <span class="icon">❌</span>
        <span>{{ testResult.error }}</span>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      testing: false,
      testResult: null
    }
  },
  
  methods: {
    async testApiConnection() {
      this.testing = true
      this.testResult = null
      
      try {
        const response = await axios.post(
          `/api/api-keys/${this.settingsProvider}/test`,
          this.currentProviderSettings
        )
        this.testResult = response.data
      } catch (error) {
        this.testResult = {
          success: false,
          error: error.response?.data?.detail || '测试请求失败'
        }
      } finally {
        this.testing = false
      }
    }
  }
}
</script>

<style scoped>
.api-key-input {
  display: flex;
  gap: 8px;
}

.api-key-input input {
  flex: 1;
}

.test-btn {
  padding: 8px 16px;
  background: #10b981;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  white-space: nowrap;
}

.test-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.test-result {
  margin-top: 12px;
  padding: 12px;
  border-radius: 6px;
  font-size: 0.9rem;
}

.test-result.success {
  background: #d1fae5;
  color: #065f46;
}

.test-result.error {
  background: #fee2e2;
  color: #991b1b;
}

.quota-info {
  margin-top: 8px;
  font-size: 0.85rem;
}

.models-list {
  margin-top: 4px;
  font-size: 0.85rem;
  color: #666;
}
</style>
```

---

#### 2. **缺少配置导入/导出功能**

**现状**：配置只能手动输入，无法备份和迁移
**问题**：
- 重装系统后配置丢失
- 无法在多台设备间同步
- 无法分享配置给其他人

**改进方案**：
```python
# backend/api/routes.py
from fastapi.responses import StreamingResponse
import json
import zipfile
import io

@router.get("/config/export")
async def export_config():
    """导出所有配置"""
    try:
        # 1. 收集配置
        configs = {
            "api_keys": {},
            "model_settings": {},
            "retrieval_config": runtime_config.copy(),
            "export_time": datetime.now().isoformat(),
            "version": "1.0.0"
        }
        
        # 2. 获取 API Key 配置（带掩码）
        for provider in MODEL_CONFIG.keys():
            saved_config = api_key_manager.get_all_provider_config(provider)
            if saved_config.get("api_key"):
                # API Key 只导出前4位和后4位
                api_key = saved_config["api_key"]
                configs["api_keys"][provider] = {
                    "api_key_masked": api_key[:4] + "*" * 20 + api_key[-4:],
                    "additional_fields": {k: v for k, v in saved_config.items() if k != "api_key"}
                }
        
        # 3. 创建导出文件
        export_data = json.dumps(configs, ensure_ascii=False, indent=2)
        
        # 4. 返回下载
        return Response(
            content=export_data,
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename=nexus_config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")

@router.post("/config/import")
async def import_config(file: UploadFile = File(...)):
    """导入配置"""
    try:
        # 1. 读取文件
        content = await file.read()
        configs = json.loads(content.decode('utf-8'))
        
        # 2. 验证格式
        if "version" not in configs:
            raise HTTPException(status_code=400, detail="无效的配置文件格式")
        
        # 3. 导入 API Keys（跳过带掩码的）
        imported_count = 0
        for provider, config in configs.get("api_keys", {}).items():
            if "api_key_masked" not in config:
                # 这是完整配置
                for field_name, field_value in config.items():
                    if field_name == "api_key":
                        api_key_manager.set_api_key(provider, field_value)
                    else:
                        api_key_manager.set_additional_field(provider, field_name, field_value)
                imported_count += 1
        
        # 4. 导入检索配置
        if "retrieval_config" in configs:
            rc = configs["retrieval_config"]
            if "chunk_size" in rc:
                runtime_config["chunk_size"] = rc["chunk_size"]
            if "chunk_overlap" in rc:
                runtime_config["chunk_overlap"] = rc["chunk_overlap"]
            if "max_context_chunks" in rc:
                runtime_config["max_context_chunks"] = rc["max_context_chunks"]
        
        return {
            "success": True,
            "message": f"成功导入 {imported_count} 个提供商的配置",
            "skipped_keys": "带掩码的 API Key 未导入，请手动输入完整 Key"
        }
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="配置文件格式错误")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")
```

**前端实现**：
```vue
<div class="config-management">
  <h4>📦 配置管理</h4>
  
  <div class="management-actions">
    <button class="action-btn" @click="exportConfig">
      📤 导出配置
    </button>
    
    <button class="action-btn" @click="showImportDialog = true">
      📥 导入配置
    </button>
  </div>
  
  <div class="config-note">
    <small>
      💡 导出说明：
      <ul>
        <li>导出的配置不包含完整的 API Key</li>
        <li>导入时请重新输入有效的 API Key</li>
        <li>建议定期备份配置</li>
      </ul>
    </small>
  </div>
</div>

<!-- 导入对话框 -->
<div v-if="showImportDialog" class="modal">
  <div class="modal-content">
    <h3>导入配置</h3>
    <p>请选择之前导出的配置文件：</p>
    
    <input 
      type="file" 
      accept=".json"
      @change="handleFileSelect"
    />
    
    <div v-if="selectedFile" class="file-preview">
      <p>已选择: {{ selectedFile.name }}</p>
      <p class="warning">⚠️ 导入将覆盖现有配置</p>
    </div>
    
    <div class="modal-actions">
      <button @click="showImportDialog = false">取消</button>
      <button 
        @click="importConfig" 
        :disabled="!selectedFile || importing"
      >
        {{ importing ? '导入中...' : '确认导入' }}
      </button>
    </div>
  </div>
</div>
```

---

#### 3. **缺少使用统计功能**

**现状**：无法追踪 API 使用量和成本
**问题**：
- 不知道消耗了多少 Token
- 无法估算成本
- 无法发现异常使用

**改进方案**：
```python
# backend/services/usage_tracker.py
import json
from datetime import datetime
from dataclasses import dataclass
from typing import Dict, List

@dataclass
class UsageRecord:
    timestamp: str
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    cost: float
    request_type: str  # "chat", "embedding", etc.

class UsageTracker:
    """API 使用量追踪器"""
    
    def __init__(self, storage_path: str = "usage_data.json"):
        self.storage_path = storage_path
        self.records: List[UsageRecord] = []
        self._load_data()
        
        # 各大平台价格（美元/1000 tokens）
        self.pricing = {
            "openai": {
                "gpt-4o": {"input": 0.005, "output": 0.015},
                "gpt-4-turbo": {"input": 0.01, "output": 0.03},
                "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015}
            },
            "anthropic": {
                "claude-3-5-sonnet-20241022": {"input": 0.003, "output": 0.015},
                "claude-3-opus-20240229": {"input": 0.015, "output": 0.075}
            },
            # ... 其他平台价格
        }
    
    def record_usage(
        self, 
        provider: str, 
        model: str, 
        input_tokens: int, 
        output_tokens: int,
        request_type: str = "chat"
    ):
        """记录一次 API 调用"""
        # 计算成本
        cost = self._calculate_cost(provider, model, input_tokens, output_tokens)
        
        record = UsageRecord(
            timestamp=datetime.now().isoformat(),
            provider=provider,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            request_type=request_type
        )
        
        self.records.append(record)
        self._save_data()
    
    def _calculate_cost(
        self, 
        provider: str, 
        model: str, 
        input_tokens: int, 
        output_tokens: int
    ) -> float:
        """计算成本"""
        if provider in self.pricing and model in self.pricing[provider]:
            rates = self.pricing[provider][model]
            return (input_tokens / 1000 * rates["input"] + 
                    output_tokens / 1000 * rates["output"])
        return 0.0
    
    def get_statistics(
        self, 
        start_date: str = None, 
        end_date: str = None,
        provider: str = None
    ) -> Dict:
        """获取统计信息"""
        filtered_records = self.records
        
        if start_date:
            filtered_records = [r for r in filtered_records if r.timestamp >= start_date]
        if end_date:
            filtered_records = [r for r in filtered_records if r.timestamp <= end_date]
        if provider:
            filtered_records = [r for r in filtered_records if r.provider == provider]
        
        total_input = sum(r.input_tokens for r in filtered_records)
        total_output = sum(r.output_tokens for r in filtered_records)
        total_cost = sum(r.cost for r in filtered_records)
        
        # 按模型统计
        by_model = {}
        for record in filtered_records:
            key = f"{record.provider}/{record.model}"
            if key not in by_model:
                by_model[key] = {
                    "requests": 0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "cost": 0
                }
            by_model[key]["requests"] += 1
            by_model[key]["input_tokens"] += record.input_tokens
            by_model[key]["output_tokens"] += record.output_tokens
            by_model[key]["cost"] += record.cost
        
        return {
            "total_requests": len(filtered_records),
            "total_input_tokens": total_input,
            "total_output_tokens": total_output,
            "total_cost": total_cost,
            "by_model": by_model
        }
    
    def _load_data(self):
        """加载数据"""
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    self.records = [UsageRecord(**r) for r in data]
        except Exception:
            self.records = []
    
    def _save_data(self):
        """保存数据"""
        try:
            with open(self.storage_path, 'w') as f:
                json.dump([
                    {
                        **vars(r),
                        "timestamp": r.timestamp.isoformat() if isinstance(r.timestamp, datetime) else r.timestamp
                    }
                    for r in self.records[-1000:]  # 只保留最近1000条
                ], f, ensure_ascii=False, indent=2)
        except Exception:
            pass

# 全局实例
usage_tracker = UsageTracker()
```

**前端统计面板**：
```vue
<template>
  <div class="usage-stats-panel">
    <div class="panel-header">
      <h3>📊 使用统计</h3>
      <select v-model="statsPeriod" @change="loadStats">
        <option value="today">今天</option>
        <option value="week">本周</option>
        <option value="month">本月</option>
        <option value="all">全部</option>
      </select>
    </div>
    
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon">💬</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.total_requests }}</div>
          <div class="stat-label">API 请求</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon">📥</div>
        <div class="stat-content">
          <div class="stat-value">{{ formatNumber(stats.total_input_tokens) }}</div>
          <div class="stat-label">输入 Tokens</div>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon">📤</div>
        <div class="stat-content">
          <div class="stat-value">{{ formatNumber(stats.total_output_tokens) }}</div>
          <div class="stat-label">输出 Tokens</div>
        </div>
      </div>
      
      <div class="stat-card highlight">
        <div class="stat-icon">💰</div>
        <div class="stat-content">
          <div class="stat-value">${{ stats.total_cost.toFixed(4) }}</div>
          <div class="stat-label">预估成本</div>
        </div>
      </div>
    </div>
    
    <div class="model-breakdown">
      <h4>按模型分布</h4>
      <div 
        v-for="(data, model) in stats.by_model" 
        :key="model"
        class="model-item"
      >
        <div class="model-info">
          <span class="model-name">{{ model }}</span>
          <span class="model-requests">{{ data.requests }} 次请求</span>
        </div>
        <div class="model-bar">
          <div 
            class="bar-fill" 
            :style="{ width: (data.cost / stats.total_cost * 100) + '%' }"
          ></div>
        </div>
        <div class="model-cost">${{ data.cost.toFixed(4) }}</div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      statsPeriod: 'week',
      stats: {
        total_requests: 0,
        total_input_tokens: 0,
        total_output_tokens: 0,
        total_cost: 0,
        by_model: {}
      }
    }
  },
  
  methods: {
    async loadStats() {
      const response = await axios.get(`/api/usage/stats?period=${this.statsPeriod}`)
      this.stats = response.data
    },
    
    formatNumber(num) {
      if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M'
      if (num >= 1000) return (num / 1000).toFixed(1) + 'K'
      return num.toString()
    }
  },
  
  mounted() {
    this.loadStats()
  }
}
</script>
```

---

#### 4. **缺少自定义 API 端点支持**

**现状**：只支持官方 API 端点
**问题**：
- 无法使用代理或第三方 API
- 无法使用兼容 API（如 LocalAI）
- 无法连接内网 API

**改进方案**：
```python
# backend/config.py
CUSTOM_API_ENDPOINTS = {
    "openai": {
        "base_url": os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        "models_endpoint": "/models",
        "chat_endpoint": "/chat/completions"
    },
    "anthropic": {
        "base_url": os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com"),
        "chat_endpoint": "/v1/messages"
    }
}

# 在 LLM Provider 中使用
class OpenAIProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo", 
                 custom_endpoint: str = None):
        from openai import OpenAI
        self.api_key = api_key or api_key_manager.get_api_key("openai") or OPENAI_API_KEY
        
        # 支持自定义端点
        base_url = custom_endpoint or CUSTOM_API_ENDPOINTS["openai"]["base_url"]
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=base_url
        )
```

**前端配置界面**：
```vue
<div class="form-group">
  <label>
    <input type="checkbox" v-model="useCustomEndpoint" />
    使用自定义 API 端点
  </label>
</div>

<div v-if="useCustomEndpoint" class="form-group">
  <label>API 端点 URL</label>
  <input 
    type="text"
    v-model="customEndpoint"
    placeholder="https://api.openai.com/v1"
  />
  <small>留空则使用官方端点</small>
</div>
```

---

#### 5. **模型推荐功能**

**现状**：用户需要手动输入模型名，容易出错
**问题**：
- 不知道该用哪个模型
- 输入错误导致无法使用
- 不了解模型能力差异

**改进方案**：
```vue
<div class="form-group">
  <label>选择模型</label>
  
  <!-- 推荐模型 -->
  <div class="model-suggestions">
    <span class="suggestion-label">推荐：</span>
    <button 
      v-for="model in recommendedModels" 
      :key="model"
      :class="['model-chip', { active: quickModel === model }]"
      @click="quickModel = model"
    >
      {{ model }}
    </button>
  </div>
  
  <!-- 或手动输入 -->
  <input 
    type="text"
    v-model="quickModel"
    placeholder="或输入其他模型名称"
    list="model-suggestions"
  />
  
  <datalist id="model-suggestions">
    <option v-for="model in allModels" :key="model" :value="model" />
  </datalist>
  
  <!-- 模型说明 -->
  <div v-if="currentModelInfo" class="model-info">
    <div class="info-item">
      <span class="label">上下文长度：</span>
      <span>{{ currentModelInfo.context_length }}</span>
    </div>
    <div class="info-item">
      <span class="label">是否支持视觉：</span>
      <span>{{ currentModelInfo.supports_vision ? '✅ 是' : '❌ 否' }}</span>
    </div>
    <div class="info-item">
      <span class="label">特点：</span>
      <span>{{ currentModelInfo.description }}</span>
    </div>
  </div>
</div>

<script>
export default {
  computed: {
    recommendedModels() {
      // 根据提供商返回推荐模型
      const recommendations = {
        "openai": ["gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"],
        "anthropic": ["claude-3-5-sonnet-20241022", "claude-3-haiku-20240307"],
        "deepseek": ["deepseek-chat", "deepseek-coder"],
        // ...
      }
      return recommendations[this.quickProvider] || []
    },
    
    currentModelInfo() {
      // 返回当前模型的详细信息
      return this.getModelInfo(this.quickModel)
    }
  }
}
</script>

<style scoped>
.model-suggestions {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 12px;
}

.suggestion-label {
  font-size: 0.9rem;
  color: #666;
}

.model-chip {
  padding: 6px 12px;
  background: #f0f0ff;
  border: 1px solid #ddd;
  border-radius: 16px;
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.2s;
}

.model-chip:hover {
  background: #e0e0ff;
}

.model-chip.active {
  background: #667eea;
  color: white;
  border-color: #667eea;
}

.model-info {
  margin-top: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  font-size: 0.9rem;
}

.info-item {
  margin-bottom: 8px;
}

.info-item:last-child {
  margin-bottom: 0;
}

.info-item .label {
  font-weight: 600;
  color: #666;
}
</style>
```

---

## 🚀 功能增强建议

### 1. **智能错误处理和重试机制**

```python
# backend/services/resilient_client.py
import asyncio
from functools import wraps
from typing import Callable, Any

class ResilientClient:
    """带重试机制的 API 客户端"""
    
    def __init__(self, max_retries: int = 3, backoff_factor: float = 1.5):
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
    
    async def call_with_retry(
        self, 
        func: Callable, 
        *args, 
        **kwargs
    ) -> Any:
        """带指数退避的重试调用"""
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                return await func(*args, **kwargs)
            except RateLimitError as e:
                last_exception = e
                wait_time = self.backoff_factor ** attempt
                await asyncio.sleep(wait_time)
            except ServerError as e:
                last_exception = e
                wait_time = self.backoff_factor ** attempt
                await asyncio.sleep(wait_time)
            except NetworkError as e:
                last_exception = e
                wait_time = self.backoff_factor ** attempt * 2
                await asyncio.sleep(wait_time)
            except AuthenticationError:
                # 不重试，认证错误无法通过重试解决
                raise
        
        raise last_exception

# 使用示例
resilient_client = ResilientClient(max_retries=3)

async def generate_with_fallback(query: str, context: str):
    providers = ["openai", "anthropic", "deepseek"]
    
    for provider in providers:
        try:
            client = get_client(provider)
            return await resilient_client.call_with_retry(
                client.generate, query, context
            )
        except Exception as e:
            continue
    
    return {"error": "所有提供商都不可用"}
```

### 2. **对话导出和分享功能**

```python
@router.get("/conversations/{session_id}/export")
async def export_conversation(
    session_id: str,
    format: str = "markdown"  # markdown, json, pdf
):
    """导出会话"""
    session = SessionManager.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    
    messages = session.get_messages()
    
    if format == "markdown":
        content = generate_markdown_export(messages)
    elif format == "json":
        content = json.dumps(messages, ensure_ascii=False, indent=2)
    else:
        raise HTTPException(status_code=400, detail="不支持的格式")
    
    return Response(
        content=content,
        media_type="text/markdown" if format == "markdown" else "application/json",
        headers={
            "Content-Disposition": f"attachment; filename=conversation_{session_id}.{format}"
        }
    )
```

### 3. **API Key 安全增强**

```python
# backend/services/secure_storage.py
import hashlib
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2

class SecureStorage:
    """加密的 API Key 存储"""
    
    def __init__(self):
        self.key = self._derive_key()
        self.cipher = Fernet(self.key)
    
    def _derive_key(self) -> bytes:
        """从机器信息派生加密密钥"""
        # 使用机器特定信息作为盐
        machine_id = f"{os.getenv('COMPUTERNAME', 'default')}-{socket.gethostname()}"
        salt = hashlib.sha256(machine_id.encode()).digest()
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(b"nexus_secret_key"))
        return key
    
    def encrypt(self, plaintext: str) -> str:
        """加密字符串"""
        encrypted = self.cipher.encrypt(plaintext.encode())
        return base64.urlsafe_b64encode(encrypted).decode()
    
    def decrypt(self, ciphertext: str) -> str:
        """解密字符串"""
        encrypted = base64.urlsafe_b64decode(ciphertext.encode())
        decrypted = self.cipher.decrypt(encrypted)
        return decrypted.decode()
    
    def save_encrypted(self, provider: str, api_key: str):
        """保存加密的 API Key"""
        encrypted_key = self.encrypt(api_key)
        api_key_manager.set_api_key(provider, encrypted_key)
    
    def get_decrypted(self, provider: str) -> str:
        """获取解密的 API Key"""
        encrypted_key = api_key_manager.get_api_key(provider)
        if encrypted_key:
            return self.decrypt(encrypted_key)
        return None
```

### 4. **Webhook 和通知功能**

```python
# backend/services/webhook_manager.py
from typing import Dict, List, Callable
import httpx

class WebhookManager:
    """Webhook 管理器"""
    
    def __init__(self):
        self.webhooks: Dict[str, List[Callable]] = {
            "api_error": [],
            "api_success": [],
            "config_change": [],
            "document_upload": []
        }
    
    def register(self, event: str, callback: Callable):
        """注册 Webhook"""
        if event in self.webhooks:
            self.webhooks[event].append(callback)
    
    async def trigger(self, event: str, data: Dict):
        """触发 Webhook"""
        if event in self.webhooks:
            for callback in self.webhooks[event]:
                try:
                    await callback(data)
                except Exception as e:
                    print(f"Webhook error: {e}")
    
    async def send_webhook(self, url: str, payload: Dict):
        """发送 HTTP Webhook"""
        try:
            async with httpx.AsyncClient() as client:
                await client.post(url, json=payload, timeout=10)
        except Exception as e:
            print(f"Webhook send failed: {e}")

# 使用示例
webhook_manager = WebhookManager()

webhook_manager.register("api_error", lambda data: notify_slack(data))
webhook_manager.register("api_success", lambda data: track_usage(data))
```

---

## 📅 实施计划

### 第一阶段：API 配置优化（优先级：🔴 高）

**目标**：提升 API 配置的可靠性和易用性

**任务清单**：
1. ✅ 实现 API 连接测试功能（后端 + 前端）
2. ✅ 添加模型推荐和说明
3. ✅ 实现配置导入/导出
4. ✅ 支持自定义 API 端点
5. ✅ API Key 加密存储

**时间估算**：2-3 天

---

### 第二阶段：使用统计（优先级：🟡 中）

**目标**：追踪 API 使用情况，帮助用户控制成本

**任务清单**：
1. ✅ 实现使用量追踪器
2. ✅ 成本计算逻辑
3. ✅ 统计面板前端
4. ✅ 使用报告生成

**时间估算**：2 天

---

### 第三阶段：智能错误处理（优先级：🟡 中）

**目标**：提升系统的健壮性和用户体验

**任务清单**：
1. ✅ 实现重试机制
2. ✅ 优雅降级策略
3. ✅ 友好的错误提示
4. ✅ 自动故障转移

**时间估算**：1-2 天

---

### 第四阶段：高级功能（优先级：🟢 低）

**目标**：提供更多实用功能

**任务清单**：
1. ⬜ 对话导出功能
2. ⬜ Webhook 通知
3. ⬜ 使用告警
4. ⬜ 配置模板

**时间估算**：3-4 天

---

## 📊 功能优先级矩阵

| 功能 | 重要性 | 紧迫性 | 难度 | 优先级 |
|------|--------|--------|------|--------|
| API 连接测试 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐ | 🔴 P0 |
| 模型推荐 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐ | 🔴 P0 |
| 配置导入/导出 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | 🔴 P0 |
| 使用统计 | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ | 🟡 P1 |
| 自定义端点 | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | 🟡 P1 |
| API Key 加密 | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ | 🟡 P1 |
| 错误重试 | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | 🟡 P1 |
| 对话导出 | ⭐⭐⭐ | ⭐ | ⭐ | 🟢 P2 |

---

## 🎯 核心改进点总结

### 🔴 最高优先级（立即实现）

1. **API 连接测试**
   - 保存前验证 Key 是否有效
   - 显示可用模型和配额
   - 友好的错误提示

2. **模型推荐**
   - 显示推荐模型列表
   - 提供模型能力说明
   - 帮助用户选择合适的模型

3. **配置导入/导出**
   - 备份配置
   - 跨设备迁移
   - 配置模板分享

### 🟡 中等优先级（本周实现）

4. **使用统计**
   - Token 消耗统计
   - 成本估算
   - 按模型分类

5. **自定义端点**
   - 支持代理
   - 支持第三方 API
   - 灵活配置

### 🟢 低优先级（后续迭代）

6. **对话导出**
7. **Webhook 通知**
8. **高级安全功能**

---

## 💡 建议的实施顺序

### **第一周（核心优化）**
```
周一-周二：API 连接测试
周三：模型推荐
周四-周五：配置导入/导出
```

### **第二周（增强功能）**
```
周一-周二：使用统计
周三-周四：自定义端点 + 错误处理
周五：测试和优化
```

### **第三周（完善细节）**
```
周一-周二：对话导出
周三-周四：Webhook（可选）
周五：文档和测试
```

---

这个计划是否符合你的需求？你可以告诉我：

1. **最想先实现哪个功能？**
   - API 连接测试（最实用）
   - 模型推荐（提升体验）
   - 配置导入/导出（保护配置）

2. **有没有特别关注的方面？**
   - 安全性
   - 易用性
   - 性能

我可以根据你的反馈调整优先级，并开始实现！ 🎯
