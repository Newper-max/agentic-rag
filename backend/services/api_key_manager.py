import os
import json
from typing import Dict, Optional, Any


class APIKeyManager:
    _instance = None
    _api_keys: Dict[str, Dict[str, Any]] = {}
    _config_file = os.path.join(os.path.dirname(__file__), "..", "api_keys.json")

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_keys()
        return cls._instance

    def _load_keys(self):
        if os.path.exists(self._config_file):
            try:
                with open(self._config_file, "r", encoding="utf-8") as f:
                    self._api_keys = json.load(f)
            except Exception:
                self._api_keys = {}

    def _save_keys(self):
        try:
            with open(self._config_file, "w", encoding="utf-8") as f:
                json.dump(self._api_keys, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving API keys: {e}")

    def set_api_key(self, provider: str, key: str):
        if provider not in self._api_keys:
            self._api_keys[provider] = {}
        self._api_keys[provider]["api_key"] = key
        self._save_keys()

    def set_additional_field(self, provider: str, field_name: str, value: str):
        if provider not in self._api_keys:
            self._api_keys[provider] = {}
        self._api_keys[provider][field_name] = value
        self._save_keys()

    def get_api_key(self, provider: str) -> Optional[str]:
        if provider in self._api_keys:
            return self._api_keys[provider].get("api_key")
        return None

    def get_additional_field(self, provider: str, field_name: str) -> Optional[str]:
        if provider in self._api_keys:
            return self._api_keys[provider].get(field_name)
        return None

    def get_all_provider_config(self, provider: str) -> Dict[str, Any]:
        return self._api_keys.get(provider, {})

    def get_all_configs(self) -> Dict[str, Dict[str, Any]]:
        return self._api_keys.copy()

    def clear_provider_config(self, provider: str):
        if provider in self._api_keys:
            del self._api_keys[provider]
            self._save_keys()

    def is_configured(self, provider: str) -> bool:
        if provider not in self._api_keys:
            return False
        return bool(self._api_keys[provider].get("api_key"))


# Global instance
api_key_manager = APIKeyManager()
