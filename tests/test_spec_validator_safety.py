from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from mcp_generator.generator_core.spec_validator import (
    SpecValidationError,
    validate_spec,
)


def load_minimal_spec():
    spec_path = Path("samples/minimal_valid.yaml")
    return yaml.safe_load(spec_path.read_text(encoding="utf-8"))


def expect_validation_error(raw, expected_text: str):
    with pytest.raises(SpecValidationError) as exc_info:
        validate_spec(raw)

    assert expected_text in str(exc_info.value)


def test_duplicate_tool_names_fail_validation():
    raw = load_minimal_spec()
    raw["tools"].append(deepcopy(raw["tools"][0]))

    expect_validation_error(raw, "Duplicate tool names")


def test_missing_api_base_url_env_fails_validation():
    raw = load_minimal_spec()
    raw["tools"][0]["api"]["base_url_env"] = "MISSING_BASE_URL"

    expect_validation_error(raw, "does not exist in runtime.environment")


def test_missing_token_provider_fails_validation():
    raw = load_minimal_spec()
    raw["tools"][-1]["auth"]["token_provider"] = "missing_provider"

    expect_validation_error(raw, "does not exist in auth.token_providers")


def test_get_body_fails_validation():
    raw = load_minimal_spec()
    raw["tools"][0]["api"]["body"] = {"bad": "value"}

    expect_validation_error(raw, "GET tools must not define body")


def test_unsupported_method_fails_validation():
    raw = load_minimal_spec()
    raw["tools"][0]["api"]["method"] = "DELETE"

    expect_validation_error(raw, "not supported by current generator")
