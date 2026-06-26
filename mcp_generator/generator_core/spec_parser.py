from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml


def strip_json_comments(value: Any) -> Any:
    """Remove JSON helper comment fields such as _comment recursively."""
    if isinstance(value, dict):
        return {
            key: strip_json_comments(val)
            for key, val in value.items()
            if not str(key).startswith("_comment")
        }
    if isinstance(value, list):
        return [strip_json_comments(item) for item in value]
    return value


def load_spec(path: Path) -> dict[str, Any]:
    """Load a YAML or JSON MCP project specification."""
    if not path.exists():
        raise FileNotFoundError(f"Spec file does not exist: {path}")

    suffix = path.suffix.lower()
    text = path.read_text(encoding="utf-8")

    if suffix in {".yaml", ".yml"}:
        data = yaml.safe_load(text)
    elif suffix == ".json":
        data = json.loads(text)
    else:
        raise ValueError("Unsupported spec format. Use .yaml, .yml, or .json")

    if not isinstance(data, dict):
        raise ValueError("Spec root must be an object/dictionary")

    return strip_json_comments(data)
