from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from mcp_generator.generator_core.models import McpProjectSpec


class SpecValidationError(ValueError):
    """Raised when MCP project specification is structurally valid but violates company rules."""


def validate_spec(raw: dict[str, Any]) -> McpProjectSpec:
    """Validate raw spec using Pydantic plus company-specific rules."""
    try:
        spec = McpProjectSpec.model_validate(raw)
    except ValidationError as exc:
        raise SpecValidationError(str(exc)) from exc

    _validate_provider_names_unique(spec)
    _validate_tool_auth(spec)
    _validate_runtime_provider_tools(spec)
    return spec


def _validate_provider_names_unique(spec: McpProjectSpec) -> None:
    names = [provider.name for provider in spec.auth.token_providers]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise SpecValidationError(f"Duplicate token provider names: {duplicates}")


def _validate_tool_auth(spec: McpProjectSpec) -> None:
    providers_by_name = {provider.name: provider for provider in spec.auth.token_providers}

    for tool in spec.tools:
        auth = tool.auth

        if auth.type == "no_auth":
            if auth.token_provider:
                raise SpecValidationError(
                    f"Tool {tool.name}: token_provider must not be set when auth.type=no_auth"
                )
            continue

        if not auth.token_provider:
            raise SpecValidationError(
                f"Tool {tool.name}: auth.token_provider is required when auth.type={auth.type}"
            )

        if auth.token_provider not in providers_by_name:
            raise SpecValidationError(
                f"Tool {tool.name}: token_provider '{auth.token_provider}' does not exist in auth.token_providers"
            )

        provider = providers_by_name[auth.token_provider]
        if provider.type != auth.type:
            raise SpecValidationError(
                f"Tool {tool.name}: auth.type '{auth.type}' does not match token provider "
                f"'{provider.name}' type '{provider.type}'"
            )


def _validate_runtime_provider_tools(spec: McpProjectSpec) -> None:
    for provider in spec.auth.token_providers:
        if provider.source == "runtime" and provider.expose_auth_tool:
            if not provider.auth_tool_name:
                raise SpecValidationError(
                    f"Token provider {provider.name}: auth_tool_name is required when expose_auth_tool=true"
                )
            if not provider.input_schema:
                raise SpecValidationError(
                    f"Token provider {provider.name}: input_schema is required for runtime provider"
                )
