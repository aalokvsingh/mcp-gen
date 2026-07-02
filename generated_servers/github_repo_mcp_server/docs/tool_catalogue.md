# Tool Catalogue - GitHub Repository MCP Server

This file is generated from the MCP server specification.

## Server

- Server name: `github_repo_mcp_server`
- Package: `github_repo_mcp`
- Version: `0.1.0`
- Transport: `streamable_http`
- Endpoint: `/mcp`

## Tools

| Tool | Title | Method | Path | Auth | Provider | Inputs | Query Params | Body Fields | Risk |
|---|---|---|---|---|---|---|---|---|---|
| get_github_repository | Get GitHub Repository | GET | /repos/{{ input.owner }}/{{ input.repo }} | bearer_token | github_bearer_token_env | owner:string:required, repo:string:required |  |  | read_only |
| list_github_branches | List GitHub Branches | GET | /repos/{{ input.owner }}/{{ input.repo }}/branches | bearer_token | github_bearer_token_env | owner:string:required, repo:string:required, per_page:integer:optional, page:integer:optional | per_page, page |  | read_only |
| get_github_file_content | Get GitHub File Content | GET | /repos/{{ input.owner }}/{{ input.repo }}/contents/{{ input.file_path }} | bearer_token | github_bearer_token_env | owner:string:required, repo:string:required, file_path:string:required, ref:string:optional | ref |  | read_only |
| list_github_issues | List GitHub Issues | GET | /repos/{{ input.owner }}/{{ input.repo }}/issues | bearer_token | github_bearer_token_env | owner:string:required, repo:string:required, state:string:optional, per_page:integer:optional, page:integer:optional | state, per_page, page |  | read_only |
| create_github_issue | Create GitHub Issue | POST | /repos/{{ input.owner }}/{{ input.repo }}/issues | bearer_token | github_bearer_token_env | owner:string:required, repo:string:required, title:string:required, body:string:optional, labels:array:optional, assignees:array:optional, confirm:boolean:required |  | title, body, labels, assignees | write_action |

## Auth Providers

| Provider | Type | Source | Inject Location | Header | Query Param | Secret Env |
|---|---|---|---|---|---|---|
| github_bearer_token_env | bearer_token | env | header | Authorization |  | GITHUB_TOKEN |
| github_bearer_token_runtime | bearer_token | runtime | header | Authorization |  |  |

## Notes

- This document is generated. Do not manually edit it unless you move it to a custom/protected location.
- Secret values are not printed here. Only environment variable names are shown.
- Tool implementation is generated under `src/<package>/tools/api_tools.py`.
