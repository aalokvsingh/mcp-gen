# MCP Network Client Runtime

This folder contains root-level client code for accessing one or more MCP servers over the network.

## Goal

Generated MCP servers run independently using streamable HTTP.

Clients can access MCP servers by network URL from:

- Direct Python client
- FastAPI gateway
- LangGraph application
- SLIM/A2A integration
- Any future MCP-compatible client

## Folder Structure

```text
mcp_clients/
├── configs/
│   └── mcp_servers.yaml
├── core/
│   ├── server_registry.py
│   ├── streamable_http_client.py
│   └── tool_invoker.py
├── direct_client/
│   └── call_tool.py
├── fastapi_gateway/
│   └── main.py
├── langgraph_client/
│   └── adapter.py
├── slim_client/
│   └── adapter.py
└── tests/