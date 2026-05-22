import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from config import HISTORY_LIMIT

class SearchHistory:
    def __init__(self):
        self.history: List[Dict[str, Any]] = []

    def add_search(self, query: str, answer: str, sources: List[str], provider: str, model: str):
        entry = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "answer": answer,
            "sources": sources,
            "provider": provider,
            "model": model
        }
        self.history.append(entry)

        if len(self.history) > HISTORY_LIMIT:
            self.history = self.history[-HISTORY_LIMIT:]

        return entry

    def get_history(self, limit: int = None) -> List[Dict[str, Any]]:
        if limit:
            return self.history[-limit:]
        return self.history

    def get_history_by_date(self, date: str) -> List[Dict[str, Any]]:
        return [h for h in self.history if h["timestamp"].startswith(date)]

    def search_history(self, keyword: str) -> List[Dict[str, Any]]:
        return [
            h for h in self.history
            if keyword.lower() in h["query"].lower() or keyword.lower() in h["answer"].lower()
        ]

    def delete_history_item(self, history_id: str) -> bool:
        for i, h in enumerate(self.history):
            if h["id"] == history_id:
                self.history.pop(i)
                return True
        return False

    def clear_history(self):
        self.history = []

    def get_statistics(self) -> Dict[str, Any]:
        if not self.history:
            return {
                "total_searches": 0,
                "provider_usage": {},
                "model_usage": {},
                "date_range": None
            }

        provider_usage = {}
        model_usage = {}

        for h in self.history:
            provider = h.get("provider", "unknown")
            model = h.get("model", "unknown")
            provider_usage[provider] = provider_usage.get(provider, 0) + 1
            model_usage[model] = model_usage.get(model, 0) + 1

        return {
            "total_searches": len(self.history),
            "provider_usage": provider_usage,
            "model_usage": model_usage,
            "date_range": {
                "first": self.history[0]["timestamp"] if self.history else None,
                "last": self.history[-1]["timestamp"] if self.history else None
            }
        }

class ConversationMessage:
    def __init__(self, role: str, content: str, sources: List[str] = None):
        self.id = str(uuid.uuid4())
        self.role = role
        self.content = content
        self.sources = sources or []
        self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "role": self.role,
            "content": self.content,
            "sources": self.sources,
            "timestamp": self.timestamp
        }

class ConversationSession:
    def __init__(self, session_id: str = None, title: str = None, mode: str = "rag"):
        self.id = session_id or str(uuid.uuid4())
        self.title = title or f"对话 {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        self.created_at = datetime.now().isoformat()
        self.updated_at = self.created_at
        self.messages: List[ConversationMessage] = []
        self.provider = "openai"
        self.model = "gpt-3.5-turbo"
        self.metadata: Dict[str, Any] = {}
        self.context_turns = 5
        self.mode = mode

    def add_message(self, role: str, content: str, sources: List[str] = None) -> ConversationMessage:
        message = ConversationMessage(role, content, sources)
        self.messages.append(message)
        self.updated_at = datetime.now().isoformat()
        self._update_title_from_first_message()
        return message

    def _update_title_from_first_message(self):
        if len(self.messages) == 1 and self.messages[0].role == "user":
            first_query = self.messages[0].content[:30]
            if len(self.messages[0].content) > 30:
                first_query += "..."
            self.title = first_query

    def get_messages(self) -> List[Dict[str, Any]]:
        return [msg.to_dict() for msg in self.messages]

    def get_context_for_query(self, current_query: str, max_turns: int = None) -> str:
        if max_turns is None:
            max_turns = self.context_turns

        recent_messages = self.messages[-max_turns * 2:] if self.messages else []

        context_parts = []
        for msg in recent_messages:
            if msg.role == "user":
                context_parts.append(f"用户问题: {msg.content}")
            else:
                context_parts.append(f"AI回答: {msg.content}")

        return "\n\n".join(context_parts)

    def clear_messages(self):
        self.messages = []
        self.updated_at = datetime.now().isoformat()

    def update_title(self, title: str):
        self.title = title
        self.updated_at = datetime.now().isoformat()

    def set_model(self, provider: str, model: str):
        self.provider = provider
        self.model = model
        self.updated_at = datetime.now().isoformat()

    def set_context_turns(self, turns: int):
        self.context_turns = max(1, min(turns, 10))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "message_count": len(self.messages),
            "provider": self.provider,
            "model": self.model,
            "context_turns": self.context_turns,
            "mode": self.mode
        }

class SessionManager:
    _sessions: Dict[str, ConversationSession] = {}
    _active_session_id: Optional[str] = None

    @classmethod
    def create_session(cls, title: str = None, provider: str = "openai", model: str = "gpt-3.5-turbo", mode: str = "rag") -> ConversationSession:
        session = ConversationSession(title=title, mode=mode)
        session.provider = provider
        session.model = model
        cls._sessions[session.id] = session
        cls._active_session_id = session.id
        return session

    @classmethod
    def get_session(cls, session_id: str) -> Optional[ConversationSession]:
        return cls._sessions.get(session_id)

    @classmethod
    def get_active_session(cls) -> Optional[ConversationSession]:
        if cls._active_session_id and cls._active_session_id in cls._sessions:
            return cls._sessions[cls._active_session_id]
        if cls._sessions:
            latest = max(cls._sessions.values(), key=lambda s: s.updated_at)
            cls._active_session_id = latest.id
            return latest
        return None

    @classmethod
    def set_active_session(cls, session_id: str) -> bool:
        if session_id in cls._sessions:
            cls._active_session_id = session_id
            return True
        return False

    @classmethod
    def list_sessions(cls, mode: str = None) -> List[Dict[str, Any]]:
        sessions = [s.to_dict() for s in cls._sessions.values()]
        if mode:
            sessions = [s for s in sessions if s.get("mode") == mode]
        return sorted(sessions, key=lambda x: x["updated_at"], reverse=True)

    @classmethod
    def delete_session(cls, session_id: str) -> bool:
        if session_id in cls._sessions:
            del cls._sessions[session_id]
            if cls._active_session_id == session_id:
                cls._active_session_id = None
            return True
        return False

    @classmethod
    def delete_all_sessions(cls):
        cls._sessions = {}
        cls._active_session_id = None

search_history = SearchHistory()