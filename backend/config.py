import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
QWEN_API_KEY = os.getenv("QWEN_API_KEY", "")
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "")
MINIMAX_GROUP_ID = os.getenv("MINIMAX_GROUP_ID", "")
DOUBAO_API_KEY = os.getenv("DOUBAO_API_KEY", "")
DOUBAO_SECRET_KEY = os.getenv("DOUBAO_SECRET_KEY", "")
SPARK_APP_ID = os.getenv("SPARK_APP_ID", "")
SPARK_API_KEY = os.getenv("SPARK_API_KEY", "")
SPARK_API_SECRET = os.getenv("SPARK_API_SECRET", "")
ZHIPU_API_KEY = os.getenv("ZHIPU_API_KEY", "")
KIMI_API_KEY = os.getenv("KIMI_API_KEY", "")
YIWAN_API_KEY = os.getenv("YIWAN_API_KEY", "")
LOCAL_MODEL_URL = os.getenv("LOCAL_MODEL_URL", "http://localhost:11434")

DEFAULT_MODEL_PROVIDER = os.getenv("DEFAULT_MODEL_PROVIDER", "openai")
DEFAULT_MODEL_NAME = os.getenv("DEFAULT_MODEL_NAME", "gpt-3.5-turbo")

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 50)) * 1024 * 1024
ALLOWED_EXTENSIONS = os.getenv("ALLOWED_EXTENSIONS", "pdf,docx,txt,png,jpg,jpeg").split(",")

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
EMBEDDING_DIMENSIONS = int(os.getenv("EMBEDDING_DIMENSIONS", 1536))

MAX_CONTEXT_CHUNKS = int(os.getenv("MAX_CONTEXT_CHUNKS", 10))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 500))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 50))

HISTORY_LIMIT = int(os.getenv("HISTORY_LIMIT", 100))

MODEL_CONFIG = {
    "openai": {
        "models": ["gpt-4o", "gpt-4-turbo", "gpt-4", "gpt-3.5-turbo"],
        "default": "gpt-3.5-turbo",
        "supports_vision": True,
        "api_key_label": "OpenAI API Key",
        "api_base": "https://api.openai.com/v1"
    },
    "anthropic": {
        "models": ["claude-3-5-sonnet-20241022", "claude-3-opus-20240229", "claude-3-sonnet-20240229", "claude-3-haiku-20240307"],
        "default": "claude-3-5-sonnet-20241022",
        "supports_vision": True,
        "api_key_label": "Anthropic API Key"
    },
    "google": {
        "models": ["gemini-1.5-pro", "gemini-1.5-flash", "gemini-1.0-pro"],
        "default": "gemini-1.5-flash",
        "supports_vision": True,
        "api_key_label": "Google API Key"
    },
    "deepseek": {
        "models": ["deepseek-chat", "deepseek-coder"],
        "default": "deepseek-chat",
        "supports_vision": False,
        "api_key_label": "DeepSeek API Key",
        "api_base": "https://api.deepseek.com"
    },
    "qwen": {
        "models": ["qwen-turbo", "qwen-plus", "qwen-max", "qwen-max-longcontext"],
        "default": "qwen-turbo",
        "supports_vision": True,
        "api_key_label": "千问 API Key",
        "api_base": "https://dashscope.aliyuncs.com/compatible-mode/v1"
    },
    "minimax": {
        "models": ["MiniMax-M2.7", "MiniMax-M2.7-highspeed", "MiniMax-M2.5", "MiniMax-M2.5-highspeed", "MiniMax-M2.1", "MiniMax-M2"],
        "default": "MiniMax-M2.5",
        "supports_vision": True,
        "api_key_label": "Minimax API Key",
        "additional_fields": [
            {"name": "group_id", "label": "Group ID", "type": "text"}
        ]
    },
    "doubao": {
        "models": ["doubao-pro-32k", "doubao-pro", "doubao-lite-32k", "doubao-lite"],
        "default": "doubao-pro-32k",
        "supports_vision": True,
        "api_key_label": "文心 API Key",
        "additional_fields": [
            {"name": "secret_key", "label": "Secret Key", "type": "text"}
        ]
    },
    "spark": {
        "models": ["generalv3.5", "generalv3", "generalv2", "general"],
        "default": "generalv3.5",
        "supports_vision": False,
        "additional_fields": [
            {"name": "app_id", "label": "APP ID", "type": "text"},
            {"name": "api_secret", "label": "API Secret", "type": "text"}
        ]
    },
    "local": {
        "models": ["llama3", "mistral", "codellama", "qwen2.5", "phi3"],
        "default": "llama3",
        "supports_vision": False,
        "api_key_label": "Ollama Base URL",
        "api_base": "http://localhost:11434"
    },
    "zhipu": {
        "models": ["glm-4", "glm-4-flash", "glm-4-plus", "glm-3-turbo"],
        "default": "glm-4-flash",
        "supports_vision": True,
        "api_key_label": "智谱AI API Key",
        "api_base": "https://open.bigmodel.cn/api/paas/v4"
    },
    "kimi": {
        "models": ["moonshot-v1-8k", "moonshot-v1-32k", "moonshot-v1-128k"],
        "default": "moonshot-v1-8k",
        "supports_vision": False,
        "api_key_label": "Kimi API Key",
        "api_base": "https://api.moonshot.cn/v1"
    },
    "yiwan": {
        "models": ["yi-large", "yi-medium", "yi-small", "yi-large-turbo"],
        "default": "yi-large",
        "supports_vision": True,
        "api_key_label": "零一万物 API Key",
        "api_base": "https://api.lingyiwanwu.com/v1"
    }
}