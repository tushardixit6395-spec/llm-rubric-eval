"""Weighted rubric scoring and pairwise response comparison."""

import logging
import math
import time
from collections.abc import Callable
from functools import wraps
from typing import Literal

from llm_eval.exceptions import InvalidRubricError, SubmissionValidationError
from llm_eval.models import (
    CriterionScore,
    EvalResult,
    ModelResponseEval,
    PairwiseOutcome,
    Rubric,
    RubricCriterion,
)

logger = logging.getLogger(__name__)


def timed_call[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    """Log execution duration at debug level without changing return values."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            logger.debug("%s finished in %.2f ms", func.__qualname__, elapsed_ms)

    return wrapper


class RubricScorer:
    """Score model responses against a validated weighted rubric."""

    def __init__(self, rubric: Rubric) -> None:
        self.rubric = rubric
        self._criteria: dict[str, RubricCriterion] = {}
        self._validate_rubric()

    def _validate_rubric(self) -> None:
        total_weight = 0.0

        for criterion in self.rubric.criteria:
            if criterion.name in self._criteria:
                raise InvalidRubricError(
                    f"Duplicate criterion: '{criterion.name}'"
                )

            self._criteria[criterion.name] = criterion
            total_weight += criterion.weight

        if not math.isclose(total_weight, 1.0, abs_tol=1e-6):
            raise InvalidRubricError(
                f"Rubric weights must sum to 1.0, got {total_weight:.4f}"
            )

    @timed_call
    def evaluate(self, submission: ModelResponseEval) -> EvalResult:
        score_map: dict[str, CriterionScore] = {}

        for item in submission.scores:
            if item.criterion_name in score_map:
                raise SubmissionValidationError(
                    f"Duplicate score for criterion '{item.criterion_name}'"
                )

            score_map[item.criterion_name] = item

        expected = set(self._criteria)
        provided = set(score_map)

        if provided != expected:
            missing = sorted(expected - provided)
            extra = sorted(provided - expected)

            raise SubmissionValidationError(
                f"Criteria mismatch (missing={missing}, unexpected={extra})"
            )

        weighted_total = 0.0
        fatal_triggered = False

        for name, criterion in self._criteria.items():
            entry = score_map[name]

            if entry.score > criterion.max_score:
                raise SubmissionValidationError(
                    f"Score {entry.score} exceeds max "
                    f"{criterion.max_score} for '{name}'"
                )

            if criterion.is_fatal and entry.score == 0:
                fatal_triggered = True

            weighted_total += (
                entry.score / criterion.max_score
            ) * criterion.weight

        final_score = round(weighted_total, 4)
        passed = (
            not fatal_triggered
            and final_score >= self.rubric.pass_threshold
        )

        return EvalResult(
            sample_id=submission.sample_id,
            model_name=submission.model_name,
            weighted_score=final_score,
            passed=passed,
            fatal_triggered=fatal_triggered,
            failure_tags=submission.failure_tags,
        )

    def compare(
        self,
        response_a: ModelResponseEval,
        response_b: ModelResponseEval,
        tie_margin: float = 0.02,
    ) -> PairwiseOutcome:
        if not 0.0 <= tie_margin <= 0.2:
            raise ValueError("tie_margin must be between 0.0 and 0.2")

        result_a = self.evaluate(response_a)
        result_b = self.evaluate(response_b)

        difference = round(
            result_a.weighted_score - result_b.weighted_score,
            4,
        )

        winner: Literal["A", "B", "tie"]

        if result_a.fatal_triggered != result_b.fatal_triggered:
            winner = "B" if result_a.fatal_triggered else "A"
        elif abs(difference) <= tie_margin:
            winner = "tie"
        else:
            winner = "A" if difference > 0 else "B"

        return PairwiseOutcome(
            winner=winner,
            score_a=result_a.weighted_score,
            score_b=result_b.weighted_score,
            margin=abs(difference),
        )
