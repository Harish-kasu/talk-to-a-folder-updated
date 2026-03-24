def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 200) -> list[str]:
    # I kept chunking simple for the MVP: moderate chunk size with overlap so
    # answers have enough context without retrieving huge blocks of text.
    clean_text = " ".join(text.split())
    if not clean_text:
        return []

    chunks: list[str] = []
    start = 0
    text_length = len(clean_text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = clean_text[start:end]
        if end < text_length:
            last_space = chunk.rfind(" ")
            if last_space > chunk_size * 0.6:
                chunk = chunk[:last_space]
                end = start + last_space
        chunks.append(chunk.strip())
        if end >= text_length:
            break
        start = max(0, end - overlap)

    return chunks
