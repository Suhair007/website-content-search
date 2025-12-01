# Project Crawl Backend

A FastAPI-based web scraper and embedding pipeline that:
1. **Extracts** content blocks from webpages (removes boilerplate, combines headings with paragraphs)
2. **Chunks** content into ≤500-token pieces using `sentence-transformers/all-MiniLM-L6-v2` tokenizer
3. **Embeds** chunks with sentence-transformers (384-dimensional vectors)
4. **Stores** embeddings + metadata in Pinecone vector DB for semantic search

---

## Directory Structure

```
backend/
├── main.py              # FastAPI app and endpoints
├── extractor.py         # HTML parsing and content block extraction
├── chunker.py           # Tokenization and chunking logic
├── embedding.py         # Sentence-transformers embedding and Pinecone storage
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

---

## Environment Setup

### 1. Fill in your Pinecone credentials in `.env`

```bash
# .env
PINECONE_API_KEY=your-actual-api-key
PINECONE_INDEX_NAME=your-index-name
PINECONE_ENVIRONMENT= # your region (e.g., us-west-1, eu-west-1)
```

### 3. Create Pinecone index (if not already created)

- Go to [Pinecone console](https://console.pinecone.io)
- Create a new index with:
  - **Name**: same as `PINECONE_INDEX_NAME` in `.env`
  - **Dimension**: `384`
  - **Metric**: `cosine`
  - **Region**: same as `PINECONE_ENVIRONMENT` in `.env`

---

## Installation

### Prerequisites
- Python 3.9+
- pip

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Backend

### Start the FastAPI server

```bash
uvicorn main:app --reload --port 8000
```

- Server runs at `http://localhost:8000`
- Interactive docs (Swagger UI) available at `http://localhost:8000/docs`
- ReDoc available at `http://localhost:8000/redoc`

---