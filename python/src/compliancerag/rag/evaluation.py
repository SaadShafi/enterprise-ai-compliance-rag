"""Golden-set evaluation: hit@k, MRR, citation accuracy, refusal correctness."""

from __future__ import annotations

from dataclasses import dataclass

from compliancerag.rag.answer import Answerer
from compliancerag.rag.retrieval import HybridRetriever

ALL_ROLES = {"staff", "compliance", "branch", "support"}

GOLDEN: list[tuple[str, set[str], str | None]] = [
    ("How often are high-risk customers reviewed?", ALL_ROLES, "POL-KYC"),
    ("Is biometric verification required for new accounts?", ALL_ROLES, "POL-KYC"),
    ("How long must KYC records be retained?", ALL_ROLES, "POL-KYC"),
    ("What cash deposit amount triggers an AML alert?", {"compliance"}, "POL-AML"),
    (
        "Within how many days must a suspicious transaction report be filed?",
        {"compliance"},
        "POL-AML",
    ),
    ("How long does a customer have to dispute a card transaction?", {"support"}, "POL-DSP"),
    ("When is provisional credit given for disputes?", {"branch"}, "POL-DSP"),
    ("When must a data breach be reported?", {"staff"}, "POL-PRV"),
    ("Can customer data be shared with third parties?", {"support"}, "POL-PRV"),
    ("How fast are Raast remittances credited?", {"branch"}, "POL-REM"),
    # access control: support staff must not see AML standards
    ("What cash deposit amount triggers an AML alert?", {"support"}, None),
    # out of scope: must refuse
    ("What is the interest rate on car loans?", ALL_ROLES, None),
]


@dataclass(frozen=True)
class EvalReport:
    questions: int
    hit_at_3: float
    mrr: float
    citation_accuracy: float
    correct_refusals: float


def evaluate(retriever: HybridRetriever, answerer: Answerer) -> EvalReport:
    hits = rr = cites = refusals = answerable = unanswerable = 0.0
    for question, roles, expected in GOLDEN:
        ranked = [h.chunk.doc_id for h in retriever.retrieve(question, roles)]
        answer = answerer.answer(question, roles)
        if expected is None:
            unanswerable += 1
            refusals += answer.refused
            continue
        answerable += 1
        hits += expected in ranked[:3]
        rr += 1 / (ranked.index(expected) + 1) if expected in ranked else 0
        cites += any(expected in c for c in answer.citations)
    return EvalReport(
        len(GOLDEN),
        round(hits / answerable, 3),
        round(rr / answerable, 3),
        round(cites / answerable, 3),
        round(refusals / max(unanswerable, 1), 3),
    )
