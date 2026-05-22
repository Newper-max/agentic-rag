import os
import json
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

@dataclass
class UsageRecord:
    timestamp: str
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    cost: float
    latency_ms: float
    success: bool
    error: Optional[str] = None

class UsageTracker:
    """API 使用量追踪器"""
    
    _instance = None
    
    PRICING = {
        "openai": {
            "gpt-4o": {"input": 5.0, "output": 15.0},
            "gpt-4-turbo": {"input": 10.0, "output": 30.0},
            "gpt-4": {"input": 30.0, "output": 60.0},
            "gpt-3.5-turbo": {"input": 0.5, "output": 1.5},
        },
        "anthropic": {
            "claude-3-5-sonnet-20241022": {"input": 3.0, "output": 15.0},
            "claude-3-opus-20240229": {"input": 15.0, "output": 75.0},
            "claude-3-sonnet-20240229": {"input": 3.0, "output": 15.0},
            "claude-3-haiku-20240307": {"input": 0.25, "output": 1.25},
        },
        "google": {
            "gemini-1.5-pro": {"input": 3.5, "output": 10.5},
            "gemini-1.5-flash": {"input": 0.35, "output": 1.05},
            "gemini-1.0-pro": {"input": 1.0, "output": 5.0},
        },
        "deepseek": {
            "deepseek-chat": {"input": 0.14, "output": 0.28},
            "deepseek-coder": {"input": 0.14, "output": 0.28},
        },
        "qwen": {
            "qwen-turbo": {"input": 0.8, "output": 2.0},
            "qwen-plus": {"input": 4.0, "output": 12.0},
            "qwen-max": {"input": 20.0, "output": 60.0},
        },
        "zhipu": {
            "glm-4-flash": {"input": 0.1, "output": 0.1},
            "glm-4-plus": {"input": 1.0, "output": 1.0},
            "glm-4": {"input": 10.0, "output": 10.0},
        },
        "kimi": {
            "moonshot-v1-8k": {"input": 1.0, "output": 3.0},
            "moonshot-v1-32k": {"input": 2.0, "output": 6.0},
            "moonshot-v1-128k": {"input": 8.0, "output": 24.0},
        },
        "yiwan": {
            "yi-large": {"input": 2.0, "output": 8.0},
            "yi-medium": {"input": 1.0, "output": 4.0},
        }
    }
    
    def __new__(cls, storage_path: str = None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, storage_path: str = None):
        if self._initialized:
            return
        self._initialized = True
        self.storage_path = storage_path or os.path.join(
            os.path.dirname(__file__), "..", "data", "usage_records.json"
        )
        self.records: List[UsageRecord] = []
        self._ensure_storage_dir()
        self._load_records()
    
    def _ensure_storage_dir(self):
        """确保存储目录存在"""
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
    
    def record(
        self,
        provider: str,
        model: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        latency_ms: float = 0.0,
        success: bool = True,
        error: Optional[str] = None
    ):
        """记录一次 API 调用"""
        cost = self._calculate_cost(provider, model, input_tokens, output_tokens)
        
        record = UsageRecord(
            timestamp=datetime.now().isoformat(),
            provider=provider,
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            latency_ms=latency_ms,
            success=success,
            error=error
        )
        
        self.records.append(record)
        self._save_records()
    
    def _calculate_cost(
        self,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """计算成本"""
        if provider not in self.PRICING or model not in self.PRICING.get(provider, {}):
            return 0.0
        
        rates = self.PRICING[provider][model]
        cost = (input_tokens / 1_000_000 * rates["input"] +
                output_tokens / 1_000_000 * rates["output"])
        return cost
    
    def get_statistics(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        provider: Optional[str] = None
    ) -> Dict:
        """获取统计信息"""
        filtered = self.records
        
        if start_date:
            filtered = [r for r in filtered if r.timestamp >= start_date]
        if end_date:
            filtered = [r for r in filtered if r.timestamp <= end_date]
        if provider:
            filtered = [r for r in filtered if r.provider == provider]
        
        total_input = sum(r.input_tokens for r in filtered)
        total_output = sum(r.output_tokens for r in filtered)
        total_cost = sum(r.cost for r in filtered)
        success_count = sum(1 for r in filtered if r.success)
        
        by_model = {}
        for record in filtered:
            key = f"{record.provider}/{record.model}"
            if key not in by_model:
                by_model[key] = {
                    "requests": 0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "cost": 0.0,
                    "success_rate": 0.0
                }
            by_model[key]["requests"] += 1
            by_model[key]["input_tokens"] += record.input_tokens
            by_model[key]["output_tokens"] += record.output_tokens
            by_model[key]["cost"] += record.cost
        
        for key in by_model:
            model_records = [r for r in filtered if f"{r.provider}/{r.model}" == key]
            success_count = sum(1 for r in model_records if r.success)
            by_model[key]["success_rate"] = success_count / len(model_records) if model_records else 0
        
        return {
            "period": {
                "start": start_date or "all",
                "end": end_date or "now"
            },
            "summary": {
                "total_requests": len(filtered),
                "success_requests": success_count,
                "total_input_tokens": total_input,
                "total_output_tokens": total_output,
                "total_cost": total_cost
            },
            "by_model": by_model,
            "daily_usage": self._get_daily_usage(filtered)
        }
    
    def _get_daily_usage(self, records: List[UsageRecord]) -> List[Dict]:
        """获取每日使用趋势"""
        daily = {}
        for record in records:
            day = record.timestamp[:10]
            if day not in daily:
                daily[day] = {"requests": 0, "cost": 0.0, "tokens": 0}
            daily[day]["requests"] += 1
            daily[day]["cost"] += record.cost
            daily[day]["tokens"] += record.input_tokens + record.output_tokens
        
        return [
            {"date": day, **data}
            for day, data in sorted(daily.items())
        ]
    
    def _load_records(self):
        """加载记录"""
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.records = [UsageRecord(**r) for r in data]
        except Exception:
            self.records = []
    
    def _save_records(self):
        """保存记录"""
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump([
                    asdict(r) for r in self.records[-5000:]
                ], f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    def clear_old_records(self, days: int = 30):
        """清除旧记录"""
        from datetime import timedelta
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        self.records = [r for r in self.records if r.timestamp >= cutoff]
        self._save_records()


usage_tracker = UsageTracker()
