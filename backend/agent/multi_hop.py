from typing import List, Dict, Any, Optional, Tuple
import re

class MultiHopReasoner:
    def __init__(self, llm_provider, retrieval_engine):
        self.llm = llm_provider
        self.retrieval_engine = retrieval_engine
        
    async def decompose_query(self, query: str) -> List[str]:
        system_prompt = """你是一个问题分解专家。你的任务是将复杂的多跳问题分解成多个简单的子问题。

多跳问题的特点：
1. 需要多个步骤才能回答
2. 答案需要综合多个方面的信息
3. 子问题之间存在逻辑关联

请将以下问题分解成2-5个简单的子问题，每个子问题应该：
- 可以独立检索或回答
- 逐步引导向最终答案
- 清晰、具体、可执行

请按顺序列出子问题，使用换行分隔。"""

        response = self.llm.generate_with_history(
            query=f"原始问题：{query}\n\n请分解这个问题为多个子问题：",
            context="",
            chat_history="",
            system_prompt=system_prompt
        )
        
        sub_questions = [q.strip() for q in response.split('\n') if q.strip()]
        sub_questions = [q for q in sub_questions if not q.startswith('原始问题') and not q.startswith('分解')]
        
        return sub_questions if sub_questions else [query]
    
    async def retrieve_for_sub_question(self, sub_question: str, context: str = "") -> Dict[str, Any]:
        try:
            results = self.retrieval_engine.retrieve(sub_question, top_k=3)
            
            if not results:
                return {
                    "sub_question": sub_question,
                    "retrieved": False,
                    "context": "",
                    "answer": None
                }
            
            context_parts = []
            for doc, score, metadata in results:
                context_parts.append(f"[来源:{metadata.get('source', 'unknown')}] {doc[:300]}")
            
            context = "\n\n".join(context_parts)
            
            system_prompt = """你是一个问答助手。请基于提供的上下文信息，回答子问题。
如果上下文中没有足够信息，请明确说明。"""
            
            answer = self.llm.generate_with_history(
                query=f"子问题：{sub_question}",
                context=context,
                chat_history="",
                system_prompt=system_prompt
            )
            
            return {
                "sub_question": sub_question,
                "retrieved": True,
                "context": context,
                "answer": answer,
                "source_count": len(results)
            }
            
        except Exception as e:
            return {
                "sub_question": sub_question,
                "retrieved": False,
                "context": "",
                "answer": None,
                "error": str(e)
            }
    
    async def synthesize_answer(self, original_query: str, sub_answers: List[Dict[str, Any]]) -> str:
        synthesis_prompt_parts = []
        synthesis_prompt_parts.append(f"原始问题：{original_query}\n\n")
        synthesis_prompt_parts.append("子问题及答案：\n")
        
        for i, ans in enumerate(sub_answers, 1):
            synthesis_prompt_parts.append(f"\n{i}. 子问题：{ans['sub_question']}")
            if ans.get('answer'):
                synthesis_prompt_parts.append(f"   答案：{ans['answer']}")
            else:
                synthesis_prompt_parts.append("   答案：未找到相关信息")
        
        synthesis_prompt = "".join(synthesis_prompt_parts)
        
        system_prompt = """你是一个综合分析专家。你的任务是将多个子问题的答案综合起来，形成一个完整、连贯的回答。

要求：
1. 综合所有子问题的答案
2. 确保回答完整、连贯
3. 突出各部分之间的逻辑关联
4. 如果某些子问题没有答案，在综合时明确说明"""

        final_answer = self.llm.generate_with_history(
            query="请综合以上子问题的答案，形成对原始问题的完整回答：",
            context=synthesis_prompt,
            chat_history="",
            system_prompt=system_prompt
        )
        
        return final_answer
    
    async def run(self, query: str) -> Dict[str, Any]:
        sub_questions = await self.decompose_query(query)
        
        sub_answers = []
        all_context = []
        
        for sub_q in sub_questions:
            result = await self.retrieve_for_sub_question(sub_q, "\n\n".join(all_context))
            sub_answers.append(result)
            
            if result.get('context'):
                all_context.append(result['context'])
        
        final_answer = await self.synthesize_answer(query, sub_answers)
        
        return {
            "original_query": query,
            "sub_questions": sub_questions,
            "sub_answers": sub_answers,
            "final_answer": final_answer,
            "hops": len(sub_questions),
            "successful_hops": sum(1 for a in sub_answers if a.get('retrieved'))
        }
