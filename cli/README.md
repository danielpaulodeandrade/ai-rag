# CLI — AI-RAG Admin Tools

This directory contains the **official command-line interface (CLI)** for the `ai-rag` project.

It is built with **Typer** and **Rich** to provide a polished, user-friendly experience for administrators and developers.

---

## 🎯 Purpose

The CLI exists to:

- **Orchestrate the RAG Lifecycle:** Manage ingestion (indexing) manually.
- **Debug:** Test queries directly against the core logic without the API layer.
- **Inspect:** Verify configuration paths and system status.

It delegates the heavy lifting to the `scripts/` directory, ensuring consistency with the Backend.

---

## 🚀 Usage

From the repository root:

### 1. System Info

Check current configuration and paths.

```bash
python cli/rag.py info
```

### 2. Ingestion (Index)

Triggers the `scripts/create_embeddings.py` pipeline to scan `rag_data/docs` and rebuild the FAISS index.

```bash
python cli/rag.py index
```

### 3. Query (Debug)

Triggers the `scripts/rag_query.py` pipeline to perform a hybrid search and generate an answer directly in the terminal.

```bash
python cli/rag.py query "How do I configure the refund policy?"
```