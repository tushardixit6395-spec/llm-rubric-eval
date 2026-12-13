"""FastAPI application exposing rubric evaluation operations."""

from fastapi import FastAPI, HTTPException

from llm_eval.exceptions import EvaluationError
from llm_eval.metrics import cohens_kappa
from llm_eval.models import (
    AnnotatorPair,
    EvalResult,
    EvaluateRequest,
    PairwiseOutcome,
    PairwiseRequest,
)
from llm_eval.scorer import RubricScorer

app = FastAPI(
    title="LLM Rubric Evaluation API",
    version="0.1.0",
    description="Evaluate model responses with weighted rubrics and compare annotator labels.",
)


@app.get("/health")
def health() -> dict[str, str]:
    """Return a basic liveness response."""
    return {"status": "ok"}


@app.post("/evaluate", response_model=EvalResult)
def evaluate_response(payload: EvaluateRequest) -> EvalResult:
    """Score one response against a rubric."""
    try:
        return RubricScorer(payload.rubric).evaluate(payload.submission)
    except EvaluationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/compare", response_model=PairwiseOutcome)
def compare_responses(payload: PairwiseRequest) -> PairwiseOutcome:
    """Compare two responses and return the preferred response or a tie."""
    try:
        scorer = RubricScorer(payload.rubric)
        return scorer.compare(payload.response_a, payload.response_b, payload.tie_margin)
    except EvaluationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/agreement/kappa")
def calculate_kappa(payload: AnnotatorPair) -> dict[str, float]:
    """Calculate Cohen's kappa for two annotator label streams."""
    try:
        return {"cohens_kappa": cohens_kappa(payload.labels_a, payload.labels_b)}
    except EvaluationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
