from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from mcp_generator.generator_core.models import McpProjectSpec


class SpecValidationError(ValueError):
    """Raised when MCP project specification is structurally valid but violates project rules."""


SUPPORTED_GENERATED_AUTH_TYPES = {"no_auth", "bearer_token", "api_key", "login_token"}
SUPPORTED_GENERATED_API_METHODS = {"GET", "POST"}


def validate_spec(raw: dict[str, Any]) -> McpProjectSpec:
    """Validate raw spec using Pydantic plus project-specific rules."""
    try:
        spec = McpProjectSpec.model_validate(raw)
    except ValidationError as exc:
        raise SpecValidationError(str(exc)) from exc

    _validate_tool_names_unique(spec)
    _validate_provider_names_unique(spec)
    _validate_environment_names_unique(spec)
    _validate_api_base_url_env_exists(spec)
    _validate_provider_env_references_exist(spec)
    _validate_tool_auth(spec)
    _validate_runtime_provider_tools(spec)
    _validate_runtime_login_token_providers(spec)
    _validate_supported_generator_scope(spec)
    _validate_api_body_rules(spec)

    return spec


def _validate_tool_names_unique(spec: McpProjectSpec) -> None:
    names = [tool.name for tool in spec.tools]
    duplicates = sorted({name for name in names if names.count(name) > 1})

    if duplicates:
        raise SpecValidationError(f"Duplicate tool names: {duplicates}")


def _validate_provider_names_unique(spec: McpProjectSpec) -> None:
    names = [provider.name for provider in spec.auth.token_providers]
    duplicates = sorted({name for name in names if names.count(name) > 1})

    if duplicates:
        raise SpecValidationError(f"Duplicate token provider names: {duplicates}")


def _validate_environment_names_unique(spec: McpProjectSpec) -> None:
    names = [env.name for env in spec.runtime.environment]
    duplicates = sorted({name for name in names if names.count(name) > 1})

    if duplicates:
        raise SpecValidationError(f"Duplicate runtime environment variable names: {duplicates}")


def _runtime_env_names(spec: McpProjectSpec) -> set[str]:
    return {env.name for env in spec.runtime.environment}


def _validate_api_base_url_env_exists(spec: McpProjectSpec) -> None:
    env_names = _runtime_env_names(spec)

    for tool in spec.tools:
        if not tool.enabled:
            continue

        if tool.type != "api" or tool.api is None:
            continue

        if tool.api.base_url_env not in env_names:
            raise SpecValidationError(
                f"Tool {tool.name}: api.base_url_env '{tool.api.base_url_env}' "
                "does not exist in runtime.environment"
            )


def _validate_provider_env_references_exist(spec: McpProjectSpec) -> None:
    env_names = _runtime_env_names(spec)

    for provider in spec.auth.token_providers:
        if provider.source != "env":
            continue

        referenced_envs = [
            provider.token_env,
            provider.api_key_env,
            provider.username_env,
            provider.password_env,
        ]

        for env_name in referenced_envs:
            if env_name and env_name not in env_names:
                raise SpecValidationError(
                    f"Token provider {provider.name}: referenced env '{env_name}' "
                    "does not exist in runtime.environment"
                )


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
                f"Tool {tool.name}: token_provider '{auth.token_provider}' "
                "does not exist in auth.token_providers"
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


def _validate_supported_generator_scope(spec: McpProjectSpec) -> None:
    """
    Fail fast for enabled API tools that the current generator cannot generate safely yet.
    """
    for tool in spec.tools:
        if not tool.enabled:
            continue

        if tool.type != "api":
            continue

        if tool.api is None:
            raise SpecValidationError(
                f"Tool {tool.name}: api section is required when type=api"
            )

        method = tool.api.method.upper()

        if method not in SUPPORTED_GENERATED_API_METHODS:
            raise SpecValidationError(
                f"Tool {tool.name}: method '{method}' is not supported by current generator. "
                f"Supported methods: {sorted(SUPPORTED_GENERATED_API_METHODS)}"
            )

        if tool.auth.type not in SUPPORTED_GENERATED_AUTH_TYPES:
            raise SpecValidationError(
                f"Tool {tool.name}: auth.type '{tool.auth.type}' is not supported by current generator. "
                f"Supported auth types: {sorted(SUPPORTED_GENERATED_AUTH_TYPES)}"
            )


def _validate_api_body_rules(spec: McpProjectSpec) -> None:
    for tool in spec.tools:
        if not tool.enabled:
            continue

        if tool.type != "api" or tool.api is None:
            continue

        method = tool.api.method.upper()

        has_body = tool.api.body is not None
        has_body_form = tool.api.body_form is not None
        has_body_raw = tool.api.body_raw is not None
        has_body_multipart = tool.api.body_multipart is not None

        if method == "GET" and any([has_body, has_body_form, has_body_raw, has_body_multipart]):
            raise SpecValidationError(
                f"Tool {tool.name}: GET tools must not define body/body_form/body_raw/body_multipart"
            )

        if method == "POST":
            unsupported_body_types = []

            if has_body_form:
                unsupported_body_types.append("body_form")
            if has_body_raw:
                unsupported_body_types.append("body_raw")
            if has_body_multipart:
                unsupported_body_types.append("body_multipart")

            if unsupported_body_types:
                raise SpecValidationError(
                    f"Tool {tool.name}: current generator only supports POST JSON body. "
                    f"Unsupported body fields: {unsupported_body_types}"
                )
                
def _validate_runtime_login_token_providers(spec: McpProjectSpec) -> None:
    env_names = _runtime_env_names(spec)

    for provider in spec.auth.token_providers:
        if provider.type != "login_token":
            continue

        if provider.source != "runtime":
            raise SpecValidationError(
                f"Token provider {provider.name}: login_token currently supports source=runtime only"
            )

        if not provider.expose_auth_tool:
            raise SpecValidationError(
                f"Token provider {provider.name}: login_token must set expose_auth_tool=true"
            )

        if not provider.auth_tool_name:
            raise SpecValidationError(
                f"Token provider {provider.name}: auth_tool_name is required for login_token"
            )

        if not provider.auth_status_tool_name:
            raise SpecValidationError(
                f"Token provider {provider.name}: auth_status_tool_name is required for login_token"
            )

        if not provider.logout_tool_name:
            raise SpecValidationError(
                f"Token provider {provider.name}: logout_tool_name is required for login_token"
            )

        if not provider.input_schema:
            raise SpecValidationError(
                f"Token provider {provider.name}: input_schema is required for login_token"
            )

        if not provider.login:
            raise SpecValidationError(
                f"Token provider {provider.name}: login section is required for login_token"
            )

        login_method = str(provider.login.get("method", "")).upper()
        if login_method != "POST":
            raise SpecValidationError(
                f"Token provider {provider.name}: login_token currently supports login.method=POST only"
            )

        login_base_url_env = provider.login.get("base_url_env")
        if not login_base_url_env:
            raise SpecValidationError(
                f"Token provider {provider.name}: login.base_url_env is required"
            )

        if login_base_url_env not in env_names:
            raise SpecValidationError(
                f"Token provider {provider.name}: login.base_url_env '{login_base_url_env}' "
                "does not exist in runtime.environment"
            )

        if not provider.login.get("path"):
            raise SpecValidationError(
                f"Token provider {provider.name}: login.path is required"
            )

        if not provider.token_response:
            raise SpecValidationError(
                f"Token provider {provider.name}: token_response is required for login_token"
            )

        if not provider.token_response.get("access_token_json_path"):
            raise SpecValidationError(
                f"Token provider {provider.name}: token_response.access_token_json_path is required"
            )

        if provider.inject is None:
            raise SpecValidationError(
                f"Token provider {provider.name}: inject section is required for login_token"
            )

        if provider.inject.location != "header":
            raise SpecValidationError(
                f"Token provider {provider.name}: login_token currently supports header injection only"
            )