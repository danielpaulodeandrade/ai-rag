# Scripts — Core RAG Pipeline

This directory contains the **engine room** of the `ai-rag` project. It implements a **hardware-optimized, local-first** Retrieval-Augmented Generation pipeline.

These scripts represent the **Single Source of Truth** for how data is ingested and how answers are generated.

---

## ⚡ Hybrid Architecture

Unlike standard RAG implementations, these scripts are engineered to maximize performance on consumer hardware (e.g., GTX 1050 Ti with 4GB VRAM) by splitting the workload:

1.  **CPU (RAM):** Handles **Embeddings & Vector Search**.
    - Uses `sentence-transformers` + `faiss-cpu`.
    - Prevents VRAM saturation during retrieval.
2.  **GPU (VRAM):** Handles **LLM Generation**.
    - Uses `ollama` (e.g., Qwen-Coder).
    - Dedicated entirely to token generation.

---

## 📂 Structure

```text
scripts/
├── create_embeddings.py   # The "Ingestion Engine" (CPU)
├── rag_query.py           # The "Inference Engine" (Hybrid)
└── README.md              # This document

```

---

## 📜 Script Responsibilities

### 1. `create_embeddings.py` (Ingestion)

**Role:** Offline processing of the knowledge base.

- **Robust Loading:** Scans `conteudo-rag/docs` handling encoding issues (UTF-8/Latin-1) automatically.
- **Chunking:** Uses `RecursiveCharacterTextSplitter` based on `pipeline.yaml` settings.
- **CPU Embeddings:** Generates vectors using `sentence-transformers` (requires `einops` for Nomic models).
- **Safe Persistence:** Saves the FAISS index + a strictly typed JSON metadata file (`texts.json`). **No unsafe pickles.**

**Usage:**

```bash
python scripts/create_embeddings.py

```

---

### 2. `rag_query.py` (Retrieval & Generation)

**Role:** Real-time semantic search and answer generation.

- **Performance Telemetry:** Measures Setup, Retrieval, and Generation times separately.
- **Hybrid Execution:**
- Loads FAISS index into RAM.
- Calculates query vector on CPU.
- Sends prompt to Ollama (GPU).

- **Configuration Driven:** Loads model names and parameters dynamically from `pipeline.yaml`.

**Usage:**

```bash
python scripts/rag_query.py "Your question here"

```

---

## 🔗 Relationship with CLI

The `cli/` directory is the **User Interface**.
The `scripts/` directory is the **Business Logic**.

When you run `rag query ...`, the CLI spawns these scripts as isolated subprocesses. This ensures that the heavy lifting (loading huge libraries like Torch/FAISS) happens only when necessary and in a clean environment.

---

## ⚙️ Configuration

All scripts enforce the configuration defined in:
`conteudo-rag/config/pipeline.yaml`

Hardcoded values (model names, chunk sizes, paths) are strictly forbidden in python files.

---

## 🚫 Anti-Patterns (What NOT to do)

- **Do not** import `cli` modules here. The dependency flow is `cli -> scripts`.
- **Do not** hardcode API keys or cloud endpoints. This is a local-first architecture.
- **Do not** use `pickle` for storing metadata. Use JSON for readability and security.

---

## ✅ Status

- **Retrieval:** Optimized (FAISS/CPU) - ~0.1s
- **Generation:** Optimized (Ollama/GPU) - ~3s to 10s
- **Telemetry:** Active
- **PDF Support:** Optional (via config)

---
