import os
import json
import tempfile
from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass
from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from api.schemas import (
    QueryRequest, QueryResponse, UploadResponse, DocumentListResponse,
    DeleteResponse, ModelInfo, ModelListResponse, SetModelRequest,
    SessionCreateRequest, SessionSwitchRequest, SessionMessagesResponse,
    HistoryResponse, HistorySearchRequest, HistoryStatsResponse,
    SessionInfo, ConfigUpdateRequest,
    SetAPIKeyRequest, ProviderConfigResponse, AllConfigsResponse,
    CategoryInfo, CategoryCreateRequest, CategoryUpdateRequest,
    DocumentWithCategoryResponse
)
from services.retrieval_engine import RetrievalEngine
from services.api_key_manager import api_key_manager
from config import MAX_FILE_SIZE, ALLOWED_EXTENSIONS, CHUNK_SIZE, CHUNK_OVERLAP, MAX_CONTEXT_CHUNKS, MODEL_CONFIG

router = APIRouter()
engine = RetrievalEngine()

runtime_config = {
    "chunk_size": CHUNK_SIZE,
    "chunk_overlap": CHUNK_OVERLAP,
    "max_context_chunks": MAX_CONTEXT_CHUNKS
}

# ==========================================
# 模式切换相关API
# ==========================================
class Mode(Enum):
    OPENCLAW = "openclaw"
    RAG = "rag"

@dataclass
class ModeConfig:
    mode: Mode
    enable_tools: bool = False
    enable_file_system: bool = False
    enable_command_execution: bool = False
    allowed_directories: list = None
    dangerous_mode: bool = False

class ModeRouter:
    def __init__(self):
        self.current_mode = Mode.OPENCLAW
        self.mode_configs = {
            Mode.OPENCLAW: ModeConfig(
                mode=Mode.OPENCLAW,
                enable_tools=True,
                enable_file_system=True,
                enable_command_execution=False,
                dangerous_mode=False
            ),
            Mode.RAG: ModeConfig(
                mode=Mode.RAG,
                enable_tools=False,
                enable_file_system=False,
                enable_command_execution=False,
                dangerous_mode=False
            )
        }

    def switch_mode(self, mode: Mode):
        if mode in self.mode_configs:
            self.current_mode = mode
            return True
        return False

    def get_current_config(self) -> ModeConfig:
        return self.mode_configs[self.current_mode]

    def enable_dangerous_mode(self, enabled: bool = True):
        if self.current_mode == Mode.OPENCLAW:
            config = self.mode_configs[Mode.OPENCLAW]
            config.dangerous_mode = enabled
            config.enable_command_execution = enabled
            return True
        return False

mode_router = ModeRouter()

class ModeSwitchRequest(BaseModel):
    mode: str

class ModeConfigRequest(BaseModel):
    enable_dangerous_mode: bool = False
    allowed_directories: list = None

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

# OpenClaw AI助手查询API（独立模式）
class OpenClawQueryRequest(BaseModel):
    query: str
    dangerous_mode: bool = False

@router.post("/openclaw/query")
async def openclaw_query(request: OpenClawQueryRequest):
    try:
        from services.llm_providers import LLMProviderFactory
        from openclaw_agent import OpenClawAgent
        from tools.system_tools import SystemTools
        
        provider = engine.current_provider or "minimax"
        model = engine.current_model
        llm_provider = LLMProviderFactory.get_provider(provider, model)
        system_tools = SystemTools()
        
        agent = OpenClawAgent(
            llm_provider,
            system_tools=system_tools,
            dangerous_mode=request.dangerous_mode
        )
        
        thought = await agent.think(request.query)
        action_result = await agent.act(thought)
        observation = await agent.observe(action_result)
        final_answer = await agent.generate_final_answer(request.query, observation)
        
        return {
            "success": True,
            "answer": final_answer,
            "thought": thought,
            "action": action_result,
            "observation": observation,
            "mode": "openclaw"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# RAG文档问答API（独立模式）
@router.post("/rag/query", response_model=QueryResponse)
async def rag_query(request: QueryRequest):
    result = engine.query_with_session(
        request.query,
        request.session_id,
        request.n_results
    )
    return QueryResponse(
        answer=result['answer'],
        sources=result['sources'],
        retrieved_chunks=result['retrieved_chunks'],
        session_id=result.get('session_id')
    )

@router.post("/rag/query/stream")
async def rag_query_stream(request: QueryRequest):
    async def event_generator():
        try:
            for chunk in engine.query_stream(
                request.query,
                request.session_id,
                request.n_results,
                request.category_id
            ):
                yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
        except Exception as e:
            error_chunk = {
                "type": "error",
                "content": f"发生错误：{str(e)}",
                "sources": [],
                "session_id": request.session_id
            }
            yield f"data: {json.dumps(error_chunk, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

# ==========================================
# 文件上传和查询API
# ==========================================
@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...), category_id: str = None):
    file_ext = file.filename.split('.')[-1].lower()

    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型。支持的类型：{', '.join(ALLOWED_EXTENSIONS)}")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过限制")

    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_ext}") as temp_file:
        temp_file.write(content)
        temp_file_path = temp_file.name

    try:
        chunks_count = engine.upload_document(temp_file_path, file.filename, category_id)
        category_info = engine.get_category_by_name(category_id) if category_id else None
        category_msg = f"，已添加到【{category_info['name']}】分类" if category_info else ""
        return UploadResponse(
            success=True,
            message=f"文件上传成功，共分割为 {chunks_count} 个片段{category_msg}",
            chunks_count=chunks_count
        )
    finally:
        os.unlink(temp_file_path)

@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    result = engine.query_with_session(
        request.query,
        request.session_id,
        request.n_results
    )
    return QueryResponse(
        answer=result['answer'],
        sources=result['sources'],
        retrieved_chunks=result['retrieved_chunks'],
        session_id=result.get('session_id')
    )

@router.post("/query/stream")
async def query_documents_stream(request: QueryRequest):
    async def event_generator():
        try:
            for chunk in engine.query_stream(
                request.query,
                request.session_id,
                request.n_results,
                request.category_id
            ):
                yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
        except Exception as e:
            error_chunk = {
                "type": "error",
                "content": f"发生错误：{str(e)}",
                "sources": [],
                "session_id": request.session_id
            }
            yield f"data: {json.dumps(error_chunk, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

@router.get("/documents", response_model=DocumentListResponse)
async def get_documents():
    documents = engine.get_all_documents()
    total_chunks = engine.get_document_count()
    return DocumentListResponse(
        documents=documents,
        total_chunks=total_chunks
    )

@router.delete("/documents/{file_name}", response_model=DeleteResponse)
async def delete_document(file_name: str):
    success = engine.delete_document(file_name)
    if success:
        return DeleteResponse(
            success=True,
            message=f"文档 {file_name} 删除成功"
        )
    else:
        raise HTTPException(status_code=404, detail=f"未找到文档 {file_name}")

@router.delete("/documents/all", response_model=DeleteResponse)
async def delete_all_documents():
    engine.delete_all()
    return DeleteResponse(
        success=True,
        message="所有文档已清空"
    )

@router.get("/model", response_model=ModelInfo)
async def get_current_model():
    info = engine.get_current_model_info()
    return ModelInfo(**info)

@router.get("/models", response_model=ModelListResponse)
async def get_available_models():
    providers = engine.get_available_providers()
    all_models = {}
    for p in providers:
        all_models[p["name"]] = engine.get_available_models(p["name"])
    return ModelListResponse(providers=providers, models=all_models)

@router.post("/model", response_model=ModelInfo)
async def set_model(request: SetModelRequest):
    try:
        engine.set_model(request.provider, request.model)
        info = engine.get_current_model_info()
        return ModelInfo(**info)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/sessions", response_model=list)
async def get_sessions(mode: str = None):
    return engine.get_conversation_sessions(mode)

@router.post("/sessions", response_model=SessionInfo)
async def create_session(request: SessionCreateRequest):
    session = engine.create_conversation_session(
        request.title,
        request.provider,
        request.model,
        request.mode
    )
    return SessionInfo(**session.to_dict())

@router.get("/sessions/{session_id}", response_model=SessionMessagesResponse)
async def get_session_messages(session_id: str):
    messages = engine.get_session_messages(session_id)
    return SessionMessagesResponse(session_id=session_id, messages=messages)

@router.post("/sessions/switch", response_model=DeleteResponse)
async def switch_session(request: SessionSwitchRequest):
    success = engine.switch_session(request.session_id)
    if success:
        return DeleteResponse(success=True, message="会话切换成功")
    else:
        raise HTTPException(status_code=404, detail="会话不存在")

@router.delete("/sessions/all", response_model=DeleteResponse)
async def delete_all_sessions():
    engine.delete_all_conversation_sessions()
    return DeleteResponse(success=True, message="所有会话已删除")

@router.delete("/sessions/{session_id}", response_model=DeleteResponse)
async def delete_session(session_id: str):
    success = engine.delete_conversation_session(session_id)
    if success:
        return DeleteResponse(success=True, message="会话删除成功")
    else:
        raise HTTPException(status_code=404, detail="会话不存在")

@router.delete("/sessions/{session_id}/context", response_model=DeleteResponse)
async def clear_session_context(session_id: str):
    success = engine.clear_session_context(session_id)
    if success:
        return DeleteResponse(success=True, message="对话上下文已清空")
    else:
        raise HTTPException(status_code=404, detail="会话不存在")

@router.get("/history", response_model=HistoryResponse)
async def get_search_history(limit: int = 100):
    items = engine.get_search_history(limit)
    return HistoryResponse(items=items, total=len(items))

@router.post("/history/search", response_model=HistoryResponse)
async def search_history(request: HistorySearchRequest):
    items = engine.search_in_history(request.keyword)
    return HistoryResponse(items=items, total=len(items))

@router.delete("/history/{history_id}", response_model=DeleteResponse)
async def delete_history_item(history_id: str):
    success = engine.delete_history_item(history_id)
    if success:
        return DeleteResponse(success=True, message="历史记录删除成功")
    else:
        raise HTTPException(status_code=404, detail="历史记录不存在")

@router.delete("/history/all", response_model=DeleteResponse)
async def clear_history():
    engine.clear_search_history()
    return DeleteResponse(success=True, message="搜索历史已清空")

@router.get("/history/stats", response_model=HistoryStatsResponse)
async def get_history_stats():
    stats = engine.get_history_statistics()
    return HistoryStatsResponse(**stats)

@router.get("/config")
async def get_config():
    return {
        "chunk_size": runtime_config["chunk_size"],
        "chunk_overlap": runtime_config["chunk_overlap"],
        "max_context_chunks": runtime_config["max_context_chunks"],
        "allowed_extensions": ALLOWED_EXTENSIONS,
        "max_file_size_mb": MAX_FILE_SIZE // (1024 * 1024)
    }

@router.post("/config", response_model=DeleteResponse)
async def update_config(request: ConfigUpdateRequest):
    if request.chunk_size is not None:
        runtime_config["chunk_size"] = max(100, min(request.chunk_size, 5000))
    if request.chunk_overlap is not None:
        runtime_config["chunk_overlap"] = max(0, min(request.chunk_overlap, 500))
    if request.max_context_chunks is not None:
        runtime_config["max_context_chunks"] = max(1, min(request.max_context_chunks, 50))
    
    return DeleteResponse(
        success=True,
        message=f"配置更新成功：chunk_size={runtime_config['chunk_size']}, chunk_overlap={runtime_config['chunk_overlap']}, max_context_chunks={runtime_config['max_context_chunks']}"
    )

@router.get("/stats")
async def get_stats():
    docs = engine.get_all_documents()
    return {
        "total_documents": len(docs),
        "total_chunks": engine.get_document_count(),
        "total_sessions": len(engine.get_conversation_sessions()),
        "history_stats": engine.get_history_statistics()
    }


@router.get("/api-keys", response_model=AllConfigsResponse)
async def get_all_api_keys():
    configs = api_key_manager.get_all_configs()
    result = {}
    
    for provider_name, provider_config in MODEL_CONFIG.items():
        saved_config = configs.get(provider_name, {})
        masked_data = {}
        
        for key, value in saved_config.items():
            if key == "api_key" and value:
                masked_data[key] = value[:4] + "*" * (len(value) - 8) + value[-4:]
            elif key != "api_key" and value:
                masked_data[key] = value
        
        masked_data["is_configured"] = api_key_manager.is_configured(provider_name)
        masked_data["api_key_label"] = provider_config.get("api_key_label", "API Key")
        masked_data["additional_fields"] = provider_config.get("additional_fields")
        result[provider_name] = masked_data
    
    return AllConfigsResponse(configs=result)


@router.get("/api-keys/{provider}", response_model=ProviderConfigResponse)
async def get_provider_config(provider: str):
    if provider not in MODEL_CONFIG:
        raise HTTPException(status_code=404, detail=f"Provider {provider} not found")
    
    config = MODEL_CONFIG[provider]
    saved_config = api_key_manager.get_all_provider_config(provider)
    
    result = {
        "provider": provider,
        "api_key_label": config.get("api_key_label", "API Key"),
        "is_configured": api_key_manager.is_configured(provider),
        "has_additional_fields": bool(config.get("additional_fields")),
        "additional_fields": config.get("additional_fields")
    }
    
    if saved_config.get("api_key"):
        api_key = saved_config["api_key"]
        result["api_key"] = api_key[:4] + "*" * (len(api_key) - 8) + api_key[-4:]
    
    for field in config.get("additional_fields", []):
        field_name = field["name"]
        if saved_config.get(field_name):
            result[field_name] = saved_config[field_name]
    
    return result


@router.post("/api-keys", response_model=DeleteResponse)
async def set_api_key(request: SetAPIKeyRequest):
    if request.provider not in MODEL_CONFIG:
        raise HTTPException(status_code=404, detail=f"Provider {request.provider} not found")
    
    if request.api_key is not None:
        api_key_manager.set_api_key(request.provider, request.api_key)
    
    if request.additional_fields:
        for field_name, field_value in request.additional_fields.items():
            api_key_manager.set_additional_field(request.provider, field_name, field_value)
    
    return DeleteResponse(success=True, message="API key configuration saved")


@router.delete("/api-keys/{provider}", response_model=DeleteResponse)
async def clear_provider_config(provider: str):
    api_key_manager.clear_provider_config(provider)
    return DeleteResponse(success=True, message=f"Configuration for {provider} cleared")

@router.get("/categories", response_model=list)
async def get_categories():
    return engine.get_all_categories()

@router.post("/categories", response_model=CategoryInfo)
async def create_category(request: CategoryCreateRequest):
    category = engine.create_category(
        request.name,
        request.description,
        request.keywords
    )
    return CategoryInfo(**category)

@router.put("/categories/{category_id}", response_model=CategoryInfo)
async def update_category(category_id: str, request: CategoryUpdateRequest):
    category = engine.update_category(
        category_id,
        request.name,
        request.description,
        request.keywords
    )
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    return CategoryInfo(**category)

@router.delete("/categories/{category_id}", response_model=DeleteResponse)
async def delete_category(category_id: str):
    success = engine.delete_category(category_id)
    if success:
        return DeleteResponse(success=True, message="分类删除成功")
    else:
        raise HTTPException(status_code=404, detail="分类不存在")

@router.get("/categories/{category_id}/documents", response_model=list)
async def get_category_documents(category_id: str):
    return engine.get_documents_by_category(category_id)

@router.get("/documents/with-categories", response_model=list)
async def get_documents_with_categories():
    return engine.get_documents_with_categories()

@router.post("/documents/{document_name}/category/{category_id}", response_model=DeleteResponse)
async def set_document_category(document_name: str, category_id: str):
    engine.set_document_category(document_name, category_id)
    return DeleteResponse(success=True, message="文档分类设置成功")

@router.get("/documents/{document_name}/category")
async def get_document_category(document_name: str):
    category_id = engine.get_document_category(document_name)
    return {"category_id": category_id}

@router.get("/categories/match", response_model=list)
async def match_categories(query: str, top_k: int = 3):
    return engine.find_matching_categories(query, top_k)

@router.get("/env-config")
async def get_env_config():
    from config import (
        OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY,
        DEEPSEEK_API_KEY, QWEN_API_KEY, MINIMAX_API_KEY,
        MINIMAX_GROUP_ID, DOUBAO_API_KEY, DOUBAO_SECRET_KEY,
        SPARK_APP_ID, SPARK_API_KEY, SPARK_API_SECRET,
        ZHIPU_API_KEY, KIMI_API_KEY, YIWAN_API_KEY
    )
    
    configs = {}
    
    if OPENAI_API_KEY and OPENAI_API_KEY != "your-openai-api-key":
        configs["openai"] = {"api_key": OPENAI_API_KEY}
    if ANTHROPIC_API_KEY and ANTHROPIC_API_KEY != "your-anthropic-api-key":
        configs["anthropic"] = {"api_key": ANTHROPIC_API_KEY}
    if GOOGLE_API_KEY and GOOGLE_API_KEY != "your-google-api-key":
        configs["google"] = {"api_key": GOOGLE_API_KEY}
    if DEEPSEEK_API_KEY and DEEPSEEK_API_KEY != "your-deepseek-api-key":
        configs["deepseek"] = {"api_key": DEEPSEEK_API_KEY}
    if QWEN_API_KEY and QWEN_API_KEY != "your-qwen-api-key":
        configs["qwen"] = {"api_key": QWEN_API_KEY}
    if MINIMAX_API_KEY and MINIMAX_API_KEY != "your-minimax-api-key":
        configs["minimax"] = {
            "api_key": MINIMAX_API_KEY,
            "group_id": MINIMAX_GROUP_ID if MINIMAX_GROUP_ID and MINIMAX_GROUP_ID != "your-minimax-group-id" else None
        }
    if DOUBAO_API_KEY and DOUBAO_API_KEY != "your-doubao-api-key":
        configs["doubao"] = {
            "api_key": DOUBAO_API_KEY,
            "secret_key": DOUBAO_SECRET_KEY if DOUBAO_SECRET_KEY and DOUBAO_SECRET_KEY != "your-doubao-secret-key" else None
        }
    if SPARK_APP_ID and SPARK_APP_ID != "your-spark-app-id":
        configs["spark"] = {
            "api_key": SPARK_API_KEY if SPARK_API_KEY and SPARK_API_KEY != "your-spark-api-key" else None,
            "app_id": SPARK_APP_ID,
            "api_secret": SPARK_API_SECRET if SPARK_API_SECRET and SPARK_API_SECRET != "your-spark-api-secret" else None
        }
    if ZHIPU_API_KEY and ZHIPU_API_KEY != "your-zhipu-api-key":
        configs["zhipu"] = {"api_key": ZHIPU_API_KEY}
    if KIMI_API_KEY and KIMI_API_KEY != "your-kimi-api-key":
        configs["kimi"] = {"api_key": KIMI_API_KEY}
    if YIWAN_API_KEY and YIWAN_API_KEY != "your-yiwan-api-key":
        configs["yiwan"] = {"api_key": YIWAN_API_KEY}
    
    return {"configs": configs, "has_config": len(configs) > 0}

@router.post("/env-config")
async def apply_env_config():
    from config import (
        OPENAI_API_KEY, ANTHROPIC_API_KEY, GOOGLE_API_KEY,
        DEEPSEEK_API_KEY, QWEN_API_KEY, MINIMAX_API_KEY,
        MINIMAX_GROUP_ID, DOUBAO_API_KEY, DOUBAO_SECRET_KEY,
        SPARK_APP_ID, SPARK_API_KEY, SPARK_API_SECRET,
        ZHIPU_API_KEY, KIMI_API_KEY, YIWAN_API_KEY
    )
    
    saved_count = 0
    
    if OPENAI_API_KEY and OPENAI_API_KEY != "your-openai-api-key":
        api_key_manager.set_api_key("openai", OPENAI_API_KEY)
        saved_count += 1
    if ANTHROPIC_API_KEY and ANTHROPIC_API_KEY != "your-anthropic-api-key":
        api_key_manager.set_api_key("anthropic", ANTHROPIC_API_KEY)
        saved_count += 1
    if GOOGLE_API_KEY and GOOGLE_API_KEY != "your-google-api-key":
        api_key_manager.set_api_key("google", GOOGLE_API_KEY)
        saved_count += 1
    if DEEPSEEK_API_KEY and DEEPSEEK_API_KEY != "your-deepseek-api-key":
        api_key_manager.set_api_key("deepseek", DEEPSEEK_API_KEY)
        saved_count += 1
    if QWEN_API_KEY and QWEN_API_KEY != "your-qwen-api-key":
        api_key_manager.set_api_key("qwen", QWEN_API_KEY)
        saved_count += 1
    if MINIMAX_API_KEY and MINIMAX_API_KEY != "your-minimax-api-key":
        api_key_manager.set_api_key("minimax", MINIMAX_API_KEY)
        if MINIMAX_GROUP_ID and MINIMAX_GROUP_ID != "your-minimax-group-id":
            api_key_manager.set_additional_field("minimax", "group_id", MINIMAX_GROUP_ID)
        saved_count += 1
    if DOUBAO_API_KEY and DOUBAO_API_KEY != "your-doubao-api-key":
        api_key_manager.set_api_key("doubao", DOUBAO_API_KEY)
        if DOUBAO_SECRET_KEY and DOUBAO_SECRET_KEY != "your-doubao-secret-key":
            api_key_manager.set_additional_field("doubao", "secret_key", DOUBAO_SECRET_KEY)
        saved_count += 1
    if SPARK_APP_ID and SPARK_APP_ID != "your-spark-app-id":
        api_key_manager.set_additional_field("spark", "app_id", SPARK_APP_ID)
        if SPARK_API_KEY and SPARK_API_KEY != "your-spark-api-key":
            api_key_manager.set_api_key("spark", SPARK_API_KEY)
        if SPARK_API_SECRET and SPARK_API_SECRET != "your-spark-api-secret":
            api_key_manager.set_additional_field("spark", "api_secret", SPARK_API_SECRET)
        saved_count += 1
    if ZHIPU_API_KEY and ZHIPU_API_KEY != "your-zhipu-api-key":
        api_key_manager.set_api_key("zhipu", ZHIPU_API_KEY)
        saved_count += 1
    if KIMI_API_KEY and KIMI_API_KEY != "your-kimi-api-key":
        api_key_manager.set_api_key("kimi", KIMI_API_KEY)
        saved_count += 1
    if YIWAN_API_KEY and YIWAN_API_KEY != "your-yiwan-api-key":
        api_key_manager.set_api_key("yiwan", YIWAN_API_KEY)
        saved_count += 1
    
    return {"success": True, "saved_count": saved_count, "message": f"已从.env文件加载 {saved_count} 个API配置"}

@router.post("/quick-config")
async def quick_config(request: dict):
    api_key = request.get("api_key")
    model = request.get("model")
    provider = request.get("provider", "openai")
    base_url = request.get("base_url")
    
    if not api_key:
        raise HTTPException(status_code=400, detail="API Key不能为空")
    if not model:
        raise HTTPException(status_code=400, detail="模型名称不能为空")
    
    try:
        engine.current_provider = provider
        engine.current_model = model
        api_key_manager.set_api_key(provider, api_key)
        if base_url:
            api_key_manager.set_additional_field(provider, "base_url", base_url)
        
        additional_fields = request.get("additional_fields", {})
        for key, value in additional_fields.items():
            if value:
                api_key_manager.set_additional_field(provider, key, value)
        
        display_name = MODEL_CONFIG.get(provider, {}).get("api_key_label", provider)
        
        return {
            "success": True,
            "message": f"快速配置成功：{provider}/{model}",
            "provider": provider,
            "model": model,
            "display_name": display_name
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"配置失败：{str(e)}")

try:
    from agentic_rag_engine import AgenticRAGAgent
    from services.llm_providers import LLMProviderFactory
    
    agentic_rag_agent = None
    
    def get_agentic_rag_agent():
        global agentic_rag_agent
        if agentic_rag_agent is None:
            provider = engine.current_provider
            model = engine.current_model
            llm_provider = LLMProviderFactory.get_provider(provider, model)
            agentic_rag_agent = AgenticRAGAgent(llm_provider, engine)
        return agentic_rag_agent
    
    @router.post("/query/agentic")
    async def agentic_query(request: QueryRequest):
        agent = get_agentic_rag_agent()
        
        try:
            result = await agent.run(request.query)
            
            return {
                "answer": result.get("final_answer", ""),
                "sources": [],
                "thought_process": result.get("thought_process", []),
                "steps_used": result.get("steps_used", 0),
                "confidence": result.get("confidence", 0.0),
                "status": result.get("status", "finished"),
                "session_id": request.session_id
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Agentic RAG执行失败：{str(e)}")
    
    @router.post("/query/agentic/stream")
    async def agentic_query_stream(request: QueryRequest):
        async def event_generator():
            agent = get_agentic_rag_agent()
            step_count = 0
            
            try:
                for thought in agent.react_engine.run(request.query):
                    step_count += 1
                    chunk = {
                        "type": "thought",
                        "step": thought.get("step", step_count),
                        "content_type": thought.get("type", "unknown"),
                        "content": thought.get("content", ""),
                        "tool": thought.get("tool"),
                        "result": thought.get("result")
                    }
                    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
                
                final_result = await agent.generate_final_answer()
                yield f"data: {json.dumps({'type': 'final', 'answer': final_result}, ensure_ascii=False)}\n\n"
                
            except Exception as e:
                error_chunk = {
                    "type": "error",
                    "content": f"发生错误：{str(e)}"
                }
                yield f"data: {json.dumps(error_chunk, ensure_ascii=False)}\n\n"
        
        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
    
    @router.get("/agentic/status")
    async def agentic_status():
        return {
            "available": True,
            "agent_name": "AgenticRAG",
            "features": [
                "智能路由",
                "ReAct推理",
                "工具调用",
                "思考过程展示"
            ]
        }
        
except ImportError:
    @router.get("/agentic/status")
    async def agentic_status():
        return {
            "available": False,
            "error": "Agentic RAG模块未安装"
        }
    
    @router.post("/query/agentic")
    async def agentic_query(request: QueryRequest):
        raise HTTPException(status_code=503, detail="Agentic RAG功能暂不可用")

@router.post("/agentic/feedback")
async def add_feedback(request: dict):
    try:
        agent = get_agentic_rag_agent()
        result = agent.add_feedback(
            query=request.get("query", ""),
            answer=request.get("answer", ""),
            feedback_type=request.get("feedback_type", "thumbs_up"),
            content=request.get("content", ""),
            rating=request.get("rating")
        )
        return {"success": True, "feedback_id": result.feedback_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"反馈保存失败：{str(e)}")

@router.get("/agentic/stats")
async def get_agentic_stats():
    try:
        agent = get_agentic_rag_agent()
        return agent.get_system_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计失败：{str(e)}")

@router.get("/agentic/feedback")
async def get_feedback(limit: int = 10):
    try:
        agent = get_agentic_rag_agent()
        feedback = agent.feedback_loop.get_recent_feedback(limit)
        return {
            "feedback": [
                {
                    "id": fb.feedback_id,
                    "query": fb.query,
                    "answer": fb.answer[:100],
                    "type": fb.feedback_type.value,
                    "content": fb.content,
                    "rating": fb.rating,
                    "timestamp": fb.timestamp
                }
                for fb in feedback
            ]
        }
    except Exception as e:
            raise HTTPException(status_code=500, detail=f"获取反馈失败：{str(e)}")
