from typing import Any
import numpy as np
from app.services.llm import embed_texts


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denominator = (np.linalg.norm(a) * np.linalg.norm(b))
    if denominator == 0:
        return 0.0
    return float(np.dot(a, b) / denominator)


def retrieve_top_chunks(question: str, chunks: list[dict[str, Any]], top_k: int = 4) -> list[dict[str, Any]]:
    question_embedding = np.array(embed_texts([question])[0], dtype=np.float32)
    scored: list[dict[str, Any]] = []

    for chunk in chunks:
        chunk_embedding = np.array(chunk["embedding"], dtype=np.float32)
        score = cosine_similarity(question_embedding, chunk_embedding)
        scored.append({**chunk, "score": round(score, 4)})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]
