# llm-rubric-eval

A lightweight Python package and FastAPI service for structured LLM output evaluation. It provides weighted rubric scoring, pairwise response comparison, basic output validators, and inter-annotator agreement metrics.

## Features

- Weighted multi-criterion scoring with configurable pass thresholds.
- Fatal-criterion overrides for critical failures.
- Pairwise response comparison with a configurable tie margin.
- Cohen's kappa for two annotator label streams.
- Batch summaries, Python syntax checks, JSON-key checks, and fenced-code extraction.
- FastAPI endpoints with Pydantic request validation.

## Requirements

- Python 3.12 or newer

## Quickstart

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Run quality checks:

```bash
ruff check src tests
mypy src tests
pytest
```

Start the API:

```bash
uvicorn llm_eval.api:app --reload
```

Interactive API documentation is available at http://127.0.0.1:8000/docs.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Liveness check |
| POST | /evaluate | Score one model response against a rubric |
| POST | /compare | Compare two responses using the same rubric |
| POST | /agreement/kappa | Calculate Cohen's kappa for two annotator label streams |

## Docker

```bash
docker build -t llm-rubric-eval .
docker run --rm -p 8000:8000 llm-rubric-eval
```

## Scope and limitations

This project evaluates scores and annotations supplied in API requests; it does not call an LLM provider or independently verify the truth of model responses. Evaluation quality depends on the rubric and the evidence supplied by annotators. The included validators check syntax and basic JSON structure only.

## License

No license has been selected yet. Until a license is added, standard copyright restrictions apply to reuse.
