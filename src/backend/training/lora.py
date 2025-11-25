from __future__ import annotations

import json
from pathlib import Path
from typing import List, Tuple

from sqlalchemy.orm import Session

from ..db import Correction, Extraction


def prepare_lora_dataset(session: Session, output_path: Path) -> Path:
    """Export corrections into a JSONL dataset for LoRA fine-tuning."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows: List[Tuple[str, str]] = []
    for corr in session.query(Correction).limit(500):
        extraction = session.get(Extraction, corr.extraction_id)
        if not extraction:
            continue
        rows.append(
            (
                json.dumps(extraction.payload),
                corr.corrected_value,
            )
        )
    with output_path.open("w", encoding="utf-8") as fh:
        for raw, corrected in rows:
            record = {"instruction": "Fix extraction", "input": raw, "output": corrected}
            fh.write(json.dumps(record) + "\n")
    return output_path


def run_lora_training(config_path: Path) -> None:
    # Placeholder: would shell out to Unsloth container with provided config.
    raise NotImplementedError("LoRA training is not wired. Use Unsloth container manually.")
