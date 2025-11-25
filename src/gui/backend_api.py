from __future__ import annotations

from pathlib import Path
from typing import List, Protocol

try:
    from backend.models import Component, ExtractionRecord, MinerUDoc  # type: ignore
except Exception:  # noqa: BLE001
    # Minimal fallbacks if backend package is not importable.
    from pydantic import BaseModel

    class Component(BaseModel):  # type: ignore
        part_number: str = "UNKNOWN"
        description: str = ""
        packages: list = []

    class ExtractionRecord(BaseModel):  # type: ignore
        components: list = []
        source_path: Path

    class MinerUDoc(BaseModel):  # type: ignore
        root: Path


class BackendAPI(Protocol):
    def load_mineru(self, path: Path) -> MinerUDoc:
        ...

    def run_extraction(self, path: Path, offline: bool = False) -> ExtractionRecord:
        ...

    def save_corrections(self, record: ExtractionRecord) -> None:
        ...

    def generate_outputs(self, record: ExtractionRecord, target_dir: Path) -> List[Path]:
        ...


class InProcessBackend:
    """Dummy backend that delegates to backend modules when available."""

    def load_mineru(self, path: Path) -> MinerUDoc:
        from backend.ingest import load_mineru_folder  # type: ignore

        return load_mineru_folder(path)

    def run_extraction(self, path: Path, offline: bool = False) -> ExtractionRecord:
        from backend.llm import LLMClient  # type: ignore

        doc = self.load_mineru(path)
        client = LLMClient()
        return client.extract_components(doc, offline=offline)

    def save_corrections(self, record: ExtractionRecord) -> None:
        # Placeholder: connect to persistence when ready.
        return None

    def generate_outputs(self, record: ExtractionRecord, target_dir: Path) -> List[Path]:
        try:
            from generators import write_footprint, write_step_model, write_symbol_library  # type: ignore
        except Exception:
            return []
        created: List[Path] = []
        if not record.components:
            return created
        comp = record.components[0]
        for pkg in comp.packages:
            sym_path = target_dir / f"{comp.part_number}.kicad_sym"
            created.append(write_symbol_library(comp, pkg, sym_path))
            fp_dir = target_dir / f"{comp.part_number}.pretty"
            created.append(write_footprint(pkg, fp_dir))
            model_dir = target_dir / f"{comp.part_number}_3d"
            created.append(write_step_model(pkg.name, model_dir))
        return created
