from pydantic import BaseModel
from typing import List, Optional


class IngestRequest(BaseModel):
    pdf_path: str
    lang: str = "hin+eng"


class SearchResult(BaseModel):
    doc_id: str
    title: str
    score: float
    tags: List[str]
    summary: Optional[str] = None


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
