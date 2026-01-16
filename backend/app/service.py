import yaml
import faiss
import json
import logging
import time
import numpy as np
from pathlib import Path
from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings

# Logging Configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RAG-Service")

# Paths (Adjusted for the new folder structure)
# backend/app/service.py -> backend/app -> backend -> ROOT
BASE_DIR = Path(__file__).resolve().parents[2]
CONFIG_PATH = BASE_DIR / "config" / "pipeline.yaml"

class RAGService:
    def __init__(self):
        self.index = None
        self.texts = []
        self.sources = []
        self.embedder = None
        self.llm_model = None
        self.llm_url = None
        self.llm_temp = 0.1
        self.config = {}

    def load_config(self):
        """Loads the YAML configuration file."""
        if not CONFIG_PATH.exists():
            raise FileNotFoundError(f"pipeline.yaml not found at: {CONFIG_PATH}")
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

    def initialize(self):
        """
        Loads (or Reloads) all resources from disk to RAM.
        Can be called at any time for 'Hot Reload'.
        """
        logger.info("🔄 [RAG Service] Initializing resources in memory...")
        
        # 1. Load Configuration
        self.load_config()
        
        # 2. Define Paths (Reads from YAML which points to rag_data)
        # Ensure your pipeline.yaml has: paths: embeddings: rag_data/embeddings/
        embed_relative_path = self.config["paths"]["embeddings"]
        embed_dir = BASE_DIR / embed_relative_path
        
        index_path = embed_dir / "index.faiss"
        texts_path = embed_dir / "texts.json"

        # 3. Load FAISS (Vector Store)
        if index_path.exists() and texts_path.exists():
            try:
                self.index = faiss.read_index(str(index_path))
                with open(texts_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.texts = [d["content"] for d in data]
                    self.sources = [d["source"] for d in data]
                logger.info(f"📚 Index loaded with {len(self.texts)} documents.")
            except Exception as e:
                logger.error(f"Error reading index: {e}")
                self.index = None
        else:
            logger.warning(f"⚠️ No index found at {embed_dir}. RAG will be empty.")
            self.index = None

        # 4. Initialize Embedding Model
        emb_cfg = self.config["embedding"]
        provider = emb_cfg.get("provider", "sentence-transformers")
        model = emb_cfg.get("model", "nomic-embed-text")
        
        # Smart fallback for base_url
        base_url = emb_cfg.get("base_url")
        if not base_url and provider == "ollama":
             base_url = "http://localhost:11434"

        logger.info(f"🔌 Embedder: {model} ({provider}) URL: {base_url}")
        
        if provider == "ollama":
            self.embedder = OllamaEmbeddings(model=model, base_url=base_url)
        else:
            self.embedder = HuggingFaceEmbeddings(
                model_name=model,
                model_kwargs={"device": "cpu", "trust_remote_code": True}
            )

        # 5. Initialize LLM Configuration
        llm_cfg = self.config["llm"]
        self.llm_model = llm_cfg["model"]
        # Ensures correct URL; if not in LLM block, try embedding block, or localhost
        self.llm_url = llm_cfg.get("base_url", base_url or "http://localhost:11434")
        self.llm_temp = llm_cfg.get("temperature", 0.1)
        
        logger.info("✅ [RAG Service] System ready and loaded.")

    def process_query(self, question: str, top_k: int = 3):
        if not self.index or not self.embedder:
            return {
                "answer": "System has not indexed knowledge yet. Please add documents to 'rag_data/docs' and run ingestion.",
                "sources": [],
                "processing_time": 0
            }

        start_time = time.time()

        # 1. Retrieval
        try:
            query_vec = self.embedder.embed_query(question)
            distances, ids = self.index.search(np.array([query_vec]), top_k)
            
            contexts = []
            for idx in ids[0]:
                if idx >= 0 and idx < len(self.texts):
                    contexts.append({
                        "content": self.texts[idx],
                        "source": self.sources[idx]
                    })
        except Exception as e:
            logger.error(f"Retrieval Error: {e}")
            return {"answer": "Error searching vector memory.", "sources": []}

        if not contexts:
            return {"answer": "I found no relevant information in the documents.", "sources": []}

        # 2. Prompt Construction
        context_text = "\n\n".join([f"--- Source: {c['source']} ---\n{c['content']}" for c in contexts])
        prompt = f"""You are an Enterprise Technical Assistant.
Use ONLY the context below. If you don't know, say you don't know.

Context:
{context_text}

Question: {question}
Answer:"""

        # 3. LLM Generation
        try:
            llm = Ollama(
                model=self.llm_model,
                base_url=self.llm_url,
                temperature=self.llm_temp
            )
            response = llm.invoke(prompt)
        except Exception as e:
            return {"answer": f"LLM Connection Error ({self.llm_url}): {str(e)}", "sources": []}

        return {
            "answer": response,
            "sources": contexts,
            "processing_time": time.time() - start_time
        }

# Singleton Instance
rag_service = RAGService()