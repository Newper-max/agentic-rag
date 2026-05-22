from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import router
from api.vision_routes import router as vision_router
from api.usage_routes import router as usage_router
from api.task_routes import router as task_router
import uvicorn

app = FastAPI(title="Nexus Agentic RAG API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173", 
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:8080",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175",
        "http://127.0.0.1:8080",
        "http://127.0.0.1:8000",
        "http://0.0.0.0:5173",
        "http://0.0.0.0:5175",
        "http://0.0.0.0:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")
app.include_router(vision_router, prefix="/api")
app.include_router(usage_router, prefix="/api")
app.include_router(task_router, prefix="/api")

@app.get("/")
def root():
    return {
        "message": "Nexus Agentic RAG API is running",
        "version": "2.0.0",
        "features": [
            "RAG Document Q&A",
            "Agentic AI Assistant",
            "Vision Understanding",
            "Speech Recognition",
            "Usage Tracking"
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)