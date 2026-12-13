"""Tests for rubric validation, scoring, and pairwise comparison."""

import pytest

from llm_eval.exceptions import SubmissionValidationError
from llm_eval.models import CriterionScore, ModelResponseEval, Rubric, RubricCriterion
from llm_eval.scorer import RubricScorer


def test_evaluate_passing_submission(
    coding_rubric: Rubric,
    strong_submission: ModelResponseEval,
) -> None:
    result = RubricScorer(coding_rubric).evaluate(strong_submission)
    assert result.passed is True
    assert result.fatal_triggered is False
    assert result.weighted_score == pytest.approx(0.9)


def test_fatal_criterion_forces_failure(
    coding_rubric: Rubric, fatal_submission: ModelResponseEval
) -> None:
    rubric = coding_rubric.model_copy(update={"pass_threshold": 0.4})
    result = RubricScorer(rubric).evaluate(fatal_submission)
    assert result.weighted_score == pytest.approx(0.5)
    assert result.fatal_triggered is True
    assert result.passed is False


@pytest.mark.parametrize("weights", [(0.5, 0.4), (0.6, 0.6)])
def test_invalid_weight_sum_raises(weights: tuple[float, float]) -> None:
    with pytest.raises(ValueError):
        Rubric(
            rubric_id="bad",
            criteria=[
                RubricCriterion(name="a", weight=weights[0]),
                RubricCriterion(name="b", weight=weights[1]),
            ],
        )


def test_score_above_max_raises(coding_rubric: Rubric) -> None:
    submission = ModelResponseEval(
        sample_id="s-1",
        model_name="m",
        scores=[
            CriterionScore(criterion_name="correctness", score=6, rationale="Out of range."),
            CriterionScore(criterion_name="edge_cases", score=3, rationale="Moderate coverage."),
            CriterionScore(criterion_name="clarity", score=3, rationale="Clear enough."),
        ],
    )
    with pytest.raises(SubmissionValidationError):
        RubricScorer(coding_rubric).evaluate(submission)


def test_pairwise_fatal_override(
    coding_rubric: Rubric,
    strong_submission: ModelResponseEval,
    fatal_submission: ModelResponseEval,
) -> None:
    outcome = RubricScorer(coding_rubric).compare(fatal_submission, strong_submission)
    assert outcome.winner == "B"


def test_missing_criterion_is_rejected(
    coding_rubric: Rubric, strong_submission: ModelResponseEval
) -> None:
    incomplete = strong_submission.model_copy(update={"scores": strong_submission.scores[:2]})
    with pytest.raises(SubmissionValidationError, match="Criteria mismatch"):
        RubricScorer(coding_rubric).evaluate(incomplete)
