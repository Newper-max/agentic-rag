import json
import os
from typing import List, Optional, Dict
from datetime import datetime

class CategoryManager:
    def __init__(self, storage_path: str = "./data/categories.json"):
        self.storage_path = storage_path
        self.categories = self._load()

    def _load(self) -> List[Dict]:
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        if os.path.exists(self.storage_path):
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    def _save(self):
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(self.categories, f, ensure_ascii=False, indent=2)

    def create_category(self, name: str, description: str = "", keywords: List[str] = None) -> Dict:
        if keywords is None:
            keywords = []

        category = {
            "id": f"cat_{len(self.categories)}_{int(datetime.now().timestamp())}",
            "name": name,
            "description": description,
            "keywords": keywords,
            "created_at": datetime.now().isoformat(),
            "document_count": 0
        }

        self.categories.append(category)
        self._save()
        return category

    def get_all_categories(self) -> List[Dict]:
        return self.categories

    def get_category(self, category_id: str) -> Optional[Dict]:
        for cat in self.categories:
            if cat["id"] == category_id:
                return cat
        return None

    def get_category_by_name(self, name: str) -> Optional[Dict]:
        for cat in self.categories:
            if cat["name"] == name:
                return cat
        return None

    def update_category(self, category_id: str, name: str = None, description: str = None, keywords: List[str] = None) -> Optional[Dict]:
        for cat in self.categories:
            if cat["id"] == category_id:
                if name is not None:
                    cat["name"] = name
                if description is not None:
                    cat["description"] = description
                if keywords is not None:
                    cat["keywords"] = keywords
                self._save()
                return cat
        return None

    def delete_category(self, category_id: str) -> bool:
        for i, cat in enumerate(self.categories):
            if cat["id"] == category_id:
                self.categories.pop(i)
                self._save()
                return True
        return False

    def update_document_count(self, category_id: str, count: int):
        for cat in self.categories:
            if cat["id"] == category_id:
                cat["document_count"] = count
                self._save()
                return

    def find_matching_categories(self, query: str, top_k: int = 3) -> List[Dict]:
        query_lower = query.lower()
        query_words = set(query_lower.split())

        scores = []
        for cat in self.categories:
            score = 0

            for keyword in cat.get("keywords", []):
                keyword_lower = keyword.lower()
                if keyword_lower in query_lower:
                    score += 10
                if keyword_lower in query_words:
                    score += 5

            if cat["name"].lower() in query_lower:
                score += 20

            if cat["description"].lower() in query_lower:
                score += 5

            if score > 0:
                scores.append((score, cat))

        scores.sort(key=lambda x: x[0], reverse=True)
        return [cat for _, cat in scores[:top_k] if _ > 0]


category_manager = CategoryManager()
