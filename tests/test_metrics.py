"""Tests for annotator agreement and batch summaries."""

import pytest

from llm_eval.exceptions import AgreementCalculationError
from llm_eval.metrics import cohens_kappa, summarize_batch
from llm_eval.models import EvalResult, FailureTag


@pytest.mark.parametrize(
    ("labels_a", "labels_b", "expected"),
    [
        (["A", "B", "A", "B"], ["A", "B", "A", "B"], 1.0),
        (["A", "A", "B", "B"], ["A", "B", "A", "B"], 0.0),
        (["A", "A", "A"], ["A", "A", "A"], 1.0),
    ],
)
def test_cohens_kappa(labels_a: list[str], labels_b: list[str], expected: float) -> None:
    assert cohens_kappa(labels_a, labels_b) == pytest.approx(expected)


def test_cohens_kappa_mismatched_lengths() -> None:
    with pytest.raises(AgreementCalculationError):
        cohens_kappa(["A", "B"], ["A"])


def test_summarize_batch() -> None:
    results = [
        EvalResult(
            sample_id="1", model_name="m1", weighted_score=0.9, passed=True,
            fatal_triggered=False, failure_tags=[],
        ),
        EvalResult(
            sample_id="2", model_name="m1", weighted_score=0.4, passed=False,
            fatal_triggered=True, failure_tags=[FailureTag.HALLUCINATION],
        ),
    ]
    summary = summarize_batch(results)
    assert summary.total == 2
    assert summary.pass_rate == pytest.approx(0.5)
    assert summary.fatal_failures == 1
    assert summary.failure_tag_counts == {"hallucination": 1}


def test_summarize_empty_batch() -> None:
    summary = summarize_batch([])
    assert summary.total == 0
    assert summary.pass_rate == 0.0
    assert summary.mean_score == 0.0
