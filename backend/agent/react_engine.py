from typing import Dict, List, Any, Optional
from .base_agent import BaseAgent, AgentStatus
import json

class ReActEngine:
    def __init__(self, agent: BaseAgent, tool_registry, max_iterations: int = 10):
        self.agent = agent
        self.tool_registry = tool_registry
        self.max_iterations = max_iterations
        
    async def run(self, query: str, context: str = "") -> Dict[str, Any]:
        self.agent.reset()
        self.agent.set_status(AgentStatus.THINKING)
        
        thought_process = []
        
        for step in range(self.max_iterations):
            self.agent.increment_step()
            
            thought = await self.agent.think(query, context)
            self.agent.add_thought_record("thought", thought)
            thought_process.append({
                "step": step + 1,
                "type": "thought",
                "content": thought
            })
            
            if self._should_finish(thought):
                self.agent.set_status(AgentStatus.FINISHED)
                break
            
            self.agent.set_status(AgentStatus.ACTING)
            action_result = await self.agent.act(thought)
            
            self.agent.add_thought_record(
                "action",
                action_result.get("action", ""),
                {"tool": action_result.get("tool"), "result": str(action_result.get("result", ""))[:200]}
            )
            thought_process.append({
                "step": step + 1,
                "type": "action",
                "content": action_result.get("action", ""),
                "tool": action_result.get("tool"),
                "result": str(action_result.get("result", ""))[:500]
            })
            
            observation = await self.agent.observe(action_result.get("result"))
            self.agent.add_thought_record("observation", observation)
            thought_process.append({
                "step": step + 1,
                "type": "observation",
                "content": observation
            })
            
            if self._is_satisfied(observation):
                break
                
            if step == self.max_iterations - 1:
                self.agent.set_status(AgentStatus.FINISHED)
        
        final_answer = await self.agent.generate_final_answer(context)
        
        return {
            "thought_process": thought_process,
            "final_answer": final_answer,
            "confidence": self.agent.state.confidence,
            "steps_used": self.agent.state.current_step,
            "status": self.agent.state.status.value
        }
    
    def _should_finish(self, thought: str) -> bool:
        finish_keywords = ["final answer", "回答完毕", "结论是", "therefore", "答案是", "总结"]
        return any(kw in thought.lower() for kw in finish_keywords)
    
    def _is_satisfied(self, observation: str) -> bool:
        if "no result" in observation.lower() or "not found" in observation.lower():
            return False
        return False
