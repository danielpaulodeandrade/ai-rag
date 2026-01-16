# Backend API — AI-RAG

This directory contains the **FastAPI** server that powers the AI-RAG Enterprise system. It provides a robust HTTP interface for the React frontend and other integrations.

---

## ⚡ Features

- **FastAPI:** High-performance, async Python web framework.
- **Stateful Memory:** Loads the FAISS index into RAM once (singleton pattern) for sub-millisecond retrieval.
- **Hot-Reload:** API endpoint to reload configuration and index without restarting the server.
- **Background Tasks:** Handles file uploads and ingestion triggers asynchronously.

---

## 🚀 Running the Server

From the project root:

```bash
python -m backend.app.main
```

The server will start at `http://localhost:8000`.

- **Swagger Documentation:** `http://localhost:8000/docs`
- **Redoc:** `http://localhost:8000/redoc`

---

## 📂 Structure

```text
backend/
├── app/
│   ├── main.py            # API Entrypoint & Routes
│   ├── service.py         # Business Logic (RAG Orchestrator)
│   ├── schemas.py         # Pydantic Models (Data Contracts)
│   ├── config_manager.py  # Configuration Management Logic
│   └── __init__.py
└── README.md              # This document
```
