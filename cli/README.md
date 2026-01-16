# CLI — ai-rag

This directory contains the **official command-line interface (CLI)** for the `ai-rag` project.

It is built with **Typer** and **Rich** to provide a polished, user-friendly experience while remaining a **thin orchestrator** over the core pipeline defined in `scripts/`.

---

## 🎯 Purpose

The CLI exists to:

- **Orchestrate the RAG Lifecycle:** Manage both ingestion (indexing) and retrieval (querying) from a single tool.
- **Ensure Isolation:** Executes core scripts as subprocesses to ensure clean environment handling.
- **Improve UX:** Provide formatted output, progress indicators, and clear error messaging using `Rich`.

It is **not** responsible for business logic. It simply parses arguments and calls the appropriate engine in `scripts/`.

---

## 🧠 Design Philosophy

- **Command-Based:** Uses subcommands (`index`, `query`, `info`) rather than flags.
- **Delegation:** The CLI never imports heavy libraries (like `torch` or `faiss`) directly. It delegates execution to `scripts/`.
- **User-Centric:** Focuses on readability and ease of use.

---

## 📂 Structure

```text
cli/
├── rag.py        # Main Typer application & entrypoint
├── __init__.py
└── README.md     # This document

```

---

## 🚀 Usage

From the repository root, use the `rag.py` entrypoint.

### 1. System Info

Check current configuration and paths.

```bash
python cli/rag.py info

```

### 2. Ingestion (Index)

Triggers the `scripts/create_embeddings.py` pipeline to scan docs and rebuild the FAISS index.

```bash
python cli/rag.py index

```

### 3. Query (Ask)

Triggers the `scripts/rag_query.py` pipeline to perform a hybrid search and generate an answer.

```bash
python cli/rag.py query "How do I configure the refund policy?"

```

**Options:**

- `--debug / -d`: Shows technical details about the execution path.

---

## 🔗 Relationship with Core Pipeline

| Layer         | Component                      | Responsibility                              |
| ------------- | ------------------------------ | ------------------------------------------- |
| **Interface** | `cli/rag.py`                   | UI, Argument Parsing, Orchestration         |
| **Ingestion** | `scripts/create_embeddings.py` | Chunking, CPU Embeddings, Vector Storage    |
| **Inference** | `scripts/rag_query.py`         | Retrieval, Context Assembly, GPU Generation |
| **Config**    | `pipeline.yaml`                | Single Source of Truth                      |

---

## 🚧 What This CLI is **Not**

- **Not a Monolith:** It does not contain the RAG logic itself.
- **Not an API:** It is for human interaction. For machine interaction, use the `backend-rag/` (planned).
- **Not for Configuration:** It reads `pipeline.yaml`, it does not modify it.

---

## ✅ Canonical Rule

> **The CLI is the conductor, not the orchestra.**
> It waves the baton, but `scripts/` plays the music.

---
