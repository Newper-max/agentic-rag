from pydantic import BaseModel
from typing import Optional, List

class QueryRequest(BaseModel):
    query: str
    n_results: int = 10
    session_id: Optional[str] = None
    category_id: Optional[str] = None

class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    retrieved_chunks: List[str]
    session_id: Optional[str] = None

class UploadRequest(BaseModel):
    category_id: Optional[str] = None

class UploadResponse(BaseModel):
    success: bool
    message: str
    chunks_count: int

class DocumentListResponse(BaseModel):
    documents: list
    total_chunks: int

class DeleteResponse(BaseModel):
    success: bool
    message: str

class ModelInfo(BaseModel):
    provider: str
    model: str
    display_name: str

class ProviderInfo(BaseModel):
    name: str
    display_name: str

class ModelListResponse(BaseModel):
    providers: List[ProviderInfo]
    models: dict

class SetModelRequest(BaseModel):
    provider: str
    model: Optional[str] = None

class SessionInfo(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str
    message_count: int
    mode: Optional[str] = "rag"

class CategoryInfo(BaseModel):
    id: str
    name: str
    description: str
    keywords: List[str]
    created_at: str
    document_count: int

class CategoryCreateRequest(BaseModel):
    name: str
    description: Optional[str] = ""
    keywords: Optional[List[str]] = []

class CategoryUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    keywords: Optional[List[str]] = None

class DocumentWithCategoryResponse(BaseModel):
    name: str
    category_id: Optional[str] = None
    category_name: Optional[str] = None

class SessionCreateRequest(BaseModel):
    title: Optional[str] = None
    provider: Optional[str] = None
    model: Optional[str] = None
    mode: Optional[str] = "rag"

class SessionSwitchRequest(BaseModel):
    session_id: str

class SessionMessagesResponse(BaseModel):
    session_id: str
    messages: List[dict]

class HistoryItem(BaseModel):
    id: str
    timestamp: str
    query: str
    answer: str
    sources: List[str]
    provider: str
    model: str

class HistoryResponse(BaseModel):
    items: List[HistoryItem]
    total: int

class HistorySearchRequest(BaseModel):
    keyword: str

class HistoryStatsResponse(BaseModel):
    total_searches: int
    provider_usage: dict
    model_usage: dict
    date_range: Optional[dict]

class ConfigUpdateRequest(BaseModel):
    chunk_size: Optional[int] = None
    chunk_overlap: Optional[int] = None
    max_context_chunks: Optional[int] = None

class SetAPIKeyRequest(BaseModel):
    provider: str
    api_key: Optional[str] = None
    additional_fields: Optional[dict] = None

class ProviderConfigResponse(BaseModel):
    provider: str
    api_key_label: str
    is_configured: bool
    has_additional_fields: bool
    additional_fields: Optional[list] = None
    api_key: Optional[str] = None
    
    class Config:
        extra = 'allow'

class AllConfigsResponse(BaseModel):
    configs: dict