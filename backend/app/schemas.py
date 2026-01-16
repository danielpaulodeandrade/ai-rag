from pydantic import BaseModel
from typing import List, Optional

class QueryRequest(BaseModel):
    question: str
    top_k: Optional[int] = 3

class SourceDoc(BaseModel):
    source: str
    content: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceDoc]
    processing_time: float