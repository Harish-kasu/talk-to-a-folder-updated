import io
import pdfplumber
from docx import Document


def parse_file_content(file_bytes: bytes, mime_type: str) -> str:
    if mime_type == "application/vnd.google-apps.document":
        return file_bytes.decode("utf-8", errors="ignore")

    if mime_type == "text/plain":
        return file_bytes.decode("utf-8", errors="ignore")

    if mime_type == "application/pdf":
        text_parts: list[str] = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    text_parts.append(page_text)
        return "\n\n".join(text_parts)

    if mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        doc = Document(io.BytesIO(file_bytes))
        return "\n".join(paragraph.text for paragraph in doc.paragraphs)

    raise ValueError(f"Unsupported mime type: {mime_type}")
