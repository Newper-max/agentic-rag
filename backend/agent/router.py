from typing import Dict, List, Literal
from enum import Enum
from pydantic import BaseModel

class QueryType(Enum):
    SIMPLE = "simple"
    RAG = "rag"
    MULTI_HOP = "multi_hop"
    COMPARISON = "comparison"
    COMPUTATION = "computation"
    UNKNOWN = "unknown"

class RouteDecision(BaseModel):
    query_type: QueryType
    confidence: float
    reasoning: str
    recommended_tools: List[str]
    suggested_max_steps: int

class QueryRouter:
    def __init__(self, llm_provider):
        self.llm = llm_provider
        
    async def classify(self, query: str) -> RouteDecision:
        system_prompt = """你是一个智能路由专家。你的任务是对用户查询进行分类并决定最佳处理路径。

查询类型：
- simple: 简单问题，不需要检索，可以直接基于知识回答
- rag: 需要检索的问题，应该使用向量搜索
- multi_hop: 多跳问题，需要分解成多个子问题
- comparison: 比较类问题，需要从多个来源获取信息
- computation: 需要计算的问题
- unknown: 无法分类的问题

请分析查询并返回JSON格式的路由决策，包含以下字段：
1. query_type: 最合适的查询类型
2. confidence: 分类置信度 (0-1)
3. reasoning: 你的推理过程
4. recommended_tools: 推荐使用的工具列表，如["vector_search"]
5. suggested_max_steps: 建议的最大处理步骤数(1-10)"""

        user_prompt = f"用户查询：{query}\n\n请分析并返回JSON格式的路由决策。"

        try:
            response = self.llm.generate_with_history(
                query=user_prompt,
                context="",
                chat_history="",
                system_prompt=system_prompt
            )
            
            import json
            import re
            
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                decision_data = json.loads(json_match.group())
                return RouteDecision(**decision_data)
        except Exception as e:
            pass
        
        return RouteDecision(
            query_type=QueryType.RAG,
            confidence=0.5,
            reasoning="默认路由到RAG",
            recommended_tools=["vector_search"],
            suggested_max_steps=5
        )
    
    def get_route_prompt(self, query: str, route_decision: RouteDecision) -> str:
        templates = {
            QueryType.SIMPLE: f"用户问题：{query}\n\n请直接回答这个问题，不需要检索额外信息。",
            QueryType.RAG: f"用户问题：{query}\n\n请使用向量检索工具搜索相关信息，然后基于检索结果回答问题。",
            QueryType.MULTI_HOP: f"用户问题：{query}\n\n这是一个多步问题，请分解成子问题，依次检索并综合回答。",
            QueryType.COMPARISON: f"用户问题：{query}\n\n这是一个比较问题，请从多个角度或多个来源检索信息进行比较分析。",
            QueryType.COMPUTATION: f"用户问题：{query}\n\n这个问题可能需要计算，请检索必要数据并进行计算。"
        }
        
        return templates.get(route_decision.query_type, templates[QueryType.RAG])
