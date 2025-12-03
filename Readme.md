# Retrieval-Augmented Generation (Gemini + FAISS)

A lightweight Retrieval-Augmented Generation (RAG) system built using:

- Google Gemini (`gemini-embedding-001`, `gemini-2.5-flash-lite`)
- FAISS (Inner Product Index)
- Local document ingestion and chunking

This project allows you to upload documents, embed content, store them in a vector index, and retrieve relevant chunks to answer user queries.

---

## Features

- Extract text from:
  - PDF ( using `PyPDF2`)
  - DOCX (using `python-docx`)
  - TXT files
- Chunk documents into overlapping segments
- Generate embeddings using Google Gemini
- Build a FAISS **IndexFlatIP** similarity index
- Persist vector database locally (`db.pkl`)
- Query documents and generate context-aware answers using Gemini
- CLI-based workflow

---

## Project Structure
```
RAG/
├── main.py                   # CLI interface and database manager
├── RAG.py                    # Core RAG logic (ingestion, chunking, embedding, FAISS index, querying)
├── requirements.txt          # Python dependencies
├── test.py                   # Testing
```

---

## How It Works

### 1. Text Extraction
`RAG.py` extracts text from:
- PDF using `PyPDF2`
- DOCX using `python-docx`
- TXT using normal file reading

Unsupported formats raise:
ValueError("Unsupported file type: <ext>")


### 2. Chunking
Documents are split into overlapping chunks:

- Chunk size: 300 characters (default)
- Overlap: 100 characters (default)

This improves embedding quality and recall.

### 3. Embedding
Embeddings are generated via:

```
client.models.embed_content(
model="gemini-embedding-001",
contents=chunk
)
```

All embeddings are stored as vectors and used to build the index.

### 4. FAISS Index
The similarity index is:

faiss.IndexFlatIP(dimension)

- Inner product similarity  
- Stored as `<name>.index`

### 5. Querying
When a user submits a query:

1. The system embeds the query using Gemini  
2. Performs FAISS similarity search  
3. Retrieves top-3 matching document chunks  
4. Sends them to Gemini **gemini-2.5-flash-lite** for answer generation  

If no chunk exceeds the similarity threshold, it returns:

"No valid answers found ..."

---

## Installation

### Install dependencies

```
pip install -r requirements.txt
```

### Environment Setup

Add your Gemini API key:
```
API_KEY="your_gemini_api_key"
```

(Or place it in `.env`)

---

## Usage

Run:
```
python main.py
```

### Upload & Process a Document
- The document is extracted, chunked, embedded, indexed
- The title + index + chunks are stored inside `db.pkl`

### Query Documents
- Select a document from the stored list
- Enter a question
- System retrieves relevant chunks and generates an answer using Gemini

### Delete a Document
- Choose a document index
- Remove it from the local DB

---

## File Types Supported

- `.pdf`
- `.docx`
- `.txt`

Unsupported formats trigger:
ValueError("Unsupported file type: <ext>")

---

## Limitations

- Embedding and generation require active internet and valid API key
- Similarity cutoff (0.5) may need tuning based on your dataset

---

## Extending the Project

You may add:

- Web UI (FastAPI / Flask) (Build under progress)
- Semantic re-ranking
- Metadata storage
- Multi-document combined querying
- Response caching
- Custom chunking strategies (sentence-based, token-based)

---

## License

This project is open for modification and personal or academic use.