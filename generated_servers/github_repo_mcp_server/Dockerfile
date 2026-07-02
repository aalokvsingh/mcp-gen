FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src

RUN pip install --no-cache-dir -e .

ENV MCP_HOST=0.0.0.0
ENV MCP_PORT=8080
ENV MCP_ENDPOINT=/mcp
ENV MCP_TRANSPORT=streamable_http

EXPOSE 8080

CMD ["python", "-m", "github_repo_mcp.server"]
