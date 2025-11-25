from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer

from .config import settings
from .db import get_session, persist_extraction, summarize
from .ingest import MinerUIngestError, load_mineru_folder
from .llm import LLMClient
from .logging import configure_logging

app = typer.Typer(add_completion=False, help="Backend utilities for MinerU → KiCAD pipeline.")


@app.callback()
def main(log_level: Optional[str] = typer.Option(None, help="Override log level (INFO, DEBUG...)")) -> None:
    configure_logging(level=log_level)


@app.command()
def ingest(path: Path) -> None:
    """Load a MinerU folder and print quick metadata."""
    try:
        doc = load_mineru_folder(path)
    except MinerUIngestError as exc:
        typer.echo(f"Error: {exc}")
        raise typer.Exit(code=1)
    typer.echo(f"Loaded MinerU folder: {path}")
    if doc.markdown_path:
        typer.echo(f"- markdown: {doc.markdown_path}")
    if doc.content_json:
        typer.echo(f"- content.json: {doc.content_json}")
    if doc.layout_json:
        typer.echo(f"- layout.json: {doc.layout_json}")
    if doc.images_dir:
        typer.echo(f"- images: {doc.images_dir}")
    typer.echo(f"- metadata: {doc.metadata}")


@app.command()
def extract(
    path: Path,
    offline: bool = typer.Option(False, help="Skip LLM call and return stub extraction."),
    persist: bool = typer.Option(False, help="Persist extraction to DB."),
) -> None:
    """Run extraction pipeline."""
    try:
        doc = load_mineru_folder(path)
    except MinerUIngestError as exc:
        typer.echo(f"Error: {exc}")
        raise typer.Exit(code=1)

    client = LLMClient()
    record = client.extract_components(doc, offline=offline)
    typer.echo(json.dumps(record.model_dump(), indent=2, default=str))

    if persist:
        session = get_session()
        extraction = persist_extraction(session, record)
        typer.echo(f"Saved extraction id={extraction.id}")


@app.command("summarize-db")
def summarize_db() -> None:
    """Print table counts."""
    session = get_session()
    stats = summarize(session)
    typer.echo(json.dumps(stats, indent=2))


if __name__ == "__main__":
    app()
