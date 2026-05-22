from typing import Dict, List, Any
from .tool_registry import ToolDefinition, ToolCategory, ToolRegistry

class VectorSearchTool:
    def __init__(self, retrieval_engine):
        self.engine = retrieval_engine
        
    async def execute(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        try:
            results = self.engine.retrieve(query, top_k)
            
            if not results or len(results) == 0:
                return {
                    "success": True,
                    "results": [],
                    "message": "No results found"
                }
            
            formatted_results = []
            for i, (doc, score, metadata) in enumerate(results):
                formatted_results.append({
                    "rank": i + 1,
                    "content": doc[:500] + "..." if len(doc) > 500 else doc,
                    "score": float(score),
                    "source": metadata.get("source", "unknown")
                })
            
            return {
                "success": True,
                "results": formatted_results,
                "count": len(formatted_results),
                "query": query
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "results": []
            }

def create_vector_search_tool_schema() -> Dict[str, Any]:
    return {
        "name": "vector_search",
        "description": "Search the document knowledge base using vector similarity. Use this when you need to find relevant information from uploaded documents.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to find relevant documents"
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of results to return (default: 5)",
                    "default": 5
                }
            },
            "required": ["query"]
        }
    }

def register_vector_search_tools(registry: ToolRegistry, retrieval_engine):
    search_tool = VectorSearchTool(retrieval_engine)
    
    registry.register(
        name="vector_search",
        description="Search document knowledge base using vector similarity",
        parameters={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
                "top_k": {"type": "integer", "description": "Number of results", "default": 5}
            },
            "required": ["query"]
        },
        function=search_tool.execute,
        category=ToolCategory.SEARCH,
        examples=[
            "Search for documents about machine learning",
            "Find information about the company policy"
        ]
    )
