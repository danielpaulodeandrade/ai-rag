#!/usr/bin/env python3
import sys
import json
import yaml
import faiss
import numpy as np
import logging
from pathlib import Path
from typing import Dict, Any

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.embeddings import OllamaEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings

# Logging Setup
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ingestion")

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "config" / "pipeline.yaml"

def load_config():
    if not CONFIG_PATH.exists():
        logger.error("❌ pipeline.yaml not found.")
        sys.exit(1)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

# --- UPDATED EMBEDDING FACTORY ---
def get_embedding_model(emb_cfg: Dict[str, Any]):
    provider = emb_cfg.get("provider", "sentence-transformers").lower()
    model_name = emb_cfg.get("model", "nomic-embed-text")
    
    # Get embedding URL or use localhost as fallback
    base_url = emb_cfg.get("base_url", "http://localhost:11434")

    logger.info(f"🔌 Initializing Embeddings: {provider} | Model: {model_name} | URL: {base_url}")

    if provider == "ollama":
        # Remote Embedding Support
        return OllamaEmbeddings(
            model=model_name,
            base_url=base_url
        )
    elif provider == "sentence-transformers":
        return HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={"device": "cpu", "trust_remote_code": True}
        )
    else:
        raise ValueError(f"Unsupported provider: {provider}")
# ----------------------------------------

def load_documents(docs_path: Path):
    docs = []
    if not docs_path.exists():
        logger.warning(f"⚠️ Folder {docs_path} does not exist.")
        return []

    for f in docs_path.glob("**/*"):
        if f.is_file():
            try:
                if f.suffix.lower() == ".pdf":
                    loader = PyPDFLoader(str(f))
                    docs.extend(loader.load())
                elif f.suffix.lower() in [".txt", ".md"]:
                    loader = TextLoader(str(f), encoding="utf-8", autodetect_encoding=True)
                    docs.extend(loader.load())
            except Exception as e:
                logger.error(f"Error reading {f.name}: {e}")
    return docs

def main():
    cfg = load_config()
    docs_dir = REPO_ROOT / cfg["paths"]["docs"]
    embed_dir = REPO_ROOT / cfg["paths"]["embeddings"]
    embed_dir.mkdir(parents=True, exist_ok=True)

    logger.info("🚀 Starting ingestion...")
    
    # 1. Load
    raw_docs = load_documents(docs_dir)
    if not raw_docs:
        logger.warning("No documents found.")
        sys.exit(0)
    logger.info(f"📄 Documents loaded: {len(raw_docs)}")

    # 2. Split
    splitter_cfg = cfg["chunk"] 
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=splitter_cfg["size"],
        chunk_overlap=splitter_cfg["overlap"]
    )
    chunks = text_splitter.split_documents(raw_docs)
    logger.info(f"🧩 Chunks generated: {len(chunks)}")

    # 3. Embed
    embedder = get_embedding_model(cfg["embedding"])
    texts = [c.page_content for c in chunks]
    metadatas = [{"source": Path(c.metadata.get("source", "")).name, "content": c.page_content} for c in chunks]

    if texts:
        # If ollama, this sends texts to the server to process
        embeddings = embedder.embed_documents(texts)
        
        # 4. Save FAISS
        dimension = len(embeddings[0])
        index = faiss.IndexFlatL2(dimension)
        index.add(np.array(embeddings).astype('float32'))
        
        faiss.write_index(index, str(embed_dir / "index.faiss"))
        
        # 5. Save Metadata
        with open(embed_dir / "texts.json", "w", encoding="utf-8") as f:
            json.dump(metadatas, f, ensure_ascii=False, indent=2)
            
        logger.info(f"✅ Success! Database saved at {embed_dir}")
    else:
        logger.warning("No processable text found.")

if __name__ == "__main__":
    main()