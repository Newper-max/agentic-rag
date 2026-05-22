from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import os
import requests
from config import (
    OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY,
    DEEPSEEK_API_KEY, LOCAL_MODEL_URL
)
from .api_key_manager import api_key_manager

class BaseLLMProvider(ABC):
    def __init__(self, provider_name: str, model_name: str):
        self.provider_name = provider_name
        self.model_name = model_name
    
    @abstractmethod
    def generate(self, prompt: str, context: str, **kwargs) -> str:
        pass

    @abstractmethod
    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        pass

    @abstractmethod
    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        pass

class OpenAIProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        super().__init__("openai", model)
        from openai import OpenAI
        self.api_key = api_key or api_key_manager.get_api_key("openai") or OPENAI_API_KEY
        self.model = model
        self.client = OpenAI(api_key=self.api_key)

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                {"role": "user", "content": full_prompt}
            ],
            temperature=kwargs.get("temperature", 0.1),
            max_tokens=kwargs.get("max_tokens", 2000)
        )
        return response.choices[0].message.content.strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=kwargs.get("temperature", 0.1),
                max_tokens=kwargs.get("max_tokens", 2000)
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"OpenAI API调用失败: {str(e)}")

    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True,
                temperature=kwargs.get("temperature", 0.1),
                max_tokens=kwargs.get("max_tokens", 2000)
            )

            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            raise Exception(f"OpenAI API流式调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"OpenAI ({self.model})"

class AnthropicProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        super().__init__("anthropic", model)
        self.api_key = api_key or api_key_manager.get_api_key("anthropic") or ANTHROPIC_API_KEY
        self.model = model

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            },
            json={
                "model": self.model,
                "max_tokens": kwargs.get("max_tokens", 2000),
                "messages": [
                    {"role": "user", "content": full_prompt}
                ],
                "system": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"
            }
        )
        data = response.json()
        return data["content"][0]["text"].strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"

            messages = []

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                },
                json={
                    "model": self.model,
                    "max_tokens": kwargs.get("max_tokens", 2000),
                    "messages": messages,
                    "system": system_msg
                }
            )
            data = response.json()
            return data["content"][0]["text"].strip()
        except Exception as e:
            raise Exception(f"Anthropic API调用失败: {str(e)}")

    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.api_key)

            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"

            messages = []

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            with client.messages.stream(
                model=self.model,
                max_tokens=kwargs.get("max_tokens", 2000),
                system=system_msg,
                messages=messages
            ) as stream:
                for text in stream.text_stream:
                    yield text
        except Exception as e:
            raise Exception(f"Anthropic API流式调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"Anthropic ({self.model})"

class GoogleProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-1.5-flash"):
        super().__init__("google", model)
        self.api_key = api_key or api_key_manager.get_api_key("google") or GOOGLE_API_KEY
        self.model = model

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent",
            params={"key": self.api_key},
            json={
                "contents": [{"parts": [{"text": full_prompt}]}],
                "systemInstruction": {
                    "parts": [{"text": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"}]
                },
                "generationConfig": {
                    "temperature": kwargs.get("temperature", 0.1),
                    "maxOutputTokens": kwargs.get("max_tokens", 2000)
                }
            }
        )
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            contents = []

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        contents.append({"role": "user", "parts": [{"text": line.replace("用户问题: ", "")}]})
                    elif line.startswith("AI回答: "):
                        contents.append({"role": "model", "parts": [{"text": line.replace("AI回答: ", "")}]})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            contents.append({"role": "user", "parts": [{"text": context_prompt}]})

            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"

            response = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent",
                params={"key": self.api_key},
                json={
                    "contents": contents,
                    "systemInstruction": {
                        "parts": [{"text": system_msg}]
                    },
                    "generationConfig": {
                        "temperature": kwargs.get("temperature", 0.1),
                        "maxOutputTokens": kwargs.get("max_tokens", 2000)
                    }
                }
            )
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e:
            raise Exception(f"Google API调用失败: {str(e)}")

    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        try:
            contents = []

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        contents.append({"role": "user", "parts": [{"text": line.replace("用户问题: ", "")}]})
                    elif line.startswith("AI回答: "):
                        contents.append({"role": "model", "parts": [{"text": line.replace("AI回答: ", "")}]})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            contents.append({"role": "user", "parts": [{"text": context_prompt}]})

            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"

            response = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent",
                params={"key": self.api_key},
                json={
                    "contents": contents,
                    "systemInstruction": {
                        "parts": [{"text": system_msg}]
                    },
                    "generationConfig": {
                        "temperature": kwargs.get("temperature", 0.1),
                        "maxOutputTokens": kwargs.get("max_tokens", 2000)
                    }
                },
                stream=True
            )

            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith("data: "):
                        import json
                        data = json.loads(line[6:])
                        if "candidates" in data and data["candidates"]:
                            parts = data["candidates"][0]["content"]["parts"]
                            for part in parts:
                                if "text" in part:
                                    yield part["text"]
        except Exception as e:
            raise Exception(f"Google API流式调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"Google ({self.model})"

class DeepSeekProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "deepseek-chat"):
        super().__init__("deepseek", model)
        from openai import OpenAI
        self.api_key = api_key or api_key_manager.get_api_key("deepseek") or DEEPSEEK_API_KEY
        self.model = model
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.deepseek.com"
        )

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                {"role": "user", "content": full_prompt}
            ],
            temperature=kwargs.get("temperature", 0.1),
            max_tokens=kwargs.get("max_tokens", 2000)
        )
        return response.choices[0].message.content.strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=kwargs.get("temperature", 0.1),
                max_tokens=kwargs.get("max_tokens", 2000)
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"DeepSeek API调用失败: {str(e)}")

    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True,
                temperature=kwargs.get("temperature", 0.1),
                max_tokens=kwargs.get("max_tokens", 2000)
            )

            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            raise Exception(f"DeepSeek API流式调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"DeepSeek ({self.model})"

class QwenProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "qwen-turbo"):
        super().__init__("qwen", model)
        from openai import OpenAI
        self.api_key = api_key or api_key_manager.get_api_key("qwen") or os.getenv("QWEN_API_KEY", "")
        self.model = model
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
        )

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                {"role": "user", "content": full_prompt}
            ],
            temperature=kwargs.get("temperature", 0.1),
            max_tokens=kwargs.get("max_tokens", 2000)
        )
        return response.choices[0].message.content.strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=kwargs.get("temperature", 0.1),
                max_tokens=kwargs.get("max_tokens", 2000)
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"Qwen API调用失败: {str(e)}")

    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stream=True,
                temperature=kwargs.get("temperature", 0.1),
                max_tokens=kwargs.get("max_tokens", 2000)
            )

            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            raise Exception(f"Qwen API流式调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"Qwen ({self.model})"

class MinimaxProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "MiniMax-M2.5"):
        super().__init__("minimax", model)
        self.api_key = api_key or api_key_manager.get_api_key("minimax") or os.getenv("MINIMAX_API_KEY", "")
        self.group_id = api_key_manager.get_additional_field("minimax", "group_id") or os.getenv("MINIMAX_GROUP_ID", "")
        self.model = model

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        request_data = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                {"role": "user", "content": full_prompt}
            ],
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 2000)
        }
        
        if self.group_id:
            request_data["group_id"] = self.group_id
        
        response = requests.post(
            "https://api.minimax.chat/v1/text/chatcompletion_v2",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            },
            json=request_data
        )
        
        if response.status_code != 200:
            raise ValueError(f"Minimax API HTTP error: {response.status_code}, {response.text}")
        
        data = response.json()
        
        # 检查Minimax的base_resp
        base_resp = data.get('base_resp', {})
        if base_resp.get('status_code') != 0:
            raise ValueError(f"Minimax API error: {base_resp.get('status_msg', 'Unknown error')}")
        
        if "choices" not in data:
            raise ValueError(f"Minimax API response missing 'choices': {data}")
        
        if not data["choices"] or len(data["choices"]) == 0:
            raise ValueError(f"Minimax API response has empty choices: {data}")
        
        choice = data["choices"][0]
        if "message" not in choice:
            raise ValueError(f"Minimax API choice missing 'message': {choice}")
        
        message = choice["message"]
        if "content" not in message:
            raise ValueError(f"Minimax API message missing 'content': {message}")
        
        return message["content"].strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            messages = []

            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"
            messages.append({"role": "system", "content": system_msg})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            request_data = {
                "model": self.model,
                "messages": messages,
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 2000)
            }
            
            if self.group_id:
                request_data["group_id"] = self.group_id
            
            response = requests.post(
                "https://api.minimax.chat/v1/text/chatcompletion_v2",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}"
                },
                json=request_data
            )
            
            if response.status_code != 200:
                raise ValueError(f"Minimax API HTTP error: {response.status_code}, {response.text}")
            
            data = response.json()
            
            # 检查Minimax的base_resp
            base_resp = data.get('base_resp', {})
            if base_resp.get('status_code') != 0:
                raise ValueError(f"Minimax API error: {base_resp.get('status_msg', 'Unknown error')}")
            
            if "choices" not in data:
                raise ValueError(f"Minimax API response missing 'choices': {data}")
            
            if not data["choices"] or len(data["choices"]) == 0:
                raise ValueError(f"Minimax API response has empty choices: {data}")
            
            choice = data["choices"][0]
            if "message" not in choice:
                raise ValueError(f"Minimax API choice missing 'message': {choice}")
            
            message = choice["message"]
            if "content" not in message:
                raise ValueError(f"Minimax API message missing 'content': {message}")
            
            return message["content"].strip()
        except Exception as e:
            raise Exception(f"Minimax API调用失败: {str(e)}")

    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        try:
            messages = []

            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"
            messages.append({"role": "system", "content": system_msg})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            import json
            
            request_data = {
                "model": self.model,
                "messages": messages,
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 2000),
                "stream": True
            }
            
            if self.group_id:
                request_data["group_id"] = self.group_id
            
            response = requests.post(
                "https://api.minimax.chat/v1/text/chatcompletion_v2",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}"
                },
                json=request_data,
                stream=True
            )
            
            if response.status_code != 200:
                raise ValueError(f"Minimax API HTTP error: {response.status_code}, {response.text}")

            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith("data: "):
                        try:
                            data = json.loads(line[6:])
                            if "choices" in data and data["choices"]:
                                content = data["choices"][0]["delta"]["content"]
                                if content:
                                    yield content
                        except:
                            continue
        except Exception as e:
            raise Exception(f"Minimax API流式调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"Minimax ({self.model})"

class DoubaoProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, secret_key: Optional[str] = None, model: str = "doubao-pro-32k"):
        super().__init__("doubao", model)
        self.api_key = api_key or api_key_manager.get_api_key("doubao") or os.getenv("DOUBAO_API_KEY", "")
        self.secret_key = secret_key or api_key_manager.get_additional_field("doubao", "secret_key") or os.getenv("DOUBAO_SECRET_KEY", "")
        self.model = model
        self.access_token = None

    def _get_access_token(self):
        if self.access_token:
            return self.access_token
        response = requests.post(
            "https://aip.baidubce.com/oauth/2.0/token",
            params={
                "grant_type": "client_credentials",
                "client_id": self.api_key,
                "client_secret": self.secret_key
            }
        )
        data = response.json()
        self.access_token = data.get("access_token")
        return self.access_token

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        access_token = self._get_access_token()
        response = requests.post(
            "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions",
            params={"access_token": access_token},
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                    {"role": "user", "content": full_prompt}
                ],
                "temperature": kwargs.get("temperature", 0.1),
                "max_tokens": kwargs.get("max_tokens", 2000)
            }
        )
        data = response.json()
        return data["result"].strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            messages = []

            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"
            messages.append({"role": "system", "content": system_msg})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            access_token = self._get_access_token()
            response = requests.post(
                "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/completions",
                params={"access_token": access_token},
                json={
                    "model": self.model,
                    "messages": messages,
                    "temperature": kwargs.get("temperature", 0.1),
                    "max_tokens": kwargs.get("max_tokens", 2000)
                }
            )
            data = response.json()
            return data["result"].strip()
        except Exception as e:
            raise Exception(f"Doubao API调用失败: {str(e)}")

    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        try:
            result = self.generate_with_history(query, context, chat_history, system_prompt, **kwargs)
            for char in result:
                yield char
        except Exception as e:
            raise Exception(f"Doubao API流式调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"Doubao ({self.model})"

class SparkProvider(BaseLLMProvider):
    def __init__(self, app_id: Optional[str] = None, api_key: Optional[str] = None, api_secret: Optional[str] = None, model: str = "generalv3.5"):
        super().__init__("spark", model)
        self.app_id = app_id or api_key_manager.get_additional_field("spark", "app_id") or os.getenv("SPARK_APP_ID", "")
        self.api_key = api_key or api_key_manager.get_api_key("spark") or os.getenv("SPARK_API_KEY", "")
        self.api_secret = api_secret or api_key_manager.get_additional_field("spark", "api_secret") or os.getenv("SPARK_API_SECRET", "")
        self.model = model
        self.domain_map = {
            "general": "general",
            "generalv2": "generalv2",
            "generalv3": "generalv3",
            "generalv3.5": "generalv3.5"
        }

    def _generate_auth_url(self):
        import base64
        import hashlib
        import time

        timestamp = str(int(time.time()))
        signature_origin = f"host: spark-api.xf-yun.com\ndate: {timestamp}\nGET /v1.1/chat HTTP/1.1"
        signature_sha = hashlib.sha256(signature_origin.encode('utf-8')).digest()
        signature = base64.b64encode(signature_sha).decode('utf-8')

        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')

        return {
            "authorization": authorization,
            "date": timestamp,
            "host": "spark-api.xf-yun.com"
        }

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        auth = self._generate_auth_url()
        response = requests.post(
            "https://spark-api.xf-yun.com/v1.1/chat",
            headers={
                "Content-Type": "application/json",
                "Authorization": auth["authorization"],
                "Date": auth["date"],
                "Host": auth["host"]
            },
            json={
                "header": {"app_id": self.app_id},
                "parameter": {"chat": {"domain": self.domain_map.get(self.model, "general")}},
                "payload": {
                    "message": {
                        "text": [
                            {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                            {"role": "user", "content": full_prompt}
                        ]
                    }
                }
            }
        )
        data = response.json()
        return data["payload"]["choices"]["text"][0]["content"].strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            text_messages = []

            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"
            text_messages.append({"role": "system", "content": system_msg})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        text_messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        text_messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            text_messages.append({"role": "user", "content": context_prompt})

            auth = self._generate_auth_url()
            response = requests.post(
                "https://spark-api.xf-yun.com/v3.1/chat",
                headers={
                    "Content-Type": "application/json",
                    "Authorization": auth["authorization"],
                    "Date": auth["date"],
                    "Host": auth["host"]
                },
                json={
                    "header": {"app_id": self.app_id},
                    "parameter": {"chat": {"domain": self.domain_map.get(self.model, "general")}},
                    "payload": {
                        "message": {"text": text_messages}
                    }
                }
            )
            data = response.json()
            return data["payload"]["choices"]["text"][0]["content"].strip()
        except Exception as e:
            raise Exception(f"Spark API调用失败: {str(e)}")

    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        try:
            result = self.generate_with_history(query, context, chat_history, system_prompt, **kwargs)
            for char in result:
                yield char
        except Exception as e:
            raise Exception(f"Spark API流式调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"Spark ({self.model})"

class LocalProvider(BaseLLMProvider):
    def __init__(self, base_url: str = None, model: str = "llama3"):
        super().__init__("local", model)
        self.base_url = base_url or LOCAL_MODEL_URL
        self.model = model

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        response = requests.post(
            f"{self.base_url}/api/chat",
            json={
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                    {"role": "user", "content": full_prompt}
                ],
                "stream": False,
                "options": {
                    "temperature": kwargs.get("temperature", 0.1),
                    "num_predict": kwargs.get("max_tokens", 2000)
                }
            }
        )
        data = response.json()
        return data["message"]["content"].strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            messages = []

            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"
            messages.append({"role": "system", "content": system_msg})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": kwargs.get("temperature", 0.1),
                        "num_predict": kwargs.get("max_tokens", 2000)
                    }
                }
            )
            data = response.json()
            return data["message"]["content"].strip()
        except Exception as e:
            raise Exception(f"Local模型(Ollama)调用失败: {str(e)}")

    def stream_generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs):
        try:
            messages = []

            system_msg = system_prompt if system_prompt else "你是一个智能助手，擅长根据提供的文档内容回答问题。"
            messages.append({"role": "system", "content": system_msg})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": True,
                    "options": {
                        "temperature": kwargs.get("temperature", 0.1),
                        "num_predict": kwargs.get("max_tokens", 2000)
                    }
                },
                stream=True
            )

            for line in response.iter_lines():
                if line:
                    import json
                    data = json.loads(line)
                    if "message" in data and "content" in data["message"]:
                        yield data["message"]["content"]
        except Exception as e:
            raise Exception(f"Local模型(Ollama)流式调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"Local ({self.model})"

class ZhipuProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "glm-4-flash"):
        super().__init__("zhipu", model)
        from openai import OpenAI
        self.api_key = api_key or api_key_manager.get_api_key("zhipu") or os.getenv("ZHIPU_API_KEY", "")
        self.model = model
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://open.bigmodel.cn/api/paas/v4"
        )

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                {"role": "user", "content": full_prompt}
            ],
            temperature=kwargs.get("temperature", 0.1),
            max_tokens=kwargs.get("max_tokens", 2000)
        )
        return response.choices[0].message.content.strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=kwargs.get("temperature", 0.1),
                max_tokens=kwargs.get("max_tokens", 2000)
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"智谱AI API调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"智谱AI ({self.model})"

class KimiProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "moonshot-v1-8k"):
        super().__init__("kimi", model)
        from openai import OpenAI
        self.api_key = api_key or api_key_manager.get_api_key("kimi") or os.getenv("KIMI_API_KEY", "")
        self.model = model
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.moonshot.cn/v1"
        )

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                {"role": "user", "content": full_prompt}
            ],
            temperature=kwargs.get("temperature", 0.1),
            max_tokens=kwargs.get("max_tokens", 2000)
        )
        return response.choices[0].message.content.strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=kwargs.get("temperature", 0.1),
                max_tokens=kwargs.get("max_tokens", 2000)
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"Kimi API调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"Kimi ({self.model})"

class YiwanProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "yi-large"):
        super().__init__("yiwan", model)
        from openai import OpenAI
        self.api_key = api_key or api_key_manager.get_api_key("yiwan") or os.getenv("YIWAN_API_KEY", "")
        self.model = model
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.lingyiwanwu.com/v1"
        )

    def generate(self, prompt: str, context: str, **kwargs) -> str:
        full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{prompt}
"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"},
                {"role": "user", "content": full_prompt}
            ],
            temperature=kwargs.get("temperature", 0.1),
            max_tokens=kwargs.get("max_tokens", 2000)
        )
        return response.choices[0].message.content.strip()

    def generate_with_history(self, query: str, context: str, chat_history: str = "", system_prompt: str = "", **kwargs) -> str:
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            else:
                messages.append({"role": "system", "content": "你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。"})

            if chat_history:
                history_lines = chat_history.split("\n\n")
                for line in history_lines:
                    if line.startswith("用户问题: "):
                        messages.append({"role": "user", "content": line.replace("用户问题: ", "")})
                    elif line.startswith("AI回答: "):
                        messages.append({"role": "assistant", "content": line.replace("AI回答: ", "")})

            context_prompt = f"""基于以下上下文信息回答问题。

上下文：
{context}

当前问题：
{query}
"""
            messages.append({"role": "user", "content": context_prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=kwargs.get("temperature", 0.1),
                max_tokens=kwargs.get("max_tokens", 2000)
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"零一万物API调用失败: {str(e)}")

    def get_provider_name(self) -> str:
        return f"零一万物 ({self.model})"

class LLMProviderFactory:
    _providers: Dict[str, BaseLLMProvider] = {}
    _current_provider: Optional[BaseLLMProvider] = None
    _current_model: str = "gpt-3.5-turbo"
    _current_provider_name: str = "openai"

    @classmethod
    def get_provider(cls, provider_name: str = "openai", model: str = None) -> BaseLLMProvider:
        key = f"{provider_name}:{model or 'default'}"

        if key not in cls._providers:
            if provider_name == "openai":
                cls._providers[key] = OpenAIProvider(model=model)
            elif provider_name == "anthropic":
                cls._providers[key] = AnthropicProvider(model=model)
            elif provider_name == "google":
                cls._providers[key] = GoogleProvider(model=model)
            elif provider_name == "deepseek":
                cls._providers[key] = DeepSeekProvider(model=model)
            elif provider_name == "qwen":
                cls._providers[key] = QwenProvider(model=model)
            elif provider_name == "minimax":
                cls._providers[key] = MinimaxProvider(model=model)
            elif provider_name == "doubao":
                cls._providers[key] = DoubaoProvider(model=model)
            elif provider_name == "spark":
                cls._providers[key] = SparkProvider(model=model)
            elif provider_name == "local":
                cls._providers[key] = LocalProvider(model=model)
            elif provider_name == "zhipu":
                cls._providers[key] = ZhipuProvider(model=model)
            elif provider_name == "kimi":
                cls._providers[key] = KimiProvider(model=model)
            elif provider_name == "yiwan":
                cls._providers[key] = YiwanProvider(model=model)
            else:
                raise ValueError(f"Unknown provider: {provider_name}")

        cls._current_provider = cls._providers[key]
        cls._current_model = model or cls._get_default_model(provider_name)
        cls._current_provider_name = provider_name

        return cls._current_provider

    @classmethod
    def _get_default_model(cls, provider_name: str) -> str:
        from config import MODEL_CONFIG
        if provider_name in MODEL_CONFIG:
            return MODEL_CONFIG[provider_name]["default"]
        return "gpt-3.5-turbo"

    @classmethod
    def get_current_provider(cls) -> Optional[BaseLLMProvider]:
        return cls._current_provider

    @classmethod
    def get_current_model(cls) -> str:
        return cls._current_model

    @classmethod
    def get_current_provider_name(cls) -> str:
        return cls._current_provider_name

    @classmethod
    def list_providers(cls) -> List[Dict[str, Any]]:
        return [
            {"name": "openai", "display_name": "OpenAI"},
            {"name": "anthropic", "display_name": "Anthropic Claude"},
            {"name": "google", "display_name": "Google Gemini"},
            {"name": "deepseek", "display_name": "DeepSeek"},
            {"name": "qwen", "display_name": "阿里千问"},
            {"name": "minimax", "display_name": "Minimax"},
            {"name": "doubao", "display_name": "百度文心"},
            {"name": "spark", "display_name": "讯飞星火"},
            {"name": "local", "display_name": "Local (Ollama)"},
            {"name": "zhipu", "display_name": "智谱AI"},
            {"name": "kimi", "display_name": "Kimi"},
            {"name": "yiwan", "display_name": "零一万物"}
        ]

    @classmethod
    def get_available_models(cls, provider_name: str) -> List[str]:
        from config import MODEL_CONFIG
        if provider_name in MODEL_CONFIG:
            return MODEL_CONFIG[provider_name]["models"]
        return []

    @classmethod
    def get_model_config(cls, provider_name: str) -> Dict[str, Any]:
        from config import MODEL_CONFIG
        return MODEL_CONFIG.get(provider_name, {})