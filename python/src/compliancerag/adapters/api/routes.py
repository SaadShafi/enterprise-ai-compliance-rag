"""RAG endpoints. Roles are supplied by the trusted Java layer, taken from the user's JWT."""

from __future__ import annotations

from dataclasses import asdict
from functools import lru_cache

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from compliancerag.rag.answer import Answerer, generator_from_env
from compliancerag.rag.evaluation import evaluate
from compliancerag.rag.ingest import load_corpus
from compliancerag.rag.retrieval import HybridRetriever

Role = str


@lru_cache(maxsize=1)
def engine() -> tuple[HybridRetriever, Answerer]:
    retriever = HybridRetriever(load_corpus())
    return retriever, Answerer(retriever, generator=generator_from_env())


class AskIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=3, max_length=1_000)
    roles: list[str] = Field(min_length=1, max_length=20)


class AskOut(BaseModel):
    answer: str
    citations: list[str]
    confidence: float
    refused: bool


class ChunkOut(BaseModel):
    doc_id: str
    section: str
    text: str
    score: float


def build_router() -> APIRouter:
    router = APIRouter(prefix="/v1")

    @router.post("/ask", response_model=AskOut)
    def ask(body: AskIn) -> AskOut:
        answer = engine()[1].answer(body.question, set(body.roles))
        return AskOut(
            answer=answer.text,
            citations=answer.citations,
            confidence=answer.confidence,
            refused=answer.refused,
        )

    @router.post("/retrieve", response_model=list[ChunkOut])
    def retrieve(body: AskIn) -> list[ChunkOut]:
        hits = engine()[0].retrieve(body.question, set(body.roles))
        return [
            ChunkOut(
                doc_id=h.chunk.doc_id, section=h.chunk.section, text=h.chunk.text, score=h.score
            )
            for h in hits
        ]

    @router.get("/evaluation")
    def evaluation() -> dict[str, float]:
        retriever, answerer = engine()
        return {k: float(v) for k, v in asdict(evaluate(retriever, answerer)).items()}

    return router
