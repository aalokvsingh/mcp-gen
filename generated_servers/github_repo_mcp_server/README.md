# GitHub Repository MCP Server

Generated MCP server from specification.

## Server

- Name: `github_repo_mcp_server`
- Package: `github_repo_mcp`
- Version: `0.1.0`
- Transport: `streamable_http`
- Endpoint: `/mcp`
- API tools: `5`
- Auth providers: `2`

## Generated Files

```text
.
├── docs/
│   └── tool_catalogue.md
├── src/
│   └── github_repo_mcp/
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

- `GITHUB_API_BASE_URL` — required, non-secret
- `GITHUB_TOKEN` — required, secret
- `GITHUB_API_VERSION` — optional, non-secret

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m github_repo_mcp.server
```

For Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m github_repo_mcp.server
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
docker build -t github_repo_mcp_server .
docker run -p 8080:8080 --env-file .env github_repo_mcp_server
```

The generated Docker image runs internally on port `8080`.

## Generated API Tool Summary

| Tool | Method | Path | Auth |
|---|---|---|---|
| get_github_repository | GET | /repos/{{ input.owner }}/{{ input.repo }} | bearer_token |
| list_github_branches | GET | /repos/{{ input.owner }}/{{ input.repo }}/branches | bearer_token |
| get_github_file_content | GET | /repos/{{ input.owner }}/{{ input.repo }}/contents/{{ input.file_path }} | bearer_token |
| list_github_issues | GET | /repos/{{ input.owner }}/{{ input.repo }}/issues | bearer_token |
| create_github_issue | POST | /repos/{{ input.owner }}/{{ input.repo }}/issues | bearer_token |

## Important Notes

- Generated files should not be manually edited.
- Move custom logic into a protected/custom directory before modifying.
- Secrets should be supplied through environment variables, not committed in source code.
- Advanced auth flows such as login-token, OAuth2, refresh-token, and per-user identity propagation are not part of this generated server milestone yet.
