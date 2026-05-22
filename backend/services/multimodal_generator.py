import base64
from typing import Dict, Optional
from .vision_detector import vision_detector
from .image_processor import image_processor

class MultimodalGenerator:
    """多模态内容生成器"""
    
    def __init__(self, llm_provider):
        self.llm = llm_provider
        self.vision_detector = vision_detector
        self.image_processor = image_processor
    
    def is_vision_supported(self) -> bool:
        """检查当前模型是否支持视觉"""
        return self.vision_detector.is_vision_capable(
            self.llm.provider_name,
            self.llm.model_name
        )
    
    async def generate_with_image(
        self,
        query: str,
        image_bytes: bytes,
        model: str = None
    ) -> Dict:
        """生成带图片的响应"""
        model = model or self.llm.model_name
        
        if not self.vision_detector.is_vision_capable(self.llm.provider_name, model):
            return {
                "success": False,
                "error": f"当前模型 {model} 不支持图片理解",
                "suggestion": "请切换到支持视觉的模型（如 GPT-4o）"
            }
        
        try:
            processed_image, metadata = self.image_processor.process_image(image_bytes)
            image_base64 = base64.b64encode(processed_image).decode()
            
            if self.llm.provider_name == "openai":
                return await self._generate_openai_vision(query, image_base64, model, metadata)
            elif self.llm.provider_name == "anthropic":
                return await self._generate_anthropic_vision(query, image_base64, model, metadata)
            elif self.llm.provider_name == "google":
                return await self._generate_google_vision(query, processed_image, model, metadata)
            else:
                return {
                    "success": False,
                    "error": f"Provider {self.llm.provider_name} 暂不支持图片理解"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _generate_openai_vision(
        self,
        query: str,
        image_base64: str,
        model: str,
        metadata: Dict
    ) -> Dict:
        """OpenAI GPT-4V 图片理解"""
        try:
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": query
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ]
            
            from openai import OpenAI
            client = OpenAI(api_key=self.llm.api_key)
            
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=2000
            )
            
            return {
                "success": True,
                "answer": response.choices[0].message.content,
                "metadata": metadata,
                "model": model
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"OpenAI Vision API 调用失败: {str(e)}"
            }
    
    async def _generate_anthropic_vision(
        self,
        query: str,
        image_base64: str,
        model: str,
        metadata: Dict
    ) -> Dict:
        """Anthropic Claude Vision 图片理解"""
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.llm.api_key)
            
            response = client.messages.create(
                model=model,
                max_tokens=1024,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/jpeg",
                                    "data": image_base64
                                }
                            },
                            {
                                "type": "text",
                                "text": query
                            }
                        ]
                    }
                ]
            )
            
            return {
                "success": True,
                "answer": response.content[0].text,
                "metadata": metadata,
                "model": model
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Anthropic Vision API 调用失败: {str(e)}"
            }
    
    async def _generate_google_vision(
        self,
        query: str,
        image_bytes: bytes,
        model: str,
        metadata: Dict
    ) -> Dict:
        """Google Gemini Vision 图片理解"""
        try:
            import requests
            
            image_base64 = base64.b64encode(image_bytes).decode()
            
            response = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                params={"key": self.llm.api_key},
                json={
                    "contents": [{
                        "parts": [
                            {
                                "text": query
                            },
                            {
                                "inline_data": {
                                    "mime_type": "image/jpeg",
                                    "data": image_base64
                                }
                            }
                        ]
                    }]
                }
            )
            
            data = response.json()
            
            if "candidates" in data and data["candidates"]:
                answer = data["candidates"][0]["content"]["parts"][0]["text"]
                return {
                    "success": True,
                    "answer": answer,
                    "metadata": metadata,
                    "model": model
                }
            else:
                return {
                    "success": False,
                    "error": "Google Gemini 响应格式错误"
                }
        except Exception as e:
            return {
                "success": False,
                "error": f"Google Gemini Vision API 调用失败: {str(e)}"
            }
    
    def get_vision_capabilities(self) -> Dict:
        """获取视觉能力信息"""
        return {
            "supported": self.is_vision_supported(),
            "model": self.llm.model_name,
            "provider": self.llm.provider_name,
            "instructions": self.vision_detector.get_vision_instructions(
                self.llm.provider_name,
                self.llm.model_name
            )
        }
