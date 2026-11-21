"""models/schemas.py — Pydantic v2 request/response schemas (one definition per concept)."""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


# ── RAG ───────────────────────────────────────────────────────────────────────

class RagQueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)           # "hi" is a valid message
    session_id: str = "default"
    top_k: int = Field(default=5, ge=1, le=12)


class RagSource(BaseModel):
    id: int
    source: str
    text: str
    score: float
    kind: Literal["text", "summary"] = "text"


class RagQueryResponse(BaseModel):
    answer: str
    abstained: bool
    route: Literal["chat", "question", "overview", "topic", "multi_part"] = "question"
    scope: List[str] = []                       # documents the question was limited to (empty = all)
    rewritten: Optional[str] = None
    parts: List[str] = []
    cited: List[int]
    sources: List[RagSource]
    steps: List[str] = []                       # search steps that ran: search, rewrite, wide
    llm_calls: int = 0
    route_ms: float = 0.0
    retrieval_ms: float
    processing_time_ms: float


class RagLogResponse(BaseModel):
    entries: List[dict]


class RagTurn(BaseModel):
    q: str
    a: str


class RagMemoryResponse(BaseModel):
    session_id: str
    summary: str
    turns: List[RagTurn]
    archived: int


class RagResetResponse(BaseModel):
    cleared_sessions: int


class RagIngestRequest(BaseModel):
    content: str = Field(..., min_length=20)
    source_name: str = "manual-upload"


class RagIngestResponse(BaseModel):
    chunks_added: int
    source_name: str
    message: str


class RagStatsResponse(BaseModel):
    total_chunks: int
    total_sources: int
    sources: List[str]


# ── Compliance ────────────────────────────────────────────────────────────────

class ComplianceRequest(BaseModel):
    document: str = Field(..., min_length=20)
    regulations: List[Literal["GDPR", "CCPA"]] = Field(default=["GDPR", "CCPA"], min_length=1)


class ComplianceItemResult(BaseModel):
    id: str
    key: str
    regulation: str
    title: str
    citation: str
    requirement: str
    status: Literal["disclosed", "unclear", "not_found"]
    quote: str = ""                     # the passage that proves it (disclosed) or might (unclear)
    rejected_quote: str = ""            # a passage the model offered that the checks did not accept
    found_by: str = ""                  # "first read" or "targeted search"
    checks: Dict[str, str] = {}         # the two support-check answers


class ComplianceRegulationResult(BaseModel):
    regulation: str
    name: str
    items: List[ComplianceItemResult]
    disclosed: int = 0
    unclear: int = 0
    not_found: int = 0
    error: str = ""


class ComplianceResponse(BaseModel):
    regulations: List[ComplianceRegulationResult]
    document_chars: int = 0
    truncated: bool = False
    processing_time_ms: float = 0.0
    run_id: str = ""


# ── Due diligence ─────────────────────────────────────────────────────────────

class DiligenceRisk(BaseModel):
    risk: str
    severity: str = "MEDIUM"
    detail: str = ""


class DiligenceResponse(BaseModel):
    summary: str
    financial_highlights: List[str]
    extracted_entities: dict
    ner_entities: List[dict]
    risks: List[dict]
    verdict: str
    verdict_reasoning: str = ""
    worst_case_scenario: str
    confidence_score: float
    rag_context: List[dict] = []
    processing_time_ms: float
    risk_counts: Dict[str, int] = {}
    run_id: str = ""                      # the saved copy of this run (empty if saving failed)
    facts: List[dict] = []                # verified figures, each with the filing's own sentence
    verification: dict = {}               # claims checked / verified / dropped, and how much of the filing was read


# ── Knowledge graph ───────────────────────────────────────────────────────────

class KGBuildRequest(BaseModel):
    text: str = Field(..., min_length=20)
    graph_id: str = "default"
    doc_id: str = "doc"
    reset: bool = False


class KGAskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=300)
    with_passages: bool = True


class KGFromKBRequest(BaseModel):
    graph_id: str = "knowledge-base"
    reset: bool = True


class KGNodeModel(BaseModel):
    id: str
    label: str
    type: str
    mentions: int
    aliases: List[str]
    degree: int
    importance: float
    community: int = -1


class KGEvidence(BaseModel):
    sentence: str
    doc: str


class KGEdgeModel(BaseModel):
    source: str
    target: str
    relation: str
    negated: bool
    support: int
    evidence: List[KGEvidence]
    category: str = "OTHER"
    year: Optional[int] = None
    amount: Optional[str] = None
    docs: List[str] = []


class KGGraphResponse(BaseModel):
    graph_id: str
    focus: Optional[str] = None
    nodes: List[KGNodeModel]
    edges: List[KGEdgeModel]


class KGBuildResponse(BaseModel):
    stats: dict
    build: dict
    graph: KGGraphResponse


class KGPathResponse(BaseModel):
    path: List[str]
    hops: Optional[int]
    steps: List[dict] = []
    graph: KGGraphResponse


# ── Evals ─────────────────────────────────────────────────────────────────────

class EvalRunRequest(BaseModel):
    suites: List[str] = []
    limit: Optional[int] = None


class EvalSuiteResult(BaseModel):
    suite: str
    title: str
    dataset: str
    n: int
    metrics: Dict[str, Any]
    tables: Dict[str, Any] = {}
    notes: List[str] = []
    ran_at: str = ""
    duration_s: float = 0.0
