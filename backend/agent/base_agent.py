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
    status: AgentStatus = AgentStatus.IDLE
    current_step: int = 0
    max_steps: int = 10
    thought_history: List[Dict[str, str]] = field(default_factory=list)
    tool_results: Dict[str, Any] = field(default_factory=dict)
    retrieved_context: List[str] = field(default_factory=list)
    confidence: float = 0.0
    needs_correction: bool = False
    error_message: Optional[str] = None

class BaseAgent(ABC):
    def __init__(self, name: str, model_provider: str, model_name: str):
        self.name = name
        self.model_provider = model_provider
        self.model_name = model_name
        self.state = AgentState()
        
    @abstractmethod
    async def think(self, user_input: str, context: str = "") -> str:
        pass
    
    @abstractmethod
    async def act(self, thought: str) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    async def observe(self, action_result: Any) -> str:
        pass
    
    @abstractmethod
    async def generate_final_answer(self, context: str = "") -> str:
        pass
    
    def reset(self):
        self.state = AgentState()
    
    def get_thought_process(self) -> List[Dict[str, str]]:
        return self.state.thought_history
    
    def set_status(self, status: AgentStatus):
        self.state.status = status
    
    def add_thought_record(self, step_type: str, content: str, metadata: Dict[str, Any] = None):
        record = {
            "step": self.state.current_step,
            "type": step_type,
            "content": content,
            "timestamp": self._get_timestamp()
        }
        if metadata:
            record.update(metadata)
        self.state.thought_history.append(record)
    
    def increment_step(self):
        self.state.current_step += 1
    
    def _get_timestamp(self) -> str:
        from datetime import datetime
        return datetime.now().isoformat()
