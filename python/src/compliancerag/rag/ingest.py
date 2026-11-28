"""Load Markdown policies with front matter and chunk them by section and sentence."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from importlib import resources

INJECTION = re.compile(
    r"(?i)\b(ignore|disregard|forget)\b.{0,40}\b(previous|prior|above)\b.{0,20}\binstructions?\b"
    r"|reveal (the )?system prompt"
)


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    section: str
    text: str
    roles: frozenset[str] = field(default_factory=frozenset)
    version: str = ""


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def is_injection(sentence: str) -> bool:
    return bool(INJECTION.search(sentence))


def parse_document(raw: str, max_sentences: int = 3, overlap: int = 1) -> list[Chunk]:
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---"):
        _, header, body = raw.split("---", 2)
        for line in header.strip().splitlines():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    doc_id = meta.get("id", "DOC")
    roles = frozenset(r.strip() for r in meta.get("roles", "").split(",") if r.strip())
    chunks: list[Chunk] = []
    for block in re.split(r"(?m)^## ", body)[1:]:
        section, _, text = block.partition("\n")
        sentences = [s for s in split_sentences(" ".join(text.split())) if not is_injection(s)]
        step = max(max_sentences - overlap, 1)
        for i in range(0, max(len(sentences), 1), step):
            window = sentences[i : i + max_sentences]
            if not window:
                continue
            chunks.append(
                Chunk(
                    f"{doc_id}#{section.strip()}#{i}",
                    doc_id,
                    meta.get("title", doc_id),
                    section.strip(),
                    " ".join(window),
                    roles,
                    meta.get("version", ""),
                )
            )
            if i + max_sentences >= len(sentences):
                break
    return chunks


def load_corpus() -> list[Chunk]:
    folder = resources.files("compliancerag.data.policies")
    chunks: list[Chunk] = []
    for entry in sorted(folder.iterdir(), key=lambda e: e.name):
        if entry.name.endswith(".md"):
            chunks.extend(parse_document(entry.read_text(encoding="utf-8")))
    return chunks
