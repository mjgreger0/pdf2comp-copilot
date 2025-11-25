from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional

import httpx

from ..config import settings
from ..models import Component, DocumentMetadata, ExtractionRecord, MinerUDoc, PackageVariant, Pin, PinType

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self, endpoint: Optional[str] = None, model_name: Optional[str] = None, timeout: float = 60.0):
        self.endpoint = endpoint or settings.llm_endpoint
        self.model_name = model_name or settings.model_name
        self.timeout = timeout

    def _default_prompt(self, doc: MinerUDoc) -> str:
        md_hint = f"Title: {doc.metadata.title if doc.metadata else 'unknown'}"
        return (
            "Extract KiCAD-ready component data as JSON.\n"
            "Keys: components[].part_number, description, packages[].name, package_type, pin_count, "
            "pins[].number, pins[].name, pins[].electrical_type, pins[].description, "
            "dimensions.pitch_mm, body_length_mm, body_width_mm, body_height_mm, lead_length_mm, lead_width_mm.\n"
            "Respond with JSON only.\n"
            f"{md_hint}\n"
            f"Document:\n{doc.raw_text[:4000] if doc.raw_text else ''}"
        )

    def extract_components(self, doc: MinerUDoc, offline: bool = False) -> ExtractionRecord:
        if offline or not doc.raw_text:
            logger.info("Offline mode: returning stub extraction")
            component = Component(
                part_number="UNKNOWN_PART",
                description="Stub component (offline)",
                packages=[
                    PackageVariant(
                        name="SOIC-8",
                        package_type="SOIC",
                        pin_count=8,
                        pins=[
                            Pin(number=str(i + 1), name=f"PIN{i+1}", electrical_type=PinType.unspecified)
                            for i in range(8)
                        ],
                    )
                ],
                metadata=doc.metadata or DocumentMetadata(),
            )
            return ExtractionRecord(
                source_path=doc.root,
                model_name="offline-stub",
                prompt_hash="offline",
                components=[component],
            )

        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": "You extract structured component data for KiCAD library generation."},
                {"role": "user", "content": self._default_prompt(doc)},
            ],
            "temperature": 0.2,
        }
        prompt_hash = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:12]
        logger.debug("Calling LLM endpoint=%s model=%s", self.endpoint, self.model_name)

        try:
            response = httpx.post(f"{self.endpoint}/chat/completions", json=payload, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            components = [Component(**c) for c in parsed.get("components", [])]
            return ExtractionRecord(
                source_path=doc.root,
                model_name=self.model_name,
                prompt_hash=prompt_hash,
                components=components,
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("LLM call failed: %s", exc)
            raise

    def apply_lora(self, adapter_path: Path) -> None:
        # Placeholder: instruct vLLM to hot-load LoRA adapter.
        logger.info("LoRA apply requested for %s (not implemented)", adapter_path)
