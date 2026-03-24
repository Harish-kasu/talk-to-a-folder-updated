from openai import OpenAI
from app.config import OPENAI_API_KEY, MODEL_NAME, EMBEDDING_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)


def embed_texts(texts: list[str]) -> list[list[float]]:
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in response.data]


def answer_with_context(question: str, contexts: list[dict]) -> str:
    context_block = "\n\n".join(
        [
            f"Source {i + 1} | File: {ctx['file_name']} | Chunk: {ctx['chunk_index']}\n{ctx['text']}"
            for i, ctx in enumerate(contexts)
        ]
    )

    system_prompt = (
        "You are a document-grounded assistant. "
        "Answer only using the provided context. "
        "If the answer is not clearly supported, say that you could not find enough evidence in the folder. "
        "Keep the answer concise, useful, and factual. "
        "Do not invent sources."
    )

    user_prompt = f"""
Question:
{question}

Context:
{context_block}

Return a short answer that references the source files naturally.
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        temperature=0.2,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content or "I could not generate an answer."
