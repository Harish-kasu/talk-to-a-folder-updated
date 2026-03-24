import re
from typing import Any

import requests

DRIVE_API = "https://www.googleapis.com/drive/v3"

SUPPORTED_MIME_TYPES = {
    "application/vnd.google-apps.document": "google_doc",
    "application/pdf": "pdf",
    "text/plain": "txt",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
}


def extract_folder_id(folder_url: str) -> str:
    match = re.search(r"/folders/([a-zA-Z0-9_-]+)", folder_url)
    if not match:
        raise ValueError("That doesn't look like a valid Google Drive folder link.")
    return match.group(1)


def _headers(access_token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token}"}


def get_folder_name(folder_id: str, access_token: str) -> str:
    response = requests.get(
        f"{DRIVE_API}/files/{folder_id}",
        headers=_headers(access_token),
        params={"fields": "id,name"},
        timeout=30,
    )
    response.raise_for_status()
    return response.json().get("name", "Untitled Folder")


def list_supported_files(folder_id: str, access_token: str) -> list[dict[str, Any]]:
    params = {
        "q": f"'{folder_id}' in parents and trashed = false",
        "fields": "files(id,name,mimeType,webViewLink)",
        "pageSize": 200,
        "supportsAllDrives": "true",
        "includeItemsFromAllDrives": "true",
    }
    response = requests.get(
        f"{DRIVE_API}/files",
        headers=_headers(access_token),
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    files = response.json().get("files", [])

    # I limited the MVP to a small set of reliable text-heavy formats so parsing
    # and citations would stay predictable during review.
    return [f for f in files if f.get("mimeType") in SUPPORTED_MIME_TYPES]


def download_file_bytes(file_id: str, mime_type: str, access_token: str) -> bytes:
    headers = _headers(access_token)
    if mime_type == "application/vnd.google-apps.document":
        response = requests.get(
            f"{DRIVE_API}/files/{file_id}/export",
            headers=headers,
            params={"mimeType": "text/plain"},
            timeout=60,
        )
    else:
        response = requests.get(
            f"{DRIVE_API}/files/{file_id}?alt=media",
            headers=headers,
            timeout=60,
        )
    response.raise_for_status()
    return response.content
