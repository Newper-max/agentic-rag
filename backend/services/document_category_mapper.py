import json
import os
from typing import List, Dict, Optional

class DocumentCategoryMapper:
    def __init__(self, storage_path: str = "./data/document_categories.json"):
        self.storage_path = storage_path
        self.doc_categories = self._load()

    def _load(self) -> Dict[str, str]:
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        if os.path.exists(self.storage_path):
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def _save(self):
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(self.doc_categories, f, ensure_ascii=False, indent=2)

    def set_document_category(self, document_name: str, category_id: str):
        self.doc_categories[document_name] = category_id
        self._save()

    def get_document_category(self, document_name: str) -> Optional[str]:
        return self.doc_categories.get(document_name)

    def remove_document(self, document_name: str):
        if document_name in self.doc_categories:
            del self.doc_categories[document_name]
            self._save()

    def get_documents_by_category(self, category_id: str) -> List[str]:
        return [
            doc_name for doc_name, cat_id in self.doc_categories.items()
            if cat_id == category_id
        ]

    def get_all_documents(self) -> List[str]:
        return list(self.doc_categories.keys())

    def remove_all_documents(self):
        self.doc_categories.clear()
        self._save()


document_category_mapper = DocumentCategoryMapper()
