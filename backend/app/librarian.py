import uuid
from transformers import pipeline
from sentence_transformers import SentenceTransformer
from .config import EMBEDDING_MODEL, LLM_MODEL_NAME


class Librarian:
    def __init__(self):
        self.embedder = SentenceTransformer(EMBEDDING_MODEL)
        self.generator = pipeline("text-generation", model=LLM_MODEL_NAME)

    def build_metadata(self, text: str, source_path: str) -> dict:
        snippet = text[:3000]
        prompt = (
            "You are a document catalog assistant for Indic-language documents. "
            "Return JSON with keys: title, summary, language, tags (list of 5-12 concise tags).\n\n"
            f"Document text:\n{snippet}"
        )
        output = self.generator(prompt, max_new_tokens=220, do_sample=False)[0]["generated_text"]

        # Lightweight fallback parser; replace with strict JSON parser in production.
        title = source_path.split("/")[-1]
        summary = output[-800:]
        tags = ["indic", "document", "ocr"]

        embedding = self.embedder.encode(text[:8000]).tolist()

        return {
            "doc_id": str(uuid.uuid4()),
            "title": title,
            "path": source_path,
            "language": "unknown",
            "summary": summary,
            "tags": tags,
            "embedding": embedding,
        }


def cosine_similarity(a, b):
    num = sum(x * y for x, y in zip(a, b))
    den_a = sum(x * x for x in a) ** 0.5
    den_b = sum(y * y for y in b) ** 0.5
    if den_a == 0 or den_b == 0:
        return 0.0
    return num / (den_a * den_b)
