# Tool Catalogue - Sample MCP Server

This file is generated from the MCP server specification.

## Server

- Server name: `sample_mcp_server`
- Package: `sample_mcp`
- Version: `0.1.0`
- Transport: `streamable_http`
- Endpoint: `/mcp`

## Tools

| Tool | Title | Method | Path | Auth | Provider | Inputs | Query Params | Body Fields | Risk |
|---|---|---|---|---|---|---|---|---|---|
| public_health_check | Public Health Check | GET | /posts/1 | no_auth |  |  |  |  | read_only |
| search_items | Search Items | GET | /items/search | bearer_token | demo_bearer_provider | query:string:required | q |  | read_only |
| get_post_by_id | Get Post By ID | GET | /posts/{{ input.post_id }} | no_auth |  | post_id:integer:required |  |  | read_only |
| search_posts_by_user | Search Posts By User | GET | /posts | no_auth |  | user_id:integer:required | userId |  | read_only |
| create_post | Create Post | POST | /posts | no_auth |  | title:string:required, body:string:required, user_id:integer:required |  | title, body, userId | write_action |
| secure_get_post_by_id | Secure Get Post By ID | GET | /posts/{{ input.post_id }} | bearer_token | demo_bearer_provider | post_id:integer:required |  |  | read_only |
| api_key_get_post_by_id | API Key Get Post By ID | GET | /posts/{{ input.post_id }} | api_key | demo_api_key_provider | post_id:integer:required |  |  | read_only |
| api_key_query_get_post_by_id | API Key Query Get Post By ID | GET | /posts/{{ input.post_id }} | api_key | demo_api_key_query_provider | post_id:integer:required |  |  | read_only |
| runtime_secure_get_post_by_id | Runtime Secure Get Post By ID | GET | /posts/{{ input.post_id }} | bearer_token | runtime_bearer_provider | post_id:integer:required |  |  | read_only |
| runtime_login_secure_get_post_by_id | Runtime Login Secure Get Post By ID | GET | /posts/{{ input.post_id }} | login_token | runtime_login_provider | post_id:integer:required |  |  | read_only |

## Auth Providers

| Provider | Type | Source | Inject Location | Header | Query Param | Secret Env |
|---|---|---|---|---|---|---|
| demo_bearer_provider | bearer_token | env | header | Authorization |  | DEMO_BEARER_TOKEN |
| demo_api_key_provider | api_key | env | header | X-API-Key |  | DEMO_API_KEY |
| demo_api_key_query_provider | api_key | env | query |  | api_key | DEMO_API_KEY |
| runtime_bearer_provider | bearer_token | runtime | header | Authorization |  |  |
| runtime_login_provider | login_token | runtime | header | Authorization |  |  |

## Notes

- This document is generated. Do not manually edit it unless you move it to a custom/protected location.
- Secret values are not printed here. Only environment variable names are shown.
- Tool implementation is generated under `src/<package>/tools/api_tools.py`.
