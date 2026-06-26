# MCP Generator Service Starter

This is the functional starter for:

- Milestone 0: project bootstrap
- Milestone 1: YAML/JSON parser and validator

## Setup

```bash
cd mcp-generator-service-starter
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -e ".[dev]"
```

## Validate sample specification

```bash
mcpgen validate samples/minimal_valid.yaml
```

Expected:

```text
Specification is valid.
```

## Inspect sample specification

```bash
mcpgen inspect samples/minimal_valid.yaml
```

## Run tests

```bash
pytest
```

## Current scope

This starter validates:

1. Required top-level sections.
2. Server name/package name.
3. Environment list.
4. Token providers.
5. Tool auth structure.
6. `no_auth` tools do not need token provider.
7. Authenticated tools must provide `token_provider`.
8. Tool `auth.type` must match token provider `type`.
9. Only one API body type is allowed.
10. Supported HTTP methods.
