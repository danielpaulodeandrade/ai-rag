# AI-RAG (Local-First)

A high-performance, **local-first Retrieval-Augmented Generation (RAG)** platform designed to run efficient coding assistants on consumer hardware (e.g., GTX 1050 Ti).

It eliminates cloud dependencies by orchestrating **FAISS**, **SentenceTransformers** (CPU), and **Ollama** (GPU).

---

## ⚡ Key Features

- **100% Local:** No OpenAI, Pinecone, or cloud API keys required.
- **Hardware Optimized:**
  - **Embeddings** run on **CPU** (via `sentence-transformers`) to save VRAM.
  - **LLM** runs on **GPU** (via Ollama).
  - Validated on **GTX 1050 Ti (4GB VRAM)** with < 10s latency.
- **Code Specialist:** Configured by default with `qwen2.5-coder:3b` for high-precision technical answers.
- **Hybrid Search:** Uses `nomic-embed-text-v1.5` for state-of-the-art semantic retrieval.

---

## 🛠️ Tech Stack

| Component        | Technology                    | Role                                |
| :--------------- | :---------------------------- | :---------------------------------- |
| **LLM Runtime**  | [Ollama](https://ollama.com/) | Hosts the generation model (GPU)    |
| **Model**        | `qwen2.5-coder:3b`            | The "Brain" (Coding & Logic)        |
| **Embeddings**   | `sentence-transformers`       | Runs `nomic-embed-text-v1.5` on CPU |
| **Vector Store** | FAISS (CPU)                   | Fast similarity search              |
| **CLI**          | Typer + Rich                  | User interface                      |
| **Config**       | YAML                          | Centralized configuration           |

---

## 🚀 Installation

### 1. Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/) installed and running.
- **Git** (for cloning).

### 2. Setup Project

```bash
# Install Python dependencies
pip install -r requirements.txt

```

### 3. Pull the LLM

Since embeddings run via Python libraries, you only need to pull the generation model in Ollama:

```bash
ollama pull qwen2.5-coder:3b

```

---

## 📖 Usage

This project includes a polished CLI to manage the pipeline.

### 1. Ingestion (Indexing)

Reads text/markdown/PDF files from `conteudo-rag/docs`, chunks them, and creates the FAISS index.

```bash
python cli/rag.py index

```

_Run this whenever you add new documents._

### 2. Query (Ask Question)

Performs semantic search and generates an answer using the local LLM.

```bash
python cli/rag.py query "How do I configure the refund policy?"

```

### 3. System Info

Checks paths and configuration status.

```bash
python cli/rag.py info

```

---

## ⚙️ Configuration

The pipeline is controlled by a single source of truth:

`conteudo-rag/config/pipeline.yaml`

Example configuration (optimized for 4GB VRAM):

```yaml
llm:
  provider: ollama
  model: qwen2.5-coder:3b
  temperature: 0.1

embedding:
  provider: sentence-transformers
  model: nomic-ai/nomic-embed-text-v1.5
  trust_remote_code: true
```

---

## 📂 Project Structure

```
ai-rag/
├── cli/
│   ├── __init__.py
│   ├── rag.py              # CLI Entrypoint (Typer)
│   └── README.md           # Info about CLI
├── config/
│   └── pipeline.yaml    # Main Configuration
├── scripts/
│   ├── create_embeddings.py # Ingestion Engine (CPU optimized)
│   └── rag_query.py         # Retrieval & Generation Engine
├── rag_data/
│   ├── config/
│   │   └── pipeline.yaml    # Main Configuration
│   ├── docs/                # Place your .txt, .md, .pdf here
│   └── embeddings/          # Generated FAISS index (Gitignored)
├── requirements.txt
├── requirements.txt
└── README.md

```

---

## 📈 Performance Benchmarks

**Hardware:** i5-8400 / 64GB RAM / GTX 1050 Ti (4GB)

| Operation                 | Time (Avg) |
| ------------------------- | ---------- |
| **Vector Search (FAISS)** | ~0.1s      |
| **LLM Generation**        | ~3s - 10s  |
| **Total Response**        | **< 15s**  |

---

## 📄 License

MIT

```

### O que mudou?
1.  **Benchmarks:** Adicionei a tabela de performance baseada nos seus testes (mostrando que é rápido).
2.  **Modelo Correto:** Removeu DeepSeek/Llama, oficializou o `qwen2.5-coder:3b`.
3.  **Arquitetura Híbrida:** Deixei claro que Embeddings rodam na CPU e LLM na GPU (isso é o diferencial técnico do seu setup).
4.  **Comandos:** Agora aponta apenas para o CLI (`cli/rag.py`), que é a forma correta de usar.

```
