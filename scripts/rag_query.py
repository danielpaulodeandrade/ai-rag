#!/usr/bin/env python3
"""
rag_query.py

Local-First RAG Query Script.
"Server-Safe" Version: Raises exceptions instead of killing the process with sys.exit().
"""

import sys
import json
import yaml
import faiss
import numpy as np
import logging
import time
from pathlib import Path

# Providers
from langchain_community.embeddings import OllamaEmbeddings
from langchain_huggingface import HuggingFaceEmbeddings

# =========================================================
# Logging & Config
# =========================================================

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("rag")

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "config" / "pipeline.yaml"

def load_config():
    if not CONFIG_PATH.exists():
        # Changed from sys.exit to raise
        raise FileNotFoundError(f"❌ pipeline.yaml not found at {CONFIG_PATH}")
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

# =========================================================
# Factories
# =========================================================

def get_embedding_client(emb_cfg):
    provider = emb_cfg.get("provider", "sentence-transformers").lower()
    model_name = emb_cfg.get("model", "nomic-embed-text")
    
    base_url = emb_cfg.get("base_url", "http://localhost:11434") 

    logger.info(f"🔌 Initializing Embeddings via: {provider} ({model_name})")

    if provider == "ollama":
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

# =========================================================
# Core Logic
# =========================================================

def load_resources(cfg):
    paths = cfg["paths"]
    embed_dir = REPO_ROOT / paths["embeddings"]
    
    index_path = embed_dir / cfg["vector_store"].get("index_file", "index.faiss")
    texts_path = embed_dir / cfg["vector_store"].get("texts_file", "texts.json")

    # Security check
    if not index_path.exists() or not texts_path.exists():
        error_msg = (
            f"❌ Index files not found at {embed_dir}
"
            f"   Expected: {index_path.name} and {texts_path.name}
"
            f"💡 TIP: Run 'python scripts/create_embeddings.py' to generate the database."
        )
        logger.error(error_msg)
        # Changed from sys.exit to raise (Critical for API not to crash silently)
        raise FileNotFoundError(error_msg)

    logger.info(f"📂 Loading index: {index_path.name}")
    index = faiss.read_index(str(index_path))

    logger.info(f"📂 Loading texts: {texts_path.name}")
    with open(texts_path, "r", encoding="utf-8") as f:
        texts_data = json.load(f)
        texts = [item["content"] for item in texts_data]
        sources = [item["source"] for item in texts_data]

    embedder = get_embedding_client(cfg["embedding"])

    return index, texts, sources, embedder

def retrieve(question, index, texts, sources, embedder, top_k=3):
    query_vec = embedder.embed_query(question)
    distances, ids = index.search(np.array([query_vec]), top_k)
    
    results = []
    for idx in ids[0]:
        if idx < len(texts) and idx >= 0:
            results.append({
                "content": texts[idx],
                "source": sources[idx]
            })
    return results

def query_llm(prompt, cfg):
    # Late import to avoid unnecessary weight if just importing
    from langchain_community.llms import Ollama
    
    llm_cfg = cfg["llm"]
    model_name = llm_cfg["model"]
    
    logger.info(f"🤖 Generating response with {model_name}...")
    
    try:
        llm = Ollama(
            model=model_name,
            temperature=llm_cfg.get("temperature", 0.1),
            base_url=llm_cfg.get("base_url", "http://localhost:11434")
        )
        return llm.invoke(prompt)
    except Exception as e:
        return f"Error connecting to Ollama: {e}"

# =========================================================
# Main (CLI Mode)
# =========================================================

def main():
    if len(sys.argv) < 2:
        print("⚠️  Usage: python scripts/rag_query.py \"Your question\"")
        sys.exit(1)

    question = sys.argv[1]
    
    # Start Global Timer
    start_total = time.time()
    
    try:
        cfg = load_config()
        # 1. SETUP
        t0 = time.time()
        index, texts, sources, embedder = load_resources(cfg)
        time_setup = time.time() - t0

        # 2. RETRIEVAL
        print("🔍 Searching...")
        t0 = time.time()
        contexts = retrieve(question, index, texts, sources, embedder, top_k=cfg["retrieval"].get("top_k", 3))
        time_retrieval = time.time() - t0

        if not contexts:
            print("❌ Nothing relevant found.")
            sys.exit(0)

        # 3. PROMPT & GENERATION
        context_text = "\n\n".join([f"--- Source: {c['source']} ---\n{c['content']}" for c in contexts])
        prompt = f"""You are a code and documentation expert. Use the context below.

Context:
{context_text}

Question: {question}
Answer:"""

        t0 = time.time()
        answer = query_llm(prompt, cfg)
        time_generation = time.time() - t0

        # End Global Timer
        time_total = time.time() - start_total

        # 4. Output
        print("\n" + "="*50)
        print(f"🗣️  RESPONSE:\n{answer}")
        print("="*50)
        
        print("\n📚 Sources:")
        seen = set()
        for c in contexts:
            if c['source'] not in seen:
                print(f" - {c['source']}")
                seen.add(c['source'])

        # 5. Performance Stats
        print("\n" + "-"*30)
        print(f"⏱️  PERFORMANCE (Model: {cfg['llm']['model']})")
        print(f"   ├─ 📂 Setup (Disk/RAM):  {time_setup:.2f}s")
        print(f"   ├─ 🔍 Search (FAISS):    {time_retrieval:.2f}s")
        print(f"   ├─ 🤖 Generation (LLM):  {time_generation:.2f}s")
        print(f"   └─ 🏁 TOTAL:             {time_total:.2f}s")
        print("-" * 30)
    
    except FileNotFoundError as e:
        print(str(e))
        sys.exit(1)

if __name__ == "__main__":
    main()
