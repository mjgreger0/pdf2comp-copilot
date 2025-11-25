# GUI scaffolding (Agent 2)

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-gui.txt  # may require system deps
export PYTHONPATH=src
python -m src.gui.main
```

## Features
- Load MinerU folder, display PDF (requires PyMuPDF).
- Offline extraction using backend stub; edit pin table.
- Generate placeholder KiCAD symbol/footprint/STEP outputs under `./output`.

## Notes
- If PySide6 or PyMuPDF are missing, the app will start but PDF viewer is disabled.
- Generators are simplified; not IPC-7351-compliant yet.
