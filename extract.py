from docx import Document
from docx.document import Document as DocumentObject
import PyPDF2
from typing import List
import os

def extract_text(file: str) -> str:
    if not os.path.isfile(file):
        raise FileNotFoundError(f"File not found: {file}")

    _, ext = os.path.splitext(file)
    extension = ext.lower().lstrip(".")

    if extension == "docx":
        doc: DocumentObject = Document(file)
        text_array: List[str] = []
        for t in doc.paragraphs:
            text_array.append(t.text)

        return "\n".join(text_array)

    elif extension == "txt":
        with open(file, "r") as f:
            return f.read()
            
    elif extension == "pdf":
        with open(file, "rb") as f:
            pdf_reader = PyPDF2.PdfReader(f)
            text_array: List[str] = [t.extract_text() for t in pdf_reader.pages]

        return "\n".join(text_array)

    else:
        raise ValueError(f"Unsupported file type: {extension}")