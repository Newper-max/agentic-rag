import chromadb
from chromadb.config import Settings
from config import CHROMA_DB_PATH

class VectorStore:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorStore, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        self.client = chromadb.PersistentClient(
            path=CHROMA_DB_PATH,
            settings=Settings(
                anonymized_telemetry=False
            )
        )
        self.collection = self.client.get_or_create_collection("documents")
    
    def add_documents(self, documents: list, metadatas: list = None, ids: list = None):
        if metadatas is None:
            metadatas = [{} for _ in documents]
        if ids is None:
            ids = [f"doc_{i}" for i in range(len(documents))]
        
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    def query(self, query_texts: list, n_results: int = 5, category_id: str = None):
        if category_id:
            results = self.collection.query(
                query_texts=query_texts,
                n_results=n_results,
                where={"category": category_id}
            )
        else:
            results = self.collection.query(
                query_texts=query_texts,
                n_results=n_results
            )
        return results
    
    def get_all_documents(self):
        try:
            docs = self.collection.get()
            return docs
        except Exception:
            return {"ids": [], "documents": [], "metadatas": []}
    
    def delete_document(self, doc_id: str):
        self.collection.delete(ids=[doc_id])

    def delete_documents_by_source(self, source: str):
        all_docs = self.collection.get()
        ids_to_delete = [
            doc_id for doc_id, meta in zip(all_docs['ids'], all_docs['metadatas'])
            if meta and meta.get('source') == source
        ]
        if ids_to_delete:
            self.collection.delete(ids=ids_to_delete)

    def delete_all(self):
        self.client.delete_collection("documents")
        self.collection = self.client.get_or_create_collection("documents")
    
    def count(self):
        return self.collection.count()