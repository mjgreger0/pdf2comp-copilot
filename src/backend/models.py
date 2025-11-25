from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import BaseModel, Field, validator


class PinType(str, Enum):
    input = "input"
    output = "output"
    bidirectional = "bidirectional"
    power_in = "power_in"
    power_out = "power_out"
    passive = "passive"
    open_collector = "open_collector"
    no_connect = "no_connect"
    unspecified = "unspecified"


class DocumentMetadata(BaseModel):
    title: Optional[str] = None
    revision: Optional[str] = None
    published_date: Optional[date] = None
    source_pdf: Optional[Path] = None


class Pin(BaseModel):
    number: str
    name: str
    description: Optional[str] = None
    electrical_type: PinType = PinType.unspecified
    group: Optional[str] = None

    @validator("number")
    def non_empty(cls, v: str) -> str:
        if not v:
            raise ValueError("pin number required")
        return v


class DimensionSet(BaseModel):
    pitch_mm: Optional[float] = None
    body_length_mm: Optional[float] = None
    body_width_mm: Optional[float] = None
    body_height_mm: Optional[float] = None
    lead_length_mm: Optional[float] = None
    lead_width_mm: Optional[float] = None
    pad_length_mm: Optional[float] = None
    pad_width_mm: Optional[float] = None
    thermal_pad: Optional[Dict[str, float]] = None
    notes: Optional[str] = None


class PackageVariant(BaseModel):
    name: str
    package_type: str
    pin_count: Optional[int] = None
    pins: List[Pin] = Field(default_factory=list)
    dimensions: DimensionSet = Field(default_factory=DimensionSet)

    @validator("pin_count")
    def pin_count_positive(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v <= 0:
            raise ValueError("pin_count must be positive")
        return v


class Component(BaseModel):
    part_number: str
    description: Optional[str] = None
    packages: List[PackageVariant] = Field(default_factory=list)
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)


class ExtractionRecord(BaseModel):
    source_path: Path
    extracted_at: datetime = Field(default_factory=datetime.utcnow)
    model_name: Optional[str] = None
    prompt_hash: Optional[str] = None
    components: List[Component] = Field(default_factory=list)


class UserCorrection(BaseModel):
    extraction_id: Optional[int] = None
    field_path: str
    original_value: Optional[str] = None
    corrected_value: str
    user_id: Optional[str] = None
    corrected_at: datetime = Field(default_factory=datetime.utcnow)


class MinerUDoc(BaseModel):
    root: Path
    markdown_path: Optional[Path] = None
    content_json: Optional[Path] = None
    layout_json: Optional[Path] = None
    images_dir: Optional[Path] = None
    metadata: Optional[DocumentMetadata] = None
    raw_text: Optional[str] = None
    layout: Optional[dict] = None

    @classmethod
    def from_folder(cls, folder: Path) -> "MinerUDoc":
        markdown = folder / "markdown.md"
        content_json = folder / "content.json"
        layout_json = folder / "layout.json"
        images_dir = folder / "images"
        metadata = DocumentMetadata(source_pdf=folder / "original.pdf")
        return cls(
            root=folder,
            markdown_path=markdown if markdown.exists() else None,
            content_json=content_json if content_json.exists() else None,
            layout_json=layout_json if layout_json.exists() else None,
            images_dir=images_dir if images_dir.exists() else None,
            metadata=metadata,
        )
