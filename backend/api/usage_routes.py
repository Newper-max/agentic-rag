from fastapi import APIRouter
from typing import Optional

router = APIRouter()

@router.get("/usage/stats")
async def get_usage_stats(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    provider: Optional[str] = None
):
    """获取使用统计"""
    try:
        from services.usage_tracker import usage_tracker
        
        stats = usage_tracker.get_statistics(
            start_date=start_date,
            end_date=end_date,
            provider=provider
        )
        
        return stats
        
    except Exception as e:
        return {
            "error": f"获取统计失败: {str(e)}",
            "period": {
                "start": start_date or "all",
                "end": end_date or "now"
            },
            "summary": {
                "total_requests": 0,
                "success_requests": 0,
                "total_input_tokens": 0,
                "total_output_tokens": 0,
                "total_cost": 0.0
            },
            "by_model": {},
            "daily_usage": []
        }

@router.post("/usage/record")
async def record_usage(
    provider: str,
    model: str,
    input_tokens: int = 0,
    output_tokens: int = 0,
    latency_ms: float = 0.0,
    success: bool = True,
    error: Optional[str] = None
):
    """记录使用量"""
    try:
        from services.usage_tracker import usage_tracker
        
        usage_tracker.record(
            provider=provider,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
            success=success,
            error=error
        )
        
        return {"success": True}
        
    except Exception as e:
        return {"success": False, "error": str(e)}

@router.get("/usage/pricing")
async def get_pricing():
    """获取定价信息"""
    try:
        from services.usage_tracker import UsageTracker
        return {
            "pricing": UsageTracker.PRICING,
            "currency": "USD",
            "unit": "$ per 1M tokens"
        }
    except Exception as e:
        return {"error": str(e)}
