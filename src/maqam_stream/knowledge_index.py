"""Review-gated in-memory index for source-linked musical knowledge."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .knowledge_import import KnowledgeRecord, load_knowledge_archive
from .source_adapters import AdaptedKnowledge, CATEGORIES, adapt_records


@dataclass(frozen=True)
class KnowledgeResolution:
    status: str
    record: AdaptedKnowledge | None
    candidate: AdaptedKnowledge | None
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class ResolvedProfileReference:
    field: str
    category: str
    source_ref: str
    weight: float | None
    resolution: KnowledgeResolution


@dataclass(frozen=True)
class GenreProfileResolution:
    genre: KnowledgeResolution
    references: tuple[ResolvedProfileReference, ...]
    warnings: tuple[str, ...]


class KnowledgeIndex:
    """Index adapted knowledge while keeping research and production access separate."""

    def __init__(self, source_records: Iterable[KnowledgeRecord]):
        self.archive_sha256: str | None = None
        self.import_warnings: tuple[str, ...] = ()
        self._all_records: tuple[AdaptedKnowledge, ...] = adapt_records(source_records)
        self._by_category_and_id: dict[tuple[str, str], list[AdaptedKnowledge]] = {}
        self._by_knowledge_id: dict[str, AdaptedKnowledge] = {}
        for record in self._all_records:
            self._by_knowledge_id[record.knowledge_id] = record
            if record.source_stable_id is not None:
                key = (record.category, record.source_stable_id)
                self._by_category_and_id.setdefault(key, []).append(record)

    @classmethod
    def from_archive(cls, path: str | Path) -> "KnowledgeIndex":
        """Build a review-gated index directly from a versioned ZIP knowledge pack."""
        report = load_knowledge_archive(path)
        index = cls(report.records)
        index.archive_sha256 = report.archive_sha256
        index.import_warnings = report.warnings
        return index

    @property
    def production_record_count(self) -> int:
        return sum(record.production_eligible for record in self._all_records)

    @property
    def records(self) -> tuple[AdaptedKnowledge, ...]:
        """Production-eligible records only; use research_records explicitly for unreviewed data."""
        return self.list_records()

    @property
    def research_records(self) -> tuple[AdaptedKnowledge, ...]:
        """All adapted records, including blocked research-only entries."""
        return self.list_records(include_research=True)

    def list_records(
        self,
        category: str | None = None,
        *,
        include_research: bool = False,
    ) -> tuple[AdaptedKnowledge, ...]:
        if category is not None and category not in CATEGORIES:
            raise ValueError(f"Unknown knowledge category: {category}")
        return tuple(
            record for record in self._all_records
            if (category is None or record.category == category)
            and (include_research or record.production_eligible)
        )

    def lookup(
        self,
        category: str,
        source_stable_id: str,
        *,
        include_research: bool = False,
    ) -> KnowledgeResolution:
        if category not in CATEGORIES:
            raise ValueError(f"Unknown knowledge category: {category}")
        matches = self._by_category_and_id.get((category, source_stable_id), [])
        if not matches:
            return KnowledgeResolution(
                status="not_found", record=None, candidate=None,
                warnings=(f"No {category} source record found for ID {source_stable_id!r}",),
            )
        if len(matches) > 1:
            ids = tuple(item.knowledge_id for item in matches)
            return KnowledgeResolution(
                status="ambiguous", record=None, candidate=None,
                warnings=(f"Source ID {source_stable_id!r} is ambiguous in {category}: {ids}",),
            )
        candidate = matches[0]
        if not candidate.production_eligible and not include_research:
            return KnowledgeResolution(
                status="blocked", record=None, candidate=candidate,
                warnings=(
                    f"{candidate.knowledge_id} is research-only; review/provenance gate is not satisfied",
                    *candidate.warnings,
                ),
            )
        if candidate.production_eligible:
            return KnowledgeResolution(status="found", record=candidate, candidate=candidate, warnings=())
        return KnowledgeResolution(
            status="research_only", record=candidate, candidate=candidate,
            warnings=candidate.warnings,
        )

    def get_by_knowledge_id(
        self,
        knowledge_id: str,
        *,
        include_research: bool = False,
    ) -> KnowledgeResolution:
        """Resolve an exact envelope ID without bypassing the production gate."""
        candidate = self._by_knowledge_id.get(knowledge_id)
        if candidate is None:
            return KnowledgeResolution(
                status="not_found", record=None, candidate=None,
                warnings=(f"No knowledge envelope found for ID {knowledge_id!r}",),
            )
        if not candidate.production_eligible and not include_research:
            return KnowledgeResolution(
                status="blocked", record=None, candidate=candidate,
                warnings=(f"{knowledge_id} is research-only; review/provenance gate is not satisfied", *candidate.warnings),
            )
        if candidate.production_eligible:
            return KnowledgeResolution(status="found", record=candidate, candidate=candidate, warnings=())
        return KnowledgeResolution(status="research_only", record=candidate, candidate=candidate, warnings=candidate.warnings)


    def lookup_knowledge_id(
        self,
        knowledge_id: str,
        *,
        include_research: bool = False,
    ) -> KnowledgeResolution:
        """Resolve an exact envelope ID without guessing a category or stable source ID."""
        candidate = self._by_knowledge_id.get(knowledge_id)
        if candidate is None:
            return KnowledgeResolution(
                status="not_found", record=None, candidate=None,
                warnings=(f"No knowledge envelope found for ID {knowledge_id!r}",),
            )
        if not candidate.production_eligible and not include_research:
            return KnowledgeResolution(
                status="blocked", record=None, candidate=candidate,
                warnings=(f"{knowledge_id} is research-only; review/provenance gate is not satisfied", *candidate.warnings),
            )
        if candidate.production_eligible:
            return KnowledgeResolution("found", candidate, candidate, ())
        return KnowledgeResolution(
            "research_only", candidate, candidate, candidate.warnings
        )

    def resolve_genre_profile(
        self,
        source_stable_id: str,
        *,
        include_research: bool = False,
    ) -> GenreProfileResolution:
        """Resolve weighted rhythm/maqam/harmony links from one genre profile."""
        genre = self.lookup("genre", source_stable_id, include_research=include_research)
        if genre.record is None:
            return GenreProfileResolution(genre=genre, references=(), warnings=genre.warnings)
        profile = genre.record.normalized_fields or {}
        if profile.get("record_type") != "genre_style_card":
            warning = f"{source_stable_id!r} is not a normalized genre style card"
            return GenreProfileResolution(genre=genre, references=(), warnings=(warning,))
        reference_fields = (
            ("rhythm_refs", "rhythm"),
            ("maqam_refs", "maqam"),
            ("progression_refs", "harmony"),
            ("chord_vocabulary_refs", "harmony"),
        )
        resolved: list[ResolvedProfileReference] = []
        warnings: list[str] = []
        for field, category in reference_fields:
            for entry in profile.get(field, []):
                if isinstance(entry, dict):
                    source_ref = entry.get("ref") or entry.get("id")
                    weight_value = entry.get("weight")
                    weight = float(weight_value) if isinstance(weight_value, (int, float)) and not isinstance(weight_value, bool) else None
                elif isinstance(entry, str):
                    source_ref, weight = entry, None
                else:
                    continue
                if not isinstance(source_ref, str) or not source_ref.strip():
                    continue
                resolution = self.lookup(category, source_ref, include_research=include_research)
                resolved.append(ResolvedProfileReference(field, category, source_ref, weight, resolution))
                if resolution.status in {"not_found", "blocked", "ambiguous"}:
                    warnings.extend(resolution.warnings)
        return GenreProfileResolution(genre=genre, references=tuple(resolved), warnings=tuple(warnings))

    def search(
        self,
        query: str,
        category: str | None = None,
        *,
        include_research: bool = False,
    ) -> tuple[AdaptedKnowledge, ...]:
        if category is not None and category not in CATEGORIES:
            raise ValueError(f"Unknown knowledge category: {category}")
        needle = query.strip().casefold()
        if not needle:
            return ()
        matches = []
        for record in self._all_records:
            if category is not None and record.category != category:
                continue
            if not include_research and not record.production_eligible:
                continue
            searchable = " ".join((
                record.display_name,
                record.source_stable_id or "",
                *record.tags,
            )).casefold()
            if needle in searchable:
                matches.append(record)
        return tuple(matches)
