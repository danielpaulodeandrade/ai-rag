# Scripts — Core RAG Pipeline

This directory contains the **engine room** of the `ai-rag` project. It implements the core logic for ingestion and retrieval.

These scripts are **shared** by both the CLI and the Backend API, ensuring consistent behavior across all interfaces.

---

## ⚡ Architecture

These scripts are engineered for **robustness** and **performance**:

1.  **`create_embeddings.py` (Ingestion)**:
    - Scans `rag_data/docs` for text and PDFs.
    - Chunks text using LangChain's recursive splitter.
    - Generates embeddings (CPU-optimized or Ollama).
    - Saves the **FAISS Index** and **Metadata JSON** to `rag_data/embeddings`.

2.  **`rag_query.py` (Inference)**:
    - Loads the FAISS index into memory.
    - Performs semantic search (Retrieval).
    - Constructs the prompt.
    - Calls the LLM (Ollama) for the final answer.
    - *Note:* The backend imports functions from this script to avoid spawning subprocesses for every request.

---

## 📂 Structure

```text
scripts/
├── create_embeddings.py   # The "Ingestion Engine"
├── rag_query.py           # The "Inference Engine" (Logic Library)
└── README.md              # This document
```