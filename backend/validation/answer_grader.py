from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

class AnswerQuality(Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    ADEQUATE = "adequate"
    POOR = "poor"
    FAILED = "failed"

@dataclass
class GradeResult:
    quality: AnswerQuality
    score: float
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    details: Dict[str, Any]

class AnswerGrader:
    def __init__(self, llm_provider=None):
        self.llm = llm_provider
        
    async def grade(
        self,
        answer: str,
        query: str,
        context: str,
        retrieved_sources: List[str] = None
    ) -> GradeResult:
        if not self.llm:
            return self._rule_based_grade(answer, query, context)
        
        return await self._llm_based_grade(answer, query, context, retrieved_sources)
    
    def _rule_based_grade(self, answer: str, query: str, context: str) -> GradeResult:
        score = 0.0
        strengths = []
        weaknesses = []
        suggestions = []
        
        if not answer or len(answer.strip()) == 0:
            return GradeResult(
                quality=AnswerQuality.FAILED,
                score=0.0,
                strengths=[],
                weaknesses=["答案为空"],
                suggestions=["请提供有效的回答"],
                details={}
            )
        
        if len(answer) > 100:
            score += 0.2
            strengths.append("回答长度适中")
        elif len(answer) < 50:
            score += 0.1
            weaknesses.append("回答过短")
            suggestions.append("请提供更详细的回答")
        
        context_words = set(context.lower().split())
        answer_words = set(answer.lower().split())
        overlap = len(context_words & answer_words) / max(len(context_words), 1)
        
        if overlap > 0.1:
            score += 0.3 * overlap
            strengths.append("回答与上下文相关")
        else:
            weaknesses.append("回答与上下文关联较弱")
            suggestions.append("请确保回答基于提供的上下文")
        
        if "不知道" not in answer and "无法" not in answer:
            score += 0.2
            strengths.append("给出了具体回答")
        else:
            weaknesses.append("包含不确定性表述")
        
        query_keywords = set(query.lower().split())
        answer_keywords = set(answer.lower().split())
        keyword_match = len(query_keywords & answer_keywords) / max(len(query_keywords), 1)
        
        if keyword_match > 0.2:
            score += 0.2
            strengths.append("回答覆盖了问题关键词")
        
        score = min(1.0, score)
        
        if score >= 0.8:
            quality = AnswerQuality.EXCELLENT
        elif score >= 0.6:
            quality = AnswerQuality.GOOD
        elif score >= 0.4:
            quality = AnswerQuality.ADEQUATE
        else:
            quality = AnswerQuality.POOR
        
        return GradeResult(
            quality=quality,
            score=score,
            strengths=strengths,
            weaknesses=weaknesses,
            suggestions=suggestions,
            details={
                "length": len(answer),
                "context_overlap": overlap,
                "keyword_match": keyword_match
            }
        )
    
    async def _llm_based_grade(
        self,
        answer: str,
        query: str,
        context: str,
        retrieved_sources: List[str] = None
    ) -> GradeResult:
        system_prompt = """你是一个答案质量评估专家。请评估以下回答的质量。

评估维度：
1. 相关性 - 回答是否针对问题
2. 准确性 - 回答是否基于提供的上下文
3. 完整性 - 回答是否完整
4. 清晰度 - 回答是否清晰易懂

请返回JSON格式：
{
    "quality": "excellent/good/adequate/poor/failed",
    "score": 0.0-1.0,
    "strengths": ["优点1", "优点2"],
    "weaknesses": ["缺点1", "缺点2"],
    "suggestions": ["改进建议1", "改进建议2"]
}"""

        user_prompt = f"""问题：{query}

上下文：
{context[:1000]}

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
                quality_str = data.get("quality", "adequate")
                try:
                    quality = AnswerQuality(quality_str)
                except:
                    quality = AnswerQuality.ADEQUATE
                
                return GradeResult(
                    quality=quality,
                    score=data.get("score", 0.5),
                    strengths=data.get("strengths", []),
                    weaknesses=data.get("weaknesses", []),
                    suggestions=data.get("suggestions", []),
                    details=data
                )
        except Exception as e:
            pass
        
        return self._rule_based_grade(answer, query, context)
    
    def should_regenerate(self, grade_result: GradeResult) -> bool:
        return grade_result.quality in [AnswerQuality.POOR, AnswerQuality.FAILED]
    
    def get_confidence_score(self, grade_result: GradeResult) -> float:
        confidence_map = {
            AnswerQuality.EXCELLENT: 0.95,
            AnswerQuality.GOOD: 0.75,
            AnswerQuality.ADEQUATE: 0.50,
            AnswerQuality.POOR: 0.25,
            AnswerQuality.FAILED: 0.0
        }
        return confidence_map.get(grade_result.quality, 0.5)
