# Indic Document Catalog

A local-first open-source stack to catalog and search PDFs written in Indic languages.

## What this repository sets up

1. **OCR for Indic PDFs** using `ocrmypdf` + `tesseract` language packs.
2. **Document librarian** that extracts text, generates tags/metadata using an open-source LLM, and creates vector embeddings.
3. **Neo4j graph database** to store document metadata, tags, entities, and relationships.
4. **Search UI** (Streamlit) to find documents by keyword and semantic similarity.

---

## Architecture

- `ingest/ocr_pipeline.py` → Runs OCR and text extraction.
- `backend/app/librarian.py` → Tagging + metadata generation + embeddings.
- `backend/app/graph_store.py` → Writes graph records to Neo4j.
- `backend/app/main.py` → FastAPI endpoints for ingest/search.
- `frontend/app.py` → Streamlit UI.

---

## Quickstart

### 1) Prerequisites

- Python 3.11+
- Docker + Docker Compose
- Tesseract OCR + Indic language packs
- (Optional but recommended) Ollama running an open-source model with Indic support

Install OCR dependencies (Ubuntu):

```bash
sudo apt update
sudo apt install -y tesseract-ocr ocrmypdf poppler-utils \
  tesseract-ocr-hin tesseract-ocr-ben tesseract-ocr-mar tesseract-ocr-tam \
  tesseract-ocr-tel tesseract-ocr-mal tesseract-ocr-guj tesseract-ocr-kan \
  tesseract-ocr-pan
```

### 2) Start Neo4j

```bash
docker compose up -d neo4j
```

Neo4j Browser: http://localhost:7474

### 3) Create Python env and install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4) Configure environment

Copy and edit:

```bash
cp .env.example .env
```

### 5) Run API

```bash
uvicorn backend.app.main:app --reload --port 8000
```

### 6) Run UI

```bash
streamlit run frontend/app.py --server.port 8501
```

---

## API examples

Ingest a PDF:

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"pdf_path":"/absolute/path/to/file.pdf","lang":"hin+eng"}'
```

Search:

```bash
curl "http://localhost:8000/search?q=land records&top_k=5"
```

---

## Notes on Indic LLM

The code is model-agnostic. By default it uses Hugging Face text generation pipeline.
Set `LLM_MODEL_NAME` in `.env` to an open-source model you prefer for Indic text tagging.

Suggested starting points:
- `Qwen/Qwen2.5-7B-Instruct` (good multilingual baseline)
- Any AI4Bharat/Sarvam open model available in your environment

---

## Next improvements

- Add language-specific prompt templates
- Add transliteration-aware search
- Add OCR confidence-based reprocessing
- Add document versioning and duplicate detection
