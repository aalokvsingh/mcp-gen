# Sample MCP Server

Generated MCP server skeleton.

## Server

- Name: `sample_mcp_server`
- Package: `sample_mcp`
- Transport: `streamable_http`
- Endpoint: `/mcp`

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
python -m sample_mcp.server
```

On Linux/Mac:

```bash
source .venv/bin/activate
pip install -e ".[dev]"
python -m sample_mcp.server
```

## Docker

```bash
docker build -t sample_mcp_server .
docker run -p 8083:8080 --env-file .env sample_mcp_server
```

The generated Docker image runs internally on port `8080`.

## MCP URL

```text
http://localhost:8083/mcp
```

## Current scope

This is Milestone 2: empty MCP server skeleton.

Tool generation starts in Milestone 3.
