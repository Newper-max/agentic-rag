from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from mode_router import ModeRouter, Mode
from openclaw_agent import OpenClawAgent
from services.llm_providers import LLMProviderFactory

router = APIRouter()
mode_router = ModeRouter()


class ModeSwitchRequest(BaseModel):
    mode: str


class ModeConfigRequest(BaseModel):
    enable_dangerous_mode: bool = False
    allowed_directories: list = None


class OpenClawQueryRequest(BaseModel):
    query: str
    dangerous_mode: bool = False


@router.post("/mode/switch")
async def switch_mode(request: ModeSwitchRequest):
    try:
        mode = Mode(request.mode)
        success = mode_router.switch_mode(mode)

        if success:
            return {
                "success": True,
                "message": f"已切换到 {mode.value} 模式",
                "mode": mode.value
            }
        else:
            raise HTTPException(status_code=400, detail="无效的模式")
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的模式")


@router.get("/mode/current")
async def get_current_mode():
    config = mode_router.get_current_config()
    return {
        "mode": config.mode.value,
        "enable_tools": config.enable_tools,
        "enable_file_system": config.enable_file_system,
        "enable_command_execution": config.enable_command_execution,
        "dangerous_mode": config.dangerous_mode
    }


@router.post("/mode/config")
async def configure_mode(request: ModeConfigRequest):
    if request.enable_dangerous_mode:
        success = mode_router.enable_dangerous_mode(True)
        if success:
            return {
                "success": True,
                "message": "危险模式已启用"
            }
        else:
            raise HTTPException(status_code=400, detail="危险模式只能在 OpenClaw 模式下启用")
    else:
        mode_router.enable_dangerous_mode(False)
        return {
            "success": True,
            "message": "危险模式已禁用"
        }


@router.post("/openclaw/query")
async def openclaw_query(request: OpenClawQueryRequest):
    if mode_router.current_mode != Mode.OPENCLAW:
        raise HTTPException(status_code=400, detail="请先切换到 OpenClaw 模式")

    try:
        llm_provider = LLMProviderFactory.get_provider()
        agent = OpenClawAgent(
            llm_provider=llm_provider,
            dangerous_mode=request.dangerous_mode
        )

        thought = await agent.think(request.query)
        action_result = await agent.act(thought)
        observation = await agent.observe(action_result)
        final_answer = await agent.generate_final_answer(request.query)

        return {
            "success": True,
            "answer": final_answer,
            "thought": thought,
            "action": action_result,
            "observation": observation
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))