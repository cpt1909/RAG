from docx import Document
from docx.document import Document as DocumentObject
import PyPDF2
from dataclasses import dataclass
from typing import List, Dict, Any
import os

@dataclass
class ExtractResponse:
    filename: str | None = None
    filetype: str | None = None
    text: str | None = None
    page_text: List[Dict[str, Any]] | None = None

def extract_text(file: str) -> ExtractResponse:
    if not os.path.isfile(file):
        raise FileNotFoundError(f"File not found: {file}")

    _, ext = os.path.splitext(file)
    extension = ext.lower().lstrip(".")

    output: ExtractResponse = ExtractResponse(filename=file, filetype=extension)

    page_text: List[Dict[str, int]] = []

    if extension == "docx":
        doc: DocumentObject = Document(file)
        for idx, para in enumerate(doc.paragraphs):
            page_text.append({
                "text": para.text,
                "loc": idx + 1
            })

    elif extension == "txt":
        with open(file, "r") as f:

            file_text: str = f.read()

            for idx, text in enumerate(file_text.split("\n")):
                page_text.append({
                    "text": text,
                    "loc": idx + 1
                })
            
    elif extension == "pdf":
        with open(file, "rb") as f:
            pdf_reader = PyPDF2.PdfReader(f)

            for idx, page in enumerate(pdf_reader.pages):
                page_text.append({
                    "text": page.extract_text(),
                    "loc": idx + 1
                })
    else:
        raise Exception(f"Unsupported file type: {extension}")
    
    
    output.text = " ".join([p["text"] for p in page_text])
    output.page_text = page_text

    return output