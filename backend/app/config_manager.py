import httpx
from pathlib import Path
from pydantic import BaseModel
from ruamel.yaml import YAML

BASE_DIR = Path(__file__).resolve().parents[2]
CONFIG_PATH = BASE_DIR / "config" / "pipeline.yaml"

# --- 1. Data Contract (Schema) ---
class ConfigUpdate(BaseModel):
    ollama_url: str
    llm_model: str
    embedding_provider: str
    embedding_model: str
    
    # Advanced fields (with safe defaults)
    temperature: float = 0.1
    num_ctx: int = 4096
    num_gpu: int = 99
    # batch_size for embeddings
    embedding_batch_size: int = 32

async def list_ollama_models(base_url: str):
    """ Lists available models from Ollama. """
    clean_url = base_url.rstrip("/")
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(f"{clean_url}/api/tags", timeout=5.0)
            resp.raise_for_status()
            data = resp.json()
            
            models_data = data.get("models", [])
            categorized = {"llms": [], "embeddings": []}
            embedding_families = ["bert", "nomic-bert", "clip"]
            
            for m in models_data:
                name = m["name"]
                family = m.get("details", {}).get("family", "").lower()
                if "embed" in name or family in embedding_families:
                    categorized["embeddings"].append(name)
                else:
                    categorized["llms"].append(name)
            return categorized
    except Exception as e:
        print(f"❌ Error connecting to Ollama ({base_url}): {e}")
        return {"llms": [], "embeddings": []}

def update_pipeline_yaml(cfg: ConfigUpdate):
    """ Updates the YAML with new parameters. """
    if not CONFIG_PATH.exists():
        raise FileNotFoundError("pipeline.yaml not found")

    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.indent(mapping=2, sequence=4, offset=2)
    yaml.width = 4096

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = yaml.load(f)

    # --- UPDATE LLM ---
    if 'llm' in data:
        llm = data['llm']
        llm['provider'] = 'ollama'
        llm['model'] = cfg.llm_model
        
        # Base URL (Insertion logic)
        if 'base_url' in llm:
            llm['base_url'] = cfg.ollama_url
        else:
            llm.insert(1, 'base_url', cfg.ollama_url)

        # Advanced Parameters
        llm['temperature'] = cfg.temperature
        llm['num_ctx'] = cfg.num_ctx
        llm['num_gpu'] = cfg.num_gpu

    # --- UPDATE EMBEDDING ---
    if 'embedding' in data:
        emb = data['embedding']
        emb['provider'] = cfg.embedding_provider
        emb['model'] = cfg.embedding_model
        emb['batch_size'] = cfg.embedding_batch_size
        
        if cfg.embedding_provider == 'ollama':
            if 'base_url' in emb:
                emb['base_url'] = cfg.ollama_url
            else:
                emb.insert(2, 'base_url', cfg.ollama_url)
            
            if 'trust_remote_code' in emb:
                del emb['trust_remote_code']
        else:
            if 'base_url' in emb:
                del emb['base_url']

    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        yaml.dump(data, f)
    
    return True