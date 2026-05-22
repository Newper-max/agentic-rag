# Agentic RAG 完整升级方案

## 📋 目录
1. [目标架构](#目标架构)
2. [分阶段实现计划](#分阶段实现计划)
3. [核心模块设计](#核心模块设计)
4. [代码实现](#代码实现)
5. [前端升级方案](#前端升级方案)

---

## 🎯 目标架构

```
用户输入
    ↓
┌─────────────────────────────────────┐
│      Query Understanding Layer       │
│  - 查询分类                          │
│  - 意图识别                          │
│  - 实体提取                          │
│  - 查询改写                          │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│      Router Layer (路由器)            │
│  - 直接回答路径                       │
│  - RAG检索路径                       │
│  - 多步推理路径                       │
│  - 工具调用路径                       │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│       Agent Core (Agent核心)          │
│  - 工具注册表                        │
│  - ReAct推理循环                      │
│  - 状态管理                          │
│  - 记忆管理                          │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│       Tools (工具集)                  │
│  - vector_search (向量检索)            │
│  - keyword_search (关键词检索)         │
│  - web_search (网络搜索)              │
│  - calculator (计算器)                │
│  - query_rewriter (查询改写)           │
│  - answer_grader (答案评估)            │
│  - document_summarizer (文档摘要)      │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│     Retrieval Layer (检索层)          │
│  - 混合检索策略                       │
│  - 重排序机制                         │
│  - 迭代优化                          │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│    Generation Layer (生成层)          │
│  - 上下文整合                         │
│  - 引用标注                          │
│  - 格式控制                          │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│    Validation Layer (验证层)          │
│  - 幻觉检测                          │
│  - 事实核查                          │
│  - 置信度评估                        │
└─────────────────────────────────────┘
    ↓
最终回答 + 思考过程展示
```

---

## 📅 分阶段实现计划

### 第一阶段：基础架构搭建（1-2周）
**目标**：建立 Agent 核心框架，实现基本工具调用

**任务清单**：
- [ ] 1.1 实现 Agent 基类和状态管理
- [ ] 1.2 实现 ReAct 推理循环
- [ ] 1.3 实现工具注册表系统
- [ ] 1.4 迁移现有检索为工具
- [ ] 1.5 实现简单的路由器

**产出**：
- `agent/base_agent.py` - Agent基类
- `agent/react_engine.py` - ReAct引擎
- `agent/tools/tool_registry.py` - 工具注册表
- `agent/tools/vector_search.py` - 向量检索工具
- `agent/router.py` - 查询路由器

---

### 第二阶段：高级RAG策略（1周）
**目标**：提升检索质量，实现混合检索和重排序

**任务清单**：
- [ ] 2.1 实现 BM25 关键词检索
- [ ] 2.2 实现混合检索策略
- [ ] 2.3 集成重排序模型
- [ ] 2.4 实现查询改写和扩展
- [ ] 2.5 添加迭代优化机制

**产出**：
- `retrieval/bm25_retriever.py` - BM25检索
- `retrieval/hybrid_retriever.py` - 混合检索
- `retrieval/reranker.py` - 重排序
- `retrieval/query_processor.py` - 查询处理

---

### 第三阶段：智能路由和决策（3-5天）
**目标**：实现查询分类和智能路由

**任务清单**：
- [ ] 3.1 实现查询分类器
- [ ] 3.2 实现意图识别
- [ ] 3.3 完善路由器逻辑
- [ ] 3.4 添加路由可视化（前端）

**产出**：
- `agent/query_classifier.py` - 查询分类
- `agent/intent_recognizer.py` - 意图识别
- 增强版路由器

---

### 第四阶段：评估和验证（1周）
**目标**：添加答案质量评估和自检机制

**任务清单**：
- [ ] 4.1 实现答案质量评估器
- [ ] 4.2 实现幻觉检测
- [ ] 4.3 实现置信度评估
- [ ] 4.4 添加自我修正机制
- [ ] 4.5 添加反馈循环

**产出**：
- `validation/answer_grader.py` - 答案评估
- `validation/hallucination_detector.py` - 幻觉检测
- `validation/self_correction.py` - 自我修正

---

### 第五阶段：前端增强和用户体验（1周）
**目标**：展示Agent思考过程，提升用户体验

**任务清单**：
- [ ] 5.1 添加思考过程展示组件
- [ ] 5.2 添加工具调用可视化
- [ ] 5.3 添加高级设置面板
- [ ] 5.4 添加使用统计
- [ ] 5.5 优化移动端体验

**产出**：
- 完整的Agentic RAG前端界面
- 思考过程展示
- 工具调用链路可视化

---

## 🔧 核心模块设计

### 模块1：Agent 基类

```python
# agent/base_agent.py
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum

class AgentStatus(Enum):
    IDLE = "idle"
    THINKING = "thinking"
    ACTING = "acting"
    GENERATING = "generating"
    VALIDATING = "validating"
    FINISHED = "finished"
    ERROR = "error"

@dataclass
class AgentState:
    """Agent内部状态"""
    status: AgentStatus = AgentStatus.IDLE
    current_step: int = 0
    max_steps: int = 10
    thought_history: List[Dict[str, str]] = field(default_factory=list)
    tool_results: Dict[str, Any] = field(default_factory=dict)
    retrieved_context: List[str] = field(default_factory=list)
    confidence: float = 0.0
    needs_correction: bool = False
    
class BaseAgent(ABC):
    """Agent基类"""
    
    def __init__(self, name: str, model_provider: str, model_name: str):
        self.name = name
        self.model_provider = model_provider
        self.model_name = model_name
        self.state = AgentState()
        
    @abstractmethod
    def think(self, user_input: str) -> str:
        """思考阶段：分析输入，决定下一步"""
        pass
    
    @abstractmethod  
    def act(self, thought: str) -> Dict[str, Any]:
        """行动阶段：执行工具调用"""
        pass
    
    @abstractmethod
    def observe(self, action_result: Any) -> str:
        """观察阶段：分析行动结果"""
        pass
    
    def reset(self):
        """重置Agent状态"""
        self.state = AgentState()
    
    def get_thought_process(self) -> List[Dict[str, str]]:
        """获取思考过程（用于前端展示）"""
        return self.state.thought_history
```

### 模块2：ReAct 推理引擎

```python
# agent/react_engine.py
from agent.base_agent import BaseAgent, AgentState, AgentStatus
from typing import Dict, List, Any, Optional
import json

class ReActEngine:
    """ReAct (Reasoning + Acting) 推理引擎"""
    
    def __init__(self, agent: BaseAgent, tool_registry):
        self.agent = agent
        self.tool_registry = tool_registry
        self.max_iterations = 10
        
    async def run(self, query: str) -> Dict[str, Any]:
        """
        执行ReAct推理循环
        
        流程：
        Thought → Action → Observation → Thought → ...
        """
        self.agent.reset()
        self.agent.state.status = AgentStatus.THINKING
        
        thought_process = []
        
        for step in range(self.max_iterations):
            # 1. Thought: 思考下一步
            thought = await self.agent.think(query)
            thought_record = {
                "step": step + 1,
                "type": "thought",
                "content": thought
            }
            thought_process.append(thought_record)
            self.agent.state.thought_history.append(thought_record)
            
            # 检查是否应该结束
            if self._should_finish(thought):
                break
            
            # 2. Action: 执行行动
            self.agent.state.status = AgentStatus.ACTING
            action_result = await self.agent.act(thought)
            thought_record = {
                "step": step + 1,
                "type": "action",
                "content": action_result.get("action", ""),
                "result": action_result.get("result", "")
            }
            thought_process.append(thought_record)
            self.agent.state.thought_history.append(thought_record)
            
            # 3. Observation: 观察结果
            observation = self.agent.observe(action_result.get("result"))
            thought_record = {
                "step": step + 1,
                "type": "observation",
                "content": observation
            }
            thought_process.append(thought_record)
            self.agent.state.thought_history.append(thought_record)
            
            # 检查是否得到满意答案
            if self._is_satisfied(observation):
                break
                
        return {
            "thought_process": thought_process,
            "final_answer": self.agent.generate_final_answer(),
            "confidence": self.agent.state.confidence,
            "steps_used": step + 1
        }
    
    def _should_finish(self, thought: str) -> bool:
        """判断是否应该结束推理"""
        finish_keywords = ["final answer", "回答完毕", "结论是", "therefore"]
        return any(kw in thought.lower() for kw in finish_keywords)
    
    def _is_satisfied(self, observation: str) -> bool:
        """判断是否得到满意答案"""
        # 可以添加置信度检查
        return False  # 默认继续迭代
```

### 模块3：工具注册表

```python
# agent/tools/tool_registry.py
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Callable
from dataclasses import dataclass

@dataclass
class ToolDefinition:
    """工具定义"""
    name: str
    description: str
    parameters: Dict[str, Any]
    function: Callable
    result_parser: Callable = None

class ToolRegistry:
    """工具注册表"""
    
    def __init__(self):
        self._tools: Dict[str, ToolDefinition] = {}
        
    def register(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        function: Callable,
        result_parser: Callable = None
    ):
        """注册工具"""
        self._tools[name] = ToolDefinition(
            name=name,
            description=description,
            parameters=parameters,
            function=function,
            result_parser=result_parser
        )
        
    def get_tool(self, name: str) -> ToolDefinition:
        """获取工具"""
        return self._tools.get(name)
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """列出所有工具"""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters
            }
            for tool in self._tools.values()
        ]
    
    async def execute(self, tool_name: str, **kwargs) -> Any:
        """执行工具"""
        tool = self.get_tool(tool_name)
        if not tool:
            raise ValueError(f"Tool {tool_name} not found")
            
        result = await tool.function(**kwargs)
        
        if tool.result_parser:
            return tool.result_parser(result)
        return result
```

### 模块4：路由器

```python
# agent/router.py
from typing import Dict, List, Literal
from enum import Enum
from pydantic import BaseModel

class QueryType(Enum):
    SIMPLE = "simple"  # 简单问题，可直接回答
    RAG = "rag"        # 需要检索的问题
    MULTI_HOP = "multi_hop"  # 多跳问题，需要分解
    COMPARISON = "comparison"  # 比较类问题
    COMPUTATION = "computation"  # 需要计算
    UNKNOWN = "unknown"

class RouteDecision(BaseModel):
    """路由决策"""
    query_type: QueryType
    confidence: float
    reasoning: str
    recommended_tools: List[str]
    suggested_max_steps: int

class QueryRouter:
    """查询路由器"""
    
    def __init__(self, llm_provider):
        self.llm = llm_provider
        
    async def classify(self, query: str) -> RouteDecision:
        """
        对查询进行分类和路由决策
        
        示例提示词：
        请分析以下查询，确定最合适的处理方式：
        1. 如果问题简单直接，可以从知识中回答
        2. 如果需要具体信息或文档支持，使用RAG检索
        3. 如果是多步骤问题，需要分解处理
        4. 如果需要计算，使用计算器
        
        返回：查询类型、置信度、推荐工具、处理步骤数
        """
        
        system_prompt = """你是一个智能路由专家。你的任务是对用户查询进行分类并决定最佳处理路径。

查询类型：
- simple: 简单问题，不需要检索，可以直接基于知识回答
- rag: 需要检索的问题，应该使用向量搜索
- multi_hop: 多跳问题，需要分解成多个子问题
- comparison: 比较类问题，需要从多个来源获取信息
- computation: 需要计算的问题

请分析查询并返回：
1. query_type: 最合适的查询类型
2. confidence: 分类置信度 (0-1)
3. reasoning: 你的推理过程
4. recommended_tools: 推荐使用的工具列表
5. suggested_max_steps: 建议的最大处理步骤数"""

        user_prompt = f"用户查询：{query}\n\n请分析并返回JSON格式的路由决策。"

        response = await self.llm.generate_with_history(
            query=user_prompt,
            context="",
            chat_history="",
            system_prompt=system_prompt
        )
        
        # 解析响应（实际应用中需要更 robust 的解析）
        try:
            # 提取JSON
            decision = json.loads(response)
            return RouteDecision(**decision)
        except:
            # 默认路由到 RAG
            return RouteDecision(
                query_type=QueryType.RAG,
                confidence=0.5,
                reasoning="默认路由到RAG",
                recommended_tools=["vector_search"],
                suggested_max_steps=5
            )
```

### 模块5：混合检索器

```python
# retrieval/hybrid_retriever.py
from typing import List, Dict, Any, Optional
from services.vector_store import VectorStore
import rank_bm25

class HybridRetriever:
    """混合检索器：结合向量搜索和关键词搜索"""
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.bm25_index = None
        self.documents = []
        
    def index_documents(self, documents: List[str], metadatas: List[Dict]):
        """建立索引"""
        self.documents = documents
        # 建立 BM25 索引
        tokenized_corpus = [doc.lower().split() for doc in documents]
        self.bm25_index = rank_bm25.BM25Okapi(tokenized_corpus)
        
    async def retrieve(
        self,
        query: str,
        top_k: int = 10,
        vector_weight: float = 0.7,
        keyword_weight: float = 0.3
    ) -> List[Dict[str, Any]]:
        """
        混合检索
        
        Args:
            query: 查询文本
            top_k: 返回结果数
            vector_weight: 向量搜索权重
            keyword_weight: BM25权重
        """
        # 1. 向量搜索
        vector_results = self.vector_store.query([query], n_results=top_k)
        
        # 2. BM25 搜索
        bm25_scores = self.bm25_index.get_scores(query.lower().split())
        bm25_results = sorted(
            enumerate(bm25_scores),
            key=lambda x: x[1],
            reverse=True
        )[:top_k]
        
        # 3. 融合结果
        fused_scores = {}
        
        # 向量得分归一化并加权
        max_vector_score = max(vector_results['distances'][0]) if vector_results['distances'] else 1
        for i, (doc, meta, score) in enumerate(zip(
            vector_results['documents'][0],
            vector_results['metadatas'][0],
            vector_results['distances'][0]
        )):
            # 距离转相似度
            similarity = 1 - (score / max_vector_score)
            fused_scores[i] = {
                'document': doc,
                'metadata': meta,
                'score': similarity * vector_weight,
                'vector_score': similarity,
                'bm25_score': 0
            }
            
        # BM25 得分归一化并加权
        max_bm25_score = bm25_results[0][1] if bm25_results else 1
        for idx, score in bm25_results:
            if idx in fused_scores:
                fused_scores[idx]['bm25_score'] = score / max_bm25_score
                fused_scores[idx]['score'] += (score / max_bm25_score) * keyword_weight
            else:
                fused_scores[idx] = {
                    'document': self.documents[idx],
                    'metadata': {},
                    'score': (score / max_bm25_score) * keyword_weight,
                    'vector_score': 0,
                    'bm25_score': score / max_bm25_score
                }
                
        # 排序返回
        sorted_results = sorted(
            fused_scores.values(),
            key=lambda x: x['score'],
            reverse=True
        )[:top_k]
        
        return sorted_results
```

### 模块6：重排序器

```python
# retrieval/reranker.py
from typing import List, Dict, Any
import requests

class Reranker:
    """结果重排序器"""
    
    def __init__(self, model_url: str = None):
        self.model_url = model_url or "http://localhost:8001"
        
    async def rerank(
        self,
        query: str,
        documents: List[str],
        top_n: int = 5
    ) -> List[Dict[str, Any]]:
        """
        使用重排序模型对检索结果进行重排
        
        可以使用 BGE-Ranker 或 Cohere 等服务
        """
        
        if not self.model_url:
            # 无重排序服务，返回原始顺序
            return [
                {"document": doc, "score": 1.0, "rank": i}
                for i, doc in enumerate(documents[:top_n])
            ]
            
        try:
            response = requests.post(
                f"{self.model_url}/rerank",
                json={
                    "query": query,
                    "documents": documents,
                    "top_n": top_n
                }
            )
            
            results = response.json()
            return [
                {
                    "document": documents[r['index']],
                    "score": r['score'],
                    "rank": i
                }
                for i, r in enumerate(results['results'])
            ]
        except Exception as e:
            # 服务不可用，返回原始结果
            return [
                {"document": doc, "score": 1.0, "rank": i}
                for i, doc in enumerate(documents[:top_n])
            ]
```

### 模块7：查询处理器

```python
# retrieval/query_processor.py
from typing import List, Dict, Any

class QueryProcessor:
    """查询处理器：改写、扩展、分解查询"""
    
    def __init__(self, llm_provider):
        self.llm = llm_provider
        
    async def expand_query(self, query: str) -> List[str]:
        """查询扩展：生成多个查询变体"""
        
        system_prompt = """你是一个查询优化专家。你的任务是将用户查询扩展成多个不同的查询变体，
以获得更好的检索效果。

扩展策略：
1. 同义词扩展：用不同的词表达相同含义
2. 角度变换：从不同角度提问
3. 具体化：将抽象问题具体化
4. 泛化：将具体问题适当泛化

请生成3-5个不同的查询变体，返回JSON数组格式。"""

        response = await self.llm.generate_with_history(
            query=f"原查询：{query}\n\n请生成扩展查询：",
            context="",
            chat_history="",
            system_prompt=system_prompt
        )
        
        try:
            queries = json.loads(response)
            return queries if isinstance(queries, list) else [query]
        except:
            return [query]
            
    async def rewrite_query(self, query: str, context: str = "") -> str:
        """查询改写：优化查询以获得更好的检索效果"""
        
        system_prompt = """你是一个查询优化专家。你的任务是将用户查询改写成更适合检索的形式。

改写原则：
1. 保持原意不变
2. 使用更清晰、具体的表达
3. 添加必要的上下文信息
4. 移除歧义和冗余信息

如果提供了对话上下文，请结合上下文进行改写。"""

        user_prompt = f"原始查询：{query}"
        if context:
            user_prompt += f"\n\n对话上下文：{context}"
        user_prompt += "\n\n请改写查询："

        rewritten = await self.llm.generate_with_history(
            query=user_prompt,
            context="",
            chat_history="",
            system_prompt=system_prompt
        )
        
        return rewritten.strip()
        
    async def decompose_query(self, query: str) -> List[str]:
        """查询分解：将复杂问题分解为简单子问题"""
        
        system_prompt = """你是一个问题分解专家。你的任务是将复杂的多跳问题分解成简单的子问题。

分解原则：
1. 每个子问题应该可以独立回答
2. 子问题的答案应该能够组合成最终答案
3. 尽量分解成2-4个子问题

请分析并返回子问题列表，JSON数组格式。"""

        response = await self.llm.generate_with_history(
            query=f"复杂问题：{query}\n\n请分解成子问题：",
            context="",
            chat_history="",
            system_prompt=system_prompt
        )
        
        try:
            sub_queries = json.loads(response)
            return sub_queries if isinstance(sub_queries, list) else [query]
        except:
            return [query]
```

### 模块8：Agentic RAG 主类

```python
# agent/agentic_rag.py
from agent.base_agent import BaseAgent, AgentState, AgentStatus
from agent.react_engine import ReActEngine
from agent.router import QueryRouter, QueryType
from agent.tools.tool_registry import ToolRegistry
from retrieval.hybrid_retriever import HybridRetriever
from retrieval.reranker import Reranker
from retrieval.query_processor import QueryProcessor
from typing import Dict, List, Any

class AgenticRAG(BaseAgent):
    """Agentic RAG 系统"""
    
    def __init__(
        self,
        vector_store,
        llm_provider,
        config: Dict[str, Any] = None
    ):
        super().__init__(
            name="AgenticRAG",
            model_provider=llm_provider.provider_name,
            model_name=llm_provider.model
        )
        
        self.config = config or {}
        self.vector_store = vector_store
        
        # 初始化各组件
        self.tool_registry = ToolRegistry()
        self.router = QueryRouter(llm_provider)
        self.hybrid_retriever = HybridRetriever(vector_store)
        self.reranker = Reranker()
        self.query_processor = QueryProcessor(llm_provider)
        
        # 注册工具
        self._register_tools()
        
        # 初始化ReAct引擎
        self.react_engine = ReActEngine(self, self.tool_registry)
        
    def _register_tools(self):
        """注册所有工具"""
        
        # 向量检索工具
        self.tool_registry.register(
            name="vector_search",
            description="在本地文档库中进行语义检索，获取与查询相关的文档片段",
            parameters={
                "query": {"type": "string", "description": "检索查询"},
                "top_k": {"type": "int", "description": "返回结果数量", "default": 5}
            },
            function=self._tool_vector_search
        )
        
        # 关键词检索工具
        self.tool_registry.register(
            name="keyword_search",
            description="使用关键词匹配进行精确检索",
            parameters={
                "query": {"type": "string", "description": "检索关键词"},
                "top_k": {"type": "int", "description": "返回结果数量", "default": 5}
            },
            function=self._tool_keyword_search
        )
        
        # 查询改写工具
        self.tool_registry.register(
            name="query_rewriter",
            description="改写查询以获得更好的检索效果",
            parameters={
                "query": {"type": "string", "description": "原始查询"}
            },
            function=self._tool_query_rewrite
        )
        
        # 查询扩展工具
        self.tool_registry.register(
            name="query_expander",
            description="扩展查询，生成多个查询变体",
            parameters={
                "query": {"type": "string", "description": "原始查询"}
            },
            function=self._tool_query_expand
        )
        
        # 答案评估工具
        self.tool_registry.register(
            name="answer_grader",
            description="评估生成的答案质量",
            parameters={
                "query": {"type": "string", "description": "原始问题"},
                "answer": {"type": "string", "description": "生成的答案"},
                "context": {"type": "string", "description": "参考上下文"}
            },
            function=self._tool_answer_grader
        )
        
        # 直接回答工具
        self.tool_registry.register(
            name="direct_answer",
            description="基于知识直接回答简单问题",
            parameters={
                "query": {"type": "string", "description": "用户问题"}
            },
            function=self._tool_direct_answer
        )
        
    async def _tool_vector_search(self, query: str, top_k: int = 5) -> Dict:
        """向量检索工具"""
        results = self.vector_store.query([query], n_results=top_k)
        return {
            "documents": results.get('documents', [[]])[0],
            "metadatas": results.get('metadatas', [[]])[0],
            "count": len(results.get('documents', [[]])[0])
        }
        
    async def _tool_keyword_search(self, query: str, top_k: int = 5) -> Dict:
        """关键词检索工具"""
        # 实现 BM25 搜索
        pass
        
    async def _tool_query_rewrite(self, query: str) -> Dict:
        """查询改写工具"""
        rewritten = await self.query_processor.rewrite_query(query)
        return {"rewritten_query": rewritten}
        
    async def _tool_query_expand(self, query: str) -> Dict:
        """查询扩展工具"""
        expanded = await self.query_processor.expand_query(query)
        return {"expanded_queries": expanded}
        
    async def _tool_answer_grader(
        self,
        query: str,
        answer: str,
        context: str
    ) -> Dict:
        """答案评估工具"""
        # 实现答案质量评估逻辑
        pass
        
    async def _tool_direct_answer(self, query: str) -> Dict:
        """直接回答工具"""
        answer = self.llm.generate(query, "")
        return {"answer": answer}
        
    async def think(self, user_input: str) -> str:
        """思考阶段"""
        
        # 基于当前状态生成思考
        context = f"当前步骤：{self.state.current_step}/{self.state.max_steps}\n"
        context += f"已检索内容：{len(self.state.retrieved_context)}条\n"
        context += f"用户问题：{user_input}"
        
        system_prompt = """你是一个智能助手，正在使用ReAct推理方式回答问题。

你的思考过程应该包括：
1. 分析当前情况
2. 决定下一步行动
3. 说明行动理由

可用的工具有：
- vector_search: 进行语义检索
- keyword_search: 关键词检索
- query_rewriter: 改写查询
- query_expander: 扩展查询
- answer_grader: 评估答案
- direct_answer: 直接回答

请输出你的思考，明确说明要使用的工具。"""

        thought = await self.llm.generate_with_history(
            query=user_input,
            context=context,
            chat_history="",
            system_prompt=system_prompt
        )
        
        self.state.current_step += 1
        return thought
        
    async def act(self, thought: str) -> Dict[str, Any]:
        """行动阶段：从思考中提取工具调用"""
        
        # 从思考中解析工具调用
        tool_name = self._parse_tool_from_thought(thought)
        
        if not tool_name:
            return {"action": "none", "result": "思考中未发现工具调用"}
            
        # 提取工具参数
        tool_args = self._parse_tool_args(thought, tool_name)
        
        # 执行工具
        try:
            result = await self.tool_registry.execute(tool_name, **tool_args)
            return {
                "action": f"{tool_name}({tool_args})",
                "result": result
            }
        except Exception as e:
            return {
                "action": f"{tool_name}({tool_args})",
                "result": f"工具执行失败：{str(e)}"
            }
            
    def observe(self, action_result: Any) -> str:
        """观察阶段：分析行动结果"""
        
        if isinstance(action_result, dict):
            if 'documents' in action_result:
                # 检索结果
                docs = action_result.get('documents', [])
                self.state.retrieved_context.extend(docs)
                return f"检索到 {len(docs)} 条相关文档"
            elif 'answer' in action_result:
                # 直接回答
                return action_result['answer']
            else:
                return str(action_result)
        return str(action_result)
        
    def generate_final_answer(self) -> str:
        """生成最终答案"""
        
        context = "\n\n".join(self.state.retrieved_context)
        
        system_prompt = """你是一个智能助手，擅长根据检索到的文档内容回答问题。

回答要求：
1. 基于提供的文档内容进行回答
2. 引用相关来源
3. 如果文档中没有相关信息，明确说明
4. 保持回答的准确性和完整性"""

        answer = self.llm.generate_with_history(
            query="请基于以下上下文生成最终答案：",
            context=context,
            chat_history="",
            system_prompt=system_prompt
        )
        
        return answer
        
    def _parse_tool_from_thought(self, thought: str) -> str:
        """从思考中解析工具名"""
        tools = ["vector_search", "keyword_search", "query_rewriter", 
                 "query_expander", "answer_grader", "direct_answer"]
        
        for tool in tools:
            if tool in thought.lower():
                return tool
        return None
        
    def _parse_tool_args(self, thought: str, tool_name: str) -> Dict:
        """从思考中解析工具参数"""
        # 简化实现，实际需要更复杂的解析
        return {"query": self.state.thought_history[-1].get("content", "")}
```

---

## 🎨 前端升级方案

### 1. 思考过程展示组件

```vue
<!-- components/ThoughtProcess.vue -->
<template>
  <div class="thought-process">
    <div class="process-header">
      <h3>🤔 Agent 思考过程</h3>
      <span class="step-badge">第 {{ currentStep }} / {{ totalSteps }} 步</span>
    </div>
    
    <div class="process-timeline">
      <div
        v-for="(step, index) in thoughtProcess"
        :key="index"
        :class="['step', step.type]"
      >
        <div class="step-icon">
          <span v-if="step.type === 'thought'">💭</span>
          <span v-else-if="step.type === 'action'">⚡</span>
          <span v-else-if="step.type === 'observation'">👁️</span>
        </div>
        
        <div class="step-content">
          <div class="step-label">{{ getStepLabel(step.type) }}</div>
          <div class="step-text">{{ step.content }}</div>
          
          <!-- 工具调用详情 -->
          <div v-if="step.type === 'action' && step.result" class="tool-result">
            <div class="tool-name">工具: {{ extractToolName(step.content) }}</div>
            <div class="tool-output">{{ formatToolOutput(step.result) }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  thoughtProcess: {
    type: Array,
    default: () => []
  },
  currentStep: {
    type: Number,
    default: 1
  },
  totalSteps: {
    type: Number,
    default: 10
  }
})

const getStepLabel = (type) => {
  const labels = {
    thought: '思考',
    action: '行动',
    observation: '观察'
  }
  return labels[type] || type
}

const extractToolName = (content) => {
  // 从思考内容中提取工具名
  const match = content.match(/使用工具[：:]\s*(\w+)/)
  return match ? match[1] : 'unknown'
}

const formatToolOutput = (output) => {
  if (typeof output === 'object') {
    return JSON.stringify(output, null, 2)
  }
  return String(output)
}
</script>

<style scoped>
.thought-process {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin: 20px 0;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.process-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.step-badge {
  background: #667eea;
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.85rem;
}

.process-timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.step {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  background: #f8f9fa;
}

.step.thought {
  border-left: 3px solid #667eea;
}

.step.action {
  border-left: 3px solid #f59e0b;
}

.step.observation {
  border-left: 3px solid #10b981;
}

.step-icon {
  font-size: 1.5rem;
}

.step-label {
  font-weight: 600;
  font-size: 0.85rem;
  color: #666;
  margin-bottom: 4px;
}

.step-text {
  color: #333;
  line-height: 1.6;
}

.tool-result {
  margin-top: 12px;
  padding: 12px;
  background: white;
  border-radius: 8px;
  font-size: 0.9rem;
}

.tool-name {
  font-weight: 600;
  color: #f59e0b;
  margin-bottom: 8px;
}

.tool-output {
  color: #666;
  font-family: monospace;
  white-space: pre-wrap;
}
</style>
```

### 2. 工具调用可视化组件

```vue
<!-- components/ToolVisualizer.vue -->
<template>
  <div class="tool-visualizer">
    <div class="visualization-header">
      <h4>🛠️ 工具调用链路</h4>
    </div>
    
    <div class="tool-chain">
      <div
        v-for="(call, index) in toolCalls"
        :key="index"
        :class="['tool-node', { active: index === currentCallIndex }]"
      >
        <div class="tool-icon">{{ getToolIcon(call.tool) }}</div>
        <div class="tool-info">
          <div class="tool-name">{{ call.tool }}</div>
          <div class="tool-status" :class="call.status">
            {{ getStatusText(call.status) }}
          </div>
        </div>
        
        <div v-if="index < toolCalls.length - 1" class="connector">
          <span>→</span>
        </div>
      </div>
    </div>
    
    <div v-if="currentCall && currentCall.output" class="tool-output-panel">
      <div class="output-header">📤 工具输出</div>
      <div class="output-content">
        {{ formatOutput(currentCall.output) }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  toolCalls: {
    type: Array,
    default: () => []
  },
  currentCallIndex: {
    type: Number,
    default: 0
  }
})

const currentCall = computed(() => {
  return props.toolCalls[props.currentCallIndex]
})

const getToolIcon = (toolName) => {
  const icons = {
    vector_search: '🔍',
    keyword_search: '📝',
    query_rewriter: '✏️',
    answer_grader: '✅',
    direct_answer: '💡'
  }
  return icons[toolName] || '🔧'
}

const getStatusText = (status) => {
  const texts = {
    pending: '等待中',
    running: '执行中',
    completed: '完成',
    failed: '失败'
  }
  return texts[status] || status
}

const formatOutput = (output) => {
  if (typeof output === 'object') {
    return JSON.stringify(output, null, 2)
  }
  return String(output)
}
</script>
```

### 3. 高级设置面板

```vue
<!-- components/AdvancedSettings.vue -->
<template>
  <div class="advanced-settings">
    <div class="settings-section">
      <h4>🤖 Agent 设置</h4>
      
      <div class="setting-item">
        <label>最大推理步骤</label>
        <input
          type="range"
          v-model="settings.max_steps"
          min="1"
          max="20"
        />
        <span>{{ settings.max_steps }} 步</span>
      </div>
      
      <div class="setting-item">
        <label>启用工具</label>
        <div class="tools-grid">
          <label
            v-for="tool in availableTools"
            :key="tool.name"
            class="tool-toggle"
          >
            <input
              type="checkbox"
              v-model="settings.enabled_tools"
              :value="tool.name"
            />
            <span>{{ tool.icon }} {{ tool.name }}</span>
          </label>
        </div>
      </div>
      
      <div class="setting-item">
        <label>推理模式</label>
        <select v-model="settings.reasoning_mode">
          <option value="react">ReAct (思考+行动)</option>
          <option value="chain_of_thought">链式思考</option>
          <option value="tree_of_thought">思维树</option>
        </select>
      </div>
    </div>
    
    <div class="settings-section">
      <h4>📚 检索设置</h4>
      
      <div class="setting-item">
        <label>检索策略</label>
        <select v-model="settings.retrieval_strategy">
          <option value="hybrid">混合检索 (向量 + BM25)</option>
          <option value="vector_only">仅向量检索</option>
          <option value="keyword_only">仅关键词检索</option>
        </select>
      </div>
      
      <div class="setting-item">
        <label>向量搜索权重</label>
        <input
          type="range"
          v-model="settings.vector_weight"
          min="0"
          max="1"
          step="0.1"
        />
        <span>{{ (settings.vector_weight * 100).toFixed(0) }}%</span>
      </div>
      
      <div class="setting-item">
        <label>启用重排序</label>
        <input
          type="checkbox"
          v-model="settings.enable_rerank"
        />
      </div>
      
      <div class="setting-item">
        <label>检索结果数</label>
        <input
          type="number"
          v-model="settings.top_k"
          min="1"
          max="20"
        />
      </div>
    </div>
    
    <div class="settings-section">
      <h4>✨ 生成设置</h4>
      
      <div class="setting-item">
        <label>温度 (创造性)</label>
        <input
          type="range"
          v-model="settings.temperature"
          min="0"
          max="1"
          step="0.1"
        />
        <span>{{ settings.temperature }}</span>
      </div>
      
      <div class="setting-item">
        <label>最大Token数</label>
        <input
          type="number"
          v-model="settings.max_tokens"
          min="100"
          max="4000"
          step="100"
        />
      </div>
    </div>
  </div>
</template>
```

---

## 📊 技术栈建议

### 后端依赖

```txt
# requirements.txt
fastapi==0.109.0
uvicorn==0.27.0
chromadb==0.4.22
openai==1.12.0
anthropic==0.18.0
rank-bm25==0.2.2
pydantic==2.6.0
python-dotenv==1.0.0
httpx==0.26.0
```

### 可选依赖（高级功能）

```txt
# 高级 RAG
sentence-transformers==2.5.1  # Embedding模型
cohere==4.37  # 重排序
 FlagEmbedding==1.0.6  # BGE-Reranker

# 评估
ragas==0.1.0  # RAG评估
langsmith==0.1.0  # 追踪和评估

# 监控
prometheus-client==0.19.0  # 指标收集
```

---

## 🎯 实施优先级

### P0 (必须)
1. Agent 基类和状态管理
2. ReAct 推理引擎
3. 工具注册表
4. 向量检索工具
5. 简单路由器

### P1 (重要)
1. 查询处理器（改写、扩展）
2. 混合检索器
3. 路由器优化
4. 答案评估工具

### P2 (增强)
1. 重排序
2. 幻觉检测
3. 自我修正机制
4. 前端思考过程展示

### P3 (优化)
1. 性能优化
2. 缓存机制
3. 并行处理
4. 监控告警

---

## 🚀 快速开始建议

### 第一周目标
1. 搭建基础架构
2. 实现 Agent 基类
3. 移植现有 RAG 功能到工具
4. 实现基本的 ReAct 循环
5. 运行简单测试

### 第二周目标
1. 实现路由器
2. 添加查询处理
3. 实现混合检索
4. 添加前端展示组件
5. 端到端测试

### 第三周目标
1. 优化和调试
2. 添加评估机制
3. 完善前端
4. 性能优化
5. 文档编写

---

## 📝 总结

这个升级方案提供了一个完整的 Agentic RAG 实现路径。核心思路是：

1. **保持现有功能**：现有的 RAG 系统可以无缝迁移
2. **模块化设计**：每个组件都可以独立开发和测试
3. **渐进式升级**：可以分阶段实现，不需要一次性全部完成
4. **用户体验优先**：通过前端展示思考过程，让用户理解 AI 的决策

建议按以下顺序实施：
1. Agent 核心（AgenticRAG 类）
2. 工具系统
3. ReAct 引擎
4. 路由器
5. 检索优化
6. 前端展示

有任何问题或需要更详细的某个模块实现，请随时告诉我！
