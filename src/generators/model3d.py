from __future__ import annotations

from pathlib import Path

try:
    import cadquery as cq  # type: ignore
except Exception:  # noqa: BLE001
    cq = None


def write_step_model(name: str, target_dir: Path) -> Path:
    """Generate a trivial STEP block for visualization. Requires cadquery."""
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / f"{name}.step"
    if cq is None:
        path.write_text("CadQuery not available. STEP model stub.", encoding="utf-8")
        return path
    result = cq.Workplane("XY").box(5, 5, 1)
    cq.exporters.export(result, path)
    return path
