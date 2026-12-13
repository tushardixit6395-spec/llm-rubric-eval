"""Batch quality summaries and inter-annotator agreement metrics."""

from collections import Counter
from collections.abc import Sequence

from llm_eval.exceptions import AgreementCalculationError
from llm_eval.models import BatchSummary, EvalResult


def cohens_kappa(labels_a: Sequence[str], labels_b: Sequence[str]) -> float:
    """Compute Cohen's kappa for two equally sized categorical label sequences."""
    if not labels_a or len(labels_a) != len(labels_b):
        raise AgreementCalculationError("Label sequences must be non-empty and equal length")
    sample_count = len(labels_a)
    observed = sum(a == b for a, b in zip(labels_a, labels_b, strict=True)) / sample_count
    counts_a = Counter(labels_a)
    counts_b = Counter(labels_b)
    categories = set(counts_a) | set(counts_b)
    expected = sum(
        (counts_a[label] / sample_count) * (counts_b[label] / sample_count)
        for label in categories
    )
    if expected == 1.0:
        return 1.0 if observed == 1.0 else 0.0
    return round((observed - expected) / (1.0 - expected), 4)


def summarize_batch(results: Sequence[EvalResult]) -> BatchSummary:
    """Aggregate pass rate, average score, fatal failures, and failure tags."""
    total = len(results)
    if total == 0:
        return BatchSummary(
            total=0, pass_rate=0.0, mean_score=0.0, fatal_failures=0, failure_tag_counts={}
        )
    passed = sum(result.passed for result in results)
    fatal_failures = sum(result.fatal_triggered for result in results)
    mean_score = sum(result.weighted_score for result in results) / total
    tag_counter: Counter[str] = Counter()
    for result in results:
        for tag in result.failure_tags:
            tag_counter[tag.value] += 1
    return BatchSummary(
        total=total,
        pass_rate=round(passed / total, 4),
        mean_score=round(mean_score, 4),
        fatal_failures=fatal_failures,
        failure_tag_counts=dict(tag_counter),
    )
