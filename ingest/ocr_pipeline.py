from pathlib import Path
import subprocess
from pypdf import PdfReader


def run_ocr(input_pdf: str, output_pdf: str, lang: str = "hin+eng") -> str:
    Path(output_pdf).parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ocrmypdf",
        "--force-ocr",
        "-l",
        lang,
        input_pdf,
        output_pdf,
    ]
    subprocess.run(cmd, check=True)
    return output_pdf


def extract_text_from_pdf(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    chunks = []
    for page in reader.pages:
        chunks.append(page.extract_text() or "")
    return "\n".join(chunks).strip()
