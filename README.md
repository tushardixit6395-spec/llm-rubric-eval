# LLM Rubric Eval

[![CI](https://github.com/tushardixit6395-spec/llm-rubric-eval/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/tushardixit6395-spec/llm-rubric-eval/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/)

A lightweight Python package and FastAPI service for evaluating structured LLM outputs with configurable rubrics. It supports weighted scoring, pairwise response comparison, basic output validation, and inter-annotator agreement metrics.

## Contents

- [Features](#features)
- [Requirements](#requirements)
- [Getting started](#getting-started)
- [Run the API](#run-the-api)
- [API endpoints](#api-endpoints)
- [API screenshots](#api-screenshots)
- [Run quality checks](#run-quality-checks)
- [Docker](#docker)
- [Project layout](#project-layout)
- [Scope and limitations](#scope-and-limitations)

## Features

- **Weighted rubric scoring:** score responses across multiple criteria with configurable pass thresholds.
- **Fatal-criterion overrides:** allow critical criterion failures to override the overall result.
- **Pairwise comparison:** compare two responses using a configurable tie margin.
- **Inter-annotator agreement:** calculate Cohen's kappa for two annotator label streams.
- **Output validation:** includes Python syntax checks, JSON-key checks, and fenced-code extraction.
- **Batch metrics:** summarize evaluation results across a batch.
- **REST API:** expose evaluation functions through FastAPI with Pydantic request validation.

## Requirements

- Python 3.12 or newer
- pip

## Getting started

### Windows (Command Prompt)

From the project folder, run:

```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Run the API

Start the development server:

```bash
uvicorn llm_eval.api:app --reload
```

Then open:

- Interactive Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

Stop the server with `Ctrl+C`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness check |
| `POST` | `/evaluate` | Score one model response against a rubric |
| `POST` | `/compare` | Compare two responses using the same rubric |
| `POST` | `/agreement/kappa` | Calculate Cohen's kappa for two annotator label streams |

For request and response schemas, open the Swagger UI at `/docs` while the API is running.

## API screenshots

The following screenshots show the interactive FastAPI documentation and the main evaluation request and schema views.

### API overview

![FastAPI overview](screenshots/api-overview.png)

### Evaluate endpoint

![Evaluate endpoint request and response](screenshots/evaluate-endpoint.png)

### API schemas

![API data schemas](screenshots/api-schemas.png)

## Run quality checks

Run these commands from the project root with the development dependencies installed:

```bash
ruff check src tests
mypy src tests
pytest
```

The test configuration also reports code coverage.

## Docker

Build the image:

```bash
docker build -t llm-rubric-eval .
```

Run the container:

```bash
docker run --rm -p 8000:8000 llm-rubric-eval
```

The API will be available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Project layout

```text
.
├── .github/
│   └── workflows/
│       └── ci.yml
├── src/
│   └── llm_eval/
│       ├── api.py
│       ├── exceptions.py
│       ├── metrics.py
│       ├── models.py
│       ├── scorer.py
│       └── validators.py
├── tests/
├── Dockerfile
├── pyproject.toml
└── README.md
```

## Scope and limitations

This project evaluates scores and annotations supplied in API requests. It does **not** call an LLM provider or independently verify the truth of model responses. Evaluation quality depends on the rubric and the evidence supplied by annotators. The included validators check syntax and basic JSON structure only.

## License

No license has been selected yet. Until a license is added, standard copyright restrictions apply to reuse.
