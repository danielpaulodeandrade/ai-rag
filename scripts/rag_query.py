#!/usr/bin/env python3
"""
rag_query.py

Local-First RAG Query Script with Time Telemetry.
Updated to use LangChain FAISS and modern Ollama.
"""
import sys
import os
import yaml
import logging
import time
import torch
from pathlib import Path
from dotenv import load_dotenv

# =========================================================
# Providers
# =========================================================
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# =========================================================
# Logging & Config
# =========================================================
load_dotenv()
logging.basicConfig(level=logging.ERROR, format="%(message)s") # Less verbose by default
logger = logging.getLogger("rag")

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "config" / "pipeline.yaml"

def load_config():
    if not CONFIG_PATH.exists():
        # Raise instead of exit to be API-friendly
        raise FileNotFoundError(f"❌ pipeline.yaml not found at {CONFIG_PATH}")
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

# =========================================================
# Factories
# =========================================================

def determine_device(runtime_cfg):
    requested = runtime_cfg.get("device", "auto").lower()
    if requested == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    elif requested == "cuda":
        return "cuda" if torch.cuda.is_available() else "cpu"
    return "cpu"

def get_embedding_client(emb_cfg, runtime_cfg):
    provider = emb_cfg.get("provider", "sentence-transformers").lower()
    model_name = emb_cfg.get("model", "nomic-embed-text")
    device = determine_device(runtime_cfg)

    # print(f"🔌 Embeddings: {provider} ({model_name}) | Device: {device}")

    if provider == "ollama":
        return OllamaEmbeddings(model=model_name)
    elif provider == "sentence-transformers":
        return HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={"device": device, "trust_remote_code": True}
        )
    else:
        raise ValueError(f"Unsupported provider: {provider}")

# =========================================================
# Core Logic
# =========================================================

def load_vectorstore(cfg):
    paths = cfg["paths"]
    embed_dir = REPO_ROOT / paths["embeddings"]
    index_name = cfg["vector_store"].get("index_file", "index.faiss").replace(".faiss", "")
    
    # Checks if LangChain files exist
    if not (embed_dir / f"{index_name}.faiss").exists():
        raise FileNotFoundError(f"❌ Index not found at {embed_dir}. Run 'python cli/rag.py index' first.")

    # print(f"📂 Loading Vector Store from: {embed_dir}")
    
    embedder = get_embedding_client(cfg["embedding"], cfg["runtime"])
    
    # allow_dangerous_deserialization is required to load local pickles
    vectorstore = FAISS.load_local(
        str(embed_dir), 
        embedder, 
        index_name=index_name,
        allow_dangerous_deserialization=True
    )
    
    return vectorstore

def retrieve(question, vectorstore, top_k=3):
    """
    Returns a list of tuples: (Document, score)
    """
    results = vectorstore.similarity_search_with_score(question, k=top_k)
    return results

def query_llm(prompt, cfg):
    llm_cfg = cfg["llm"]
    model_name = llm_cfg["model"]
    base_url = (os.getenv("OLLAMA_HOST") or "http://localhost:11434")

    # print(f"🤖 Generating response with {model_name}...")

    try:
        llm = ChatOllama(
            model=model_name,
            temperature=llm_cfg.get("temperature", 0.1),
            base_url=base_url,
            num_ctx=llm_cfg.get("num_ctx", 2048)
        )
        response = llm.invoke(prompt)
        return response.content
    except Exception as e:
        return f"Error connecting to Ollama: {e}"

# =========================================================
# Main
# =========================================================

def main():
    if len(sys.argv) < 2:
        print("⚠️  Usage: python scripts/rag_query.py \"Your question\"")
        sys.exit(1)

    question = sys.argv[1]
    
    start_total = time.time()
    try:
        cfg = load_config()

        # 1. SETUP
        t0 = time.time()
        vectorstore = load_vectorstore(cfg)
        time_setup = time.time() - t0

        # 2. RETRIEVAL
        print("🔍 Searching for relevant contexts...")
        t0 = time.time()
        results = retrieve(question, vectorstore, top_k=cfg["retrieval"].get("top_k", 3))
        time_retrieval = time.time() - t0

        if not results:
            print("❌ Nothing relevant found.")
            sys.exit(0)

        # 3. PROMPT & GENERATION
        context_text = ""
        sources = set()
        
        for doc, score in results:
            src = doc.metadata.get("source", "unknown")
            sources.add(src)
            context_text += f"\n--- Source: {src} (Score: {score:.2f}) ---\n{doc.page_content}\n"

        prompt = f"""You are a precise technical assistant. Answer the question based EXCLUSIVELY on the provided context.
If the answer is not in the context, say you don't know.

Context:
{context_text}

Question: {question}
Answer:"""

        t0 = time.time()
        answer = query_llm(prompt, cfg)
        time_generation = time.time() - t0

        time_total = time.time() - start_total

        # 4. Output
        print("\n" + "="*50)
        print(f"🗣️  RESPONSE:\n{answer}")
        print("="*50)
        
        print("\n📚 Sources Used:")
        for src in sources:
            print(f" - {src}")

        # 5. Stats
        print("\n" + "-"*30)
        print(f"⏱️  PERFORMANCE")
        print(f"   ├─ 📂 Setup:     {time_setup:.2f}s")
        print(f"   ├─ 🔍 Search:    {time_retrieval:.2f}s")
        print(f"   ├─ 🤖 Generation:{time_generation:.2f}s")
        print(f"   └─ 🏁 TOTAL:     {time_total:.2f}s")
        print("-" * 30)
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
