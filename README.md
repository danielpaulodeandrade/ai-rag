# AI-RAG Enterprise (Local-First)

A high-performance, **local-first Retrieval-Augmented Generation (RAG)** platform designed for Enterprise Knowledge Management on consumer hardware.

It eliminates cloud dependencies by orchestrating **FAISS**, **SentenceTransformers** (CPU), and **Ollama** (GPU), now featuring a complete **Full Stack** architecture (FastAPI + React).

---

## ⚡ Key Features

- **100% Local:** No OpenAI, Pinecone, or cloud API keys required.
- **Hardware Optimized:**
  - **Embeddings** run on **CPU** (via `sentence-transformers`) to save VRAM.
  - **LLM** runs on **GPU** (via Ollama).
  - Validated on **GTX 1050 Ti (4GB VRAM)** with < 10s latency.
- **Full Stack Experience:**
  - **Frontend:** Modern React + Vite chat interface.
  - **Backend:** Robust FastAPI server with "Hot-Reload" memory management.
  - **CLI:** Quick terminal tools for admin tasks.
- **Knowledge Management:**
  - Save valid answers back to the knowledge base (Learning Loop).
  - Configurable via `pipeline.yaml` or UI.

---

## 🛠️ Tech Stack

| Component        | Technology                    | Role                                |
| :--------------- | :---------------------------- | :---------------------------------- |
| **Frontend**     | React, Vite, TailwindCSS      | Chat UI & Admin Dashboard           |
| **Backend**      | FastAPI (Python)              | API, Orchestration, Memory State    |
| **LLM Runtime**  | [Ollama](https://ollama.com/) | Hosts the generation model (GPU)    |
| **Embeddings**   | `sentence-transformers`       | Runs `nomic-embed-text-v1.5` on CPU |
| **Vector Store** | FAISS (CPU)                   | Fast similarity search              |
| **Config**       | YAML                          | Centralized configuration           |

---

## 🚀 Installation & Usage

### 1. Prerequisites

- Python 3.10+
- Node.js 18+
- [Ollama](https://ollama.com/) installed and running.

### 2. Setup (First Time)

```bash
# 1. Install Python Backend dependencies
pip install -r requirements.txt

# 2. Install Frontend dependencies
cd frontend
npm install
cd ..

# 3. Pull the LLM (Required)
ollama pull qwen2.5-coder:1.5b
ollama pull nomic-embed-text
```

### 3. Running the System

You need two terminals:

**Terminal 1: Backend API**
```bash
python -m backend.app.main
```
_API runs at: http://localhost:8000_

**Terminal 2: Frontend UI**
```bash
cd frontend
npm run dev
```
_UI runs at: http://localhost:5173_

---

## 📖 CLI Usage (Admin/Dev)

The CLI is useful for headless server management or quick tests.

```bash
# 1. Ingestion (Index new documents)
python cli/rag.py index

# 2. Quick Test Query
python cli/rag.py query "How do I configure the policy?"

# 3. System Info
python cli/rag.py info
```

---

## ⚙️ Configuration

The pipeline is controlled by a single source of truth:

`config/pipeline.yaml`

Example configuration:

```yaml
llm:
  provider: ollama
  model: qwen2.5-coder:1.5b
  temperature: 0.1

embedding:
  provider: sentence-transformers
  model: nomic-embed-text
```

---

## 📂 Project Structure

```
ai-rag/
├── backend/            # FastAPI Server
├── frontend/           # React Application
├── cli/                # Command Line Tools
├── scripts/            # Core RAG Logic (Ingestion/Query)
├── config/             # Configuration Files
└── rag_data/           # Data Storage
    ├── docs/           # Place your .txt, .md, .pdf here
    └── embeddings/     # Generated FAISS index
```