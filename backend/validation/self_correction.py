from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

class CorrectionType(Enum):
    QUALITY_IMPROVEMENT = "quality_improvement"
    HALLUCINATION_FIX = "hallucination_fix"
    CONTEXT_ENRICHMENT = "context_enrichment"
    REFORMULATION = "reformulation"
    NONE = "none"

@dataclass
class CorrectionResult:
    corrected: bool
    correction_type: CorrectionType
    original_answer: str
    corrected_answer: str
    reason: str
    improvements: List[str]

class SelfCorrectionEngine:
    def __init__(self, llm_provider, retrieval_engine):
        self.llm = llm_provider
        self.retrieval_engine = retrieval_engine
        self.max_corrections = 3
        
    async def should_correct(
        self,
        answer: str,
        query: str,
        grade_result=None,
        hallucination_result=None
    ) -> bool:
        if not self.llm:
            return False
        
        if grade_result and hasattr(grade_result, 'quality'):
            from .answer_grader import AnswerQuality
            if grade_result.quality in [AnswerQuality.POOR, AnswerQuality.FAILED]:
                return True
        
        if hallucination_result and hasattr(hallucination_result, 'has_hallucination'):
            if hallucination_result.has_hallucination:
                return True
        
        return False
    
    async def correct(
        self,
        answer: str,
        query: str,
        context: str,
        correction_type: CorrectionType = None,
        correction_count: int = 0
    ) -> CorrectionResult:
        if correction_count >= self.max_corrections:
            return CorrectionResult(
                corrected=False,
                correction_type=CorrectionType.NONE,
                original_answer=answer,
                corrected_answer=answer,
                reason="已达到最大修正次数",
                improvements=[]
            )
        
        if not correction_type:
            correction_type = await self._determine_correction_type(answer, query, context)
        
        if correction_type == CorrectionType.NONE:
            return CorrectionResult(
                corrected=False,
                correction_type=CorrectionType.NONE,
                original_answer=answer,
                corrected_answer=answer,
                reason="不需要修正",
                improvements=[]
            )
        
        return await self._apply_correction(
            answer,
            query,
            context,
            correction_type
        )
    
    async def _determine_correction_type(
        self,
        answer: str,
        query: str,
        context: str
    ) -> CorrectionType:
        system_prompt = """你是一个答案修正专家。请分析以下回答，确定最需要的修正类型。

修正类型：
- quality_improvement: 质量改进，回答不够详细或清晰
- hallucination_fix: 修正可能的虚假信息
- context_enrichment: 基于更多上下文重新生成
- reformulation: 重新组织回答，使其更清晰
- none: 不需要修正

请返回JSON格式：
{
    "correction_type": "quality_improvement/hallucination_fix/context_enrichment/reformulation/none",
    "reason": "选择原因"
}"""

        user_prompt = f"""问题：{query}

上下文：
{context[:600]}

回答：
{answer}"""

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
                data = json.loads(json_match.group())
                type_str = data.get("correction_type", "none")
                
                type_map = {
                    "quality_improvement": CorrectionType.QUALITY_IMPROVEMENT,
                    "hallucination_fix": CorrectionType.HALLUCINATION_FIX,
                    "context_enrichment": CorrectionType.CONTEXT_ENRICHMENT,
                    "reformulation": CorrectionType.REFORMULATION,
                    "none": CorrectionType.NONE
                }
                
                return type_map.get(type_str, CorrectionType.NONE)
                
        except Exception as e:
            pass
        
        return CorrectionType.NONE
    
    async def _apply_correction(
        self,
        answer: str,
        query: str,
        context: str,
        correction_type: CorrectionType
    ) -> CorrectionResult:
        prompts = {
            CorrectionType.QUALITY_IMPROVEMENT: """你是一个质量改进专家。请改进以下回答，使其更详细、准确、清晰。

要求：
1. 基于提供的上下文
2. 补充更多细节
3. 保持准确性
4. 使表达更清晰""",
            
            CorrectionType.HALLUCINATION_FIX: """你是一个事实核查专家。请修正以下回答中的虚假信息。

要求：
1. 只保留上下文中有依据的信息
2. 移除无法验证的声称
3. 明确标注不确定性
4. 保持回答的完整性""",
            
            CorrectionType.CONTEXT_ENRICHMENT: """你是一个上下文增强专家。请基于更多相关上下文重新生成回答。

要求：
1. 检索更多相关信息
2. 综合多方面的信息
3. 提供更全面的回答
4. 保持回答的准确性""",
            
            CorrectionType.REFORMULATION: """你是一个表达优化专家。请重新组织以下回答，使其更清晰、更有逻辑。

要求：
1. 改善结构
2. 使用更清晰的表达
3. 保持原意
4. 提高可读性"""
        }
        
        system_prompt = prompts.get(correction_type, prompts[CorrectionType.QUALITY_IMPROVEMENT])
        
        try:
            corrected = self.llm.generate_with_history(
                query=f"原始问题：{query}\n\n原始回答：{answer}",
                context=context,
                chat_history="",
                system_prompt=system_prompt
            )
            
            improvements = self._compare_improvements(answer, corrected)
            
            return CorrectionResult(
                corrected=True,
                correction_type=correction_type,
                original_answer=answer,
                corrected_answer=corrected,
                reason=f"通过{correction_type.value}进行修正",
                improvements=improvements
            )
            
        except Exception as e:
            return CorrectionResult(
                corrected=False,
                correction_type=correction_type,
                original_answer=answer,
                corrected_answer=answer,
                reason=f"修正失败：{str(e)}",
                improvements=[]
            )
    
    def _compare_improvements(self, original: str, corrected: str) -> List[str]:
        improvements = []
        
        if len(corrected) > len(original) * 1.2:
            improvements.append("回答更加详细")
        
        if corrected != original:
            improvements.append("内容已优化")
        
        return improvements
    
    async def correct_with_feedback(
        self,
        answer: str,
        query: str,
        context: str,
        feedback: str
    ) -> str:
        system_prompt = """你是一个答案修正专家。用户对以下回答提供了反馈，请根据反馈修正回答。

要求：
1. 认真考虑用户的反馈
2. 保持回答的准确性
3. 解决用户提出的问题
4. 保持简洁清晰"""

        try:
            corrected = self.llm.generate_with_history(
                query=f"原始问题：{query}\n\n原始回答：{answer}\n\n用户反馈：{feedback}",
                context=context,
                chat_history="",
                system_prompt=system_prompt
            )
            
            return corrected
            
        except Exception as e:
            return answer
