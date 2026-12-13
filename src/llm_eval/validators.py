"""Small helpers for checking common structured model-output formats."""

import ast
import json


def check_python_syntax(code: str) -> tuple[bool, str | None]:
    """Return whether Python source parses, plus a concise syntax error if not."""
    if not code.strip():
        return False, "Empty code block"
    try:
        ast.parse(code)
    except SyntaxError as exc:
        return False, f"Line {exc.lineno}: {exc.msg}"
    return True, None


def check_json_keys(raw_output: str, required_keys: set[str]) -> tuple[bool, list[str]]:
    """Check that a JSON object contains every required key."""
    try:
        parsed = json.loads(raw_output)
    except json.JSONDecodeError:
        return False, sorted(required_keys)
    if not isinstance(parsed, dict):
        return False, sorted(required_keys)
    missing = sorted(required_keys - set(parsed))
    return not missing, missing


def extract_fenced_code(markdown_text: str, language: str = "python") -> str | None:
    """Extract the first fenced code block for a language, if present."""
    lines = markdown_text.splitlines()
    for line_index, line in enumerate(lines):
        if line.strip() == f"```{language}":
            extracted: list[str] = []
            for candidate in lines[line_index + 1 :]:
                if candidate.strip() == "```":
                    return "\n".join(extracted).strip()
                extracted.append(candidate)
            return None
    return None
