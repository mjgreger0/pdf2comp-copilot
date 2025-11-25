from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from ..models import MinerUDoc


class MinerUIngestError(RuntimeError):
    pass


def load_mineru_folder(folder: Path) -> MinerUDoc:
    if not folder.exists():
        raise MinerUIngestError(f"Folder does not exist: {folder}")

    doc = MinerUDoc.from_folder(folder)
    markdown_text: Optional[str] = None
    raw_text: Optional[str] = None
    layout: Optional[dict] = None

    if doc.markdown_path and doc.markdown_path.exists():
        markdown_text = doc.markdown_path.read_text(encoding="utf-8", errors="ignore")
    if doc.content_json and doc.content_json.exists():
        try:
            raw_text = json.loads(doc.content_json.read_text(encoding="utf-8")).get("content")
        except Exception as exc:  # noqa: BLE001
            raise MinerUIngestError(f"Failed to parse content.json: {exc}") from exc
    if doc.layout_json and doc.layout_json.exists():
        try:
            layout = json.loads(doc.layout_json.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            raise MinerUIngestError(f"Failed to parse layout.json: {exc}") from exc

    doc.raw_text = raw_text or markdown_text
    doc.layout = layout
    return doc
