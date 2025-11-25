# STATUS

## Completed (backend)
- Repo scaffolding with pyproject/requirements and config via Pydantic settings.
- Pydantic data models for metadata/components/packages/pins/dimensions.
- MinerU ingestion loader for markdown/content/layout JSON.
- LLM client wrapper (httpx) with offline stub path.
- SQLAlchemy models and persistence helpers; summary command.
- Typer CLI with ingest/extract/summarize commands.
- Training dataset export stub for LoRA (NotImplemented for training run).

## Partial / placeholders
- LLM call assumes OpenAI-compatible chat endpoint; no retries/backoff yet.
- LoRA apply/training functions are stubbed.
- No validation beyond basic pin count positive.
- Generators are minimal (SOIC-style only); GUI lacks persistence and validation.

## How to run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=src
python -m src.backend.cli ingest /data/projects/ai/MinerU/ads1013/vlm
python -m src.backend.cli extract /data/projects/ai/MinerU/ads1013/vlm --offline
```

## Next steps
- Flesh out LLM prompt template and add retry/backoff.
- Implement validation on ExtractionRecord vs package pin counts.
- Add migration support (alembic) and better metadata parsing from MinerU.
- Integrate GUI + generators once available.

## GUI/Generators (initial)
- PySide6 GUI skeleton with PDF viewer (PyMuPDF), component/package/pin editors, stub backend integration.
- Generators: minimal KiCAD symbol writer, simple SOIC footprint writer, cadquery STEP stub fallback.
- BackendAPI stub wires GUI to backend modules for offline extraction.

### GUI Todo
- Improve pin editor with type dropdown and validation.
- Wire save corrections to DB/persistence.
- Add highlights on PDF from MinerU layout.
- Expand generators for IPC-7351 compliance and multiple package shapes.
