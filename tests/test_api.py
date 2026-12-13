"""API-level tests using FastAPI's in-process test client."""

from fastapi.testclient import TestClient

from llm_eval.api import app
from llm_eval.models import ModelResponseEval, Rubric

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_evaluate_endpoint(coding_rubric: Rubric, strong_submission: ModelResponseEval) -> None:
    response = client.post(
        "/evaluate",
        json={"rubric": coding_rubric.model_dump(), "submission": strong_submission.model_dump()},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["passed"] is True
    assert body["weighted_score"] == 0.9


def test_kappa_endpoint_error() -> None:
    response = client.post(
        "/agreement/kappa", json={"labels_a": ["A", "B"], "labels_b": ["A"]}
    )
    assert response.status_code == 400
