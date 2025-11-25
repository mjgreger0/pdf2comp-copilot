from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, MetaData, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, sessionmaker

from .config import settings
from .models import Component, ExtractionRecord, PackageVariant

metadata_obj = MetaData(naming_convention={"pk": "pk_%(table_name)s"})


class Base(DeclarativeBase):
    metadata = metadata_obj


class Datasheet(Base):
    __tablename__ = "datasheets"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    path: Mapped[str] = mapped_column(String, unique=True)
    title: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    revision: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    extra: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    extractions: Mapped[list["Extraction"]] = relationship(back_populates="datasheet")


class Extraction(Base):
    __tablename__ = "extractions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    datasheet_id: Mapped[int] = mapped_column(ForeignKey("datasheets.id"))
    model_name: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    prompt_hash: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    payload: Mapped[dict] = mapped_column(JSON)
    datasheet: Mapped["Datasheet"] = relationship(back_populates="extractions")
    components: Mapped[list["ComponentRow"]] = relationship(back_populates="extraction")


class ComponentRow(Base):
    __tablename__ = "components"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    extraction_id: Mapped[int] = mapped_column(ForeignKey("extractions.id"))
    part_number: Mapped[str] = mapped_column(String)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[Optional[dict]] = mapped_column("metadata", JSON, nullable=True)
    extraction: Mapped["Extraction"] = relationship(back_populates="components")
    packages: Mapped[list["PackageRow"]] = relationship(back_populates="component")


class PackageRow(Base):
    __tablename__ = "packages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    component_id: Mapped[int] = mapped_column(ForeignKey("components.id"))
    name: Mapped[str] = mapped_column(String)
    package_type: Mapped[str] = mapped_column(String)
    pin_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    dimensions: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    component: Mapped["ComponentRow"] = relationship(back_populates="packages")
    pins: Mapped[list["PinRow"]] = relationship(back_populates="package")


class PinRow(Base):
    __tablename__ = "pins"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    package_id: Mapped[int] = mapped_column(ForeignKey("packages.id"))
    number: Mapped[str] = mapped_column(String)
    name: Mapped[str] = mapped_column(String)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    electrical_type: Mapped[str] = mapped_column(String)
    package: Mapped["PackageRow"] = relationship(back_populates="pins")


class Correction(Base):
    __tablename__ = "corrections"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    extraction_id: Mapped[int] = mapped_column(ForeignKey("extractions.id"))
    field_path: Mapped[str] = mapped_column(String)
    original_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    corrected_value: Mapped[str] = mapped_column(Text)
    user_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    corrected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class TrainingSet(Base):
    __tablename__ = "training_sets"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    adapter_path: Mapped[str] = mapped_column(String)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


def get_engine(echo: bool = False):
    return create_engine(settings.db_url, echo=echo, future=True)


def get_session(echo: bool = False) -> Session:
    engine = get_engine(echo=echo)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)()


def persist_extraction(session: Session, record: ExtractionRecord) -> Extraction:
    datasheet = session.scalar(select(Datasheet).where(Datasheet.path == str(record.source_path)))
    if datasheet is None:
        datasheet = Datasheet(path=str(record.source_path))
        session.add(datasheet)
        session.flush()

    extraction = Extraction(
        datasheet_id=datasheet.id,
        model_name=record.model_name,
        prompt_hash=record.prompt_hash,
        payload=record.model_dump(),
    )
    session.add(extraction)
    session.flush()

    for comp in record.components:
        comp_row = ComponentRow(
            extraction_id=extraction.id,
            part_number=comp.part_number,
            description=comp.description,
            metadata_json=comp.metadata.model_dump() if comp.metadata else None,
        )
        session.add(comp_row)
        session.flush()
        for pkg in comp.packages:
            pkg_row = PackageRow(
                component_id=comp_row.id,
                name=pkg.name,
                package_type=pkg.package_type,
                pin_count=pkg.pin_count,
                dimensions=pkg.dimensions.model_dump(),
            )
            session.add(pkg_row)
            session.flush()
            for pin in pkg.pins:
                session.add(
                    PinRow(
                        package_id=pkg_row.id,
                        number=pin.number,
                        name=pin.name,
                        description=pin.description,
                        electrical_type=pin.electrical_type.value,
                    )
                )
    session.commit()
    return extraction


def summarize(session: Session) -> dict:
    datasheet_count = session.scalar(select(Datasheet).count()) or 0
    extraction_count = session.scalar(select(Extraction).count()) or 0
    component_count = session.scalar(select(ComponentRow).count()) or 0
    package_count = session.scalar(select(PackageRow).count()) or 0
    pin_count = session.scalar(select(PinRow).count()) or 0
    return {
        "datasheets": datasheet_count,
        "extractions": extraction_count,
        "components": component_count,
        "packages": package_count,
        "pins": pin_count,
    }


def components_from_db(session: Session) -> Iterable[Component]:
    stmt = select(ComponentRow).limit(50)
    for row in session.scalars(stmt):
        pkg_objs = []
        for pkg in row.packages:
            pins = [
                {"number": pin.number, "name": pin.name, "description": pin.description, "electrical_type": pin.electrical_type}
                for pin in pkg.pins
            ]
            pkg_objs.append(
                PackageVariant(
                    name=pkg.name,
                    package_type=pkg.package_type,
                    pin_count=pkg.pin_count,
                    pins=pins,
                    dimensions=pkg.dimensions or {},
                )
            )
        yield Component(part_number=row.part_number, description=row.description, packages=pkg_objs, metadata=row.metadata_json or {})
