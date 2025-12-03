from docx import Document
from docx.document import Document as DocumentObject
import PyPDF2
import os
from typing import List, Tuple
from faiss import IndexFlatIP
from google import genai
from dotenv import load_dotenv
import faiss
import numpy as np
from numpy.typing import NDArray
import httpx

load_dotenv()

abspath = lambda filename : str(os.path.join(os.path.abspath(os.path.dirname(__file__)), filename))

def process_document(filename: str) -> Tuple[IndexFlatIP, List[str]]:
    print(f"Processing {filename}...")

    filename = abspath(filename)

    print("(1/4) Extracting data...")
    text = extract_text(filename)

    print("(2/4) Chunking...")
    chunks = chunker(text)

    print("(3/4) Generating vectors...")
    embeddings = generate_embeddings(chunks)
    embeddings = np.array(embeddings)

    print("(4/4) Indexing...")
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings.astype('float32'))

    print("Successfully Generated Document Vectors...")
    return index, chunks

def query_response(query, index, chunks):
    embeddings: List = generate_embeddings([query])
    embeddings: NDArray = np.array(embeddings).reshape(1, -1).astype('float32')
    scores, idx = index.search(embeddings, 3)
    client = genai.Client(
        api_key=os.getenv("API_KEY"),
    )

    context: str = "\n".join([chunks[j] for i, j in enumerate(idx[0]) if scores[0][i] > 0.5])

    if context:
        response = client.models.generate_content(
            model = "gemini-2.5-flash-lite",
            contents = f"Context: {context}\n\nQuestion: {query}\n\nAnswer based on the context:",
            config = {
                "system_instruction": f"You are answering questions about a document",
            }
        )

        return response.text
    return "No valid answers found ..."

# EXTRACT TEXT FROM GIVEN DOCUMENT

def extract_text(filename: str) -> str:
    if not os.path.isfile(filename):
        raise FileNotFoundError(f"File not found: {filename}")

    _, ext = os.path.splitext(filename)
    extension = ext.lower().lstrip(".")

    if extension == "docx":
        doc: DocumentObject = Document(filename)
        text_array: List[str] = []
        for t in doc.paragraphs:
            text_array.append(t.text)

        return "\n".join(text_array)

    elif extension == "txt":
        with open(filename, "r") as f:
            return f.read()

    elif extension == "pdf":
        with open(filename, "rb") as f:
            pdf_reader = PyPDF2.PdfReader(f)
            text_array: List[str] = [t.extract_text() for t in pdf_reader.pages]

        return "\n".join(text_array)

    else:
        raise ValueError(f"Unsupported file type: {extension}")


# SPLIT TEXT INTO CHUNKS

CHUNK_SIZE: int = 300
OVERLAP: int = 100
def chunker(text: str) -> List[str]:
    chunks = []
    for start in range(0, len(text), CHUNK_SIZE - OVERLAP):
        chunk_text = text[start : start + CHUNK_SIZE]
        chunks.append(chunk_text)
    return chunks


# CONVERT EACH CHUNK TEXT TO VECTOR EMBEDDINGS

def generate_embeddings(chunks) -> List[List[float]]:
    client = genai.Client(
        api_key=os.environ['API_KEY']
    )

    embeddings = []
    for chunk in chunks:

        result = client.models.embed_content(
            model="gemini-embedding-001",
            contents=chunk
        )

        embeddings.append(result.embeddings[0].values)

    return embeddings



def create_index(embeddings: List[List[float]], name: str):
    embeddings = np.array(embeddings)
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings.astype('float32'))

    faiss.write_index(index, f"{name}.index")