# Website Content Search

A full-stack application for searching through website content using semantic search powered by vector embeddings and Pinecone.

## Project Structure

```
project crawl/
├── backend/          # FastAPI backend
│   ├── main.py      # API endpoints
│   ├── extractor.py # HTML content extraction
│   ├── chunker.py   # Text chunking
│   └── embedding.py # Vector embeddings and Pinecone integration
├── frontend/        # React + Vite frontend
│   ├── src/
│   │   ├── App.jsx  # Main application component
│   │   └── App.css  # Styles
│   └── package.json
└── README.md        # This file
```

## Quick Start

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables (create `.env` file):
```bash
PINECONE_API_KEY=your-api-key
PINECONE_INDEX_NAME=your-index-name
PINECONE_ENVIRONMENT=us-east-1
```

4. Start the backend server:
```bash
uvicorn main:app --reload --port 8000
```

The backend API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Technologies

- **Backend**: FastAPI, Python, sentence-transformers, Pinecone
- **Frontend**: React, Vite, JavaScript
- **Vector Database**: Pinecone
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2 (384-dimensional)

