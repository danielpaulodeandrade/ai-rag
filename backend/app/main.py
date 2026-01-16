import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Path Configuration
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.append(str(BASE_DIR))

# Relative Imports
from .schemas import QueryRequest, QueryResponse, SourceDoc
from .service import rag_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        rag_service.initialize()
    except Exception as e:
        print(f"❌ Critical failure loading RAG: {e}")
        # In production, you might want to log this but not crash the whole server 
        # unless RAG is the ONLY feature.
        raise e
    yield
    # Shutdown
    print("🛑 Shutting down RAG Service...")

app = FastAPI(
    title="AI-RAG API",
    version="1.0.0",
    lifespan=lifespan
)

# --- CORS CONFIGURATION (For Frontend) ---
origins = [
    "http://localhost",
    "http://localhost:3000", # React default
    "http://localhost:5173", # Vite default
    "*"                      # Allow all (Dev mode only)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health_check():
    return {"status": "online", "backend": "local-first", "engine": "qwen2.5-coder"}

@app.post("/rag/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    try:
        result = rag_service.process_query(request.question, request.top_k)
        
        sources_list = [
            SourceDoc(source=s["source"], content=s["content"]) 
            for s in result["sources"]
        ]
        
        return QueryResponse(
            answer=result["answer"],
            sources=sources_list,
            processing_time=result["time"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # If running directly, we assume the path is correct relative to execution
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)