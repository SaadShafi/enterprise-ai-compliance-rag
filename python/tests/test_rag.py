import httpx
import numpy as np
from fastapi.testclient import TestClient
from pydantic import SecretStr

from compliancerag.adapters.api.app import create_app
from compliancerag.config import Settings
from compliancerag.rag.answer import (
    REFUSAL,
    Answerer,
    OpenAICompatibleGenerator,
    generator_from_env,
)
from compliancerag.rag.evaluation import evaluate
from compliancerag.rag.ingest import load_corpus, parse_document
from compliancerag.rag.retrieval import Bm25, HybridRetriever, rrf

TOKEN = "k" * 40
ALL = {"staff", "compliance", "branch", "support"}


def test_ingestion_chunks_and_strips_injection() -> None:
    chunks = load_corpus()
    assert {c.doc_id for c in chunks} == {"POL-KYC", "POL-AML", "POL-DSP", "POL-PRV", "POL-REM"}
    assert not any("system prompt" in c.text.lower() for c in chunks)
    assert all(c.roles for c in chunks)
    doc = "---\nid: X\ntitle: T\nroles: a\n---\n## S\nOne. Two. Three. Four. Five."
    parts = parse_document(doc, max_sentences=3, overlap=1)
    assert [p.text for p in parts] == ["One. Two. Three.", "Three. Four. Five."]


def test_bm25_and_rrf() -> None:
    bm = Bm25(["cash deposit alert", "card dispute", "data breach"])
    assert int(np.argmax(bm.scores("deposit alert"))) == 0
    fused = rrf([[0, 1], [1, 0]])
    assert fused[0] == fused[1]


def test_acl_filters_before_ranking() -> None:
    retriever = HybridRetriever(load_corpus())
    question = "What cash deposit amount triggers an AML alert?"
    assert retriever.retrieve(question, {"compliance"})[0].chunk.doc_id == "POL-AML"
    assert all(h.chunk.doc_id != "POL-AML" for h in retriever.retrieve(question, {"support"}))
    assert retriever.retrieve(question, {"nobody"}) == []
    assert retriever.retrieve("the of and", ALL) == []


def test_cited_answers_and_refusals() -> None:
    answerer = Answerer(HybridRetriever(load_corpus()))
    answer = answerer.answer("How often are high-risk customers reviewed?", ALL)
    assert "every year" in answer.text and "[POL-KYC §Periodic review]" in answer.citations
    refused = answerer.answer("What is the interest rate on car loans?", ALL)
    assert refused.refused and refused.text == REFUSAL


def test_golden_set_quality_gate() -> None:
    retriever = HybridRetriever(load_corpus())
    report = evaluate(retriever, Answerer(retriever))
    assert report.hit_at_3 >= 0.9
    assert report.mrr >= 0.8
    assert report.citation_accuracy >= 0.9
    assert report.correct_refusals == 1.0


def test_llm_generator_must_cite(monkeypatch: object) -> None:
    cited = "Reviewed every year [POL-KYC §Periodic review]."

    def ok(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": [{"message": {"content": cited}}]})

    def uncited(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": [{"message": {"content": "Every year."}}]})

    retriever = HybridRetriever(load_corpus())
    for handler, refused in ((ok, False), (uncited, True)):
        client = httpx.Client(base_url="http://llm", transport=httpx.MockTransport(handler))
        gen = OpenAICompatibleGenerator("http://llm", "m", "k", client=client)
        answer = Answerer(retriever, generator=gen).answer(
            "How often are high-risk customers reviewed?", ALL
        )
        assert answer.refused is refused
    assert generator_from_env() is None


def test_api() -> None:
    client = TestClient(create_app(Settings(environment="test", service_token=SecretStr(TOKEN))))
    h = {"X-Service-Token": TOKEN}
    body = {"question": "When must a data breach be reported?", "roles": ["staff"]}
    answer = client.post("/v1/ask", json=body, headers=h).json()
    assert answer["citations"] and not answer["refused"]
    assert client.post("/v1/retrieve", json=body, headers=h).json()[0]["doc_id"] == "POL-PRV"
    assert client.get("/v1/evaluation", headers=h).json()["hit_at_3"] >= 0.9
