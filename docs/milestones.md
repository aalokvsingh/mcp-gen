# MCP Generator Service Milestones

## M0 - Project Bootstrap

Functional output:

```bash
python -m mcp_generator --help
mcpgen --help
```

## M1 - Specification Parser and Validator

Functional output:

```bash
mcpgen validate samples/minimal_valid.yaml
mcpgen inspect samples/minimal_valid.yaml
pytest
```

## M2 - Empty MCP Server Generator

Next milestone. Generate:

```text
generated_servers/<server.name>/
├── pyproject.toml
├── Dockerfile
├── .env.example
├── README.md
└── src/<package_name>/
    ├── server.py
    ├── config.py
    └── logging_setup.py
```

## M3 - No-Auth API Tool Generator

Generate first tool with:

```yaml
auth:
  type: "no_auth"
```

## M4 - All API Method Generator

Support GET, POST, PUT, PATCH, DELETE and body/query/header/path mappings.

## M5 - Safety Layer

Implement:

- `secret_redaction`
- `tool_consent`
- `risk_class`
- `annotations`

## M6 - Env Token Providers

Implement token providers for:

- bearer token
- API key
- basic auth
- custom header

## M7 - Runtime Auth Tools

Generate:

- authenticate tool
- auth status tool
- logout tool

## M8 - Refresh Token and Expiry

Support token refresh and authentication_required errors.

## M9 - Test Generator

Generate pytest tests for generated MCP server.

## M10 - Docker Multi-Server Runtime

Each generated MCP server runs internally on 8080.

## M11 - LangGraph / SLIM Client Config Generator

Generate `mcp_servers.generated.yaml`.

## M12 - Generator FastAPI Service

Wrap generator core in FastAPI endpoints.

## M13 - Production Hardening

Add RBAC, audit, diff, dry-run, backup, template versioning.
