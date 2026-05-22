from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass
import re

@dataclass
class HallucinationResult:
    has_hallucination: bool
    confidence: float
    hallucinated_facts: List[str]
    verified_facts: List[str]
    unverified_facts: List[str]
    analysis: str

class HallucinationDetector:
    def __init__(self, llm_provider=None):
        self.llm = llm_provider
        self.hallucination_patterns = [
            r"(?:据|根据).*?(?:报道|研究|显示|表明|显示)",
            r"已经[证确实明]?[实明]",
            r"众所周知",
            r"毫无疑问",
            r"必须指出",
            r"毫无疑问地",
            r"不言而喻"
        ]
        self.specificity_patterns = [
            r"\d+[年月日万个%]",
            r"第\d+[次章节条款]",
            r"\d{4}年\d{1,2}月\d{1,2}日",
            r"\$\d+",
            r"%\d+"
        ]
        
    async def detect(
        self,
        answer: str,
        context: str,
        query: str = ""
    ) -> HallucinationResult:
        hallucinated_facts = []
        verified_facts = []
        unverified_facts = []
        
        sentences = self._split_sentences(answer)
        
        for sentence in sentences:
            if self._is_fact_claim(sentence):
                verification_result = self._verify_fact(sentence, context)
                
                if verification_result == "verified":
                    verified_facts.append(sentence)
                elif verification_result == "hallucinated":
                    hallucinated_facts.append(sentence)
                else:
                    unverified_facts.append(sentence)
        
        has_hallucination = len(hallucinated_facts) > 0
        
        confidence = 1.0 - (len(hallucinated_facts) / max(len(sentences), 1))
        
        if self.llm:
            llm_analysis = await self._llm_detect(answer, context, query)
            if llm_analysis:
                return llm_analysis
        
        analysis = self._generate_analysis(
            hallucinated_facts,
            verified_facts,
            unverified_facts
        )
        
        return HallucinationResult(
            has_hallucination=has_hallucination,
            confidence=confidence,
            hallucinated_facts=hallucinated_facts,
            verified_facts=verified_facts,
            unverified_facts=unverified_facts,
            analysis=analysis
        )
    
    def _split_sentences(self, text: str) -> List[str]:
        sentences = re.split(r'[。！？\n]', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _is_fact_claim(self, sentence: str) -> bool:
        if len(sentence) < 10:
            return False
        
        for pattern in self.hallucination_patterns:
            if re.search(pattern, sentence):
                return True
        
        has_specificity = any(re.search(p, sentence) for p in self.specificity_patterns)
        
        claim_words = ["是", "有", "认为", "指出", "说明", "表明", "显示"]
        if any(word in sentence for word in claim_words):
            return True
        
        return has_specificity
    
    def _verify_fact(self, fact: str, context: str) -> str:
        context_lower = context.lower()
        fact_lower = fact.lower()
        
        numbers = re.findall(r'\d+', fact)
        for num in numbers:
            if num not in context_lower:
                return "hallucinated"
        
        keywords = [w for w in fact if len(w) > 1]
        match_count = sum(1 for kw in keywords if kw in context_lower)
        
        if match_count / max(len(keywords), 1) > 0.5:
            return "verified"
        
        return "unverified"
    
    async def _llm_detect(
        self,
        answer: str,
        context: str,
        query: str
    ) -> Optional[HallucinationResult]:
        system_prompt = """你是一个幻觉检测专家。请检测回答中是否存在幻觉（虚假信息）。

幻觉是指回答中包含的、无法从上下文中验证的信息。

请返回JSON格式：
{
    "has_hallucination": true/false,
    "confidence": 0.0-1.0,
    "hallucinated_facts": ["虚假信息1", "虚假信息2"],
    "verified_facts": ["已验证信息1"],
    "unverified_facts": ["未验证信息1"],
    "analysis": "分析说明"
}"""

        user_prompt = f"""问题：{query}

上下文：
{context[:800]}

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
                return HallucinationResult(
                    has_hallucination=data.get("has_hallucination", False),
                    confidence=data.get("confidence", 0.5),
                    hallucinated_facts=data.get("hallucinated_facts", []),
                    verified_facts=data.get("verified_facts", []),
                    unverified_facts=data.get("unverified_facts", []),
                    analysis=data.get("analysis", "")
                )
        except Exception as e:
            pass
        
        return None
    
    def _generate_analysis(
        self,
        hallucinated: List[str],
        verified: List[str],
        unverified: List[str]
    ) -> str:
        parts = []
        
        if hallucinated:
            parts.append(f"检测到 {len(hallucinated)} 处可能的虚假信息")
        
        if verified:
            parts.append(f"{len(verified)} 处信息已验证")
        
        if unverified:
            parts.append(f"{len(unverified)} 处信息无法验证")
        
        if not parts:
            parts.append("未检测到明显的幻觉")
        
        return "。".join(parts)
    
    def get_risk_level(self, result: HallucinationResult) -> str:
        if result.has_hallucination:
            if len(result.hallucinated_facts) > 3:
                return "high"
            elif len(result.hallucinated_facts) > 1:
                return "medium"
            else:
                return "low"
        
        if result.confidence < 0.5:
            return "medium"
        
        return "low"
