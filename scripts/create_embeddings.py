#!/usr/bin/env python3
"""
create_embeddings.py

Robust RAG Ingestion Script.
Generates embeddings and saves the FAISS index using LangChain standards.
"""

import sys
import torch
from pathlib import Path
import yaml
from typing import List, Dict, Any

# LangChain Core
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

# Embedding Providers
from langchain_ollama import OllamaEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings

# PDF (Optional)
try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

# =========================================================
# Paths & Config
# =========================================================

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "config" / "pipeline.yaml"

def load_config() -> Dict[str, Any]:
    if not CONFIG_PATH.exists():
        print(f"❌ Critical Error: Configuration file not found at {CONFIG_PATH}")
        sys.exit(1)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

# =========================================================
# Robust File Readers
# =========================================================

def read_text_safe(file_path: Path) -> str:
    """Attempts to read text file handling different encodings (Windows vs Linux)."""
    # 1. Try UTF-8 (Modern standard)
    try:
        return file_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        pass
    
    # 2. Try Latin-1 (Common in Windows/Brazil for files with accents)
    try:
        return file_path.read_text(encoding="latin-1")
    except Exception as e:
        print(f"⚠️  Severe error reading {file_path.name}: {e}")
        return ""

def load_documents_robust(paths_cfg: Dict, exp_cfg: Dict) -> List[Document]:
    """Manually scans directories to avoid DirectoryLoader breakages."""
    docs_path = REPO_ROOT / paths_cfg["docs"]
    enable_pdf = exp_cfg.get("enable_pdf", False)
    
    if not docs_path.exists():
        print(f"⚠️ Warning: Document folder not found: {docs_path}")
        return []

    documents = []
    
    print(f"[Loader] Starting safe scan at: {docs_path}")

    # 1. Process .txt and .md (Manual Loop)
    extensions = ["*.txt", "*.md"]
    text_files = []
    for ext in extensions:
        text_files.extend(list(docs_path.rglob(ext)))

    for file_path in text_files:
        content = read_text_safe(file_path)
        if content and content.strip():
            doc = Document(
                page_content=content,
                metadata={"source": str(file_path.name)}
            )
            documents.append(doc)
        else:
            print(f"⚠️  Empty or unreadable file ignored: {file_path.name}")

    # 2. Process PDF (If enabled)
    if enable_pdf and HAS_PYPDF:
        print(f"[Loader] Searching for PDFs...")
        pdf_files = list(docs_path.rglob("*.pdf"))
        for pdf_file in pdf_files:
            try:
                reader = PdfReader(str(pdf_file))
                text = "\n".join([page.extract_text() for page in reader.pages if page.extract_text()])
                if text.strip():
                    documents.append(Document(page_content=text, metadata={"source": str(pdf_file.name)}))
            except Exception as e:
                print(f"⚠️  Failed to read PDF {pdf_file.name}: {e}")
    
    return documents

# =========================================================
# Factories (Embeddings)
# =========================================================

def determine_device(runtime_cfg: Dict) -> str:
    """Resolves the device (CPU/CUDA) based on config and availability."""
    requested = runtime_cfg.get("device", "auto").lower()
    
    if requested == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    elif requested == "cuda":
        if torch.cuda.is_available():
            return "cuda"
        else:
            print("⚠️ CUDA requested but not available. Using CPU.")
            return "cpu"
    return "cpu"

def get_embedding_model(emb_cfg: Dict[str, Any], runtime_cfg: Dict[str, Any]):
    provider = emb_cfg.get("provider", "sentence-transformers").lower()
    model_name = emb_cfg.get("model", "nomic-embed-text")
    device = determine_device(runtime_cfg)
    
    print(f"[Config] Embedding Provider: {provider} | Model: {model_name} | Device: {device}")

    if provider == "ollama":
        return OllamaEmbeddings(model=model_name)
    elif provider == "sentence-transformers":
        model_kwargs = {"device": device, "trust_remote_code": True}
        return HuggingFaceEmbeddings(model_name=model_name, model_kwargs=model_kwargs)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

# =========================================================
# Main Pipeline
# =========================================================

def main():
    cfg = load_config()
    chunk_cfg = cfg["chunk"]
    paths_cfg = cfg["paths"]
    store_cfg = cfg["vector_store"]
    exp_cfg = cfg.get("experimental", {})
    runtime_cfg = cfg["runtime"]

    embed_dir = REPO_ROOT / paths_cfg["embeddings"]
    embed_dir.mkdir(parents=True, exist_ok=True)

    # 1. Robust Ingestion
    raw_docs = load_documents_robust(paths_cfg, exp_cfg)
    
    if not raw_docs:
        print("❌ No valid documents found. Check if files contain text.")
        return

    print(f"[Ingestion] {len(raw_docs)} documents loaded successfully.")

    # 2. Chunking
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_cfg.get("size", 500),
        chunk_overlap=chunk_cfg.get("overlap", 50),
        separators=["\n\n", "\n", " ", ""]
    )
    
    chunks = splitter.split_documents(raw_docs)
    print(f"[Chunking] Generated {len(chunks)} chunks.")

    # 3. Embeddings & Indexing
    try:
        embedding_model = get_embedding_model(cfg["embedding"], runtime_cfg)
        print("[Vector Store] Generating embeddings (this may take a while)...")
        vectorstore = FAISS.from_documents(chunks, embedding_model)
    except Exception as e:
        print(f"❌ Error generating embeddings. Verify if the model was pulled (ollama pull {cfg['embedding']['model']})")
        print(f"Error detail: {e}")
        return
    
    # 4. Persistence (Uses LangChain standard, saves index.faiss and index.pkl)
    index_file = store_cfg.get("index_file", "index.faiss")
    # LangChain saves as 'index.faiss' and 'index.pkl' based on the passed name
    # We will use only the folder name and let LangChain manage internal files
    vectorstore.save_local(str(embed_dir), index_name=index_file.replace(".faiss", ""))
    
    print(f"✅ Success! Vector store updated at: {embed_dir}")

if __name__ == "__main__":
    main()
