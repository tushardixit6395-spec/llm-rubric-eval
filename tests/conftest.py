"""Shared fixtures for the evaluation test suite."""

import pytest

from llm_eval.models import CriterionScore, FailureTag, ModelResponseEval, Rubric, RubricCriterion


@pytest.fixture
def coding_rubric() -> Rubric:
    return Rubric(
        rubric_id="py-coding-v1",
        pass_threshold=0.75,
        criteria=[
            RubricCriterion(name="correctness", weight=0.5, max_score=5, is_fatal=True),
            RubricCriterion(name="edge_cases", weight=0.3, max_score=5),
            RubricCriterion(name="clarity", weight=0.2, max_score=5),
        ],
    )


@pytest.fixture
def strong_submission() -> ModelResponseEval:
    return ModelResponseEval(
        sample_id="task-101",
        model_name="model-alpha",
        scores=[
            CriterionScore(criterion_name="correctness", score=5, rationale="All tests pass."),
            CriterionScore(criterion_name="edge_cases", score=4, rationale="Handles empty list."),
            CriterionScore(criterion_name="clarity", score=4, rationale="Readable naming."),
        ],
    )


@pytest.fixture
def fatal_submission() -> ModelResponseEval:
    return ModelResponseEval(
        sample_id="task-101",
        model_name="model-beta",
        scores=[
            CriterionScore(criterion_name="correctness", score=0, rationale="Syntax failure."),
            CriterionScore(criterion_name="edge_cases", score=5, rationale="Listed edge cases."),
            CriterionScore(criterion_name="clarity", score=5, rationale="Well formatted."),
        ],
        failure_tags=[FailureTag.LOGIC_BUG],
    )
