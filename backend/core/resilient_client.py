import asyncio
from typing import Callable, Any, Optional
from dataclasses import dataclass
from enum import Enum
import time

class ErrorType(Enum):
    RATE_LIMIT = "rate_limit"
    SERVER_ERROR = "server_error"
    NETWORK_ERROR = "network_error"
    AUTH_ERROR = "auth_error"
    TIMEOUT = "timeout"

@dataclass
class RetryConfig:
    max_retries: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0

class ResilientClient:
    """带智能重试的 API 客户端"""
    
    def __init__(self, config: RetryConfig = None):
        self.config = config or RetryConfig()
        self.error_messages = {
            ErrorType.RATE_LIMIT: "请求频率超限，正在等待...",
            ErrorType.SERVER_ERROR: "服务器错误，正在重试...",
            ErrorType.NETWORK_ERROR: "网络不稳定，正在重试...",
            ErrorType.TIMEOUT: "请求超时，正在重试...",
        }
    
    async def call_with_retry(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """带指数退避的重试机制"""
        last_error = None
        
        for attempt in range(self.config.max_retries):
            try:
                return await func(*args, **kwargs)
                
            except RateLimitError as e:
                last_error = e
                delay = self._calculate_delay(attempt, ErrorType.RATE_LIMIT)
                
            except ServerError as e:
                last_error = e
                delay = self._calculate_delay(attempt, ErrorType.SERVER_ERROR)
                
            except NetworkError as e:
                last_error = e
                delay = self._calculate_delay(attempt, ErrorType.NETWORK_ERROR)
                
            except TimeoutError as e:
                last_error = e
                delay = self._calculate_delay(attempt, ErrorType.TIMEOUT)
                
            except AuthError as e:
                raise APIError(f"认证失败: {str(e)}")
            
            if attempt < self.config.max_retries - 1:
                print(f"{self.error_messages.get(type(last_error), '重试中...')} ({attempt + 1}/{self.config.max_retries})")
                await asyncio.sleep(delay)
        
        raise last_error
    
    def _calculate_delay(self, attempt: int, error_type: ErrorType) -> float:
        """计算延迟时间"""
        if error_type == ErrorType.RATE_LIMIT:
            base = self.config.base_delay * 10
        else:
            base = self.config.base_delay
        
        delay = min(base * (self.config.exponential_base ** attempt), self.config.max_delay)
        return delay


class RateLimitError(Exception):
    """速率限制错误"""
    pass

class ServerError(Exception):
    """服务器错误"""
    pass

class NetworkError(Exception):
    """网络错误"""
    pass

class AuthError(Exception):
    """认证错误"""
    pass

class APIError(Exception):
    """API错误"""
    pass


resilient_client = ResilientClient(RetryConfig(max_retries=3))
