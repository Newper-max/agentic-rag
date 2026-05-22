# 🎯 Nexus 智能助手 - 完整项目计划书

> 📅 文档版本：v1.0
> 📝 最后更新：2024年1月
> 🎯 项目代号：Nexus

## 📋 项目概览

### 你的需求画像
- **使用场景**：开发/学习工具 🎓
- **时间投入**：全职投入 ⏰
- **技术栈**：前后端都熟悉 💻
- **最终目标**：实用 + 强大 + 可展示 + 持续迭代 + 学习实践 📈
- **预算范围**：充足，追求最好 💰
- **特别功能**：图片理解 + 语音交互 + 定时任务 + 美观界面 🖼️🎤⏰✨

---

## 🛠️ 最新技术栈

### 前端技术栈
```yaml
框架: Vue 3.4 + Composition API
构建: Vite 5.2
状态管理: Pinia 2.1
路由: Vue Router 4.2
HTTP客户端: Axios 1.6
样式: SCSS + CSS Variables
Markdown渲染: markdown-it
代码高亮: Prism.js
图标: Emoji + Lucide Icons
动画: CSS Transitions + Vue Transition
响应式: Tailwind CSS (可选)
```

### 后端技术栈
```yaml
框架: FastAPI 0.109
服务器: Uvicorn 0.27
向量数据库: ChromaDB 0.4.22
LLM SDK:
  - OpenAI SDK 1.12
  - Anthropic SDK 0.18
  - Google GenAI SDK
Embedding: sentence-transformers 2.5.1
任务队列: Celery + Redis (定时任务)
数据库: SQLite (会话/配置) + ChromaDB (向量)
认证: JWT + bcrypt
加密: cryptography (Fernet)
```

### 最新 AI 模型支持
```yaml
视觉模型:
  - GPT-4o (推荐)
  - GPT-4 Turbo Vision
  - Claude 3.5 Sonnet (支持图片)
  - Gemini 1.5 Pro/Flash

文本模型:
  - GPT-4o
  - GPT-4 Turbo
  - GPT-3.5 Turbo
  - Claude 3.5 Sonnet
  - Claude 3 Opus
  - Gemini 1.5 Pro
  - DeepSeek V3
  - 阿里千问 2.5

Embedding模型:
  - text-embedding-3-small (推荐)
  - text-embedding-3-large
  - bge-large-zh (中文)
```

### 项目定位
打造一个**功能强大、体验优秀、可展示、可迭代**的智能助手系统，集 AI 助手、文档问答、媒体交互、任务管理于一体。

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                           Nexus 前端 (Vue 3)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │   🤖 AI助手   │  │   📚 RAG    │  │   ⏰ 任务    │             │
│  │   OpenClaw   │  │   文档问答   │  │   定时提醒   │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │              🔀 模式切换 | 🖼️ 图片 | 🎤 语音 | ⚙️ 设置        │    │
│  └──────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
                                ↓
┌─────────────────────────────────────────────────────────────────────┐
│                         Nexus 后端 (FastAPI)                          │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │                      Mode Router (模式路由)                    │    │
│  │              OpenClaw 模式 ←→ RAG 模式 ←→ 任务模式            │    │
│  └──────────────────────────────────────────────────────────────┘    │
│                                ↓                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │  Agent Core  │  │  RAG Engine  │  │ Task Manager │             │
│  │ (Agent核心)   │  │ (检索引擎)   │  │ (任务管理)   │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │                    Tool System (工具系统)                      │    │
│  │  📁文件 │ 💻命令 │ 🔍检索 │ 🖼️图片 │ 🎤语音 │ ⏰定时 │ 🌐网络   │    │
│  └──────────────────────────────────────────────────────────────┘    │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │                   Multi-Model LLM Gateway                      │    │
│  │     OpenAI │ Anthropic │ Google │ DeepSeek │ 阿里千问 │ ...   │    │
│  └──────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📅 整体实施计划（12周）

```
Week 1-2:   Phase 1 - 基础架构重构 + API 配置优化
Week 3-4:   Phase 2 - Agentic 核心能力
Week 5-6:   Phase 3 - 双模式系统
Week 7-8:   Phase 4 - 多模态交互（图片 + 语音）
Week 9-10:  Phase 5 - 定时任务系统
Week 11-12: Phase 6 - UI 优化 + 完善 + 展示
```

---

## 🔴 Phase 1: 基础架构重构 + API 配置优化（Week 1-2）

### 目标
- 建立更健壮的基础架构
- 完善 API 配置体验
- 为后续功能打下基础

### 任务清单

#### 1.1 API 配置系统重写（Week 1）

```python
# backend/api/api_manager.py

class APIManager:
    """增强版 API 管理器"""
    
    def __init__(self):
        self.providers = self._load_provider_configs()
        
    async def test_connection(self, provider: str, config: dict) -> dict:
        """
        测试 API 连接
        返回：连接状态、可用模型、账户信息
        """
        try:
            # 1. 创建测试客户端
            client = self._create_client(provider, config)
            
            # 2. 测试连接
            status = await client.health_check()
            
            # 3. 获取可用模型
            models = await client.list_models()
            
            # 4. 获取账户信息（如果支持）
            quota = await client.get_quota()
            
            return {
                "success": True,
                "status": status,
                "models": models,
                "quota": quota,
                "capabilities": self._detect_capabilities(provider, models)
            }
        except AuthError:
            return {"success": False, "error": "API Key 无效或已过期"}
        except RateLimitError:
            return {"success": False, "error": "请求频率超限"}
        except NetworkError:
            return {"success": False, "error": "网络连接失败"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _detect_capabilities(self, provider: str, models: list) -> dict:
        """
        检测模型能力
        """
        capabilities = {
            "vision": False,      # 图片理解
            "audio": False,       # 语音处理
            "function_call": False # 函数调用
        }
        
        # 根据模型名称检测
        vision_keywords = ["vision", "gpt-4o", "claude-3", "gemini-1.5"]
        audio_keywords = ["tts", "whisper", "audio"]
        
        for model in models:
            if any(kw in model.lower() for kw in vision_keywords):
                capabilities["vision"] = True
            if any(kw in model.lower() for kw in audio_keywords):
                capabilities["audio"] = True
        
        return capabilities
    
    async def save_config(self, provider: str, config: dict) -> bool:
        """保存配置（加密存储）"""
        encrypted = self._encrypt_config(config)
        api_key_manager.save_config(provider, encrypted)
        return True
```

**前端实现**：

```vue
<!-- components/APISettings.vue -->
<template>
  <div class="api-settings">
    <!-- 快速配置卡片 -->
    <div class="quick-config-card">
      <h3>⚡ 快速配置</h3>
      
      <!-- 提供商选择 -->
      <div class="form-group">
        <label>选择 AI 提供商</label>
        <select v-model="selectedProvider" @change="onProviderChange">
          <option v-for="p in providers" :key="p.name" :value="p.name">
            {{ p.display_name }}
          </option>
        </select>
      </div>
      
      <!-- API Key 输入 -->
      <div class="form-group">
        <label>API Key</label>
        <div class="input-with-action">
          <input 
            type="password" 
            v-model="apiKey" 
            placeholder="输入 API Key"
          />
          <button 
            class="test-btn"
            @click="testConnection"
            :disabled="!apiKey || testing"
          >
            {{ testing ? '测试中...' : '测试连接' }}
          </button>
        </div>
      </div>
      
      <!-- 测试结果 -->
      <div v-if="testResult" :class="['test-result', testResult.success ? 'success' : 'error']">
        <div v-if="testResult.success" class="success-content">
          <div class="status-badge">
            <span class="icon">✅</span>
            <span>连接成功</span>
          </div>
          
          <!-- 能力检测 -->
          <div class="capabilities">
            <span class="cap-label">检测到的能力：</span>
            <span v-if="testResult.capabilities?.vision" class="cap-badge">🖼️ 图像理解</span>
            <span v-if="testResult.capabilities?.audio" class="cap-badge">🎤 语音处理</span>
            <span v-if="testResult.capabilities?.function_call" class="cap-badge">⚡ 函数调用</span>
          </div>
          
          <!-- 可用模型 -->
          <div class="models-list">
            <span class="models-label">可用模型：</span>
            <div class="model-chips">
              <span 
                v-for="model in testResult.models?.slice(0, 5)" 
                :key="model"
                :class="['model-chip', { 'recommended': isRecommended(model) }]"
                @click="selectModel(model)"
              >
                {{ model }}
              </span>
              <span v-if="testResult.models?.length > 5" class="more-models">
                +{{ testResult.models.length - 5 }} 更多
              </span>
            </div>
          </div>
          
          <!-- 账户配额 -->
          <div v-if="testResult.quota" class="quota-info">
            <div class="quota-bar">
              <div 
                class="quota-used" 
                :style="{ width: testResult.quota.used_percent + '%' }"
              ></div>
            </div>
            <span class="quota-text">
              已使用: {{ testResult.quota.used }} / {{ testResult.quota.total }}
              (${{ testResult.quota.cost?.toFixed(2) }} USD)
            </span>
          </div>
        </div>
        
        <div v-else class="error-content">
          <span class="icon">❌</span>
          <span>{{ testResult.error }}</span>
        </div>
      </div>
      
      <!-- 模型选择 -->
      <div class="form-group">
        <label>选择模型</label>
        <div class="model-recommendations">
          <span class="rec-label">推荐：</span>
          <button 
            v-for="model in recommendedModels" 
            :key="model"
            :class="['model-btn', { active: selectedModel === model }]"
            @click="selectedModel = model"
          >
            {{ model }}
          </button>
        </div>
        <input 
          type="text" 
          v-model="selectedModel" 
          placeholder="或输入其他模型"
          class="model-input"
        />
        
        <!-- 模型说明 -->
        <div v-if="modelInfo" class="model-info">
          <div class="info-row">
            <span class="info-label">上下文长度：</span>
            <span>{{ modelInfo.context_length }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">图像理解：</span>
            <span>{{ modelInfo.vision ? '✅ 支持' : '❌ 不支持' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">特点：</span>
            <span>{{ modelInfo.description }}</span>
          </div>
        </div>
      </div>
      
      <!-- 保存按钮 -->
      <button 
        class="save-btn"
        @click="saveConfig"
        :disabled="!selectedModel || saving"
      >
        {{ saving ? '保存中...' : '💾 保存并使用' }}
      </button>
    </div>
    
    <!-- 配置导入/导出 -->
    <div class="config-management-card">
      <h3>📦 配置管理</h3>
      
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
          💡 导出的配置会隐藏完整 API Key，重新导入后需重新输入。
        </small>
      </div>
    </div>
  </div>
</template>
```

#### 1.2 错误处理和重试机制（Week 1）

```python
# backend/core/resilient_client.py

import asyncio
from typing import Callable, Any, Optional
from dataclasses import dataclass
from enum import Enum
import time

class ErrorType(Enum):
    RATE_LIMIT = "rate_limit"
    SERVER_ERROR = "server_error"
    NETWORK_ERROR = "network_error"
    AUTH_ERROR = "auth_error"
    TIMEOUT = "timeout"

@dataclass
class RetryConfig:
    max_retries: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0

class ResilientClient:
    """带智能重试的 API 客户端"""
    
    def __init__(self, config: RetryConfig = None):
        self.config = config or RetryConfig()
        self.error_messages = {
            ErrorType.RATE_LIMIT: "请求频率超限，正在等待...",
            ErrorType.SERVER_ERROR: "服务器错误，正在重试...",
            ErrorType.NETWORK_ERROR: "网络不稳定，正在重试...",
            ErrorType.TIMEOUT: "请求超时，正在重试...",
        }
    
    async def call_with_retry(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """带指数退避的重试机制"""
        last_error = None
        
        for attempt in range(self.config.max_retries):
            try:
                return await func(*args, **kwargs)
                
            except RateLimitError as e:
                last_error = e
                delay = self._calculate_delay(attempt, ErrorType.RATE_LIMIT)
                
            except ServerError as e:
                last_error = e
                delay = self._calculate_delay(attempt, ErrorType.SERVER_ERROR)
                
            except NetworkError as e:
                last_error = e
                delay = self._calculate_delay(attempt, ErrorType.NETWORK_ERROR)
                
            except TimeoutError as e:
                last_error = e
                delay = self._calculate_delay(attempt, ErrorType.TIMEOUT)
                
            except AuthError as e:
                # 认证错误不重试，直接抛出
                raise APIError(f"认证失败: {str(e)}")
            
            if attempt < self.config.max_retries - 1:
                print(f"{self.error_messages.get(type(last_error), '重试中...')} ({attempt + 1}/{self.config.max_retries})")
                await asyncio.sleep(delay)
        
        raise last_error
    
    def _calculate_delay(self, attempt: int, error_type: ErrorType) -> float:
        """计算延迟时间"""
        if error_type == ErrorType.RATE_LIMIT:
            # 限流错误需要更长的等待时间
            base = self.config.base_delay * 10
        else:
            base = self.config.base_delay
        
        delay = min(base * (self.config.exponential_base ** attempt), self.config.max_delay)
        return delay

# 使用示例
client = ResilientClient(RetryConfig(max_retries=3))

async def generate_with_fallback(query: str):
    """带自动故障转移的生成"""
    providers = ["openai", "anthropic", "deepseek"]
    last_error = None
    
    for provider in providers:
        try:
            llm = LLMFactory.get_client(provider)
            return await client.call_with_retry(llm.generate, query)
        except Exception as e:
            last_error = e
            print(f"{provider} 失败，尝试下一个...")
            continue
    
    raise APIError(f"所有 Provider 都失败了: {last_error}")
```

#### 1.3 使用追踪系统（Week 2）

```python
# backend/services/usage_tracker.py

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
import json
import os

@dataclass
class UsageRecord:
    timestamp: str
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    cost: float
    latency_ms: float
    success: bool
    error: Optional[str] = None

class UsageTracker:
    """API 使用量追踪器"""
    
    # 各大平台价格（$/1M tokens）
    PRICING = {
        "openai": {
            "gpt-4o": {"input": 5.0, "output": 15.0},
            "gpt-4-turbo": {"input": 10.0, "output": 30.0},
            "gpt-4": {"input": 30.0, "output": 60.0},
            "gpt-3.5-turbo": {"input": 0.5, "output": 1.5},
        },
        "anthropic": {
            "claude-3-5-sonnet-20241022": {"input": 3.0, "output": 15.0},
            "claude-3-opus-20240229": {"input": 15.0, "output": 75.0},
            "claude-3-sonnet-20240229": {"input": 3.0, "output": 15.0},
        },
        "google": {
            "gemini-1.5-pro": {"input": 3.5, "output": 10.5},
            "gemini-1.5-flash": {"input": 0.35, "output": 1.05},
        },
        "deepseek": {
            "deepseek-chat": {"input": 0.14, "output": 0.28},
        }
    }
    
    def __init__(self, storage_path: str = "data/usage_records.json"):
        self.storage_path = storage_path
        self.records: List[UsageRecord] = []
        self._ensure_storage_dir()
        self._load_records()
    
    def _ensure_storage_dir(self):
        """确保存储目录存在"""
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
    
    def record(
        self,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        latency_ms: float,
        success: bool = True,
        error: Optional[str] = None
    ):
        """记录一次 API 调用"""
        cost = self._calculate_cost(provider, model, input_tokens, output_tokens)
        
        record = UsageRecord(
            timestamp=datetime.now().isoformat(),
            provider=provider,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            latency_ms=latency_ms,
            success=success,
            error=error
        )
        
        self.records.append(record)
        self._save_records()
    
    def _calculate_cost(
        self,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """计算成本"""
        if provider not in self.PRICING or model not in self.PRICING[provider]:
            return 0.0
        
        rates = self.PRICING[provider][model]
        cost = (input_tokens / 1_000_000 * rates["input"] +
                output_tokens / 1_000_000 * rates["output"])
        return cost
    
    def get_statistics(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        provider: Optional[str] = None
    ) -> Dict:
        """获取统计信息"""
        filtered = self.records
        
        if start_date:
            filtered = [r for r in filtered if r.timestamp >= start_date]
        if end_date:
            filtered = [r for r in filtered if r.timestamp <= end_date]
        if provider:
            filtered = [r for r in filtered if r.provider == provider]
        
        total_input = sum(r.input_tokens for r in filtered)
        total_output = sum(r.output_tokens for r in filtered)
        total_cost = sum(r.cost for r in filtered)
        success_count = sum(1 for r in filtered if r.success)
        
        # 按模型统计
        by_model = {}
        for record in filtered:
            key = f"{record.provider}/{record.model}"
            if key not in by_model:
                by_model[key] = {
                    "requests": 0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "cost": 0.0,
                    "success_rate": 0.0
                }
            by_model[key]["requests"] += 1
            by_model[key]["input_tokens"] += record.input_tokens
            by_model[key]["output_tokens"] += record.output_tokens
            by_model[key]["cost"] += record.cost
        
        # 计算成功率
        for key in by_model:
            model_records = [r for r in filtered if f"{r.provider}/{r.model}" == key]
            by_model[key]["success_rate"] = sum(1 for r in model_records if r.success) / len(model_records)
        
        return {
            "period": {
                "start": start_date or "all",
                "end": end_date or "now"
            },
            "summary": {
                "total_requests": len(filtered),
                "success_requests": success_count,
                "total_input_tokens": total_input,
                "total_output_tokens": total_output,
                "total_cost": total_cost
            },
            "by_model": by_model,
            "daily_usage": self._get_daily_usage(filtered)
        }
    
    def _get_daily_usage(self, records: List[UsageRecord]) -> List[Dict]:
        """获取每日使用趋势"""
        daily = {}
        for record in records:
            day = record.timestamp[:10]  # YYYY-MM-DD
            if day not in daily:
                daily[day] = {"requests": 0, "cost": 0.0, "tokens": 0}
            daily[day]["requests"] += 1
            daily[day]["cost"] += record.cost
            daily[day]["tokens"] += record.input_tokens + record.output_tokens
        
        return [
            {"date": day, **data}
            for day, data in sorted(daily.items())
        ]
    
    def _load_records(self):
        """加载记录"""
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    self.records = [UsageRecord(**r) for r in data]
        except Exception:
            self.records = []
    
    def _save_records(self):
        """保存记录"""
        try:
            with open(self.storage_path, 'w') as f:
                json.dump([
                    {
                        **vars(r),
                        "timestamp": r.timestamp
                    }
                    for r in self.records[-5000:]  # 保留最近5000条
                ], f, ensure_ascii=False, indent=2)
        except Exception:
            pass

# 全局实例
usage_tracker = UsageTracker()
```

#### 1.4 配置加密存储（Week 2）

```python
# backend/services/secure_storage.py

import os
import base64
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import platform

class SecureStorage:
    """机器绑定的加密存储"""
    
    def __init__(self):
        self.key = self._derive_machine_key()
        self.cipher = Fernet(self.key)
    
    def _derive_machine_key(self) -> bytes:
        """从机器信息派生密钥"""
        # 组合多源机器信息
        machine_info = (
            f"{platform.node()}-"
            f"{platform.machine()}-"
            f"{platform.processor()}-"
            f"{platform.system()}"
        )
        
        salt = hashlib.sha256(machine_info.encode()).digest()
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        
        return Fernet.generate_from_key(kdf.derive(b"nexus_secret_key_v1"))
    
    def encrypt(self, plaintext: str) -> str:
        """加密"""
        encrypted = self.cipher.encrypt(plaintext.encode())
        return base64.urlsafe_b64encode(encrypted).decode()
    
    def decrypt(self, ciphertext: str) -> str:
        """解密"""
        encrypted = base64.urlsafe_b64decode(ciphertext.encode())
        decrypted = self.cipher.decrypt(encrypted)
        return decrypted.decode()
    
    def save_secure(self, provider: str, key: str, value: str):
        """安全保存"""
        encrypted_value = self.encrypt(value)
        api_key_manager.set_additional_field(provider, key, encrypted_value)
    
    def load_secure(self, provider: str, key: str) -> Optional[str]:
        """安全加载"""
        encrypted = api_key_manager.get_additional_field(provider, key)
        if encrypted:
            return self.decrypt(encrypted)
        return None

secure_storage = SecureStorage()
```

### Phase 1 验收标准
- [ ] API 连接测试功能正常
- [ ] 模型推荐和说明完整
- [ ] 配置导入/导出工作正常
- [ ] 使用统计面板显示正确
- [ ] 错误处理和重试机制有效

---

## 🟠 Phase 2: Agentic 核心能力（Week 3-4）

### 目标
实现完整的 Agentic RAG 能力，让 AI 能够：
- 自主决策是否检索
- 调用多种工具
- 进行 ReAct 推理
- 处理复杂问题

### 任务清单

#### 2.1 Agent 基类和状态管理（Week 3）

```python
# backend/agent/base_agent.py

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from enum import Enum
from datetime import datetime

class AgentStatus(Enum):
    IDLE = "idle"
    THINKING = "thinking"
    ACTING = "acting"
    OBSERVING = "observing"
    GENERATING = "generating"
    VALIDATING = "validating"
    FINISHED = "finished"
    ERROR = "error"

@dataclass
class AgentState:
    """Agent 内部状态"""
    status: AgentStatus = AgentStatus.IDLE
    current_step: int = 0
    max_steps: int = 10
    
    # 推理历史
    thought_history: List[Dict[str, Any]] = field(default_factory=list)
    
    # 工具调用记录
    tool_calls: List[Dict[str, Any]] = field(default_factory=list)
    tool_results: Dict[str, Any] = field(default_factory=dict)
    
    # 检索结果
    retrieved_context: List[str] = field(default_factory=list)
    
    # 置信度和质量
    confidence: float = 0.0
    needs_correction: bool = False
    
    # 元数据
    start_time: Optional[str] = None
    error_message: Optional[str] = None

class BaseAgent(ABC):
    """Agent 基类"""
    
    def __init__(self, name: str, model_provider: str, model_name: str):
        self.name = name
        self.model_provider = model_provider
        self.model_name = model_name
        self.state = AgentState()
    
    @abstractmethod
    async def think(self, user_input: str, context: str = "") -> str:
        """思考：分析输入，决定下一步"""
        pass
    
    @abstractmethod
    async def act(self, thought: str) -> Dict[str, Any]:
        """行动：执行工具或生成响应"""
        pass
    
    @abstractmethod
    async def observe(self, action_result: Any) -> str:
        """观察：分析行动结果"""
        pass
    
    @abstractmethod
    async def generate_final_answer(
        self, 
        original_query: str,
        context: str = ""
    ) -> str:
        """生成最终答案"""
        pass
    
    def reset(self):
        """重置 Agent 状态"""
        self.state = AgentState()
    
    def get_thought_process(self) -> List[Dict[str, Any]]:
        """获取思考过程（用于前端展示）"""
        return self.state.thought_history
    
    def add_thought_record(
        self,
        step_type: str,
        content: str,
        metadata: Dict[str, Any] = None
    ):
        """添加思考记录"""
        record = {
            "step": self.state.current_step,
            "type": step_type,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        if metadata:
            record["metadata"] = metadata
        self.state.thought_history.append(record)
    
    def increment_step(self):
        """步骤递增"""
        self.state.current_step += 1
```

#### 2.2 工具注册表系统（Week 3）

```python
# backend/agent/tools/tool_registry.py

from dataclasses import dataclass
from typing import Dict, List, Callable, Any, Optional
from enum import Enum

class ToolCategory(Enum):
    RETRIEVAL = "retrieval"      # 检索工具
    COMPUTATION = "computation"  # 计算工具
    WEB = "web"                  # 网络工具
    FILE = "file"                # 文件工具
    SYSTEM = "system"            # 系统工具
    UTILITY = "utility"          # 工具类

@dataclass
class ToolDefinition:
    """工具定义"""
    name: str
    description: str
    category: ToolCategory
    parameters: Dict[str, Dict[str, Any]]  # 参数 schema
    function: Callable
    examples: List[str] = None
    requires_confirmation: bool = False  # 是否需要确认

class ToolRegistry:
    """工具注册表"""
    
    def __init__(self):
        self._tools: Dict[str, ToolDefinition] = {}
        self._categories: Dict[ToolCategory, List[str]] = {}
    
    def register(
        self,
        name: str,
        description: str,
        category: ToolCategory,
        parameters: Dict[str, Any],
        function: Callable,
        examples: List[str] = None,
        requires_confirmation: bool = False
    ):
        """注册工具"""
        tool_def = ToolDefinition(
            name=name,
            description=description,
            category=category,
            parameters=parameters,
            function=function,
            examples=examples,
            requires_confirmation=requires_confirmation
        )
        
        self._tools[name] = tool_def
        
        if category not in self._categories:
            self._categories[category] = []
        self._categories[category].append(name)
    
    def get_tool(self, name: str) -> Optional[ToolDefinition]:
        """获取工具定义"""
        return self._tools.get(name)
    
    def list_tools(self, category: ToolCategory = None) -> List[ToolDefinition]:
        """列出工具"""
        if category:
            tool_names = self._categories.get(category, [])
            return [self._tools[name] for name in tool_names if name in self._tools]
        return list(self._tools.values())
    
    def list_by_category(self) -> Dict[ToolCategory, List[ToolDefinition]]:
        """按类别列出工具"""
        result = {}
        for category in ToolCategory:
            result[category] = self.list_tools(category)
        return result
    
    async def execute(
        self,
        tool_name: str,
        **kwargs
    ) -> Dict[str, Any]:
        """执行工具"""
        tool = self.get_tool(tool_name)
        if not tool:
            raise ValueError(f"Tool {tool_name} not found")
        
        try:
            result = await tool.function(**kwargs)
            return {
                "success": True,
                "tool": tool_name,
                "result": result
            }
        except Exception as e:
            return {
                "success": False,
                "tool": tool_name,
                "error": str(e)
            }
    
    def get_tools_for_prompt(self) -> str:
        """生成工具描述（用于 LLM prompt）"""
        lines = ["\n## 可用工具：\n"]
        
        for category in ToolCategory:
            tools = self.list_tools(category)
            if not tools:
                continue
            
            lines.append(f"\n### {category.value.upper()}")
            
            for tool in tools:
                lines.append(f"\n**{tool.name}**")
                lines.append(f"描述: {tool.description}")
                lines.append("参数:")
                for param_name, param_info in tool.parameters.items():
                    required = param_info.get("required", False)
                    param_type = param_info.get("type", "any")
                    desc = param_info.get("description", "")
                    lines.append(f"  - {param_name} ({param_type}){'[必需]' if required else '[可选]'}: {desc}")
        
        return "\n".join(lines)

# 全局工具注册表
tool_registry = ToolRegistry()

# 注册基础工具
def register_basic_tools():
    """注册基础工具集"""
    
    # 向量检索
    tool_registry.register(
        name="vector_search",
        description="在本地文档库中进行语义检索，获取与查询相关的文档片段",
        category=ToolCategory.RETRIEVAL,
        parameters={
            "query": {
                "type": "string",
                "description": "检索查询",
                "required": True
            },
            "top_k": {
                "type": "integer",
                "description": "返回结果数量",
                "required": False,
                "default": 5
            }
        },
        function=lambda query, top_k=5: vector_retriever.search(query, top_k)
    )
    
    # 关键词检索
    tool_registry.register(
        name="keyword_search",
        description="使用关键词匹配进行精确检索",
        category=ToolCategory.RETRIEVAL,
        parameters={
            "query": {"type": "string", "description": "检索关键词", "required": True},
            "top_k": {"type": "integer", "description": "返回数量", "required": False, "default": 5}
        },
        function=lambda query, top_k=5: keyword_retriever.search(query, top_k)
    )
    
    # 网络搜索
    tool_registry.register(
        name="web_search",
        description="搜索互联网获取最新信息",
        category=ToolCategory.WEB,
        parameters={
            "query": {"type": "string", "description": "搜索查询", "required": True},
            "num_results": {"type": "integer", "description": "结果数量", "required": False, "default": 5}
        },
        function=web_search_tool
    )
    
    # 计算器
    tool_registry.register(
        name="calculator",
        description="执行数学计算",
        category=ToolCategory.COMPUTATION,
        parameters={
            "expression": {"type": "string", "description": "数学表达式", "required": True}
        },
        function=calculate_tool
    )
    
    # 文件读取
    tool_registry.register(
        name="read_file",
        description="读取文件内容",
        category=ToolCategory.FILE,
        parameters={
            "path": {"type": "string", "description": "文件路径", "required": True},
            "lines": {"type": "integer", "description": "读取行数", "required": False}
        },
        function=read_file_tool,
        requires_confirmation=True
    )
```

#### 2.3 ReAct 推理引擎（Week 4）

```python
# backend/agent/react_engine.py

from typing import Dict, List, Any, Optional
from agent.base_agent import BaseAgent, AgentState, AgentStatus
from agent.tools.tool_registry import ToolRegistry
import json

class ReActEngine:
    """ReAct (Reasoning + Acting) 推理引擎"""
    
    def __init__(
        self,
        agent: BaseAgent,
        tool_registry: ToolRegistry,
        max_iterations: int = 10
    ):
        self.agent = agent
        self.tool_registry = tool_registry
        self.max_iterations = max_iterations
    
    async def run(self, query: str, context: str = "") -> Dict[str, Any]:
        """
        执行 ReAct 推理循环
        
        流程：
        1. Thought: AI 分析情况，决定下一步
        2. Action: 如果需要执行操作，调用工具
        3. Observation: 分析操作结果
        4. 重复直到得到满意答案
        """
        self.agent.reset()
        self.agent.state.start_time = self._get_timestamp()
        self.agent.state.status = AgentStatus.THINKING
        
        thought_process = []
        
        for step in range(self.max_iterations):
            self.agent.state.current_step = step + 1
            
            # 1. Thought: 思考
            thought = await self.agent.think(query)
            thought_record = {
                "step": step + 1,
                "type": "thought",
                "content": thought,
                "timestamp": self._get_timestamp()
            }
            thought_process.append(thought_record)
            self.agent.add_thought_record("thought", thought)
            
            # 检查是否应该结束
            if self._should_finish(thought):
                break
            
            # 2. Action: 行动
            self.agent.state.status = AgentStatus.ACTING
            action_result = await self.agent.act(thought)
            
            action_record = {
                "step": step + 1,
                "type": "action",
                "content": action_result.get("action", "none"),
                "tool": action_result.get("tool"),
                "timestamp": self._get_timestamp()
            }
            thought_process.append(action_record)
            self.agent.add_thought_record(
                "action",
                action_result.get("action", "none"),
                {"result": action_result}
            )
            
            # 3. Observation: 观察
            self.agent.state.status = AgentStatus.OBSERVING
            observation = await self.agent.observe(action_result.get("result"))
            
            observation_record = {
                "step": step + 1,
                "type": "observation",
                "content": observation[:500],  # 限制长度
                "timestamp": self._get_timestamp()
            }
            thought_process.append(observation_record)
            self.agent.add_thought_record("observation", observation)
            
            # 检查是否得到满意答案
            if self._is_satisfied(observation, step):
                break
        
        # 生成最终答案
        self.agent.state.status = AgentStatus.GENERATING
        final_answer = await self.agent.generate_final_answer(query, context)
        
        self.agent.state.status = AgentStatus.FINISHED
        
        return {
            "query": query,
            "answer": final_answer,
            "thought_process": thought_process,
            "steps_used": step + 1,
            "confidence": self.agent.state.confidence,
            "retrieved_context": self.agent.state.retrieved_context,
            "tool_calls": self.agent.state.tool_calls
        }
    
    def _should_finish(self, thought: str) -> bool:
        """判断是否应该结束推理"""
        finish_keywords = [
            "final answer",
            "回答完毕",
            "结论是",
            "therefore",
            "in conclusion",
            "最终答案"
        ]
        return any(kw in thought.lower() for kw in finish_keywords)
    
    def _is_satisfied(self, observation: str, step: int) -> bool:
        """判断是否得到满意答案"""
        # 如果检索到足够多的上下文，可以生成答案
        if len(self.agent.state.retrieved_context) >= 3:
            return True
        
        # 如果置信度足够高
        if self.agent.state.confidence > 0.8:
            return True
        
        # 如果已经尝试了足够多次
        if step >= 3 and len(self.agent.state.retrieved_context) > 0:
            return True
        
        return False
    
    def _get_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().isoformat()
```

#### 2.4 查询路由器（Week 4）

```python
# backend/agent/router.py

from enum import Enum
from dataclasses import dataclass
from typing import List, Optional

class QueryType(Enum):
    SIMPLE = "simple"      # 简单问题，可直接回答
    RAG = "rag"            # 需要检索的问题
    MULTI_HOP = "multi_hop"  # 多跳问题，需要分解
    COMPARISON = "comparison"  # 比较类问题
    COMPUTATION = "computation"  # 需要计算
    CODE = "code"          # 代码相关
    UNKNOWN = "unknown"

@dataclass
class RouteDecision:
    """路由决策"""
    query_type: QueryType
    confidence: float
    reasoning: str
    recommended_tools: List[str]
    suggested_max_steps: int
    requires_vision: bool = False

class QueryRouter:
    """查询路由器 - AI 自动判断查询类型"""
    
    def __init__(self, llm_provider):
        self.llm = llm_provider
    
    async def classify(self, query: str) -> RouteDecision:
        """分类查询并返回路由决策"""
        
        system_prompt = """你是一个智能路由专家。你的任务是对用户查询进行分类并决定最佳处理路径。

## 查询类型定义：

1. **simple（简单）**
   - 定义：用户问题简单明确，不需要额外信息
   - 示例："今天天气怎么样"、"你好"
   - 处理：直接用知识回答

2. **rag（检索）**
   - 定义：需要从本地文档中获取信息
   - 示例："根据我上传的文档，总结一下Python的特点"
   - 处理：检索文档后回答

3. **multi_hop（多跳）**
   - 定义：需要多个步骤或多个信息源
   - 示例："乔布斯创立的苹果公司现任CEO是谁？"
   - 处理：分解成子问题逐步回答

4. **comparison（比较）**
   - 定义：需要比较多个事物
   - 示例："比较一下Python和JavaScript的优劣"
   - 处理：收集多方面的信息进行比较

5. **computation（计算）**
   - 定义：需要数学计算
   - 示例："计算一下 123 * 456"
   - 处理：使用计算器工具

6. **code（代码）**
   - 定义：与代码相关
   - 示例："帮我写一个快速排序算法"
   - 处理：代码生成和解释

7. **vision（图文）**
   - 定义：涉及图片理解
   - 示例："帮我看看这张图片里有什么"
   - 处理：需要视觉模型支持

请分析用户查询并返回JSON格式的路由决策。"""

        response = await self.llm.generate_with_history(
            query=f"用户查询：{query}\n\n请分析并返回JSON格式的路由决策：",
            context="",
            chat_history="",
            system_prompt=system_prompt
        )
        
        try:
            # 解析 JSON 响应
            decision_data = json.loads(response)
            
            return RouteDecision(
                query_type=QueryType(decision_data.get("query_type", "unknown")),
                confidence=decision_data.get("confidence", 0.5),
                reasoning=decision_data.get("reasoning", ""),
                recommended_tools=decision_data.get("recommended_tools", []),
                suggested_max_steps=decision_data.get("suggested_max_steps", 5),
                requires_vision=decision_data.get("requires_vision", False)
            )
        except (json.JSONDecodeError, ValueError):
            # 默认路由到 RAG
            return RouteDecision(
                query_type=QueryType.RAG,
                confidence=0.5,
                reasoning="默认路由，无法解析",
                recommended_tools=["vector_search"],
                suggested_max_steps=5
            )
    
    def get_route_prompt(self, query: str, decision: RouteDecision) -> str:
        """生成路由提示词"""
        
        tool_descriptions = {
            "vector_search": "从本地文档库检索相关信息",
            "keyword_search": "用关键词精确搜索",
            "web_search": "搜索互联网",
            "calculator": "执行数学计算",
            "read_file": "读取文件",
            "direct_answer": "直接用知识回答"
        }
        
        tools_intro = "\n".join([
            f"- {tool}: {tool_descriptions.get(tool, '未知工具')}"
            for tool in decision.recommended_tools
        ])
        
        prompt = f"""基于以下路由决策处理查询：

查询类型：{decision.query_type.value}
置信度：{decision.confidence:.0%}
推理过程：{decision.reasoning}

推荐使用的工具：
{tools_intro}

请按照这个决策处理用户查询。"""
        
        return prompt
```

### Phase 2 验收标准
- [ ] Agent 状态管理正常工作
- [ ] 工具注册表功能完整
- [ ] ReAct 推理循环能够执行
- [ ] 查询路由器能正确分类
- [ ] 能够调用多个工具协同工作

---

## 🟡 Phase 3: 双模式系统（Week 5-6）

### 目标
实现 OpenClaw AI 助手模式和 RAG 文档问答模式的可视化切换

### 任务清单

#### 3.1 可爱模式切换按钮（Week 5）

```vue
<!-- components/ModeToggle.vue -->
<template>
  <div class="mode-toggle-container">
    <button 
      class="mode-toggle-btn"
      @click="toggleMode"
      :class="{ 'is-rag': isRAGMode }"
      :title="isRAGMode ? '切换到 AI 助手模式' : '切换到 RAG 文档问答模式'"
    >
      <div class="toggle-track">
        <!-- OpenClaw 侧 -->
        <div class="mode-option openclaw">
          <span class="mode-icon">🤖</span>
          <span class="mode-label">AI助手</span>
        </div>
        
        <!-- 滑动指示器 -->
        <div class="slider" :class="{ 'slide-right': isRAGMode }">
          <div class="slider-icon">
            {{ isRAGMode ? '📚' : '🤖' }}
          </div>
        </div>
        
        <!-- RAG 侧 -->
        <div class="mode-option rag">
          <span class="mode-icon">📚</span>
          <span class="mode-label">文档问答</span>
        </div>
      </div>
      
      <!-- 装饰粒子 -->
      <div class="particles" v-if="animating">
        <span 
          v-for="i in 8" 
          :key="i" 
          class="particle"
          :style="getParticleStyle(i)"
        >
          ✨
        </span>
      </div>
    </button>
    
    <!-- 模式说明 -->
    <transition name="fade-slide">
      <div class="mode-description" :key="currentMode">
        <div class="desc-icon">{{ currentMode === 'openclaw' ? '🔧' : '📄' }}</div>
        <div class="desc-text">
          {{ currentMode === 'openclaw' 
              ? '强大的 AI 助手，可以执行命令、操作文件' 
              : '基于文档的智能问答，所有回答都来自您的文档' }}
        </div>
      </div>
    </transition>
  </div>
</template>

<script>
export default {
  name: 'ModeToggle',
  
  props: {
    initialMode: {
      type: String,
      default: 'rag'
    }
  },
  
  data() {
    return {
      isRAGMode: this.initialMode === 'rag',
      animating: false
    }
  },
  
  computed: {
    currentMode() {
      return this.isRAGMode ? 'rag' : 'openclaw'
    }
  },
  
  methods: {
    toggleMode() {
      this.animating = true
      this.isRAGMode = !this.isRAGMode
      
      // 触发动画
      setTimeout(() => {
        this.animating = false
      }, 800)
      
      // 通知父组件
      this.$emit('mode-change', this.currentMode)
    },
    
    getParticleStyle(index) {
      const angle = (index / 8) * 360
      const delay = index * 0.05
      return {
        '--angle': angle + 'deg',
        '--delay': delay + 's'
      }
    }
  }
}
</script>

<style scoped>
.mode-toggle-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.mode-toggle-btn {
  position: relative;
  padding: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 50px;
  cursor: pointer;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
  transition: transform 0.3s, box-shadow 0.3s;
}

.mode-toggle-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.mode-toggle-btn:active {
  transform: scale(0.95);
}

.toggle-track {
  position: relative;
  display: flex;
  align-items: center;
  background: white;
  border-radius: 40px;
  padding: 8px 16px;
  gap: 8px;
}

.mode-option {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  z-index: 1;
  transition: color 0.4s;
}

.mode-option.openclaw {
  color: #667eea;
}

.mode-option.rag {
  color: #764ba2;
}

.mode-icon {
  font-size: 1.2rem;
}

.mode-label {
  font-size: 0.85rem;
  font-weight: 600;
}

.slider {
  position: absolute;
  top: 8px;
  left: 8px;
  width: calc(50% - 12px);
  height: calc(100% - 16px);
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.slider.slide-right {
  transform: translateX(100%);
}

.slider-icon {
  font-size: 1.3rem;
  animation: bounce 0.3s ease;
}

@keyframes bounce {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.2); }
}

/* 粒子动画 */
.particles {
  position: absolute;
  top: 50%;
  left: 50%;
  pointer-events: none;
}

.particle {
  position: absolute;
  font-size: 0.8rem;
  animation: particle-burst 0.8s ease-out forwards;
  animation-delay: var(--delay);
}

@keyframes particle-burst {
  0% {
    opacity: 1;
    transform: translate(-50%, -50%) rotate(var(--angle)) translateY(0) scale(0);
  }
  100% {
    opacity: 0;
    transform: translate(-50%, -50%) rotate(var(--angle)) translateY(-30px) scale(1);
  }
}

/* 模式说明 */
.mode-description {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: white;
  border-radius: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.desc-icon {
  font-size: 1.2rem;
}

.desc-text {
  font-size: 0.85rem;
  color: #666;
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
</style>
```

#### 3.2 OpenClaw 模式界面（Week 5）

```vue
<!-- components/OpenClawMode.vue -->
<template>
  <div class="openclaw-mode">
    <!-- 模式标识 -->
    <div class="mode-header">
      <div class="mode-badge">
        <span class="badge-icon">🤖</span>
        <span class="badge-text">OpenClaw AI 助手</span>
      </div>
      <p class="mode-description">
        功能强大的 AI 助手，可以帮助你操作系统文件、运行命令、编写代码等
      </p>
    </div>
    
    <!-- 工具面板 -->
    <div class="tools-panel">
      <div class="panel-header">
        <h3>🛠️ 可用工具</h3>
        <span class="tool-count">{{ enabledTools.length }} 个工具已启用</span>
      </div>
      
      <div class="tools-grid">
        <div 
          v-for="category in toolCategories" 
          :key="category.name"
          class="tool-category"
        >
          <h4 class="category-title">{{ category.icon }} {{ category.name }}</h4>
          <div class="category-tools">
            <button
              v-for="tool in category.tools"
              :key="tool.name"
              :class="['tool-btn', { active: tool.enabled, disabled: tool.requiresConfirm && !dangerousModeEnabled }]"
              @click="useTool(tool)"
              :title="tool.description"
            >
              <span class="tool-icon">{{ tool.icon }}</span>
              <span class="tool-name">{{ tool.name }}</span>
              <span v-if="tool.requiresConfirm" class="confirm-badge">⚠️</span>
            </button>
          </div>
        </div>
      </div>
      
      <!-- 危险模式开关 -->
      <div class="dangerous-mode-toggle">
        <label class="toggle-label">
          <input 
            type="checkbox" 
            v-model="dangerousModeEnabled"
          />
          <span class="toggle-switch"></span>
          <span class="toggle-text">
            ⚠️ 启用危险操作
            <small>（允许文件删除、命令执行等）</small>
          </span>
        </label>
      </div>
    </div>
    
    <!-- 对话区域 -->
    <div class="chat-container">
      <div class="messages" ref="messagesContainer">
        <div 
          v-for="(msg, index) in messages" 
          :key="index"
          :class="['message', msg.type]"
        >
          <div class="message-header">
            <span class="role-badge">{{ msg.type === 'user' ? '👤' : '🤖' }}</span>
            <span class="role-name">{{ msg.type === 'user' ? '你' : 'AI' }}</span>
            
            <button 
              v-if="msg.thoughtProcess?.length > 0"
              class="show-thought-btn"
              @click="toggleThoughtProcess(index)"
            >
              🧠 {{ expandedThoughts.includes(index) ? '隐藏' : '显示' }}思考过程
            </button>
          </div>
          
          <!-- 思考过程 -->
          <div v-if="expandedThoughts.includes(index) && msg.thoughtProcess" class="thought-process">
            <div 
              v-for="(step, sIdx) in msg.thoughtProcess"
              :key="sIdx"
              :class="['thought-step', step.type]"
            >
              <div class="step-header">
                <span class="step-icon">
                  {{ step.type === 'thought' ? '💭' : step.type === 'action' ? '⚡' : '👁️' }}
                </span>
                <span class="step-label">步骤 {{ step.step }} - {{ step.type }}</span>
              </div>
              <div class="step-content">{{ step.content }}</div>
              
              <!-- 工具调用详情 -->
              <div v-if="step.type === 'action' && step.metadata?.result" class="tool-result">
                <div class="result-header">📤 工具输出：</div>
                <pre class="result-content">{{ formatResult(step.metadata.result) }}</pre>
              </div>
            </div>
          </div>
          
          <!-- 消息内容 -->
          <div class="message-content" v-html="renderMarkdown(msg.content)"></div>
          
          <!-- 工具调用汇总 -->
          <div v-if="msg.toolCalls?.length > 0" class="tool-summary">
            <span class="summary-label">🛠️ 调用了 {{ msg.toolCalls.length }} 个工具：</span>
            <div class="tool-tags">
              <span 
                v-for="call in msg.toolCalls" 
                :key="call.tool"
                :class="['tool-tag', call.success ? 'success' : 'error']"
              >
                {{ call.tool }}
              </span>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 输入区域 -->
      <div class="input-area">
        <div class="input-toolbar">
          <button 
            class="toolbar-btn"
            @click="attachFile"
            title="附加文件"
          >
            📎
          </button>
          <button 
            class="toolbar-btn"
            @click="attachImage"
            title="附加图片"
            :disabled="!supportsVision"
          >
            🖼️
          </button>
          <button 
            class="toolbar-btn"
            @click="startVoiceInput"
            title="语音输入"
            :disabled="!supportsAudio"
          >
            🎤
          </button>
        </div>
        
        <div class="input-wrapper">
          <textarea
            v-model="inputMessage"
            @keydown.enter.exact.prevent="sendMessage"
            placeholder="输入你的问题或指令..."
            rows="3"
          ></textarea>
          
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
      messages: [],
      inputMessage: '',
      isLoading: false,
      expandedThoughts: [],
      dangerousModeEnabled: false,
      supportsVision: false,
      supportsAudio: false,
      
      toolCategories: [
        {
          name: '文件系统',
          icon: '📁',
          tools: [
            { name: '读取文件', icon: '📄', enabled: true, description: '读取文件内容' },
            { name: '写入文件', icon: '✏️', enabled: true, description: '创建或修改文件', requiresConfirm: true },
            { name: '搜索文件', icon: '🔍', enabled: true, description: '在目录中搜索文件' },
          ]
        },
        {
          name: '系统操作',
          icon: '💻',
          tools: [
            { name: '运行命令', icon: '▶️', enabled: true, description: '执行终端命令', requiresConfirm: true },
            { name: '系统信息', icon: 'ℹ️', enabled: true, description: '查看系统信息' },
          ]
        },
        {
          name: '网络',
          icon: '🌐',
          tools: [
            { name: '网络搜索', icon: '🔎', enabled: true, description: '搜索互联网' },
            { name: '获取网页', icon: '📡', enabled: true, description: '获取网页内容' },
          ]
        }
      ]
    }
  },
  
  computed: {
    enabledTools() {
      const tools = []
      for (const cat of this.toolCategories) {
        for (const tool of cat.tools) {
          if (tool.enabled) {
            tools.push(tool)
          }
        }
      }
      return tools
    }
  },
  
  methods: {
    async sendMessage() {
      if (!this.inputMessage.trim()) return
      
      this.messages.push({
        type: 'user',
        content: this.inputMessage
      })
      
      this.isLoading = true
      this.inputMessage = ''
      
      try {
        const response = await axios.post('/api/openclaw/query', {
          query: this.inputMessage,
          dangerous_mode: this.dangerousModeEnabled
        })
        
        this.messages.push({
          type: 'assistant',
          content: response.data.answer,
          thoughtProcess: response.data.thought_process,
          toolCalls: response.data.tool_results
        })
        
        this.scrollToBottom()
      } catch (error) {
        this.showError('发送失败：' + error.message)
      } finally {
        this.isLoading = false
      }
    },
    
    useTool(tool) {
      if (tool.requiresConfirm && !this.dangerousModeEnabled) {
        this.showWarning('此操作需要先启用危险模式')
        return
      }
      
      this.inputMessage = `[使用工具: ${tool.name}] `
    },
    
    toggleThoughtProcess(index) {
      const idx = this.expandedThoughts.indexOf(index)
      if (idx > -1) {
        this.expandedThoughts.splice(idx, 1)
      } else {
        this.expandedThoughts.push(index)
      }
    },
    
    attachFile() {
      // 实现文件附加
    },
    
    attachImage() {
      // 实现图片附加
    },
    
    startVoiceInput() {
      // 实现语音输入
    },
    
    renderMarkdown(content) {
      // 简单的 Markdown 渲染
      return content
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
        .replace(/```(\w+)?\n([\s\S]*?)```/g, '<pre><code>$2</code></pre>')
        .replace(/\n/g, '<br>')
    },
    
    scrollToBottom() {
      this.$nextTick(() => {
        this.$refs.messagesContainer.scrollTop = this.$refs.messagesContainer.scrollHeight
      })
    }
  },
  
  mounted() {
    // 检测模型能力
    this.checkCapabilities()
  }
}
</script>
```

#### 3.3 RAG 模式界面（Week 6）

```vue
<!-- components/RAGMode.vue -->
<template>
  <div class="rag-mode">
    <!-- 模式标识 -->
    <div class="mode-header">
      <div class="mode-badge">
        <span class="badge-icon">📚</span>
        <span class="badge-text">RAG 文档问答</span>
      </div>
      <p class="mode-description">
        基于您上传的文档进行智能问答，所有回答都有据可依
      </p>
    </div>
    
    <!-- 文档管理 -->
    <div class="document-section">
      <div class="section-header">
        <h3>📄 文档库</h3>
        <button class="upload-btn" @click="triggerUpload">
          + 上传文档
        </button>
        <input 
          type="file" 
          ref="fileInput" 
          @change="handleUpload" 
          multiple 
          accept=".pdf,.docx,.txt,.md,.png,.jpg"
          hidden
        />
      </div>
      
      <!-- 统计卡片 -->
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-icon">📚</div>
          <div class="stat-content">
            <div class="stat-value">{{ documents.length }}</div>
            <div class="stat-label">文档数</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">📦</div>
          <div class="stat-content">
            <div class="stat-value">{{ totalChunks }}</div>
            <div class="stat-label">文本块</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">💰</div>
          <div class="stat-content">
            <div class="stat-value">${{ estimatedCost.toFixed(4) }}</div>
            <div class="stat-label">预估成本</div>
          </div>
        </div>
      </div>
      
      <!-- 文档列表 -->
      <div class="document-list">
        <div 
          v-for="doc in documents" 
          :key="doc.id"
          class="document-item"
        >
          <div class="doc-icon">{{ getDocIcon(doc.type) }}</div>
          <div class="doc-info">
            <div class="doc-name">{{ doc.filename }}</div>
            <div class="doc-meta">
              {{ doc.chunks }} 块 · {{ formatSize(doc.size) }}
            </div>
          </div>
          <div class="doc-actions">
            <button @click="previewDoc(doc)" title="预览">👁️</button>
            <button @click="deleteDoc(doc.id)" title="删除">🗑️</button>
          </div>
        </div>
        
        <div v-if="documents.length === 0" class="empty-state">
          <div class="empty-icon">📭</div>
          <p>还没有上传文档</p>
          <p class="hint">点击上方按钮上传文档开始使用</p>
        </div>
      </div>
    </div>
    
    <!-- 对话区域 -->
    <div class="chat-container">
      <div class="messages" ref="messagesContainer">
        <!-- 消息列表 -->
        <div 
          v-for="(msg, index) in messages" 
          :key="index"
          :class="['message', msg.type]"
        >
          <div class="message-header">
            <span>{{ msg.type === 'user' ? '👤' : '🤖' }}</span>
          </div>
          
          <div class="message-content">{{ msg.content }}</div>
          
          <!-- 来源文档 -->
          <div v-if="msg.sources?.length > 0" class="sources-section">
            <div class="sources-header">
              <span>📚 参考文档 ({{ msg.sources.length }})</span>
            </div>
            <div class="sources-list">
              <div 
                v-for="source in msg.sources"
                :key="source.id"
                class="source-item"
                @click="showSourceDetail(source)"
              >
                <span class="source-name">{{ source.filename }}</span>
                <span class="source-score">
                  {{ (source.relevance * 100).toFixed(0) }}%
                </span>
              </div>
            </div>
          </div>
          
          <!-- 检索详情 -->
          <div v-if="msg.retrievedChunks" class="retrieval-details">
            <button 
              class="toggle-details"
              @click="toggleDetails(index)"
            >
              📖 {{ expandedDetails.includes(index) ? '收起' : '查看' }} 检索详情
            </button>
            
            <div v-if="expandedDetails.includes(index)" class="chunks-list">
              <div 
                v-for="(chunk, cIdx) in msg.retrievedChunks"
                :key="cIdx"
                class="chunk-item"
              >
                <div class="chunk-header">
                  <span class="chunk-index">块 {{ cIdx + 1 }}</span>
                  <span class="chunk-score">
                    {{ (chunk.relevance * 100).toFixed(0) }}%
                  </span>
                </div>
                <div class="chunk-text">{{ chunk.text }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 输入区域 -->
      <div class="input-area">
        <div class="input-toolbar">
          <button 
            class="toolbar-btn"
            @click="attachImage"
            title="附加图片"
            :disabled="!supportsVision"
          >
            🖼️
          </button>
        </div>
        
        <div class="input-wrapper">
          <input
            type="text"
            v-model="inputMessage"
            @keyup.enter="sendMessage"
            placeholder="基于文档提问..."
            :disabled="documents.length === 0 || isLoading"
          />
          <button 
            class="send-btn"
            @click="sendMessage"
            :disabled="!inputMessage.trim() || documents.length === 0 || isLoading"
          >
            {{ isLoading ? '检索中...' : '发送' }}
          </button>
        </div>
        
        <div v-if="documents.length === 0" class="warning">
          ⚠️ 请先上传文档才能提问
        </div>
      </div>
    </div>
  </div>
</template>
```

### Phase 3 验收标准
- [ ] 可爱模式切换按钮正常工作
- [ ] OpenClaw 模式界面完整
- [ ] RAG 模式界面完整
- [ ] 两种模式能正确切换
- [ ] 模式状态能持久保存

---

## 🟢 Phase 4: 多模态交互（Week 7-8）

### 目标
实现图片理解和语音交互功能，让系统能够：
- 自动检测模型是否支持图片理解
- 支持发送图片让 AI 分析
- 支持语音输入和语音输出
- 提供多媒体交互体验

### 任务清单

#### 4.1 图片理解系统（Week 7）

**Step 4.1.1: 能力检测**

```python
# backend/services/vision_detector.py

class VisionCapabilityDetector:
    """视觉能力检测器"""
    
    # 支持视觉的模型列表
    VISION_CAPABLE_MODELS = {
        "openai": [
            "gpt-4o", "gpt-4o-mini",
            "gpt-4-turbo", "gpt-4-vision-preview"
        ],
        "anthropic": [
            "claude-3-5-sonnet-20241022", "claude-3-opus-20240229",
            "claude-3-sonnet-20240229", "claude-3-haiku-20240307"
        ],
        "google": [
            "gemini-1.5-pro", "gemini-1.5-flash",
            "gemini-1.0-pro-vision"
        ]
    }
    
    def is_vision_capable(self, provider: str, model: str) -> bool:
        """检测模型是否支持视觉"""
        if provider not in self.VISION_CAPABLE_MODELS:
            return False
        
        models = self.VISION_CAPABLE_MODELS[provider]
        return any(model.startswith(m) for m in models)
    
    def get_vision_instructions(self, provider: str, model: str) -> str:
        """获取视觉使用说明"""
        if not self.is_vision_capable(provider, model):
            return "⚠️ 当前模型不支持图片理解功能"
        
        return """✅ 当前模型支持图片理解
支持的操作：
• 上传图片让 AI 分析
• 图片问答（如"这张图里有什么？"）
• 图表解读
• 截图分析
• 文档扫描理解"""
```

**Step 4.1.2: 图片处理**

```python
# backend/services/image_processor.py

import io
from PIL import Image
from typing import Tuple

class ImageProcessor:
    """图片处理器"""
    
    MAX_DIMENSION = 2048  # 最大边长
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    SUPPORTED_FORMATS = ['png', 'jpg', 'jpeg', 'gif', 'webp']
    
    def process_image(self, image_bytes: bytes) -> Tuple[bytes, dict]:
        """
        处理图片
        
        Returns:
            (processed_bytes, metadata)
        """
        img = Image.open(io.BytesIO(image_bytes))
        original_size = img.size
        original_format = img.format
        
        # 1. 转换 RGBA 到 RGB（如果需要）
        if img.mode == 'RGBA':
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])
            img = background
        
        # 2. 调整尺寸
        img = self._resize_if_needed(img)
        
        # 3. 优化质量
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=85, optimize=True)
        processed_bytes = output.getvalue()
        
        # 4. 压缩到限制大小
        while len(processed_bytes) > self.MAX_FILE_SIZE:
            img = img.resize((int(img.size[0] * 0.9), int(img.size[1] * 0.9)), Image.LANCZOS)
            output = io.BytesIO()
            img.save(output, format='JPEG', quality=85, optimize=True)
            processed_bytes = output.getvalue()
        
        metadata = {
            "original_size": original_size,
            "processed_size": img.size,
            "format": original_format,
            "size_bytes": len(processed_bytes)
        }
        
        return processed_bytes, metadata
    
    def _resize_if_needed(self, img: Image.Image) -> Image.Image:
        """如果图片过大则调整尺寸"""
        width, height = img.size
        
        if width > self.MAX_DIMENSION or height > self.MAX_DIMENSION:
            if width > height:
                new_width = self.MAX_DIMENSION
                new_height = int(height * (self.MAX_DIMENSION / width))
            else:
                new_height = self.MAX_DIMENSION
                new_width = int(width * (self.MAX_DIMENSION / height))
            
            img = img.resize((new_width, new_height), Image.LANCZOS)
        
        return img
```

**Step 4.1.3: 多模态 API 调用**

```python
# backend/services/multimodal_generator.py

class MultimodalGenerator:
    """多模态内容生成器"""
    
    def __init__(self, llm_provider):
        self.llm = llm_provider
        self.image_processor = ImageProcessor()
        self.vision_detector = VisionCapabilityDetector()
    
    async def generate_with_image(
        self,
        query: str,
        image_bytes: bytes,
        model: str
    ) -> dict:
        """生成带图片的响应"""
        
        # 1. 检测能力
        if not self.vision_detector.is_vision_capable(self.llm.provider, model):
            return {
                "success": False,
                "error": f"当前模型 {model} 不支持图片理解",
                "suggestion": "请切换到支持视觉的模型（如 GPT-4o）"
            }
        
        # 2. 处理图片
        processed_image, metadata = self.image_processor.process_image(image_bytes)
        
        # 3. 转换为 base64
        image_base64 = base64.b64encode(processed_image).decode()
        
        # 4. 构建多模态消息
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": query
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_base64}"
                        }
                    }
                ]
            }
        ]
        
        # 5. 调用 API
        try:
            response = await self.llm.chat_completion(messages, model)
            return {
                "success": True,
                "answer": response["content"],
                "metadata": metadata,
                "model": model
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
```

**Step 4.1.4: 前端图片上传组件**

```vue
<!-- components/ImageUploader.vue -->
<template>
  <div class="image-uploader">
    <!-- 图片预览 -->
    <div v-if="previewUrl" class="image-preview">
      <img :src="previewUrl" alt="Preview" />
      <button class="remove-btn" @click="removeImage">×</button>
    </div>
    
    <!-- 上传区域 -->
    <div v-else class="upload-zone" @click="triggerUpload">
      <div class="upload-content">
        <span class="upload-icon">🖼️</span>
        <p>点击上传图片</p>
        <small>支持 PNG, JPG, GIF (最大 10MB)</small>
      </div>
      <input
        type="file"
        ref="fileInput"
        @change="handleFileSelect"
        accept="image/*"
        hidden
      />
    </div>
    
    <!-- 图片输入框 -->
    <div v-if="previewUrl" class="query-input">
      <input
        v-model="query"
        type="text"
        placeholder="关于这张图片，你想问什么？"
        @keyup.enter="submitQuery"
      />
      <button @click="submitQuery" :disabled="!query">发送</button>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      selectedFile: null,
      previewUrl: null,
      query: '',
      uploading: false
    }
  },
  
  methods: {
    triggerUpload() {
      this.$refs.fileInput.click()
    },
    
    async handleFileSelect(event) {
      const file = event.target.files[0]
      if (!file) return
      
      // 验证文件
      if (!this.validateFile(file)) return
      
      this.selectedFile = file
      this.previewUrl = URL.createObjectURL(file)
    },
    
    validateFile(file) {
      const maxSize = 10 * 1024 * 1024 // 10MB
      if (file.size > maxSize) {
        this.$emit('error', '文件过大，请选择小于 10MB 的图片')
        return false
      }
      
      const allowedTypes = ['image/png', 'image/jpeg', 'image/gif', 'image/webp']
      if (!allowedTypes.includes(file.type)) {
        this.$emit('error', '不支持的图片格式')
        return false
      }
      
      return true
    },
    
    async submitQuery() {
      if (!this.query.trim() || !this.selectedFile) return
      
      this.uploading = true
      
      try {
        const formData = new FormData()
        formData.append('image', this.selectedFile)
        formData.append('query', this.query)
        
        const response = await axios.post('/api/vision/query', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })
        
        this.$emit('response', response.data)
        this.reset()
      } catch (error) {
        this.$emit('error', error.message)
      } finally {
        this.uploading = false
      }
    },
    
    removeImage() {
      this.selectedFile = null
      this.previewUrl = null
      this.query = ''
    },
    
    reset() {
      this.$refs.fileInput.value = ''
      this.removeImage()
    }
  }
}
</script>
```

#### 4.2 语音交互系统（Week 8）

**Step 4.2.1: 语音识别**

```python
# backend/services/speech_recognizer.py

import asyncio
import base64
from typing import Optional

class SpeechRecognizer:
    """语音识别器"""
    
    def __init__(self):
        # 语音识别配置
        self.sample_rate = 16000
        self.language = "zh-CN"  # 中文
        self.timeout = 30  # 超时时间
    
    async def recognize_from_bytes(
        self,
        audio_bytes: bytes,
        provider: str = "openai"
    ) -> dict:
        """
        从字节数据识别语音
        
        Args:
            audio_bytes: 音频数据
            provider: 识别提供商
            
        Returns:
            {"success": bool, "text": str, "duration": float}
        """
        try:
            if provider == "openai":
                return await self._recognize_openai(audio_bytes)
            elif provider == "google":
                return await self._recognize_google(audio_bytes)
            else:
                raise ValueError(f"不支持的提供商: {provider}")
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "text": ""
            }
    
    async def _recognize_openai(self, audio_bytes: bytes) -> dict:
        """使用 OpenAI Whisper 识别"""
        from openai import AsyncOpenAI
        
        client = AsyncOpenAI()
        
        # 将音频写入临时文件
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            f.write(audio_bytes)
            temp_path = f.name
        
        try:
            with open(temp_path, "rb") as audio_file:
                transcript = await client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="zh"
                )
            
            return {
                "success": True,
                "text": transcript.text,
                "duration": 0  # TODO: 计算时长
            }
        finally:
            os.unlink(temp_path)
```

**Step 4.2.2: 语音合成**

```python
# backend/services/speech_synthesizer.py

class SpeechSynthesizer:
    """语音合成器"""
    
    VOICES = {
        "openai": {
            "alloy": "男声，中性质感",
            "echo": "男声，温暖质感",
            "fable": "男声，英式口音",
            "onyx": "男声，深沉质感",
            "nova": "女声，清亮质感",
            "shimmer": "女声，柔和质感"
        },
        "google": {
            "zh-CN-Wavenet-A": "女声，中文",
            "zh-CN-Wavenet-B": "男声，中文"
        }
    }
    
    def __init__(self):
        self.default_provider = "openai"
        self.default_voice = "nova"
    
    async def synthesize(
        self,
        text: str,
        provider: str = None,
        voice: str = None,
        speed: float = 1.0
    ) -> bytes:
        """
        合成语音
        
        Args:
            text: 要合成的文本
            provider: TTS 提供商
            voice: 声音选择
            speed: 语速 (0.25 - 4.0)
            
        Returns:
            音频字节数据
        """
        provider = provider or self.default_provider
        voice = voice or self.default_voice
        
        if provider == "openai":
            return await self._synthesize_openai(text, voice, speed)
        else:
            raise ValueError(f"不支持的提供商: {provider}")
    
    async def _synthesize_openai(
        self,
        text: str,
        voice: str,
        speed: float
    ) -> bytes:
        """使用 OpenAI TTS"""
        from openai import AsyncOpenAI
        
        client = AsyncOpenAI()
        
        response = await client.audio.speech.create(
            model="tts-1",
            voice=voice,
            input=text,
            speed=speed
        )
        
        # 返回字节数据
        return response.content
```

**Step 4.2.3: 前端语音组件**

```vue
<!-- components/VoiceInput.vue -->
<template>
  <div class="voice-input">
    <!-- 录音按钮 -->
    <button
      :class="['mic-button', { recording: isRecording }]"
      @mousedown="startRecording"
      @mouseup="stopRecording"
      @mouseleave="stopRecording"
      :disabled="!isSupported"
    >
      <span class="mic-icon">{{ isRecording ? '🔴' : '🎤' }}</span>
    </button>
    
    <!-- 录音时长 -->
    <div v-if="isRecording" class="recording-info">
      <span class="duration">{{ formatDuration(recordingDuration) }}</span>
      <span class="waveform">▂▃▅▇</span>
    </div>
    
    <!-- 识别结果 -->
    <div v-if="recognizedText" class="recognized-text">
      <span class="label">识别结果：</span>
      <span class="text">{{ recognizedText }}</span>
      <button class="retry-btn" @click="clearText">×</button>
    </div>
    
    <!-- 播放按钮 -->
    <button
      v-if="audioUrl"
      class="play-button"
      @click="togglePlayback"
    >
      {{ isPlaying ? '⏸️' : '▶️' }}
    </button>
  </div>
</template>

<script>
export default {
  data() {
    return {
      isRecording: false,
      isPlaying: false,
      isSupported: false,
      recordingDuration: 0,
      recognizedText: '',
      audioUrl: null,
      mediaRecorder: null,
      audioChunks: []
    }
  },
  
  mounted() {
    this.checkSupport()
  },
  
  methods: {
    checkSupport() {
      this.isSupported = !!(navigator.mediaDevices && 
                          navigator.mediaDevices.getUserMedia)
    },
    
    async startRecording() {
      if (!this.isSupported) return
      
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
          audio: true 
        })
        
        this.mediaRecorder = new MediaRecorder(stream)
        this.audioChunks = []
        
        this.mediaRecorder.ondataavailable = (e) => {
          this.audioChunks.push(e.data)
        }
        
        this.mediaRecorder.onstop = () => {
          this.sendToServer()
        }
        
        this.mediaRecorder.start()
        this.isRecording = true
        this.startDurationTimer()
        
      } catch (error) {
        console.error('无法访问麦克风:', error)
        this.$emit('error', '无法访问麦克风，请检查权限设置')
      }
    },
    
    stopRecording() {
      if (this.mediaRecorder && this.isRecording) {
        this.mediaRecorder.stop()
        this.isRecording = false
        this.stopDurationTimer()
      }
    },
    
    startDurationTimer() {
      this.recordingDuration = 0
      this.timer = setInterval(() => {
        this.recordingDuration++
      }, 1000)
    },
    
    stopDurationTimer() {
      if (this.timer) {
        clearInterval(this.timer)
      }
    },
    
    async sendToServer() {
      const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' })
      
      const formData = new FormData()
      formData.append('audio', audioBlob, 'recording.webm')
      
      try {
        const response = await axios.post('/api/speech/recognize', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })
        
        if (response.data.success) {
          this.recognizedText = response.data.text
          this.$emit('recognized', this.recognizedText)
        } else {
          this.$emit('error', response.data.error)
        }
      } catch (error) {
        this.$emit('error', '语音识别失败')
      }
    },
    
    clearText() {
      this.recognizedText = ''
    },
    
    togglePlayback() {
      if (!this.audioUrl) return
      
      const audio = new Audio(this.audioUrl)
      
      if (this.isPlaying) {
        audio.pause()
      } else {
        audio.play()
      }
      
      this.isPlaying = !this.isPlaying
    },
    
    formatDuration(seconds) {
      const mins = Math.floor(seconds / 60)
      const secs = seconds % 60
      return `${mins}:${secs.toString().padStart(2, '0')}`
    }
  }
}
</script>
```

**Step 4.2.4: 语音播放组件**

```vue
<!-- components/VoiceOutput.vue -->
<template>
  <div v-if="isPlaying" class="voice-output">
    <button class="stop-btn" @click="stopPlayback">
      ⏹️ 停止
    </button>
    <div class="audio-visualizer">
      <div 
        v-for="i in 12" 
        :key="i"
        :class="['bar', { active: isPlaying }]"
        :style="{ animationDelay: (i * 0.1) + 's' }"
      ></div>
    </div>
    <span class="status">正在播放...</span>
  </div>
</template>

<script>
export default {
  props: {
    audioUrl: {
      type: String,
      required: true
    }
  },
  
  data() {
    return {
      isPlaying: true,
      audio: null
    }
  },
  
  mounted() {
    this.startPlayback()
  },
  
  methods: {
    startPlayback() {
      this.audio = new Audio(this.audioUrl)
      
      this.audio.onended = () => {
        this.isPlaying = false
        this.$emit('ended')
      }
      
      this.audio.play()
    },
    
    stopPlayback() {
      if (this.audio) {
        this.audio.pause()
        this.audio.currentTime = 0
      }
      this.isPlaying = false
      this.$emit('ended')
    }
  },
  
  beforeUnmount() {
    this.stopPlayback()
  }
}
</script>
```

### Phase 4 验收标准
- [ ] 能自动检测模型是否支持视觉
- [ ] 图片上传和预览正常
- [ ] 图片理解功能工作正常
- [ ] 语音输入识别正常
- [ ] 语音输出播放正常
- [ ] 多模态切换流畅

---

## 🔵 Phase 5: 定时任务系统（Week 9-10）

### 目标
实现完整的定时任务和提醒系统，让 AI 助手能够：
- 创建和管理定时任务
- 设置任务提醒
- 启用/禁用任务
- 任务到期自动提醒

### 任务清单

#### 5.1 任务数据模型

```python
# backend/models/scheduled_task.py

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional, List
from enum import Enum

class TaskStatus(Enum):
    PENDING = "pending"      # 等待中
    ACTIVE = "active"       # 已启用
    PAUSED = "paused"       # 已暂停
    COMPLETED = "completed" # 已完成
    FAILED = "failed"       # 执行失败

class TaskFrequency(Enum):
    ONCE = "once"           # 单次
    DAILY = "daily"         # 每天
    WEEKLY = "weekly"       # 每周
    MONTHLY = "monthly"     # 每月

@dataclass
class ScheduledTask:
    """定时任务"""
    id: str
    name: str
    description: str
    task_type: str  # "reminder", "action", "report"
    
    # 时间设置
    frequency: TaskFrequency = TaskFrequency.ONCE
    start_time: datetime
    end_time: Optional[datetime] = None
    
    # 任务内容
    message: str
    action_config: dict = field(default_factory=dict)
    
    # 状态
    status: TaskStatus = TaskStatus.PENDING
    is_enabled: bool = True
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    run_count: int = 0
    max_runs: Optional[int] = None
    
    # 设置
    notify_before: int = 0  # 提前多少分钟提醒
    repeat_interval: Optional[int] = None  # 重复间隔（秒）
    
    # 元数据
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def should_run(self) -> bool:
        """判断是否应该执行"""
        if not self.is_enabled:
            return False
        
        if self.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
            return False
        
        if self.max_runs and self.run_count >= self.max_runs:
            self.status = TaskStatus.COMPLETED
            return False
        
        now = datetime.now()
        
        if self.next_run and now >= self.next_run:
            return True
        
        return False
    
    def calculate_next_run(self) -> Optional[datetime]:
        """计算下次执行时间"""
        if self.frequency == TaskFrequency.ONCE:
            return None
        
        if not self.next_run:
            return self.start_time
        
        delta_map = {
            TaskFrequency.DAILY: timedelta(days=1),
            TaskFrequency.WEEKLY: timedelta(weeks=1),
            TaskFrequency.MONTHLY: timedelta(days=30)
        }
        
        return self.next_run + delta_map.get(self.frequency, timedelta(days=1))
```

#### 5.2 任务管理器

```python
# backend/services/task_manager.py

import asyncio
from typing import Dict, List, Optional
from datetime import datetime
import json

class TaskManager:
    """任务管理器"""
    
    def __init__(self):
        self.tasks: Dict[str, ScheduledTask] = {}
        self.running = False
        self.check_interval = 60  # 每60秒检查一次
    
    async def start(self):
        """启动任务调度器"""
        self.running = True
        asyncio.create_task(self._scheduler_loop())
    
    async def stop(self):
        """停止任务调度器"""
        self.running = False
    
    async def _scheduler_loop(self):
        """调度循环"""
        while self.running:
            try:
                await self._check_and_run_tasks()
            except Exception as e:
                print(f"调度器错误: {e}")
            
            await asyncio.sleep(self.check_interval)
    
    async def _check_and_run_tasks(self):
        """检查并运行到期的任务"""
        now = datetime.now()
        
        for task_id, task in list(self.tasks.items()):
            if task.should_run():
                await self._execute_task(task)
    
    async def _execute_task(self, task: ScheduledTask):
        """执行任务"""
        try:
            task.last_run = datetime.now()
            task.run_count += 1
            
            # 根据任务类型执行
            if task.task_type == "reminder":
                await self._send_reminder(task)
            elif task.task_type == "action":
                await self._execute_action(task)
            elif task.task_type == "report":
                await self._generate_report(task)
            
            # 计算下次执行时间
            task.next_run = task.calculate_next_run()
            
            if not task.next_run:
                task.status = TaskStatus.COMPLETED
            
            # 保存任务状态
            self._save_task(task)
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.last_error = str(e)
    
    async def _send_reminder(self, task: ScheduledTask):
        """发送提醒"""
        # 发送通知
        notification = {
            "type": "reminder",
            "title": task.name,
            "message": task.message,
            "task_id": task.id,
            "time": task.next_run.isoformat() if task.next_run else None
        }
        
        # 可以通过 WebSocket、邮件、桌面通知等方式发送
        await self._send_notification(notification)
    
    async def _send_notification(self, notification: dict):
        """发送通知"""
        # TODO: 实现通知发送逻辑
        # 可以是 WebSocket、邮件、桌面通知等
        print(f"发送通知: {notification}")
```

#### 5.3 任务管理 API

```python
# backend/api/task_routes.py

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

router = APIRouter(prefix="/api/tasks")

class TaskCreateRequest(BaseModel):
    name: str
    description: str = ""
    task_type: str = "reminder"
    message: str
    frequency: str = "once"
    start_time: str  # ISO 格式时间
    end_time: Optional[str] = None
    repeat_interval: Optional[int] = None
    is_enabled: bool = True

class TaskUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    message: Optional[str] = None
    is_enabled: Optional[bool] = None
    frequency: Optional[str] = None

@router.post("/")
async def create_task(request: TaskCreateRequest):
    """创建任务"""
    task = task_manager.create_task(request)
    return {"success": True, "task": task}

@router.get("/")
async def list_tasks(enabled_only: bool = False):
    """列出所有任务"""
    tasks = task_manager.list_tasks(enabled_only)
    return {"tasks": tasks}

@router.get("/{task_id}")
async def get_task(task_id: str):
    """获取任务详情"""
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return task

@router.put("/{task_id}")
async def update_task(task_id: str, request: TaskUpdateRequest):
    """更新任务"""
    task = task_manager.update_task(task_id, request)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"success": True, "task": task}

@router.delete("/{task_id}")
async def delete_task(task_id: str):
    """删除任务"""
    success = task_manager.delete_task(task_id)
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"success": True}

@router.post("/{task_id}/toggle")
async def toggle_task(task_id: str):
    """启用/禁用任务"""
    task = task_manager.toggle_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"success": True, "is_enabled": task.is_enabled}

@router.post("/{task_id}/run")
async def run_task_now(task_id: str):
    """立即执行任务"""
    task = task_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    await task_manager._execute_task(task)
    return {"success": True, "message": "任务已执行"}
```

#### 5.4 前端任务管理组件

```vue
<!-- components/TaskManager.vue -->
<template>
  <div class="task-manager">
    <!-- 任务列表 -->
    <div class="task-list">
      <div class="list-header">
        <h3>⏰ 定时任务</h3>
        <button class="add-btn" @click="showCreateDialog = true">
          + 新建任务
        </button>
      </div>
      
      <div class="tasks">
        <div 
          v-for="task in tasks"
          :key="task.id"
          :class="['task-item', { disabled: !task.is_enabled }]"
        >
          <div class="task-status">
            <button 
              class="toggle-btn"
              :class="{ active: task.is_enabled }"
              @click="toggleTask(task)"
            >
              {{ task.is_enabled ? '🔔' : '🔕' }}
            </button>
          </div>
          
          <div class="task-content">
            <div class="task-name">{{ task.name }}</div>
            <div class="task-description">{{ task.description }}</div>
            <div class="task-schedule">
              <span class="schedule-icon">🕐</span>
              {{ formatSchedule(task) }}
            </div>
            <div v-if="task.next_run" class="task-next">
              下次执行：{{ formatDateTime(task.next_run) }}
            </div>
          </div>
          
          <div class="task-actions">
            <button @click="editTask(task)" title="编辑">✏️</button>
            <button @click="runNow(task)" title="立即执行">▶️</button>
            <button @click="deleteTask(task.id)" title="删除">🗑️</button>
          </div>
        </div>
        
        <div v-if="tasks.length === 0" class="empty-state">
          <div class="empty-icon">📅</div>
          <p>还没有定时任务</p>
          <p class="hint">创建一个任务，让 AI 助手提醒你</p>
        </div>
      </div>
    </div>
    
    <!-- 创建/编辑对话框 -->
    <div v-if="showCreateDialog" class="modal">
      <div class="modal-content">
        <div class="modal-header">
          <h3>{{ editingTask ? '编辑任务' : '新建任务' }}</h3>
          <button class="close-btn" @click="closeDialog">×</button>
        </div>
        
        <div class="modal-body">
          <!-- 任务名称 -->
          <div class="form-group">
            <label>任务名称</label>
            <input 
              v-model="taskForm.name" 
              type="text"
              placeholder="给任务起个名字"
            />
          </div>
          
          <!-- 任务描述 -->
          <div class="form-group">
            <label>描述</label>
            <textarea 
              v-model="taskForm.description"
              placeholder="任务的详细描述"
              rows="3"
            ></textarea>
          </div>
          
          <!-- 提醒内容 -->
          <div class="form-group">
            <label>提醒内容</label>
            <textarea 
              v-model="taskForm.message"
              placeholder="要提醒的内容"
              rows="2"
            ></textarea>
          </div>
          
          <!-- 执行频率 -->
          <div class="form-group">
            <label>执行频率</label>
            <select v-model="taskForm.frequency">
              <option value="once">单次</option>
              <option value="daily">每天</option>
              <option value="weekly">每周</option>
              <option value="monthly">每月</option>
            </select>
          </div>
          
          <!-- 开始时间 -->
          <div class="form-group">
            <label>开始时间</label>
            <input 
              v-model="taskForm.start_time"
              type="datetime-local"
            />
          </div>
          
          <!-- 启用状态 -->
          <div class="form-group">
            <label class="checkbox-label">
              <input 
                type="checkbox"
                v-model="taskForm.is_enabled"
              />
              <span>立即启用</span>
            </label>
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="cancel-btn" @click="closeDialog">取消</button>
          <button class="save-btn" @click="saveTask">
            {{ editingTask ? '保存修改' : '创建任务' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      tasks: [],
      showCreateDialog: false,
      editingTask: null,
      taskForm: {
        name: '',
        description: '',
        message: '',
        frequency: 'once',
        start_time: '',
        is_enabled: true
      }
    }
  },
  
  mounted() {
    this.loadTasks()
  },
  
  methods: {
    async loadTasks() {
      try {
        const response = await axios.get('/api/tasks/')
        this.tasks = response.data.tasks
      } catch (error) {
        console.error('加载任务失败:', error)
      }
    },
    
    async saveTask() {
      try {
        if (this.editingTask) {
          await axios.put(`/api/tasks/${this.editingTask.id}`, this.taskForm)
        } else {
          await axios.post('/api/tasks/', this.taskForm)
        }
        this.closeDialog()
        this.loadTasks()
      } catch (error) {
        console.error('保存任务失败:', error)
      }
    },
    
    async toggleTask(task) {
      try {
        await axios.post(`/api/tasks/${task.id}/toggle`)
        task.is_enabled = !task.is_enabled
      } catch (error) {
        console.error('切换任务状态失败:', error)
      }
    },
    
    async deleteTask(taskId) {
      if (!confirm('确定要删除这个任务吗？')) return
      
      try {
        await axios.delete(`/api/tasks/${taskId}`)
        this.loadTasks()
      } catch (error) {
        console.error('删除任务失败:', error)
      }
    },
    
    editTask(task) {
      this.editingTask = task
      this.taskForm = { ...task }
      this.showCreateDialog = true
    },
    
    async runNow(task) {
      try {
        await axios.post(`/api/tasks/${task.id}/run`)
        alert('任务已执行')
      } catch (error) {
        console.error('执行任务失败:', error)
      }
    },
    
    closeDialog() {
      this.showCreateDialog = false
      this.editingTask = null
      this.taskForm = {
        name: '',
        description: '',
        message: '',
        frequency: 'once',
        start_time: '',
        is_enabled: true
      }
    },
    
    formatSchedule(task) {
      const freqMap = {
        once: '单次',
        daily: '每天',
        weekly: '每周',
        monthly: '每月'
      }
      return freqMap[task.frequency] || task.frequency
    },
    
    formatDateTime(dt) {
      if (!dt) return ''
      const date = new Date(dt)
      return date.toLocaleString('zh-CN')
    }
  }
}
</script>
```

### Phase 5 验收标准
- [ ] 能够创建、编辑、删除任务
- [ ] 任务能够按时执行
- [ ] 能够启用/禁用任务
- [ ] 能够立即执行任务
- [ ] 任务列表显示正确
- [ ] 任务到期能够提醒

---

## 🟣 Phase 6: UI 优化 + 完善（Week 11-12）

### 目标
提升用户体验，完善界面细节，优化性能

### 任务清单

#### 6.1 现代化 UI 组件库

```vue
<!-- components/ui/ModernButton.vue -->
<template>
  <button
    :class="[
      'modern-btn',
      `btn-${type}`,
      `btn-${size}`,
      { 'btn-loading': loading, 'btn-block': block }
    ]"
    :disabled="disabled || loading"
    @click="$emit('click', $event)"
  >
    <span v-if="loading" class="btn-spinner"></span>
    <span class="btn-content" :class="{ hidden: loading }">
      <slot></slot>
    </span>
  </button>
</template>

<script>
export default {
  name: 'ModernButton',
  props: {
    type: {
      type: String,
      default: 'primary',
      validator: v => ['primary', 'secondary', 'success', 'warning', 'danger', 'ghost'].includes(v)
    },
    size: {
      type: String,
      default: 'medium',
      validator: v => ['small', 'medium', 'large'].includes(v)
    },
    loading: Boolean,
    disabled: Boolean,
    block: Boolean
  }
}
</script>

<style scoped>
.modern-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  position: relative;
  overflow: hidden;
}

.modern-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.2),
    transparent
  );
  transition: left 0.5s;
}

.modern-btn:hover::before {
  left: 100%;
}

.modern-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 类型变体 */
.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-secondary {
  background: #f1f3f5;
  color: #495057;
}

.btn-success {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: white;
}

.btn-danger {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: white;
}

/* 尺寸 */
.btn-small {
  padding: 6px 12px;
  font-size: 0.85rem;
}

.btn-medium {
  padding: 10px 20px;
  font-size: 1rem;
}

.btn-large {
  padding: 14px 28px;
  font-size: 1.1rem;
}

.btn-block {
  width: 100%;
}
</style>
```

#### 6.2 动画效果

```css
/* animations.css */

/* 淡入淡出 */
@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes fadeOut {
  from { opacity: 1; }
  to { opacity: 0; }
}

/* 滑入滑出 */
@keyframes slideInFromRight {
  from { transform: translateX(100%); opacity: 0; }
  to { transform: translateX(0); opacity: 1; }
}

@keyframes slideInFromLeft {
  from { transform: translateX(-100%); opacity: 0; }
  to { transform: translateX(0); opacity: 1; }
}

/* 缩放 */
@keyframes scaleIn {
  from { transform: scale(0.8); opacity: 0; }
  to { transform: scale(1); opacity: 1; }
}

/* 脉冲 */
@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

/* 弹性 */
@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

/* 加载旋转 */
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* 组合动画 */
.fade-in {
  animation: fadeIn 0.3s ease-out;
}

.slide-in {
  animation: slideInFromRight 0.4s ease-out;
}

.scale-in {
  animation: scaleIn 0.3s ease-out;
}
```

### Phase 6 验收标准
- [ ] UI 整体美观协调
- [ ] 动画流畅自然
- [ ] 响应速度快
- [ ] 移动端适配良好
- [ ] 无障碍访问支持
- [ ] 可作为展示项目使用

---

## 📊 完整功能清单

### 核心功能（必须实现）
- ✅ 双模式切换
- ✅ AI 助手对话
- ✅ RAG 文档问答
- ✅ API 配置管理
- ✅ 多模型支持

### 高级功能（重要）
- 🔲 图片理解
- 🔲 语音交互
- 🔲 定时任务
- 🔲 使用统计
- 🔲 错误重试

### 增强功能（完善）
- 🔲 导出导入
- 🔲 性能监控
- 🔲 通知提醒
- 🔲 代码高亮
- 🔲 Markdown 渲染

### 优化功能（锦上添花）
- 🔲 移动端适配
- 🔲 深色模式优化
- 🔲 快捷键支持
- 🔲 无障碍访问
- 🔲 国际化

---

## 🎓 学习价值

通过完成这个项目，你将掌握：

### 前端技能
1. Vue 3 Composition API 深入理解
2. 状态管理（Pinia）
3. 组件库设计
4. CSS 动画和过渡
5. 响应式设计
6. Web APIs（媒体、通知等）

### 后端技能
1. FastAPI 高级用法
2. 异步编程（asyncio）
3. 向量数据库应用
4. LLM API 集成
5. 中间件和认证
6. 数据库设计

### AI/ML 技能
1. RAG 系统设计
2. Agent 系统原理
3. ReAct 推理模式
4. 多模态 AI 应用
5. Embedding 和向量搜索
6. Prompt 工程

### 工程化技能
1. 项目架构设计
2. 代码规范和文档
3. 错误处理和日志
4. 性能优化
5. 测试策略
6. CI/CD 基础

---

## 🚀 快速开始

### 环境准备
```bash
# Python 3.10+
python --version

# Node.js 18+
node --version

# Git
git --version
```

### 克隆项目
```bash
git clone <your-repo-url>
cd nexus
```

### 安装依赖
```bash
# 后端
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 前端
cd frontend
npm install
```

### 启动项目
```bash
# 后端
cd backend
uvicorn main:app --reload --port 8000

# 前端（另一个终端）
cd frontend
npm run dev
```

### 访问应用
打开浏览器访问 http://localhost:5173

---

## 📚 推荐学习资源

### AI/LLM
- [OpenAI API 文档](https://platform.openai.com/docs)
- [Anthropic Claude 文档](https://docs.anthropic.com/)
- [LangChain 文档](https://python.langchain.com/)
- [RAG 最佳实践](https://www.pinecone.io/learn/)

### 前端
- [Vue 3 文档](https://vuejs.org/)
- [Pinia 文档](https://pinia.vuejs.org/)
- [现代 CSS](https://moderncss.dev/)

### 后端
- [FastAPI 教程](https://fastapi.tiangolo.com/tutorial/)
- [Python 异步编程](https://docs.python.org/3/library/asyncio.html)

---

## ⚠️ 注意事项

### 安全
- API Key 妥善保管，不要提交到 Git
- 使用环境变量存储敏感信息
- 定期更新依赖包
- 注意 SQL 注入和 XSS 攻击

### 性能
- 合理设置超时时间
- 使用缓存减少 API 调用
- 懒加载非必要组件
- 优化图片大小

### 维护
- 保持代码注释更新
- 定期检查依赖更新
- 备份重要数据
- 记录问题和解决方案

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

---

## 📄 许可证

MIT License

---

## 🙏 致谢

感谢所有开源项目的贡献者！

---

**项目开始日期**：2024年1月  
**预计完成日期**：2024年3月  
**项目版本**：1.0.0  
**项目状态**：规划中

---

*祝你开发愉快！ 🚀*
