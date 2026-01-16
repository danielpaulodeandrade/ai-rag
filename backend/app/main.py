import sys
import shutil
import subprocess
import time
from pathlib import Path
from datetime import datetime
from typing import List

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Internal Imports
# We import the singleton instance 'rag_service' from service.py
from .service import rag_service
from .config_manager import list_ollama_models, update_pipeline_yaml, ConfigUpdate

# Paths
BASE_DIR = Path(__file__).resolve().parents[2]
DOCS_DIR = BASE_DIR / "rag_data" / "docs"

# =================================================================
# 1. APP INITIALIZATION
# =================================================================
app = FastAPI(title="AI RAG Enterprise")

# CORS Configuration
origins = ["*"] # Allow all for development

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =================================================================
# 2. LIFECYCLE EVENTS
# =================================================================
@app.on_event("startup")
async def startup_event():
    print("🔥 [RAG Service] Initializing resources in memory...")
    try:
        rag_service.initialize()
        print("✅ [RAG Service] System ready and loaded.")
    except Exception as e:
        print(f"❌ Critical startup error: {e}")

# =================================================================
# 3. DATA MODELS (Pydantic)
# =================================================================
class QueryRequest(BaseModel):
    question: str
    top_k: int = 3

class KnowledgeRequest(BaseModel):
    author: str
    content: str
    original_question: str

# =================================================================
# 4. HELPER FUNCTIONS
# =================================================================
def run_ingestion_script():
    """Runs the ingestion script in background to avoid blocking the API"""
    print("🔄 Starting automatic re-ingestion...")
    try:
        # Calls create_embeddings.py as a subprocess
        subprocess.run([sys.executable, "scripts/create_embeddings.py"], check=True)
        
        # Reloads RAG service memory (Hot-Reload)
        rag_service.initialize() 
        print("✅ Re-ingestion completed and memory updated!")
    except Exception as e:
        print(f"❌ Ingestion error: {e}")

# =================================================================
# 5. ROUTES (ENDPOINTS)
# =================================================================

# --- Main Chat Route ---
@app.post("/rag/query")
async def query_rag(request: QueryRequest):
    try:
        response = rag_service.process_query(request.question, request.top_k)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- System Config Routes ---
@app.get("/system/models")
async def get_available_models(url: str):
    """Lists Ollama models categorized."""
    return await list_ollama_models(url)

@app.post("/system/config")
async def update_config(cfg: ConfigUpdate):
    """Updates pipeline.yaml and restarts the service."""
    try:
        update_pipeline_yaml(cfg)
        rag_service.initialize() # Reload configs
        return {"status": "Configuration updated and system reloaded!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- Backend Reload Route ---
@app.post("/system/reload")
async def reload_system():
    """Forces FAISS index and config reload without restarting server."""
    try:
        print("⚡ [Admin] Manual memory reload requested...")
        rag_service.initialize()
        return {"status": "success", "message": "RAM memory updated successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# --- File Upload Route ---
@app.post("/rag/upload")
async def upload_document(
    background_tasks: BackgroundTasks, 
    file: UploadFile = File(...)
):
    """Saves file and triggers ingestion."""
    try:
        file_location = DOCS_DIR / file.filename
        
        with open(file_location, "wb+") as file_object:
            shutil.copyfileobj(file.file, file_object)
            
        background_tasks.add_task(run_ingestion_script)
        
        return {
            "message": f"File '{file.filename}' saved.",
            "status": "Background ingestion started"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- Save Knowledge Route (Learning) ---
@app.post("/rag/save-knowledge")
async def save_knowledge(item: KnowledgeRequest, background_tasks: BackgroundTasks):
    """Saves a validated answer and triggers ingestion."""
    try:
        # UPDATED: Using 'generated' to match standard structure
        TARGET_DIR = DOCS_DIR / "generated"
        TARGET_DIR.mkdir(parents=True, exist_ok=True)

        filename = f"solution_{int(time.time())}.md"
        filepath = TARGET_DIR / filename
        
        current_time = datetime.now().strftime("%Y-%m-%d at %H:%M:%S")

        md_content = f"""# Validated Solution: {item.original_question}

---
**Validation Author:** {item.author}
**Save Date:** {current_time}
**Type:** RAG Generated Knowledge
---

## Context/Question
{item.original_question}

## Official Solution
{item.content}
"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md_content)
            
        background_tasks.add_task(run_ingestion_script)
        
        return {
            "status": "success", 
            "file": filename, 
            "message": f"Knowledge saved by {item.author}!"
        }
        
    except Exception as e:
        print(f"Error saving: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)