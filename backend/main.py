from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl, field_validator
import requests
import os
from dotenv import load_dotenv
from extractor import extract_content_blocks
from chunker import chunk_blocks
from embedding import embed_and_store, query_pinecone

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    url: HttpUrl
    top_k: int = 10
    
    @field_validator('query')
    @classmethod
    def validate_query(cls, v):
        if not v or not v.strip():
            raise ValueError("Search query cannot be empty")
        return v.strip()
    
    @field_validator('top_k')
    @classmethod
    def validate_top_k(cls, v):
        if v < 1 or v > 50:
            raise ValueError("top_k must be between 1 and 50")
        return v

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.post("/api/query")
async def query_vector_db(request: QueryRequest):
    """Scrape the provided URL, index its content, then run a semantic query returning top-k results.

    Workflow:
    1. Fetch the provided `url` and extract content blocks using `extract_content_blocks`.
    2. Chunk the content with `chunk_blocks` and embed + upsert to Pinecone using `embed_and_store`.
    3. Vectorize the `query` and query Pinecone for the top `top_k` results.
    4. Filter results to the provided URL (domain and subpaths) and return them.
    """
    try:
        query = request.query
        url = str(request.url) 
        top_k = request.top_k 

        pinecone_api_key = os.getenv("PINECONE_API_KEY")
        pinecone_index_name = os.getenv("PINECONE_INDEX_NAME")
        page_title = os.getenv("PAGE_TITLE", "")

        if not pinecone_api_key or not pinecone_index_name:
            raise HTTPException(
                status_code=500,
                detail="Pinecone not configured. Please set PINECONE_API_KEY and PINECONE_INDEX_NAME."
            )

        # 1) Fetch and extract content from the URL
        try:
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
        except requests.RequestException as e:
            raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")

        blocks = extract_content_blocks(resp.text, url)
        chunks = chunk_blocks(blocks, chunk_size=500)

        # 2) Embed and store chunks in Pinecone
        stored_count = 0
        store_message = "Not stored (Pinecone not configured)"
        try:
            stored_count = embed_and_store(
                chunks=chunks,
                url=url,
                title=page_title,
                pinecone_index_name=pinecone_index_name,
                pinecone_api_key=pinecone_api_key,
            )
            store_message = f"Stored {stored_count} chunks"
        except Exception as e:
            # continue to query even if storing failed; surface the error later
            store_message = f"Failed to store chunks: {str(e)}"

        # 3) Query Pinecone with the user's query (vectorized inside query_pinecone)
        raw_results = []
        try:
            raw_results = query_pinecone(
                query_text=query,
                pinecone_index_name=pinecone_index_name,
                pinecone_api_key=pinecone_api_key,
                top_k=top_k * 3,  # fetch extra candidates to allow filtering
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to query vector DB: {str(e)}")

        # 4) Filter results to only the requested URL (domain and subpaths)
        normalized_url = url.rstrip('/')
        filtered = []
        for r in raw_results:
            result_url = r.get('url', '').rstrip('/')
            if result_url.startswith(normalized_url):
                filtered.append(r)

        # Trim to top_k and format
        results = filtered[:top_k]
        formatted_results = []
        for result in results:
            score = result.get('score', 0)
            match_percentage = max(0, min(100, round(score * 100)))
            formatted_results.append({
                'chunk_id': result.get('chunk_id', ''),
                'text': result.get('text', ''),
                'html': result.get('html', ''),
                'url': result.get('url', ''),
                'path': result.get('path', ''),
                'title': result.get('title', ''),
                'score': score,
                'match_percentage': match_percentage,
                'token_count': result.get('token_count', 0),
            })

        return {
            'query': query,
            'url': url,
            'stored_count': stored_count,
            'store_message': store_message,
            'results': formatted_results,
            'count': len(formatted_results),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")