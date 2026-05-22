from typing import Dict, List, Any, Optional

try:
    from agent.base_agent import BaseAgent, AgentState, AgentStatus
    from agent.react_engine import ReActEngine
    from agent.router import QueryRouter, QueryType, RouteDecision
    from agent.tools.tool_registry import ToolRegistry, ToolCategory
    from agent.tools.vector_search import register_vector_search_tools
    from agent.multi_hop import MultiHopReasoner
    from retrieval.hybrid_retriever import HybridRetriever
    from validation.answer_grader import AnswerGrader, AnswerQuality
    from validation.hallucination_detector import HallucinationDetector
    from validation.self_correction import SelfCorrectionEngine, CorrectionType
    from validation.feedback_loop import FeedbackLoop, FeedbackType
except ImportError:
    from .agent.base_agent import BaseAgent, AgentState, AgentStatus
    from .agent.react_engine import ReActEngine
    from .agent.router import QueryRouter, QueryType, RouteDecision
    from .agent.tools.tool_registry import ToolRegistry, ToolCategory
    from .agent.tools.vector_search import register_vector_search_tools
    from .agent.multi_hop import MultiHopReasoner
    from .retrieval.hybrid_retriever import HybridRetriever
    from .validation.answer_grader import AnswerGrader, AnswerQuality
    from .validation.hallucination_detector import HallucinationDetector
    from .validation.self_correction import SelfCorrectionEngine, CorrectionType
    from .validation.feedback_loop import FeedbackLoop, FeedbackType

class AgenticRAGAgent(BaseAgent):
    def __init__(self, llm_provider, retrieval_engine, name: str = "AgenticRAG"):
        super().__init__(name, llm_provider.provider_name, llm_provider.model_name)
        self.llm = llm_provider
        self.retrieval_engine = retrieval_engine
        self.tool_registry = ToolRegistry()
        register_vector_search_tools(self.tool_registry, retrieval_engine)
        self.router = QueryRouter(llm_provider)
        self.react_engine = ReActEngine(self, self.tool_registry, max_iterations=10)
        self.multi_hop_reasoner = MultiHopReasoner(llm_provider, retrieval_engine)
        self.answer_grader = AnswerGrader(llm_provider)
        self.hallucination_detector = HallucinationDetector(llm_provider)
        self.self_correction = SelfCorrectionEngine(llm_provider, retrieval_engine)
        self.feedback_loop = FeedbackLoop()
        self.enable_validation = True
        self.enable_self_correction = True
        
    async def think(self, user_input: str, context: str = "") -> str:
        route_decision = await self.router.classify(user_input)
        self.state.route_decision = route_decision
        
        if route_decision.query_type == QueryType.SIMPLE:
            return "这是一个简单问题，可以直接回答。"
        
        if route_decision.query_type == QueryType.MULTI_HOP:
            return "这是一个多跳问题，需要分解成多个子问题。"
        
        prompt = self.router.get_route_prompt(user_input, route_decision)
        
        system_prompt = f"""你是一个智能助手，擅长分析和分解问题。
当前任务类型：{route_decision.query_type.value}
置信度：{route_decision.confidence}
推理过程：{route_decision.reasoning}

可用工具：{', '.join(route_decision.recommended_tools)}

请分析用户问题，决定下一步行动。"""
        
        response = self.llm.generate_with_history(
            query=user_input,
            context=context,
            chat_history="",
            system_prompt=system_prompt
        )
        
        return response
    
    async def act(self, thought: str) -> Dict[str, Any]:
        if "vector_search" in thought.lower() or "检索" in thought:
            return await self._execute_vector_search(thought)
        
        return {
            "tool": "none",
            "action": "generate_response",
            "result": thought
        }
    
    async def _execute_vector_search(self, thought: str) -> Dict[str, Any]:
        import re
        
        query_match = re.search(r'检索[：:](.+?)(?:\n|$)', thought)
        if query_match:
            query = query_match.group(1).strip()
        else:
            query = thought
        
        try:
            results = self.retrieval_engine.retrieve(query, top_k=5)
            
            if results:
                context_parts = []
                for doc, score, metadata in results[:3]:
                    context_parts.append(f"[相关度:{score:.3f}] {doc[:300]}...")
                
                context = "\n\n".join(context_parts)
                self.state.retrieved_context.append(context)
                
                return {
                    "tool": "vector_search",
                    "action": f"检索到{len(results)}条相关结果",
                    "result": context
                }
        except Exception as e:
            return {
                "tool": "vector_search",
                "action": "检索失败",
                "result": f"Error: {str(e)}"
            }
        
        return {
            "tool": "vector_search",
            "action": "检索完成",
            "result": "未找到相关结果"
        }
    
    async def observe(self, action_result: Any) -> str:
        if not action_result:
            return "没有获得有效结果"
        
        result_str = str(action_result)
        
        if "error" in result_str.lower():
            self.state.needs_correction = True
            return f"出现问题：{result_str}，需要调整策略"
        
        if len(result_str) < 50:
            self.state.needs_correction = True
            return f"结果不足：{result_str}，需要更多检索"
        
        self.state.confidence = min(0.9, len(result_str) / 1000)
        return f"获得结果：{result_str[:200]}..."
    
    async def generate_final_answer(self, context: str = "") -> str:
        if self.state.retrieved_context:
            full_context = "\n\n".join(self.state.retrieved_context)
        else:
            full_context = context
        
        system_prompt = """你是一个智能助手，擅长基于提供的文档内容回答问题。

请根据以下上下文信息，给出准确、详细的回答。
如果上下文中没有相关信息，请明确说明。"""
        
        answer = self.llm.generate_with_history(
            query="请基于以上信息给出完整回答",
            context=full_context,
            chat_history="",
            system_prompt=system_prompt
        )
        
        return answer
    
    async def validate_and_correct(self, answer: str, query: str, context: str) -> Dict[str, Any]:
        validation_result = {
            "original_answer": answer,
            "corrected_answer": answer,
            "was_corrected": False,
            "grade_result": None,
            "hallucination_result": None,
            "correction_result": None
        }
        
        if not self.enable_validation:
            return validation_result
        
        try:
            grade_result = await self.answer_grader.grade(answer, query, context)
            validation_result["grade_result"] = {
                "quality": grade_result.quality.value,
                "score": grade_result.score,
                "strengths": grade_result.strengths,
                "weaknesses": grade_result.weaknesses
            }
            
            hallucination_result = await self.hallucination_detector.detect(answer, context, query)
            validation_result["hallucination_result"] = {
                "has_hallucination": hallucination_result.has_hallucination,
                "confidence": hallucination_result.confidence,
                "risk_level": self.hallucination_detector.get_risk_level(hallucination_result),
                "hallucinated_facts": hallucination_result.hallucinated_facts
            }
            
            should_correct = await self.self_correction.should_correct(
                answer, query, grade_result, hallucination_result
            )
            
            if should_correct and self.enable_self_correction:
                correction_result = await self.self_correction.correct(
                    answer, query, context
                )
                
                if correction_result.corrected:
                    validation_result["corrected_answer"] = correction_result.corrected_answer
                    validation_result["was_corrected"] = True
                    validation_result["correction_result"] = {
                        "correction_type": correction_result.correction_type.value,
                        "reason": correction_result.reason,
                        "improvements": correction_result.improvements
                    }
            
            self.state.confidence = self.answer_grader.get_confidence_score(grade_result)
            
        except Exception as e:
            print(f"验证过程出错: {e}")
        
        return validation_result
    
    async def run(self, query: str) -> Dict[str, Any]:
        route_decision = await self.router.classify(query)
        
        if route_decision.query_type == QueryType.MULTI_HOP:
            result = await self.run_multi_hop(query)
        else:
            result = await self.react_engine.run(query, context="")
        
        if self.enable_validation and result.get("final_answer"):
            context = "\n\n".join(self.state.retrieved_context)
            validation = await self.validate_and_correct(
                result["final_answer"],
                query,
                context
            )
            result["validation"] = validation
            result["final_answer"] = validation["corrected_answer"]
        
        return result
    
    async def run_multi_hop(self, query: str) -> Dict[str, Any]:
        result = await self.multi_hop_reasoner.run(query)
        
        return {
            "final_answer": result["final_answer"],
            "thought_process": [
                {
                    "step": i + 1,
                    "type": "sub_question",
                    "content": sq,
                    "answer": sa.get("answer", "")
                }
                for i, (sq, sa) in enumerate(zip(
                    result["sub_questions"],
                    result["sub_answers"]
                ))
            ],
            "hops": result["hops"],
            "successful_hops": result["successful_hops"],
            "is_multi_hop": True
        }
    
    def add_feedback(
        self,
        query: str,
        answer: str,
        feedback_type: str,
        content: str = "",
        rating: int = None
    ):
        fb_type = FeedbackType(feedback_type)
        return self.feedback_loop.add_feedback(query, answer, fb_type, content, rating)
    
    def get_system_stats(self) -> Dict[str, Any]:
        return {
            "feedback_analysis": self.feedback_loop.analyze_patterns(),
            "suggestions": self.feedback_loop.get_improvement_suggestions(),
            "validation_enabled": self.enable_validation,
            "self_correction_enabled": self.enable_self_correction
        }
