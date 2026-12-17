"""Loss-preserving loader for external MAQAM knowledge files.

Supports JSON, YAML single/multi-document streams, and keyed rhythm/maqam maps.
Source payloads are never renamed, flattened, or modified.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


SUPPORTED_SUFFIXES = {".json", ".yaml", ".yml"}
ID_FIELDS = ("id", "genre_id", "rhythm_id", "maqam_id", "pattern_id", "instrument_id")
KEYED_RECORD_FILES = {"maqamat.yaml"}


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


def _read_documents(path: Path) -> list[Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return [json.loads(text)]
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "YAML import requires the optional dependency: "
            'pip install -e ".[knowledge]"'
        ) from exc
    return list(yaml.safe_load_all(text))


def _records_from_document(
    document: Any, path: Path, index_offset: int = 0
) -> list[KnowledgeRecord]:
    if isinstance(document, list):
        collection, items = path.stem, document
        keyed_items = False
    elif isinstance(document, dict):
        # MAQAM DAW stores rhythm and maqam libraries as {stable_key: record}.
        # Preserve each value as-is and keep the key as importer metadata.
        if path.name.startswith("rhythms.") or path.name in KEYED_RECORD_FILES:
            collection = path.stem
            items = list(document.items())
            keyed_items = True
        elif any(document.get(key) not in (None, "") for key in ID_FIELDS) or (
            "names" in document and "taxonomy" in document
        ):
            # A genre card may itself contain nested rhythms/instruments lists.
            # Recognized record IDs take precedence over envelope-field detection.
            collection, items, keyed_items = path.stem, [document], False
        else:
            collection = str(document.get("collection") or document.get("type") or path.stem)
            items = None
            for key in ("items", "records", "cards", "genres", "rhythms", "maqamat", "instruments", "patterns"):
                if isinstance(document.get(key), list):
                    items = document[key]
                    collection = key
                    break
            if items is None:
                items = [document]
            keyed_items = False
    else:
        raise ValueError("Top-level knowledge document must be an object or a list")

    output: list[KnowledgeRecord] = []
    for local_index, item in enumerate(items):
        if keyed_items:
            source_key, payload = item
            if not isinstance(payload, dict):
                raise ValueError(f"Record {source_key!r} must be an object")
            stable_id = str(source_key)
        else:
            payload = item
            if not isinstance(payload, dict):
                raise ValueError(f"Record {local_index} must be an object")
            stable_id = next(
                (str(payload[key]) for key in ID_FIELDS if payload.get(key) not in (None, "")),
                None,
            )
        output.append(KnowledgeRecord(
            source_path=path.as_posix(),
            collection=collection,
            index=index_offset + local_index,
            stable_id=stable_id,
            payload=payload,
        ))
    return output


def load_knowledge_file(path: str | Path) -> ImportReport:
    source = Path(path)
    if source.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise ValueError(f"Unsupported knowledge file type: {source.suffix}")
    records: list[KnowledgeRecord] = []
    warnings: list[str] = []
    documents = _read_documents(source)
    for document in documents:
        if document is None:
            continue
        records.extend(_records_from_document(document, source, len(records)))
    if not records:
        warnings.append(f"{source}: document contains no records")
    missing_ids = sum(record.stable_id is None for record in records)
    if missing_ids:
        warnings.append(
            f"{source}: {missing_ids} record(s) have no recognized stable ID; source data was preserved"
        )
    return ImportReport(tuple(records), tuple(warnings))


def load_knowledge_directory(path: str | Path) -> ImportReport:
    root = Path(path)
    if not root.is_dir():
        raise NotADirectoryError(root)
    records: list[KnowledgeRecord] = []
    warnings: list[str] = []
    for source in sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in SUPPORTED_SUFFIXES
    ):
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
            warnings.append(
                f"Duplicate stable ID '{record.stable_id}' in collection '{record.collection}'"
            )
        seen.add(key)
    return ImportReport(tuple(records), tuple(warnings))
