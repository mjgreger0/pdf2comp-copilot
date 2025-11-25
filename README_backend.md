# Backend scaffolding (Agent 1)

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Sample CLI usage (safe offline paths):
```bash
export PYTHONPATH=src
python -m src.backend.cli ingest /data/projects/ai/MinerU/ads1013/vlm
python -m src.backend.cli extract /data/projects/ai/MinerU/ads1013/vlm --offline
python -m src.backend.cli summarize-db
```

## Configuration
- Copy `.env.example` to `.env` and adjust as needed.
- Defaults aim at SQLite for local runs; override `DB_URL` for PostgreSQL.
- LLM endpoint defaults to an OpenAI-compatible vLLM server; pass `--offline` to skip calls.

## Notes
- Generators and training are stubbed; see STATUS.md for completeness.
- Model cache expected at `/data/projects/ai/huggingface/models`.
