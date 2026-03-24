from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import FRONTEND_URL, OPENAI_API_KEY
from app.schemas import ChatRequest, ChatResponse, Citation, FileSummary, IngestRequest, IngestResponse
from app.services.chunker import chunk_text
from app.services.google_drive import download_file_bytes, extract_folder_id, get_folder_name, list_supported_files
from app.services.index_store import load_index, save_index
from app.services.llm import answer_with_context, embed_texts
from app.services.parser import parse_file_content
from app.services.retriever import retrieve_top_chunks

app = FastAPI(title="Talk to a Folder API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/folders/ingest", response_model=IngestResponse)
def ingest_folder(payload: IngestRequest):
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY is missing.")

    try:
        folder_id = extract_folder_id(payload.folder_url)
        folder_name = get_folder_name(folder_id, payload.access_token)
        files = list_supported_files(folder_id, payload.access_token)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if not files:
        raise HTTPException(
            status_code=400,
            detail="No supported files were found in that folder. This MVP currently supports Google Docs, PDF, TXT, and DOCX.",
        )

    all_chunks = []
    file_summaries: list[FileSummary] = []

    for file in files:
        try:
            raw_bytes = download_file_bytes(file["id"], file["mimeType"], payload.access_token)
            text = parse_file_content(raw_bytes, file["mimeType"])
            chunks = chunk_text(text)

            if not chunks:
                file_summaries.append(
                    FileSummary(
                        file_id=file["id"],
                        file_name=file["name"],
                        mime_type=file["mimeType"],
                        web_view_link=file.get("webViewLink"),
                        status="skipped",
                        chunk_count=0,
                        note="File was readable, but there was not enough text to index.",
                    )
                )
                continue

            embeddings = embed_texts(chunks)
            for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                all_chunks.append(
                    {
                        "file_id": file["id"],
                        "file_name": file["name"],
                        "mime_type": file["mimeType"],
                        "web_view_link": file.get("webViewLink"),
                        "chunk_index": idx,
                        "text": chunk,
                        "embedding": embedding,
                    }
                )

            file_summaries.append(
                FileSummary(
                    file_id=file["id"],
                    file_name=file["name"],
                    mime_type=file["mimeType"],
                    web_view_link=file.get("webViewLink"),
                    status="indexed",
                    chunk_count=len(chunks),
                    note="Indexed successfully.",
                )
            )
        except Exception:
            file_summaries.append(
                FileSummary(
                    file_id=file["id"],
                    file_name=file["name"],
                    mime_type=file["mimeType"],
                    web_view_link=file.get("webViewLink"),
                    status="failed",
                    chunk_count=0,
                    note="Download or parsing failed for this file.",
                )
            )

    if not all_chunks:
        raise HTTPException(
            status_code=400,
            detail="The folder was reachable, but none of the files produced usable text chunks.",
        )

    save_index(
        folder_id,
        {
            "folder_id": folder_id,
            "folder_name": folder_name,
            "files": [item.model_dump() for item in file_summaries],
            "chunks": all_chunks,
        },
    )

    successful_files = [f for f in file_summaries if f.status == "indexed"]
    failed_files = [f for f in file_summaries if f.status == "failed"]
    return IngestResponse(
        folder_id=folder_id,
        folder_name=folder_name,
        files_indexed=len(successful_files),
        chunks_indexed=len(all_chunks),
        files_failed=len(failed_files),
        files=file_summaries,
    )


@app.post("/chat/query", response_model=ChatResponse)
def chat_query(payload: ChatRequest):
    try:
        index_data = load_index(payload.folder_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    chunks = index_data.get("chunks", [])
    if not chunks:
        raise HTTPException(status_code=400, detail="No indexed content found for this folder.")

    top_chunks = retrieve_top_chunks(payload.question, chunks, top_k=4)
    answer = answer_with_context(payload.question, top_chunks)

    citations = [
        Citation(
            file_id=chunk["file_id"],
            file_name=chunk["file_name"],
            web_view_link=chunk.get("web_view_link"),
            snippet=chunk["text"][:220] + ("..." if len(chunk["text"]) > 220 else ""),
            chunk_index=chunk["chunk_index"],
            score=chunk["score"],
        )
        for chunk in top_chunks
    ]

    return ChatResponse(answer=answer, citations=citations)
