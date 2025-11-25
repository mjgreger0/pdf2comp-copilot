You are Agent 2 (GUI + Generators) working in this repo: /data/home/mgreger/proj/pdf2comp-copilot.

Goals
- Build initial Qt6 desktop app skeleton to review/edit extracted data and prepare KiCAD outputs.
- Implement minimal-but-runnable components where possible; leave TODOs for heavy features (LLM, CadQuery) with clear notes.
- Document completeness vs placeholders in STATUS.md (append to existing if present).

Environment constraints
- Fedora 42 target. Python 3.12+ in venv. No internet; assume required packages may need manual install by user.
- PDF input from MinerU folders; original PDF available alongside. Use PyMuPDF (fitz) for rendering if installed; else stub with message.
- Keep file outputs under ./output/<component>/ for now.

Architecture guidance
- GUI tech: PySide6 (preferred) or PyQt6 if PySide6 unavailable.
- Use backend Pydantic models (IR) from src/backend when available; otherwise replicate minimal interfaces to keep app runnable.
- Generators: KiCAD symbol (.kicad_sym), footprint (.kicad_mod), 3D STEP via CadQuery; implement scaffolding and at least one simple package example (e.g., SOIC-8) if feasible with math helpers.
- Validation: basic checks (pin count vs pads) with user feedback in UI status bar/log.

Tasks
1) Project layout
   - Create src/gui package with __init__.py.
   - Add main.py entrypoint to launch the GUI.
   - Add requirements-gui.txt listing PySide6, PyMuPDF, cadquery (optional), numpy (for geometry), etc. Note if install needed.

2) GUI skeleton
   - Main window with: left tree (components/packages), center PDF viewer, right editor tabs (pins, packages, metadata), bottom log/status.
   - PDF viewer widget: if PyMuPDF available, render current page to QPixmap; support page nav buttons; hook placeholder to highlight regions later. If not available, show label indicating missing dependency.
   - Data editor: use QTableView/QTreeView bound to IR objects; allow editing pin name/type, package dimensions. Track user edits (mark modified).
   - Toolbar/actions: Open MinerU folder, Load extraction JSON (from backend), Save corrections, Generate outputs.

3) Backend integration points
   - Define interface class BackendAPI with methods load_mineru(path), run_extraction(path), save_corrections(ir), generate_outputs(ir, target_dir). Implement a dummy/in-process version that reads JSON from a local sample and stores edits in memory.
   - Wire GUI actions to BackendAPI; handle exceptions with message boxes.

4) Generators
   - Create src/generators package with symbol.py, footprint.py, model3d.py.
   - Implement minimal KiCAD symbol writer for a generic rectangular symbol with pins placed left/right based on type; output to output/<component>.kicad_sym.
   - Implement basic IPC-7351-ish footprint generator for SOIC-like packages: compute pad pitch, pad size, courtyard. Use plain text writer for .kicad_mod.
   - Add CadQuery-based STEP stub; if cadquery unavailable, write TODO and log warning.

5) Status tracking
   - Add/update STATUS.md with sections: Completed, Partial, TODO, How to run GUI.
   - Keep instructions concise; include commands to activate venv and run python -m src.gui.main (or equivalent).

Style
- ASCII only; concise comments where logic is non-obvious.
- Favor modular widgets (separate files if needed) but keep total scope reasonable for MVP.
