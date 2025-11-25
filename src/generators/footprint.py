from __future__ import annotations

from math import ceil
from pathlib import Path

try:
    from backend.models import PackageVariant  # type: ignore
except Exception:  # noqa: BLE001
    PackageVariant = object  # type: ignore


def _soic_pads(pkg: PackageVariant):
    pins = getattr(pkg, "pin_count", 0) or len(getattr(pkg, "pins", []))
    pitch = getattr(pkg.dimensions, "pitch_mm", 1.27) if hasattr(pkg, "dimensions") else 1.27
    rows = 2
    per_side = ceil(pins / rows) if pins else 4
    pads = []
    for side in range(rows):
        x = -3 if side == 0 else 3
        for i in range(per_side):
            y = (per_side - 1) * pitch / 2 - i * pitch
            pad_num = i + 1 if side == 0 else per_side + i + 1
            pads.append((pad_num, x, y))
    return pads


def write_footprint(pkg: PackageVariant, target_dir: Path) -> Path:
    """Write a crude .kicad_mod footprint for SOIC-like packages."""
    target_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{pkg.name}.kicad_mod"
    path = target_dir / filename
    pads = _soic_pads(pkg)
    lines = [
        f"(module {pkg.name} (layer F.Cu) (tedit 0)",
        '  (fp_text reference "U" (at 0 0) (layer F.SilkS))',
        f'  (fp_text value "{pkg.name}" (at 0 -1.5) (layer F.Fab))',
    ]
    for pad_num, x, y in pads:
        lines.append(
            f'  (pad "{pad_num}" smd rect (at {x:.2f} {y:.2f}) (size 1.5 0.6) (layers F.Cu F.Paste F.Mask))'
        )
    lines.append(")")
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
