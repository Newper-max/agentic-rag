from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from typing import Optional
import tempfile
import os

router = APIRouter()

@router.post("/vision/query")
async def vision_query(
    image: UploadFile = File(...),
    query: str = Form(default="这张图片里有什么？")
):
    """图片理解查询"""
    try:
        from services.llm_providers import LLMProviderFactory
        from services.multimodal_generator import MultimodalGenerator
        
        provider = LLMProviderFactory.get_current_provider()
        if not provider:
            raise HTTPException(status_code=400, detail="请先配置AI模型")
        
        multimodal = MultimodalGenerator(provider)
        
        if not multimodal.is_vision_supported():
            return {
                "success": False,
                "error": "当前模型不支持图片理解",
                "suggestion": "请切换到 GPT-4o、Claude 3.5 Sonnet 或 Gemini 1.5 Pro 等支持视觉的模型"
            }
        
        image_bytes = await image.read()
        
        result = await multimodal.generate_with_image(query, image_bytes)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"图片理解失败: {str(e)}")

@router.get("/vision/capabilities")
async def get_vision_capabilities():
    """获取视觉能力"""
    try:
        from services.llm_providers import LLMProviderFactory
        from services.multimodal_generator import MultimodalGenerator
        from services.vision_detector import vision_detector
        
        provider = LLMProviderFactory.get_current_provider()
        if not provider:
            return {
                "supported": False,
                "error": "请先配置AI模型"
            }
        
        multimodal = MultimodalGenerator(provider)
        capabilities = multimodal.get_vision_capabilities()
        
        return {
            "supported": capabilities["supported"],
            "model": capabilities["model"],
            "provider": capabilities["provider"],
            "instructions": capabilities["instructions"],
            "supported_formats": vision_detector.get_supported_formats(),
            "max_size_mb": vision_detector.get_max_image_size() // (1024 * 1024)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取视觉能力失败: {str(e)}")

@router.post("/speech/recognize")
async def speech_recognize(
    audio: UploadFile = File(...)
):
    """语音识别"""
    try:
        import io
        
        audio_bytes = await audio.read()
        
        try:
            from openai import OpenAI
            from services.api_key_manager import api_key_manager
            from config import OPENAI_API_KEY
            
            api_key = api_key_manager.get_api_key("openai") or OPENAI_API_KEY
            if not api_key:
                return {
                    "success": False,
                    "error": "请先配置 OpenAI API Key"
                }
            
            client = OpenAI(api_key=api_key)
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as f:
                f.write(audio_bytes)
                temp_path = f.name
            
            try:
                with open(temp_path, "rb") as audio_file:
                    transcript = client.audio.transcriptions.create(
                        model="whisper-1",
                        file=audio_file,
                        language="zh"
                    )
                
                return {
                    "success": True,
                    "text": transcript.text,
                    "duration": 0
                }
            finally:
                os.unlink(temp_path)
                
        except Exception as e:
            return {
                "success": False,
                "error": f"语音识别失败: {str(e)}"
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"语音识别失败: {str(e)}")

@router.post("/speech/synthesize")
async def speech_synthesize(text: str):
    """语音合成"""
    try:
        from openai import OpenAI
        from services.api_key_manager import api_key_manager
        from config import OPENAI_API_KEY
        
        api_key = api_key_manager.get_api_key("openai") or OPENAI_API_KEY
        if not api_key:
            return {
                "success": False,
                "error": "请先配置 OpenAI API Key"
            }
        
        client = OpenAI(api_key=api_key)
        
        response = client.audio.speech.create(
            model="tts-1",
            voice="nova",
            input=text
        )
        
        audio_bytes = response.content
        
        import base64
        audio_base64 = base64.b64encode(audio_bytes).decode()
        
        return {
            "success": True,
            "audio": f"data:audio/mp3;base64,{audio_base64}"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"语音合成失败: {str(e)}"
        }
