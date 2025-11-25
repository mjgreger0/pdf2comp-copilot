from __future__ import annotations

from pathlib import Path
from typing import Iterable

try:
    from backend.models import Component, PackageVariant, Pin  # type: ignore
except Exception:  # noqa: BLE001
    Component = object  # type: ignore
    PackageVariant = object  # type: ignore
    Pin = object  # type: ignore


def _pin_line(pin: Pin, x: int, y: int, length: int = 100) -> str:
    return f'    (pin line (at {x} {y}) (length {length}) (name "{getattr(pin, "name", "")}") (number "{getattr(pin, "number", "")}"))'


def write_symbol_library(component: Component, package: PackageVariant, target_file: Path) -> Path:
    """Write a minimal KiCAD 6 .kicad_sym file for the given component/package."""
    target_file.parent.mkdir(parents=True, exist_ok=True)
    pins = getattr(package, "pins", [])
    left: Iterable[Pin] = pins[: len(pins) // 2]
    right: Iterable[Pin] = pins[len(pins) // 2 :]

    lines = [
        "(kicad_symbol_lib (version 20211014) (generator pdf2comp)",
        f'  (symbol "{component.part_number}_{package.name}"',
        f'    (property "Reference" "U" (at 0 0 0))',
        f'    (property "Value" "{component.part_number}" (at 0 -2 0))',
    ]
    y = 0
    for pin in left:
        lines.append(_pin_line(pin, -5, y))
        y -= 2
    y = 0
    for pin in right:
        lines.append(_pin_line(pin, 5, y))
        y -= 2
    lines.append("  )")
    lines.append(")")

    target_file.write_text("\n".join(lines), encoding="utf-8")
    return target_file
