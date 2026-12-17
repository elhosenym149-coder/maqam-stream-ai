"""Loss-preserving loader for external MAQAM knowledge files.

The importer deliberately does not flatten or rename source fields. It wraps each
record with provenance so adapters can be written after the real source schema is audited.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


SUPPORTED_SUFFIXES = {".json", ".yaml", ".yml"}
ID_FIELDS = ("id", "genre_id", "rhythm_id", "maqam_id", "pattern_id", "instrument_id")


@dataclass(frozen=True)
class KnowledgeRecord:
    source_path: str
    collection: str
    index: int
    stable_id: str | None
    payload: dict[str, Any]


@dataclass(frozen=True)
class ImportReport:
    records: tuple[KnowledgeRecord, ...]
    warnings: tuple[str, ...]


def _read_source(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise RuntimeError("YAML import requires the optional dependency: pip install maqam-stream-ai[knowledge]") from exc
    return yaml.safe_load(text)


def _records_from_document(document: Any, path: Path) -> list[KnowledgeRecord]:
    if isinstance(document, list):
        collection, items = path.stem, document
    elif isinstance(document, dict):
        collection = str(document.get("collection") or document.get("type") or path.stem)
        items = None
        for key in ("items", "records", "cards", "genres", "rhythms", "maqamat", "instruments", "patterns"):
            if isinstance(document.get(key), list):
                items = document[key]
                collection = key
                break
        if items is None:
            # A single record is a valid source document. Preserve it unchanged.
            items = [document]
    else:
        raise ValueError("Top-level knowledge document must be an object or a list")

    output: list[KnowledgeRecord] = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"Record {index} must be an object")
        stable_id = next((str(item[key]) for key in ID_FIELDS if item.get(key) not in (None, "")), None)
        output.append(KnowledgeRecord(
            source_path=path.as_posix(),
            collection=collection,
            index=index,
            stable_id=stable_id,
            payload=item,
        ))
    return output


def load_knowledge_file(path: str | Path) -> ImportReport:
    source = Path(path)
    if source.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise ValueError(f"Unsupported knowledge file type: {source.suffix}")
    document = _read_source(source)
    records = _records_from_document(document, source)
    warnings = []
    if not records:
        warnings.append(f"{source}: document contains no records")
    missing_ids = sum(record.stable_id is None for record in records)
    if missing_ids:
        warnings.append(f"{source}: {missing_ids} record(s) have no recognized stable ID; source data was preserved")
    return ImportReport(tuple(records), tuple(warnings))


def load_knowledge_directory(path: str | Path) -> ImportReport:
    root = Path(path)
    if not root.is_dir():
        raise NotADirectoryError(root)
    records: list[KnowledgeRecord] = []
    warnings: list[str] = []
    for source in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_SUFFIXES):
        try:
            report = load_knowledge_file(source)
            records.extend(report.records)
            warnings.extend(report.warnings)
        except Exception as exc:
            warnings.append(f"{source}: import failed: {exc}")
    seen: set[tuple[str, str]] = set()
    for record in records:
        if record.stable_id is None:
            continue
        key = (record.collection, record.stable_id)
        if key in seen:
            warnings.append(f"Duplicate stable ID '{record.stable_id}' in collection '{record.collection}'")
        seen.add(key)
    return ImportReport(tuple(records), tuple(warnings))
