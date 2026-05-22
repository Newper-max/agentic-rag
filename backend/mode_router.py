from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass


class Mode(Enum):
    OPENCLAW = "openclaw"
    RAG = "rag"


@dataclass
class ModeConfig:
    mode: Mode
    enable_tools: bool = False
    enable_file_system: bool = False
    enable_command_execution: bool = False
    allowed_directories: list = None
    dangerous_mode: bool = False


class ModeRouter:
    def __init__(self):
        self.current_mode = Mode.OPENCLAW
        self.mode_configs = {
            Mode.OPENCLAW: ModeConfig(
                mode=Mode.OPENCLAW,
                enable_tools=True,
                enable_file_system=True,
                enable_command_execution=False,
                dangerous_mode=False
            ),
            Mode.RAG: ModeConfig(
                mode=Mode.RAG,
                enable_tools=False,
                enable_file_system=False,
                enable_command_execution=False,
                dangerous_mode=False
            )
        }

    def switch_mode(self, mode: Mode):
        if mode in self.mode_configs:
            self.current_mode = mode
            return True
        return False

    def get_current_config(self) -> ModeConfig:
        return self.mode_configs[self.current_mode]

    def enable_dangerous_mode(self, enabled: bool = True):
        if self.current_mode == Mode.OPENCLAW:
            config = self.mode_configs[Mode.OPENCLAW]
            config.dangerous_mode = enabled
            config.enable_command_execution = enabled
            return True
        return False

    async def route_request(
        self,
        query: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        config = self.get_current_config()

        if config.mode == Mode.RAG:
            return await self._handle_rag_mode(query, context)
        else:
            return await self._handle_openclaw_mode(query, context)

    async def _handle_rag_mode(
        self,
        query: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        return {
            "mode": "rag",
            "query": query,
            "context": context,
            "message": "RAG mode request"
        }

    async def _handle_openclaw_mode(
        self,
        query: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        return {
            "mode": "openclaw",
            "query": query,
            "context": context,
            "message": "OpenClaw mode request"
        }