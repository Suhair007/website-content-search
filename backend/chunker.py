from typing import List, Dict
from transformers import AutoTokenizer


def chunk_blocks(
    blocks: List[Dict],
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    chunk_size: int = 500
) -> List[Dict]:
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    out_chunks = []

    for b_idx, block in enumerate(blocks):
        text = block.get("text", "")
        if not text or not text.strip():
            continue

        # Clean whitespace once
        text = " ".join(text.split())

        # Tokenize
        token_ids = tokenizer.encode(
            text,
            add_special_tokens=False
        )
        if not token_ids:
            continue

        # Create chunks
        for chunk_index, start in enumerate(range(0, len(token_ids), chunk_size)):
            token_chunk = token_ids[start:start + chunk_size]

            # Decode back to text
            chunk_text = tokenizer.decode(
                token_chunk,
                skip_special_tokens=True,
                clean_up_tokenization_spaces=True
            ).strip()

            if not chunk_text:
                continue

            out_chunks.append({
                "chunk_id": f"{b_idx}-{chunk_index}",
                "text": chunk_text,
                "html": block.get("html", "")[:2000],  # limit HTML size
                "path": block.get("path", ""),
                "token_count": len(token_chunk)
            })

    return out_chunks
