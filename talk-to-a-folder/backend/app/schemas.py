from pydantic import BaseModel, Field
from typing import List


class IngestRequest(BaseModel):
    folder_url: str = Field(..., description="Google Drive folder URL")
    access_token: str = Field(..., description="Google OAuth access token with Drive read scope")


class FileSummary(BaseModel):
    file_id: str
    file_name: str
    mime_type: str
    web_view_link: str | None = None
    status: str
    chunk_count: int = 0
    note: str | None = None


class IngestResponse(BaseModel):
    folder_id: str
    folder_name: str
    files_indexed: int
    chunks_indexed: int
    files_failed: int = 0
    files: List[FileSummary]


class ChatRequest(BaseModel):
    folder_id: str
    question: str


class Citation(BaseModel):
    file_id: str
    file_name: str
    web_view_link: str | None = None
    snippet: str
    chunk_index: int
    score: float


class ChatResponse(BaseModel):
    answer: str
    citations: List[Citation]
