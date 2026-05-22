from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

from agent.base_agent import BaseAgent, AgentState, AgentStatus
from tools.system_tools import SystemTools


class OpenClawAgent(BaseAgent):
    def __init__(
        self,
        llm_provider,
        system_tools: SystemTools = None,
        dangerous_mode: bool = False
    ):
        super().__init__("OpenClaw", llm_provider.provider_name, llm_provider.model_name)
        self.llm = llm_provider
        self.system_tools = system_tools or SystemTools()
        self.dangerous_mode = dangerous_mode

    async def think(self, user_input: str, context: str = "") -> str:
        system_prompt = """你是一个功能强大的 AI 助手，名叫 OpenClaw。

你的能力：
1. 读取、写入、搜索文件
2. 执行系统命令
3. 获取系统信息
4. 执行代码
5. 回答各种问题

当用户提出问题时，请判断：
1. 问题是否需要执行操作？（如读取文件、运行命令）
2. 如果需要，应该使用什么工具？
3. 操作是否有风险？

请用 JSON 格式返回你的思考结果：
{
    "needs_action": true/false,
    "action_type": "read_file/write_file/run_command/...",
    "action_args": {...},
    "reasoning": "为什么这样做"
}

如果没有需要执行的操作，返回：
{
    "needs_action": false,
    "reasoning": "为什么可以直接回答"
}"""

        response = self.llm.generate_with_history(
            query=user_input,
            context=context,
            chat_history="",
            system_prompt=system_prompt
        )

        self.add_thought_record("thought", response)
        self.increment_step()

        return response

    async def act(self, thought: str) -> Dict[str, Any]:
        import json
        
        try:
            thought_data = json.loads(thought)

            if not thought_data.get("needs_action"):
                return {
                    "tool": "none",
                    "action": "direct_answer",
                    "result": None
                }

            action_type = thought_data.get("action_type")
            action_args = thought_data.get("action_args", {})

            if not self.dangerous_mode and action_type in ["run_command", "delete_file"]:
                return {
                    "tool": action_type,
                    "action": "blocked",
                    "result": f"危险操作已被阻止。如需执行，请在设置中启用危险模式。"
                }

            tool_result = await self._execute_tool(action_type, action_args)

            self.state.tool_results[action_type] = tool_result
            self.add_thought_record(
                "action",
                f"执行 {action_type}",
                {"result": tool_result}
            )

            return {
                "tool": action_type,
                "action": "executed",
                "result": tool_result
            }

        except json.JSONDecodeError:
            return {
                "tool": "none",
                "action": "parse_error",
                "result": "无法解析思考结果"
            }

    async def _execute_tool(self, tool_name: str, args: Dict[str, Any]) -> Any:
        tool_map = {
            "read_file": self.system_tools.read_file,
            "write_file": self.system_tools.write_file,
            "list_directory": self.system_tools.list_directory,
            "search_files": self.system_tools.search_files,
            "run_command": self.system_tools.run_command,
            "get_system_info": self.system_tools.get_system_info,
            "list_processes": self.system_tools.list_processes,
            "web_search": self.system_tools.web_search,
            "fetch_url": self.system_tools.fetch_url
        }

        tool_func = tool_map.get(tool_name)

        if tool_func:
            return await tool_func(**args)
        else:
            return {
                "success": False,
                "error": f"未知工具: {tool_name}"
            }

    async def observe(self, action_result: Any) -> str:
        if not action_result:
            return "没有获得任何结果"

        result_str = str(action_result)

        if isinstance(action_result, dict):
            if not action_result.get("success", True):
                return f"操作失败：{action_result.get('error', '未知错误')}"

        self.add_thought_record("observation", result_str)

        return result_str

    async def generate_final_answer(
        self,
        original_query: str,
        context: str = ""
    ) -> str:
        tool_results = []
        for tool_name, result in self.state.tool_results.items():
            tool_results.append(f"【{tool_name}】\n{result}")

        full_context = context + "\n\n" + "\n\n".join(tool_results)

        system_prompt = """你是一个智能助手，擅长综合信息和回答问题。

请基于用户的原始问题和工具执行结果，给出清晰、准确的回答。

回答要求：
1. 直接回答用户的问题
2. 如果执行了操作，说明操作结果
3. 如果操作失败，说明原因和解决方案
4. 保持回答简洁、有条理

格式建议：
- 使用列表展示多项目
- 使用代码块展示代码或输出
- 重要信息加粗"""

        answer = self.llm.generate_with_history(
            query=f"用户问题：{original_query}\n\n工具执行结果：\n{full_context}",
            context="",
            chat_history="",
            system_prompt=system_prompt
        )

        return answer