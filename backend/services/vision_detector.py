from typing import Dict, List

class VisionCapabilityDetector:
    """视觉能力检测器"""
    
    VISION_CAPABLE_MODELS = {
        "openai": [
            "gpt-4o", "gpt-4o-mini",
            "gpt-4-turbo", "gpt-4-vision-preview"
        ],
        "anthropic": [
            "claude-3-5-sonnet-20241022", "claude-3-opus-20240229",
            "claude-3-sonnet-20240229", "claude-3-haiku-20240307"
        ],
        "google": [
            "gemini-1.5-pro", "gemini-1.5-flash",
            "gemini-1.0-pro-vision"
        ],
        "qwen": [
            "qwen-vl-plus", "qwen-vl-max"
        ],
        "zhipu": [
            "glm-4v", "glm-4v-plus"
        ]
    }
    
    AUDIO_CAPABLE_MODELS = {
        "openai": ["whisper-1", "tts-1", "tts-1-hd"]
    }
    
    FUNCTION_CALL_MODELS = {
        "openai": ["gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"],
        "anthropic": ["claude-3-5-sonnet-20241022", "claude-3-opus-20240229"],
        "deepseek": ["deepseek-chat"],
        "qwen": ["qwen-plus", "qwen-max"]
    }
    
    def is_vision_capable(self, provider: str, model: str) -> bool:
        """检测模型是否支持视觉"""
        if provider not in self.VISION_CAPABLE_MODELS:
            return False
        
        models = self.VISION_CAPABLE_MODELS[provider]
        return any(model.startswith(m) or m in model for m in models)
    
    def is_audio_capable(self, provider: str, model: str) -> bool:
        """检测模型是否支持音频"""
        if provider not in self.AUDIO_CAPABLE_MODELS:
            return False
        
        models = self.AUDIO_CAPABLE_MODELS[provider]
        return any(model.startswith(m) for m in models)
    
    def is_function_call_capable(self, provider: str, model: str) -> bool:
        """检测模型是否支持函数调用"""
        if provider not in self.FUNCTION_CALL_MODELS:
            return False
        
        models = self.FUNCTION_CALL_MODELS[provider]
        return any(model.startswith(m) or m in model for m in models)
    
    def get_capabilities(self, provider: str, model: str) -> Dict[str, bool]:
        """获取模型的所有能力"""
        return {
            "vision": self.is_vision_capable(provider, model),
            "audio": self.is_audio_capable(provider, model),
            "function_call": self.is_function_call_capable(provider, model)
        }
    
    def get_vision_instructions(self, provider: str, model: str) -> str:
        """获取视觉使用说明"""
        if not self.is_vision_capable(provider, model):
            return "⚠️ 当前模型不支持图片理解功能"
        
        instructions = f"✅ {model} 支持图片理解\n\n支持的操作：\n"
        instructions += "• 上传图片让 AI 分析\n"
        instructions += "• 图片问答（如"这张图里有什么？"）\n"
        instructions += "• 图表解读\n"
        instructions += "• 截图分析\n"
        instructions += "• 文档扫描理解"
        
        return instructions
    
    def get_supported_formats(self) -> List[str]:
        """获取支持的图片格式"""
        return ["png", "jpg", "jpeg", "gif", "webp", "bmp"]
    
    def get_max_image_size(self) -> int:
        """获取支持的最大图片大小（字节）"""
        return 10 * 1024 * 1024
    
    def get_max_dimensions(self) -> int:
        """获取支持的最大边长（像素）"""
        return 2048


vision_detector = VisionCapabilityDetector()
