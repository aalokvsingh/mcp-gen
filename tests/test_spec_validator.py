from pathlib import Path

import pytest

from mcp_generator.generator_core.spec_parser import load_spec
from mcp_generator.generator_core.spec_validator import SpecValidationError, validate_spec


def test_valid_spec_passes():
    raw = load_spec(Path("samples/minimal_valid.yaml"))
    spec = validate_spec(raw)
    assert spec.server.package_name == "sample_mcp"
    assert len(spec.tools) == 2


def test_missing_token_provider_fails():
    raw = load_spec(Path("samples/invalid_missing_provider.yaml"))
    with pytest.raises(SpecValidationError) as exc:
        validate_spec(raw)
    assert "auth.token_provider is required" in str(exc.value)


def test_provider_type_mismatch_fails():
    raw = load_spec(Path("samples/minimal_valid.yaml"))
    raw["tools"][1]["auth"]["type"] = "api_key"
    with pytest.raises(SpecValidationError) as exc:
        validate_spec(raw)
    assert "does not match token provider" in str(exc.value)


def test_no_auth_must_not_have_provider():
    raw = load_spec(Path("samples/minimal_valid.yaml"))
    raw["tools"][0]["auth"]["token_provider"] = "project_bearer_token_env"
    with pytest.raises(SpecValidationError) as exc:
        validate_spec(raw)
    assert "must not be set when auth.type=no_auth" in str(exc.value)


def test_only_one_body_type_is_allowed():
    raw = load_spec(Path("samples/minimal_valid.yaml"))
    raw["tools"][1]["api"]["body"] = {"a": "b"}
    raw["tools"][1]["api"]["body_form"] = {"x": "y"}
    with pytest.raises(SpecValidationError) as exc:
        validate_spec(raw)
    assert "Only one API body type is allowed" in str(exc.value)
