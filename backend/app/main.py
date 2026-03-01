from pathlib import Path
from fastapi import FastAPI, HTTPException
from sentence_transformers import SentenceTransformer

from .config import DATA_DIR, EMBEDDING_MODEL
from .schemas import IngestRequest, SearchResponse, SearchResult
from .librarian import Librarian, cosine_similarity
from .graph_store import GraphStore
from ingest.ocr_pipeline import run_ocr, extract_text_from_pdf


app = FastAPI(title="Indic Document Catalog API")
store = GraphStore()
librarian = Librarian()
embedder = SentenceTransformer(EMBEDDING_MODEL)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ingest")
def ingest(req: IngestRequest):
    input_pdf = Path(req.pdf_path)
    if not input_pdf.exists():
        raise HTTPException(status_code=404, detail="PDF not found")

    ocr_dir = Path(DATA_DIR) / "processed"
    ocr_pdf = ocr_dir / f"{input_pdf.stem}.ocr.pdf"

    run_ocr(str(input_pdf), str(ocr_pdf), lang=req.lang)
    text = extract_text_from_pdf(str(ocr_pdf))
    if not text:
        raise HTTPException(status_code=400, detail="No text extracted after OCR")

    metadata = librarian.build_metadata(text=text, source_path=str(input_pdf))
    store.upsert_document(metadata)

    return {"status": "indexed", "doc_id": metadata["doc_id"], "title": metadata["title"]}


@app.get("/search", response_model=SearchResponse)
def search(q: str, top_k: int = 5):
    q_vec = embedder.encode(q).tolist()
    docs = store.get_all_documents()

    scored = []
    for d in docs:
        emb = d.get("embedding") or []
        score = cosine_similarity(q_vec, emb) if emb else 0.0
        scored.append(
            SearchResult(
                doc_id=d["doc_id"],
                title=d.get("title") or "Untitled",
                score=float(score),
                tags=d.get("tags") or [],
                summary=d.get("summary"),
            )
        )

    ranked = sorted(scored, key=lambda x: x.score, reverse=True)[:top_k]
    return SearchResponse(query=q, results=ranked)
