from typing import List, Dict, Any, Optional, Tuple
import re
from collections import Counter

class HybridRetriever:
    def __init__(self, vector_store=None):
        self.vector_store = vector_store
        self.bm25_index = None
        self.documents = []
        self.doc_ids = []
        
    def index_documents(self, documents: List[str], metadatas: List[Dict] = None):
        self.documents = documents
        self._build_bm25_index()
        
    def _build_bm25_index(self):
        if not self.documents:
            return
            
        self.tokenized_corpus = [self._tokenize(doc) for doc in self.documents]
        
        self.doc_freqs = Counter()
        for tokens in self.tokenized_corpus:
            self.doc_freqs.update(set(tokens))
        
        self.avg_doc_len = sum(len(tokens) for tokens in self.tokenized_corpus) / len(self.tokenized_corpus)
        self.N = len(self.tokenized_corpus)
        
    def _tokenize(self, text: str) -> List[str]:
        text = text.lower()
        tokens = re.findall(r'\w+', text)
        return tokens
    
    def _get_idf(self, term: str) -> float:
        df = self.doc_freqs.get(term, 0)
        if df == 0:
            return 0
        return max(0, 1.5 * (self.N - df + 0.5) / (df + 0.5))
    
    def _bm25_score(self, query_tokens: List[str], doc_idx: int) -> float:
        doc_len = len(self.tokenized_corpus[doc_idx])
        score = 0.0
        
        for term in query_tokens:
            if term in self.tokenized_corpus[doc_idx]:
                tf = self.tokenized_corpus[doc_idx].count(term)
                idf = self._get_idf(term)
                
                k1 = 1.5
                b = 0.75
                
                numerator = tf * (k1 + 1)
                denominator = tf + k1 * (1 - b + b * doc_len / self.avg_doc_len)
                
                score += idf * numerator / denominator
                
        return score
    
    async def retrieve(
        self,
        query: str,
        top_k: int = 10,
        vector_weight: float = 0.7,
        use_hybrid: bool = True
    ) -> List[Tuple[str, float, Dict]]:
        query_tokens = self._tokenize(query)
        
        bm25_scores = []
        for i in range(len(self.documents)):
            score = self._bm25_score(query_tokens, i)
            bm25_scores.append((i, score))
        
        bm25_scores.sort(key=lambda x: x[1], reverse=True)
        
        if not use_hybrid or not self.vector_store:
            results = []
            for idx, score in bm25_scores[:top_k]:
                results.append((self.documents[idx], score, {}))
            return results
        
        try:
            vector_results = self.vector_store.similarity_search_with_score(query, k=top_k)
            
            vector_scores = {}
            for doc, score in vector_results:
                for i, doc_text in enumerate(self.documents):
                    if doc_text == doc.page_content:
                        vector_scores[i] = score
                        break
            
            hybrid_scores = []
            for i, doc in enumerate(self.documents):
                bm25_score = bm25_scores[i][1] if i < len(bm25_scores) else 0
                vec_score = vector_scores.get(i, 0)
                
                max_bm25 = max(s for _, s in bm25_scores) if bm25_scores else 1
                max_vec = max(vector_scores.values()) if vector_scores else 1
                
                norm_bm25 = bm25_score / max_bm25 if max_bm25 > 0 else 0
                norm_vec = vec_score / max_vec if max_vec > 0 else 0
                
                final_score = (1 - vector_weight) * norm_bm25 + vector_weight * norm_vec
                hybrid_scores.append((i, final_score))
            
            hybrid_scores.sort(key=lambda x: x[1], reverse=True)
            
            results = []
            for idx, score in hybrid_scores[:top_k]:
                results.append((self.documents[idx], score, {}))
            
            return results
            
        except Exception as e:
            results = []
            for idx, score in bm25_scores[:top_k]:
                results.append((self.documents[idx], score, {}))
            return results
