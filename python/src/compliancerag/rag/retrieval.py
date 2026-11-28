"""BM25 + vector hybrid retrieval with RRF, ACL filtering and lexical re-ranking."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from compliancerag.rag.ingest import Chunk

STOPWORDS = frozenset(
    [
        "a",
        "an",
        "the",
        "is",
        "are",
        "was",
        "were",
        "be",
        "been",
        "of",
        "to",
        "in",
        "on",
        "for",
        "and",
        "or",
        "with",
        "by",
        "at",
        "as",
        "from",
        "that",
        "this",
        "it",
        "its",
        "what",
        "which",
        "who",
        "when",
        "how",
        "do",
        "does",
        "can",
        "must",
        "should",
        "may",
        "will",
        "i",
        "we",
        "you",
        "they",
        "my",
        "our",
        "your",
        "their",
    ]
)


def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


class Bm25:
    def __init__(self, docs: Sequence[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.k1, self.b = k1, b
        self.tokens = [tokenize(d) for d in docs]
        self.avgdl = sum(len(t) for t in self.tokens) / max(len(self.tokens), 1)
        df: Counter[str] = Counter(term for toks in self.tokens for term in set(toks))
        n = len(self.tokens)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.tf = [Counter(t) for t in self.tokens]

    def scores(self, query: str) -> np.ndarray:
        q = tokenize(query)
        out = np.zeros(len(self.tokens))
        for i, (tf, toks) in enumerate(zip(self.tf, self.tokens, strict=True)):
            norm = self.k1 * (1 - self.b + self.b * len(toks) / self.avgdl)
            out[i] = sum(
                self.idf.get(t, 0.0) * tf[t] * (self.k1 + 1) / (tf[t] + norm) for t in q if t in tf
            )
        return out


class EmbeddingPort(Protocol):
    def fit(self, docs: Sequence[str]) -> None: ...

    def similarities(self, query: str) -> np.ndarray: ...


class TfidfEmbedding:
    """Sparse stand-in for a neural embedding model, behind the same port."""

    def __init__(self) -> None:
        self._vectorizer = TfidfVectorizer(
            ngram_range=(1, 2), sublinear_tf=True, stop_words="english"
        )
        self._matrix: object = None

    def fit(self, docs: Sequence[str]) -> None:
        self._matrix = self._vectorizer.fit_transform(docs)

    def similarities(self, query: str) -> np.ndarray:
        q = self._vectorizer.transform([query])
        return np.asarray((self._matrix @ q.T).toarray()).ravel()


def rrf(rankings: Sequence[Sequence[int]], k: int = 60) -> dict[int, float]:
    fused: dict[int, float] = {}
    for ranking in rankings:
        for rank, idx in enumerate(ranking):
            fused[idx] = fused.get(idx, 0.0) + 1.0 / (k + rank + 1)
    return fused


def rerank_score(query: str, chunk: Chunk) -> float:
    q = set(tokenize(query))
    if not q:
        return 0.0
    text_tokens = set(tokenize(chunk.text))
    section_tokens = set(tokenize(chunk.section + " " + chunk.title))
    coverage = len(q & text_tokens) / len(q)
    title_bonus = 0.3 * len(q & section_tokens) / len(q)
    bigrams = {" ".join(p) for p in zip(tokenize(query), tokenize(query)[1:], strict=False)}
    phrase_bonus = 0.2 * any(b in " ".join(tokenize(chunk.text)) for b in bigrams)
    return coverage + title_bonus + phrase_bonus


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


class HybridRetriever:
    def __init__(self, chunks: Sequence[Chunk], embedding: EmbeddingPort | None = None) -> None:
        self.chunks = list(chunks)
        texts = [f"{c.title}. {c.section}. {c.text}" for c in self.chunks]
        self.bm25 = Bm25(texts)
        self.embedding = embedding or TfidfEmbedding()
        self.embedding.fit(texts)

    def retrieve(self, query: str, roles: set[str], k: int = 5, candidates: int = 20) -> list[Hit]:
        allowed = [i for i, c in enumerate(self.chunks) if c.roles & roles]
        if not allowed or not tokenize(query):
            return []
        bm = self.bm25.scores(query)
        vec = self.embedding.similarities(query)
        by_bm = sorted((i for i in allowed if bm[i] > 0), key=lambda i: -bm[i])[:candidates]
        by_vec = sorted((i for i in allowed if vec[i] > 0), key=lambda i: -vec[i])[:candidates]
        fused = rrf([by_bm, by_vec])
        reranked = sorted(
            fused, key=lambda i: -(rerank_score(query, self.chunks[i]) + 10 * fused[i])
        )
        return [
            Hit(self.chunks[i], round(rerank_score(query, self.chunks[i]), 4)) for i in reranked[:k]
        ]
