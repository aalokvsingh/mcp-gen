from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


AuthType = Literal[
    "no_auth",
    "bearer_token",
    "api_key",
    "basic_auth",
    "login_token",
    "oauth2_client_credentials",
    "oauth2_password",
    "custom_header",
]

ToolType = Literal["api", "function", "database", "auth", "composite"]
HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="allow")


class Metadata(StrictModel):
    project_name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    owner: Optional[str] = None
    version: Optional[str] = None
    tags: list[str] = Field(default_factory=list)


class Transport(StrictModel):
    type: str = "streamable_http"
    host: str = "0.0.0.0"
    port: int = 8080
    endpoint: str = "/mcp"


class Server(StrictModel):
    name: str
    package_name: str
    language: str = "python"
    framework: str = "fastmcp"
    version: str = "0.1.0"
    transport: Transport = Field(default_factory=Transport)


class PythonRuntime(StrictModel):
    version: str = "3.11"
    dependency_manager: str = "pip"


class EnvironmentVar(StrictModel):
    name: str
    required: bool = False
    default: Any = ""
    secret: bool = False


class Runtime(StrictModel):
    python: PythonRuntime = Field(default_factory=PythonRuntime)
    environment: list[EnvironmentVar] = Field(default_factory=list)


class InjectConfig(StrictModel):
    location: str
    header_name: Optional[str] = None
    query_param_name: Optional[str] = None
    value_template: Optional[str] = None


class TokenProvider(StrictModel):
    name: str
    type: AuthType
    source: Literal["env", "runtime"]
    inject: Optional[InjectConfig] = None

    # Common optional fields used by different auth types.
    token_env: Optional[str] = None
    api_key_env: Optional[str] = None
    username_env: Optional[str] = None
    password_env: Optional[str] = None

    expose_auth_tool: bool = False
    auth_tool_name: Optional[str] = None
    auth_status_tool_name: Optional[str] = None
    logout_tool_name: Optional[str] = None

    input_schema: Optional[dict[str, Any]] = None
    login: Optional[dict[str, Any]] = None
    token_response: Optional[dict[str, Any]] = None
    refresh: Optional[dict[str, Any]] = None
    cache: Optional[dict[str, Any]] = None


class AuthSection(StrictModel):
    token_providers: list[TokenProvider] = Field(default_factory=list)


class SecretRedaction(StrictModel):
    enabled: bool = True
    mask_value: str = "<redacted>"
    redact_keys: list[str] = Field(default_factory=list)


class ToolConsent(StrictModel):
    enabled: bool = True
    require_confirmation_for: list[str] = Field(default_factory=list)


class Security(StrictModel):
    input_validation: dict[str, Any] = Field(default_factory=dict)
    output_sanitization: dict[str, Any] = Field(default_factory=dict)
    secret_redaction: SecretRedaction = Field(default_factory=SecretRedaction)
    tool_consent: ToolConsent = Field(default_factory=ToolConsent)


class Observability(StrictModel):
    logging: dict[str, Any] = Field(default_factory=dict)
    audit: dict[str, Any] = Field(default_factory=dict)


class ResponseEnvelope(StrictModel):
    enabled: bool = True
    success: dict[str, Any] = Field(default_factory=dict)
    error: dict[str, Any] = Field(default_factory=dict)


class ToolAuth(StrictModel):
    type: AuthType
    token_provider: Optional[str] = None


class ToolAnnotations(StrictModel):
    read_only: Optional[bool] = None
    idempotent: Optional[bool] = None
    external_side_effect: Optional[bool] = None
    risk_level: Optional[str] = None
    requires_confirmation: Optional[bool] = None


class ApiConfig(StrictModel):
    method: HttpMethod
    base_url_env: str
    path: str
    headers: dict[str, Any] = Field(default_factory=dict)
    query_params: dict[str, Any] = Field(default_factory=dict)
    query_array_encoding: Optional[str] = None
    body: Optional[dict[str, Any]] = None
    body_form: Optional[dict[str, Any]] = None
    body_raw: Optional[Any] = None
    body_multipart: Optional[dict[str, Any]] = None
    timeout_seconds: int = 20

    @model_validator(mode="after")
    def only_one_body_type(self) -> "ApiConfig":
        body_fields = [
            self.body is not None,
            self.body_form is not None,
            self.body_raw is not None,
            self.body_multipart is not None,
        ]
        if sum(body_fields) > 1:
            raise ValueError("Only one API body type is allowed: body, body_form, body_raw, body_multipart")
        return self


class Tool(StrictModel):
    name: str
    title: Optional[str] = None
    type: ToolType
    enabled: bool = True
    description: Optional[str] = None
    risk_class: Optional[str] = None
    annotations: ToolAnnotations = Field(default_factory=ToolAnnotations)
    input_schema: dict[str, Any] = Field(default_factory=dict)
    output_schema: dict[str, Any] = Field(default_factory=dict)
    api: Optional[ApiConfig] = None
    auth: ToolAuth

    @model_validator(mode="after")
    def api_required_for_api_tools(self) -> "Tool":
        if self.type == "api" and self.api is None:
            raise ValueError(f"Tool {self.name}: api section is required when type=api")
        return self


class Resource(StrictModel):
    name: str
    enabled: bool = True


class Prompt(StrictModel):
    name: str
    enabled: bool = True


class Generation(StrictModel):
    mode: str = "create_or_update"
    overwrite_policy: str = "generated_only"
    preserve: dict[str, Any] = Field(default_factory=dict)


class Testing(StrictModel):
    unit_tests: dict[str, Any] = Field(default_factory=dict)
    integration_tests: dict[str, Any] = Field(default_factory=dict)


class Deployment(StrictModel):
    docker: dict[str, Any] = Field(default_factory=dict)
    kubernetes: dict[str, Any] = Field(default_factory=dict)


class Documentation(StrictModel):
    generate_readme: bool = True
    generate_tool_catalogue: bool = True
    generate_auth_flow_doc: bool = True


class McpProjectSpec(StrictModel):
    schema_version: str
    metadata: Metadata
    server: Server
    runtime: Runtime = Field(default_factory=Runtime)
    auth: AuthSection = Field(default_factory=AuthSection)
    security: Security = Field(default_factory=Security)
    observability: Observability = Field(default_factory=Observability)
    response_envelope: ResponseEnvelope = Field(default_factory=ResponseEnvelope)
    tools: list[Tool] = Field(default_factory=list)
    resources: list[Resource] = Field(default_factory=list)
    prompts: list[Prompt] = Field(default_factory=list)
    generation: Generation = Field(default_factory=Generation)
    testing: Testing = Field(default_factory=Testing)
    deployment: Deployment = Field(default_factory=Deployment)
    documentation: Documentation = Field(default_factory=Documentation)
