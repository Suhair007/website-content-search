from typing import List, Dict, Optional, Any
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from more_itertools import chunked
import uuid

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384

# Load once (major performance win)
model = SentenceTransformer(MODEL_NAME)


def batch_embed_texts(text_list: List[str]) -> List[List[float]]:
    """Batch embed all texts and return list of embeddings."""
    if not text_list:
        return []
    embeddings = model.encode(text_list, batch_size=32, convert_to_tensor=False)
    return [e.tolist() for e in embeddings]


def build_metadata(chunk: Dict, url: str, title: Optional[str]) -> Dict:
    """Prepare metadata for Pinecone."""
    return {
        "url": url,
        "title": title or "Untitled",
        "path": chunk.get("path", ""),
        "chunk_id": chunk.get("chunk_id", ""),
        "text": chunk.get("text", "")[:5000],
        "html": chunk.get("html", "")[:2000],
        "token_count": chunk.get("token_count", 0),
    }


def embed_chunks(chunks: List[Dict]) -> List[Dict]:
    """Embed chunks while preserving original ordering and avoiding index mismatches."""
    # collect (original_index, cleaned_text) for valid texts
    indexed_texts = [
        (i, c["text"].strip())
        for i, c in enumerate(chunks)
        if isinstance(c.get("text"), str) and c.get("text").strip()
    ]

    if not indexed_texts:
        return [dict(c) for c in chunks]

    texts = [t for (_, t) in indexed_texts]
    embeddings = batch_embed_texts(texts) 

    # map original index -> embedding
    emb_map = {}
    for (orig_idx, _), emb in zip(indexed_texts, embeddings):
        # ensure embedding is a plain list (safe if batch_embed_texts returns np arrays)
        emb_map[orig_idx] = emb.tolist() if hasattr(emb, "tolist") else emb

    # attach embeddings back to original chunks, preserving order
    out_chunks = []
    for i, chunk in enumerate(chunks):
        chunk_copy = dict(chunk)  # avoid mutating input
        if i in emb_map:
            chunk_copy["embedding"] = emb_map[i]
        out_chunks.append(chunk_copy)

    return out_chunks


def embed_and_store(
    chunks: List[Dict],
    url: str,
    title: Optional[str] = None,
    pinecone_index_name: str = "default",
    pinecone_api_key: str = "",
) -> int:

    pc = Pinecone(api_key=pinecone_api_key)
    index = pc.Index(pinecone_index_name)

    embedded_chunks = embed_chunks(chunks)

    vectors = []
    url_hash = uuid.uuid5(uuid.NAMESPACE_URL, url).hex[:8]

    for chunk in embedded_chunks:
        chunk_id = chunk.get("chunk_id")
        unique_id = f"{url_hash}-{chunk_id}"

        vectors.append(
            (
                unique_id,
                chunk["embedding"],
                build_metadata(chunk, url, title),
            )
        )

    # batch upload 100 at a time
    count = 0
    for batch in chunked(vectors, 100):
        index.upsert(vectors=batch)
        count += len(batch)

    return count


def query_pinecone(
    query_text: str,
    pinecone_index_name: str = "default",
    pinecone_api_key: str = "",
    top_k: int = 5,
) -> List[Dict]:
    # Initialize Pinecone v3.0+
    pc = Pinecone(api_key=pinecone_api_key)
    index = pc.Index(pinecone_index_name)

    # Generate query embedding
    query_embedding = model.encode(query_text, convert_to_tensor=False).tolist()

    # Query Pinecone
    results = index.query(vector=query_embedding, top_k=top_k, include_metadata=True)

    # Parse results
    output = []
    for match in results.get("matches", []):
        output.append(
            {
                "chunk_id": match["metadata"].get("chunk_id", ""),
                "score": match["score"],
                "text": match["metadata"].get("text", ""),
                "html": match["metadata"].get("html", ""),
                "url": match["metadata"].get("url", ""),
                "path": match["metadata"].get("path", ""),
                "title": match["metadata"].get("title", ""),
                "token_count": match["metadata"].get("token_count", 0),
            }
        )
    return output
