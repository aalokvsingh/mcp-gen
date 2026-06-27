from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from mcp_generator.generator_core.spec_validator import (
    SpecValidationError,
    validate_spec,
)


def load_spec(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_minimal_spec():
    return load_spec(Path("samples/minimal_valid.yaml"))


def test_valid_spec_passes():
    raw = load_minimal_spec()

    spec = validate_spec(raw)

    assert spec.server.package_name == "sample_mcp"
    assert len(spec.tools) == 8
    assert len(spec.auth.token_providers) == 3


def test_missing_token_provider_fails():
    raw = load_minimal_spec()

    # Pick an authenticated tool and remove token_provider.
    raw["tools"][-1]["auth"]["token_provider"] = None

    with pytest.raises(SpecValidationError) as exc:
        validate_spec(raw)

    assert "auth.token_provider is required" in str(exc.value)


def test_no_auth_tool_must_not_have_token_provider():
    raw = load_minimal_spec()

    raw["tools"][0]["auth"]["type"] = "no_auth"
    raw["tools"][0]["auth"]["token_provider"] = "demo_bearer_provider"

    with pytest.raises(SpecValidationError) as exc:
        validate_spec(raw)

    assert "token_provider must not be set when auth.type=no_auth" in str(exc.value)


def test_auth_type_must_match_provider_type():
    raw = load_minimal_spec()

    # api_key_query_get_post_by_id uses an api_key provider.
    # Change auth.type to bearer_token to force mismatch.
    raw["tools"][-1]["auth"]["type"] = "bearer_token"

    with pytest.raises(SpecValidationError) as exc:
        validate_spec(raw)

    assert "does not match token provider" in str(exc.value)


def test_duplicate_provider_names_fail():
    raw = load_minimal_spec()

    duplicate_provider = deepcopy(raw["auth"]["token_providers"][0])
    raw["auth"]["token_providers"].append(duplicate_provider)

    with pytest.raises(SpecValidationError) as exc:
        validate_spec(raw)

    assert "Duplicate token provider names" in str(exc.value)
