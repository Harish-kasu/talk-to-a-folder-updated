import json
from pathlib import Path
from typing import Any
from app.config import INDEX_DIR


def index_path(folder_id: str) -> Path:
    return INDEX_DIR / f"{folder_id}.json"


def save_index(folder_id: str, payload: dict[str, Any]) -> None:
    path = index_path(folder_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def load_index(folder_id: str) -> dict[str, Any]:
    path = index_path(folder_id)
    if not path.exists():
        raise FileNotFoundError("Folder index not found. Please ingest the folder first.")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
