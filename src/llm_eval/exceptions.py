"""Domain-specific exceptions raised by the evaluation package."""


class EvaluationError(Exception):
    """Base error for evaluation failures."""


class InvalidRubricError(EvaluationError):
    """Raised when a rubric definition fails integrity checks."""


class SubmissionValidationError(EvaluationError):
    """Raised when a response evaluation does not match its rubric."""


class AgreementCalculationError(EvaluationError):
    """Raised when annotator agreement cannot be computed."""
