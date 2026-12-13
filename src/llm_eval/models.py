"""Validated data models for rubric-based LLM evaluation."""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class FailureTag(StrEnum):
    HALLUCINATION = "hallucination"
    LOGIC_BUG = "logic_bug"
    EDGE_CASE_MISS = "edge_case_miss"
    INSTRUCTION_VIOLATION = "instruction_violation"
    FORMAT_ERROR = "format_error"
    SAFETY_RISK = "safety_risk"


class RubricCriterion(BaseModel):
    name: str = Field(min_length=1)
    weight: float = Field(gt=0.0, le=1.0)
    max_score: int = Field(default=5, ge=1, le=5)
    is_fatal: bool = False
    description: str = ""


class Rubric(BaseModel):
    rubric_id: str = Field(min_length=1)
    version: str = "1.0"
    criteria: list[RubricCriterion] = Field(min_length=1)
    pass_threshold: float = Field(default=0.75, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validate_criteria(self) -> "Rubric":
        names = [criterion.name for criterion in self.criteria]
        if len(names) != len(set(names)):
            raise ValueError("Criterion names must be unique")
        total_weight = sum(criterion.weight for criterion in self.criteria)
        if abs(total_weight - 1.0) > 1e-6:
            raise ValueError(f"Rubric weights must sum to 1.0, got {total_weight:.4f}")
        return self


class CriterionScore(BaseModel):
    criterion_name: str = Field(min_length=1)
    score: int = Field(ge=0)
    rationale: str = Field(min_length=5)


class ModelResponseEval(BaseModel):
    sample_id: str = Field(min_length=1)
    model_name: str = Field(min_length=1)
    scores: list[CriterionScore] = Field(min_length=1)
    failure_tags: list[FailureTag] = Field(default_factory=list)


class EvalResult(BaseModel):
    sample_id: str
    model_name: str
    weighted_score: float
    passed: bool
    fatal_triggered: bool
    failure_tags: list[FailureTag]


class EvaluateRequest(BaseModel):
    rubric: Rubric
    submission: ModelResponseEval


class PairwiseRequest(BaseModel):
    rubric: Rubric
    response_a: ModelResponseEval
    response_b: ModelResponseEval
    tie_margin: float = Field(default=0.02, ge=0.0, le=0.2)


class PairwiseOutcome(BaseModel):
    winner: Literal["A", "B", "tie"]
    score_a: float
    score_b: float
    margin: float


class AnnotatorPair(BaseModel):
    labels_a: list[str] = Field(min_length=1)
    labels_b: list[str] = Field(min_length=1)


class BatchSummary(BaseModel):
    total: int
    pass_rate: float
    mean_score: float
    fatal_failures: int
    failure_tag_counts: dict[str, int]
