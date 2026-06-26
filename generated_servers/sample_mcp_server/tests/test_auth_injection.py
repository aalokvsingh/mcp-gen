from sample_mcp.tools import api_tools


class DummyMcp:
    def __init__(self):
        self.registered_tools = {}

    def tool(self):
        def decorator(func):
            self.registered_tools[func.__name__] = func
            return func

        return decorator


class FakeApiClient:
    calls = []

    def __init__(self, timeout_seconds: int = 20):
        self.timeout_seconds = timeout_seconds

    def request(
        self,
        method,
        url,
        headers=None,
        query_params=None,
        json_body=None,
    ):
        self.__class__.calls.append(
            {
                "method": method,
                "url": url,
                "headers": headers or {},
                "query_params": query_params or {},
                "json_body": json_body,
            }
        )

        return {
            "status": "ok",
            "status_code": 200,
            "data": {},
            "error_code": None,
            "message": "fake request completed",
            "retriable": False,
        }


def register_tools(monkeypatch):
    FakeApiClient.calls = []

    monkeypatch.setattr(api_tools, "ApiClient", FakeApiClient)

    dummy_mcp = DummyMcp()
    api_tools.register_api_tools(dummy_mcp)

    return dummy_mcp.registered_tools


def test_bearer_token_header_injection(monkeypatch):
    tools = register_tools(monkeypatch)

    tool_name = 'secure_get_post_by_id'

    if tool_name is None:
        return

    tools[tool_name](post_id=1)

    call = FakeApiClient.calls[-1]

    assert call["headers"]["Authorization"] == "Bearer demo-token-123"


def test_api_key_header_injection(monkeypatch):
    tools = register_tools(monkeypatch)

    tool_name = 'api_key_get_post_by_id'

    if tool_name is None:
        return

    tools[tool_name](post_id=1)

    call = FakeApiClient.calls[-1]

    assert call["headers"]["X-API-Key"] == "demo-api-key-123"


def test_api_key_query_injection(monkeypatch):
    tools = register_tools(monkeypatch)

    tool_name = 'api_key_query_get_post_by_id'

    if tool_name is None:
        return

    tools[tool_name](post_id=1)

    call = FakeApiClient.calls[-1]

    assert call["query_params"]["api_key"] == "demo-api-key-123"
