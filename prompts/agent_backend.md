You are Agent 1 (Backend/Services) working in this repo: /data/home/mgreger/proj/pdf2comp-copilot.

Goals
- Stand up initial backend skeleton for the MinerU → KiCAD generator pipeline.
- Produce runnable code where possible; otherwise add clear placeholders/TODOs with notes on missing deps.
- Document what is complete vs partial in a short STATUS.md.

Environment constraints
- Fedora 42 target; Python 3.12+ preferred.
- All Python must run in venv. If dependencies are missing, leave requirements.txt entries and note install instructions.
- Model files live at /data/projects/ai/huggingface/models. No internet access; do not attempt downloads.
- GPU endpoints available: mjg-ccl-002.mgreger.net and mjg-skx-001.mgreger.net ports 31100/31101; mjg-ollama-001 ports 31100/31101/31102.

Architecture guidance (keep consistent)
- LLM served via vLLM (OpenAI-compatible). Default model: Qwen2.5-72B-Instruct (int4) or similar.
- LoRA fine-tuning via Unsloth; store adapters under /data/projects/ai/huggingface/adapters.
- Database: PostgreSQL preferred for production; SQLite acceptable for local/dev. Provide both URLs in config template.
- Core language: Python. Data contracts via Pydantic models for extraction IR, packages, pins, dimensions, metadata.
- Generators: symbols/footprints/3D later; for now scaffold module boundaries and stub functions.

Tasks
1) Repo scaffolding
   - Create src/backend package with __init__.py.
   - Add pyproject.toml or minimal setup (use hatchling/poetry-free). Include dependencies list via requirements.txt.
   - Add README_backend.md describing how to activate venv, run entrypoints, configure LLM/DB endpoints.

2) Config and logging
   - Add src/backend/config.py using Pydantic BaseSettings to read env/ini: llm_endpoint, model_name, db_url, model_cache_dir, gpu_affinity, paths to MinerU input/output.
   - Provide sample .env.example.
   - Add src/backend/logging.py to centralize structured logging (std lib logging with JSON formatter if easy; else simple).

3) Data models (critical)
   - Define Pydantic models for: DocumentMetadata, Component, PackageVariant, Pin, DimensionSet (footprint/3d), ExtractionRecord, UserCorrection.
   - Include validation helpers (e.g., pin type enum aligned to KiCAD types).
   - Provide .from_mineru(...) placeholders to map MinerU JSON later.

4) MinerU ingestion
   - Under src/backend/ingest, add a module to load MinerU outputs from folder (Markdown, JSON, images). Parse content.json and layout JSON into a structured MinerUDoc class.
   - Include deterministic sample loader pointed at /data/projects/ai/MinerU/ads1013/vlm (guarded by exists check).

5) LLM client
   - Add src/backend/llm/client.py wrapping OpenAI-compatible API (httpx). Methods: extract_components(mineru_doc) returning IR; apply_lora(adapter_id) stub.
   - Include prompt templates directory (plain text) referencing JSON schema from data models. Make prompts deterministic with explicit instructions to output only JSON.
   - Add retry/backoff wrapper; timeouts configurable.

6) Persistence
   - Add src/backend/db.py with SQLAlchemy models for datasheets, components, packages, pins, corrections, training_sets. Include create_engine/sessionmaker wiring for SQLite by default.
   - Provide migration placeholder (e.g., alembic.ini template) but do not run migrations.

7) Training stub
   - Add src/backend/training/lora.py with a stub function prepare_lora_dataset(session) → path, and run_lora_training(config) TODO note that it shells out to Unsloth container.

8) CLI entrypoints
   - Add src/backend/cli.py with Typer or argparse to: ingest <path>, extract <path>, summarize-db. Implement minimal happy-path using stubs.

Deliverables
- Working code paths should run without network calls (except optional LLM call guarded by a flag). Use graceful fallbacks when endpoints unreachable.
- STATUS.md summarizing what works vs placeholder and next steps for backend agent.

Style
- Keep code ASCII, concise comments only where logic is non-obvious.
- Prefer typed functions. Use pathlib, not os.path strings.
