from typing import List
from services.vector_store import VectorStore
from services.document_loader import DocumentLoader
from services.llm_providers import LLMProviderFactory
from services.session_manager import search_history, SessionManager
from services.category_manager import category_manager
from services.document_category_mapper import document_category_mapper
from config import MAX_CONTEXT_CHUNKS, CHUNK_SIZE, CHUNK_OVERLAP, DEFAULT_MODEL_PROVIDER, DEFAULT_MODEL_NAME

class RetrievalEngine:
    def __init__(self):
        self.vector_store = VectorStore()
        self.current_provider = DEFAULT_MODEL_PROVIDER
        self.current_model = DEFAULT_MODEL_NAME

    def set_model(self, provider: str, model: str = None):
        self.current_provider = provider
        self.current_model = model or LLMProviderFactory._get_default_model(provider)
        LLMProviderFactory.get_provider(provider, self.current_model)

    def get_current_model_info(self):
        return {
            "provider": self.current_provider,
            "model": self.current_model,
            "display_name": LLMProviderFactory.get_provider(self.current_provider, self.current_model).get_provider_name()
        }

    def upload_document(self, file_path: str, file_name: str, category_id: str = None):
        text = DocumentLoader.load_file(file_path)
        chunks = DocumentLoader.chunk_text(text, CHUNK_SIZE, CHUNK_OVERLAP)

        metadatas = [{"source": file_name, "chunk_index": i, "category": category_id} for i in range(len(chunks))]
        ids = [f"{file_name}_{i}" for i in range(len(chunks))]

        self.vector_store.add_documents(chunks, metadatas, ids)

        if category_id:
            document_category_mapper.set_document_category(file_name, category_id)
            category = category_manager.get_category(category_id)
            if category:
                docs_in_cat = document_category_mapper.get_documents_by_category(category_id)
                category_manager.update_document_count(category_id, len(docs_in_cat))

        return len(chunks)

    def retrieve(self, query: str, n_results: int = None, category_id: str = None):
        if n_results is None:
            n_results = MAX_CONTEXT_CHUNKS
        results = self.vector_store.query([query], n_results=n_results, category_id=category_id)
        return results

    def generate_answer(self, query: str, context: str, chat_history: str = "", **kwargs) -> str:
        try:
            provider = LLMProviderFactory.get_provider(self.current_provider, self.current_model)

            system_prompt = """你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。

重要规则：
1. 如果上下文中没有相关信息，请明确说明"根据当前文档无法找到相关信息"
2. 在多轮对话中，请结合之前的对话历史来回答后续问题
3. 如果用户追问，请基于之前的对话上下文来理解和回答"""

            if chat_history:
                system_prompt += f"""

对话历史（最近的对话）：
{chat_history}
请结合对话历史来回答当前问题。如果当前问题是对之前问题的跟进，请直接使用相关历史信息回答。"""

            full_prompt = f"""基于以下上下文信息回答问题。如果上下文中没有相关信息，请说明无法从提供的文档中找到答案。

上下文：
{context}

问题：
{query}
"""

            answer = provider.generate_with_history(query, context, chat_history, system_prompt)
            
            if not answer:
                return "抱歉，AI暂时无法生成回答，请稍后重试。检查是否已正确配置API密钥。"
            
            return answer
            
        except Exception as e:
            error_msg = str(e)
            if "api_key" in error_msg.lower() or "invalid" in error_msg.lower():
                return f"API密钥配置错误或已失效：{error_msg}。请在设置中检查并更新API密钥。"
            elif "quota" in error_msg.lower() or "limit" in error_msg.lower():
                return f"API配额已用尽或达到限制：{error_msg}。请检查您的API账户余额。"
            elif "timeout" in error_msg.lower() or "connection" in error_msg.lower():
                return f"网络连接问题：{error_msg}。请检查网络连接后重试。"
            else:
                return f"生成回答时发生错误：{error_msg}。请稍后重试或联系管理员。"

    def query(self, query: str, n_results: int = None, session_id: str = None, save_history: bool = True, use_context: bool = True, category_id: str = None):
        if n_results is None:
            n_results = MAX_CONTEXT_CHUNKS

        retrieval_results = self.retrieve(query, n_results, category_id)

        session = None
        chat_history = ""
        if session_id:
            session = SessionManager.get_session(session_id)

        if use_context and session:
            chat_history = session.get_context_for_query(query)

        context = ""
        sources = []
        retrieved_chunks = []

        if retrieval_results['documents'] and retrieval_results['documents'][0]:
            context = "\n\n".join(retrieval_results['documents'][0])
            retrieved_chunks = retrieval_results['documents'][0]
            
            if retrieval_results['metadatas'] and retrieval_results['metadatas'][0]:
                seen = set()
                for meta in retrieval_results['metadatas'][0]:
                    source = meta.get('source', 'Unknown')
                    if source not in seen:
                        sources.append(source)
                        seen.add(source)

        answer = self.generate_answer(query, context, chat_history)

        result = {
            "answer": answer,
            "sources": sources,
            "retrieved_chunks": retrieved_chunks
        }

        if save_history:
            search_history.add_search(
                query, answer, sources,
                self.current_provider, self.current_model
            )

        if session:
            session.add_message("user", query)
            session.add_message("assistant", answer, sources)

        return result

    def query_with_session(self, query: str, session_id: str = None, n_results: int = None):
        if not session_id:
            session = SessionManager.get_active_session()
            if session:
                session_id = session.id
            else:
                session = SessionManager.create_session()
                session_id = session.id

        result = self.query(query, n_results, session_id, save_history=True, use_context=True)
        result["session_id"] = session_id

        return result

    def query_stream(self, query: str, session_id: str = None, n_results: int = None, category_id: str = None):
        if n_results is None:
            n_results = MAX_CONTEXT_CHUNKS

        session = None
        chat_history = ""

        if session_id:
            session = SessionManager.get_session(session_id)
        else:
            session = SessionManager.get_active_session()
            if session:
                session_id = session.id
            else:
                session = SessionManager.create_session()
                session_id = session.id

        if session:
            chat_history = session.get_context_for_query(query)

        retrieval_results = self.retrieve(query, n_results, category_id)

        context = ""
        sources = []

        if retrieval_results['documents'] and retrieval_results['documents'][0]:
            context = "\n\n".join(retrieval_results['documents'][0])
            
            if retrieval_results['metadatas'] and retrieval_results['metadatas'][0]:
                seen = set()
                for meta in retrieval_results['metadatas'][0]:
                    source = meta.get('source', 'Unknown')
                    if source not in seen:
                        sources.append(source)
                        seen.add(source)

        system_prompt = """你是一个智能助手，擅长根据提供的文档内容回答问题。回答要详细、准确。

重要规则：
1. 如果上下文中没有相关信息，请明确说明"根据当前文档无法找到相关信息"
2. 在多轮对话中，请结合之前的对话历史来回答后续问题
3. 如果用户追问，请基于之前的对话上下文来理解和回答"""

        if chat_history:
            system_prompt += f"""

对话历史（最近的对话）：
{chat_history}
请结合对话历史来回答当前问题。如果当前问题是对之前问题的跟进，请直接使用相关历史信息回答。"""

        provider = LLMProviderFactory.get_provider(self.current_provider, self.current_model)
        full_answer = ""

        try:
            for chunk in provider.stream_generate_with_history(query, context, chat_history, system_prompt):
                full_answer += chunk
                yield {
                    "type": "content",
                    "content": chunk
                }

            session.add_message("user", query)
            session.add_message("assistant", full_answer, sources)

            search_history.add_search(
                query, full_answer, sources,
                self.current_provider, self.current_model
            )

            yield {
                "type": "final",
                "content": full_answer,
                "sources": sources,
                "session_id": session_id
            }

        except Exception as e:
            error_msg = str(e)
            error_answer = ""

            if "api_key" in error_msg.lower() or "invalid" in error_msg.lower():
                error_answer = f"API密钥配置错误或已失效：{error_msg}。请在设置中检查并更新API密钥。"
            elif "quota" in error_msg.lower() or "limit" in error_msg.lower():
                error_answer = f"API配额已用尽或达到限制：{error_msg}。请检查您的API账户余额。"
            elif "timeout" in error_msg.lower() or "connection" in error_msg.lower():
                error_answer = f"网络连接问题：{error_msg}。请检查网络连接后重试。"
            else:
                error_answer = f"生成回答时发生错误：{error_msg}。请稍后重试或联系管理员。"

            session.add_message("user", query)
            session.add_message("assistant", error_answer)

            yield {
                "type": "error",
                "content": error_answer,
                "sources": sources,
                "session_id": session_id
            }

    def get_all_documents(self):
        docs = self.vector_store.get_all_documents()
        unique_sources = set()

        if docs['metadatas']:
            for meta in docs['metadatas']:
                if isinstance(meta, dict) and 'source' in meta:
                    unique_sources.add(meta['source'])

        return list(unique_sources)

    def delete_document(self, file_name: str):
        self.vector_store.delete_documents_by_source(file_name)

        category_id = document_category_mapper.get_document_category(file_name)
        if category_id:
            category = category_manager.get_category(category_id)
            if category:
                docs_in_cat = document_category_mapper.get_documents_by_category(category_id)
                category_manager.update_document_count(category_id, len(docs_in_cat) - 1 if len(docs_in_cat) > 0 else 0)

        document_category_mapper.remove_document(file_name)
        return True

    def delete_all(self):
        self.vector_store.delete_all()
        SessionManager.delete_all_sessions()
        search_history.clear_history()
        document_category_mapper.remove_all_documents()
        for cat in category_manager.get_all_categories():
            category_manager.update_document_count(cat["id"], 0)

    def delete_all_conversation_sessions(self):
        SessionManager.delete_all_sessions()

    def get_document_count(self):
        return self.vector_store.count()

    def get_search_history(self, limit: int = None):
        return search_history.get_history(limit)

    def search_in_history(self, keyword: str):
        return search_history.search_history(keyword)

    def delete_history_item(self, history_id: str):
        return search_history.delete_history_item(history_id)

    def get_all_categories(self):
        return category_manager.get_all_categories()

    def get_category_by_name(self, name: str):
        return category_manager.get_category_by_name(name)

    def create_category(self, name: str, description: str = "", keywords: List[str] = None):
        return category_manager.create_category(name, description, keywords)

    def update_category(self, category_id: str, name: str = None, description: str = None, keywords: List[str] = None):
        return category_manager.update_category(category_id, name, description, keywords)

    def delete_category(self, category_id: str):
        docs = document_category_mapper.get_documents_by_category(category_id)
        for doc in docs:
            self.delete_document(doc)
        return category_manager.delete_category(category_id)

    def get_documents_by_category(self, category_id: str):
        return document_category_mapper.get_documents_by_category(category_id)

    def find_matching_categories(self, query: str, top_k: int = 3):
        return category_manager.find_matching_categories(query, top_k)

    def get_document_category(self, document_name: str):
        return document_category_mapper.get_document_category(document_name)

    def set_document_category(self, document_name: str, category_id: str):
        old_category_id = document_category_mapper.get_document_category(document_name)
        if old_category_id:
            old_category = category_manager.get_category(old_category_id)
            if old_category:
                docs_in_cat = document_category_mapper.get_documents_by_category(old_category_id)
                category_manager.update_document_count(old_category_id, len(docs_in_cat) - 1 if len(docs_in_cat) > 0 else 0)

        document_category_mapper.set_document_category(document_name, category_id)

        new_category = category_manager.get_category(category_id)
        if new_category:
            docs_in_cat = document_category_mapper.get_documents_by_category(category_id)
            category_manager.update_document_count(category_id, len(docs_in_cat))

    def get_documents_with_categories(self):
        all_docs = self.get_all_documents()
        result = []
        for doc in all_docs:
            category_id = document_category_mapper.get_document_category(doc)
            category = category_manager.get_category(category_id) if category_id else None
            result.append({
                "name": doc,
                "category_id": category_id,
                "category_name": category["name"] if category else None
            })
        return result

    def clear_search_history(self):
        search_history.clear_history()

    def get_history_statistics(self):
        return search_history.get_statistics()

    def create_conversation_session(self, title: str = None, provider: str = None, model: str = None, mode: str = "rag"):
        if provider is None:
            provider = self.current_provider
        if model is None:
            model = self.current_model
        session = SessionManager.create_session(title, provider, model, mode)
        self.set_model(provider, model)
        return session

    def get_conversation_sessions(self, mode: str = None):
        return SessionManager.list_sessions(mode)

    def get_session_messages(self, session_id: str):
        session = SessionManager.get_session(session_id)
        if session:
            return session.get_messages()
        return []

    def switch_session(self, session_id: str):
        session = SessionManager.get_session(session_id)
        if session:
            SessionManager.set_active_session(session_id)
            self.set_model(session.provider, session.model)
            return True
        return False

    def delete_conversation_session(self, session_id: str):
        return SessionManager.delete_session(session_id)

    def get_available_providers(self):
        return LLMProviderFactory.list_providers()

    def get_available_models(self, provider: str):
        return LLMProviderFactory.get_available_models(provider)

    def get_model_config(self, provider: str):
        return LLMProviderFactory.get_model_config(provider)

    def clear_session_context(self, session_id: str):
        session = SessionManager.get_session(session_id)
        if session:
            session.clear_messages()
            return True
        return False