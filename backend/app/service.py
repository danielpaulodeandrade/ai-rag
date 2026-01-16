import sys
import time
from pathlib import Path

# Add project root to path to import 'scripts'
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.append(str(BASE_DIR))

# Import updated functions from the script
from scripts.rag_query import load_vectorstore, retrieve, query_llm, load_config

class RAGService:
    def __init__(self):
        self.cfg = None
        self.vectorstore = None
        self._is_loaded = False

    def initialize(self):
        """Loads everything into RAM (Cold Start)."""
        print("🔥 [RAG Service] Initializing resources in memory...")
        self.cfg = load_config()
        
        # Load FAISS Vector Store (LangChain format)
        self.vectorstore = load_vectorstore(self.cfg)
        self._is_loaded = True
        print("✅ [RAG Service] System ready and loaded.")

    def process_query(self, question: str, top_k: int = 3):
        if not self._is_loaded:
            raise RuntimeError("RAG Service has not been initialized!")

        start_time = time.time()

        # 1. Retrieval (CPU - Ultra fast since it's in RAM)
        # retrieve now returns a list of (Document, score) tuples
        results_tuples = retrieve(
            question, 
            self.vectorstore, 
            top_k=top_k
        )

        # 2. Format Context & Sources
        if not results_tuples:
            return {
                "answer": "I found no relevant information in the documents.",
                "sources": [],
                "time": time.time() - start_time
            }

        contexts_formatted = []
        context_text = ""
        
        for doc, score in results_tuples:
            src = doc.metadata.get("source", "unknown")
            content = doc.page_content
            
            contexts_formatted.append({
                "source": src,
                "content": content,
                "score": float(score) # Ensure it's serializable
            })
            
            context_text += f"\n--- Source: {src} (Score: {score:.2f}) ---\n{content}\n"

        # 3. Prompt Construction
        prompt = f"""You are an expert technical assistant.
Use ONLY the context below. If you don't know, say you don't know.

Context:
{context_text}

Question: {question}
Answer:"""

        # 4. LLM Generation (GPU - Ollama)
        answer = query_llm(prompt, self.cfg)

        total_time = time.time() - start_time

        return {
            "answer": answer,
            "sources": contexts_formatted,
            "time": total_time
        }

# Singleton instance
rag_service = RAGService()
