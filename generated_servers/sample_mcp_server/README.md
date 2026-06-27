# Sample MCP Server

Generated MCP server from specification.

## Server

- Name: `sample_mcp_server`
- Package: `sample_mcp`
- Version: `0.1.0`
- Transport: `streamable_http`
- Endpoint: `/mcp`
- API tools: `10`
- Auth providers: `5`

## Generated Files

```text
.
├── docs/
│   └── tool_catalogue.md
├── src/
│   └── sample_mcp/
│       ├── server.py
│       ├── config.py
│       ├── clients/
│       │   └── api_client.py
│       └── tools/
│           └── api_tools.py
└── tests/
    ├── test_server_import.py
    ├── test_generated_tools_registration.py
    └── test_auth_injection.py
```

## Tool Catalogue

See generated tool documentation:

```text
docs/tool_catalogue.md
```

The catalogue contains tool names, API methods, paths, input fields, query/body fields, auth type, token provider, and risk class.

## Environment

Copy environment template:

```bash
cp .env.example .env
```

Then update `.env` with real values.

Configured environment variables:

- `PROJECT_BASE_URL` — required, non-secret
- `API_TOKEN` — optional, secret
- `DEMO_BEARER_TOKEN` — optional, secret
- `DEMO_API_KEY` — optional, secret

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m sample_mcp.server
```

For Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m sample_mcp.server
```

## MCP URL

```text
http://localhost:8080/mcp
```

## Run Tests

```bash
pytest
```

Generated tests verify:

- Server imports correctly
- Generated tools are registered correctly
- Bearer token header injection
- API key header injection
- API key query parameter injection

## Docker

```bash
docker build -t sample_mcp_server .
docker run -p 8080:8080 --env-file .env sample_mcp_server
```

The generated Docker image runs internally on port `8080`.

## Generated API Tool Summary

| Tool | Method | Path | Auth |
|---|---|---|---|
| public_health_check | GET | /posts/1 | no_auth |
| search_items | GET | /items/search | bearer_token |
| get_post_by_id | GET | /posts/{{ input.post_id }} | no_auth |
| search_posts_by_user | GET | /posts | no_auth |
| create_post | POST | /posts | no_auth |
| secure_get_post_by_id | GET | /posts/{{ input.post_id }} | bearer_token |
| api_key_get_post_by_id | GET | /posts/{{ input.post_id }} | api_key |
| api_key_query_get_post_by_id | GET | /posts/{{ input.post_id }} | api_key |
| runtime_secure_get_post_by_id | GET | /posts/{{ input.post_id }} | bearer_token |
| runtime_login_secure_get_post_by_id | GET | /posts/{{ input.post_id }} | login_token |

## Important Notes

- Generated files should not be manually edited.
- Move custom logic into a protected/custom directory before modifying.
- Secrets should be supplied through environment variables, not committed in source code.
- Advanced auth flows such as login-token, OAuth2, refresh-token, and per-user identity propagation are not part of this generated server milestone yet.
