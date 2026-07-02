from github_repo_mcp.auth import runtime_token_store
from github_repo_mcp.tools import api_tools, auth_tools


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

        if url.endswith("/auth/login"):
            return {
                "status": "ok",
                "status_code": 200,
                "data": {
                    "access_token": "login-generated-token-123",
                    "refresh_token": "refresh-token-123",
                    "expires_in": 3600,
                },
                "error_code": None,
                "message": "fake login completed",
                "retriable": False,
            }

        if url.endswith("/auth/refresh"):
            return {
                "status": "ok",
                "status_code": 200,
                "data": {
                    "access_token": "refreshed-token-456",
                    "refresh_token": "refresh-token-456",
                    "expires_in": 3600,
                },
                "error_code": None,
                "message": "fake refresh completed",
                "retriable": False,
            }

        return {
            "status": "ok",
            "status_code": 200,
            "data": {},
            "error_code": None,
            "message": "fake request completed",
            "retriable": False,
        }


def register_all_tools(monkeypatch):
    FakeApiClient.calls = []

    monkeypatch.setattr(auth_tools, "ApiClient", FakeApiClient)
    monkeypatch.setattr(api_tools, "ApiClient", FakeApiClient)

    dummy_mcp = DummyMcp()
    auth_tools.register_auth_tools(dummy_mcp)
    api_tools.register_api_tools(dummy_mcp)

    return dummy_mcp.registered_tools


def test_runtime_login_token_flow(monkeypatch):
    provider_name = None
    login_tool_name = None
    status_tool_name = None
    logout_tool_name = None
    login_api_tool_name = None

    if not provider_name:
        return

    runtime_token_store.clear_token(provider_name)

    tools = register_all_tools(monkeypatch)

    unauthenticated_result = tools[login_api_tool_name](post_id=7)

    assert unauthenticated_result["status"] == "error"
    assert unauthenticated_result["error_code"] == "not_authenticated"
    assert FakeApiClient.calls == []

    login_result = tools[login_tool_name](
        username="alok",
        password="secret",
    )

    assert login_result["status"] == "ok"
    assert login_result["authenticated"] is True

    login_call = FakeApiClient.calls[-1]

    assert login_call["method"] == "POST"
    assert login_call["url"].endswith("/auth/login")
    assert login_call["json_body"] == {
        "username": "alok",
        "password": "secret",
    }

    status_result = tools[status_tool_name]()

    assert status_result["status"] == "ok"
    assert status_result["authenticated"] is True

    api_result = tools[login_api_tool_name](post_id=7)

    assert api_result["status"] == "ok"

    api_call = FakeApiClient.calls[-1]

    assert api_call["headers"]["Authorization"] == "Bearer login-generated-token-123"

    logout_result = tools[logout_tool_name]()

    assert logout_result["status"] == "ok"
    assert logout_result["authenticated"] is False

    status_after_logout = tools[status_tool_name]()

    assert status_after_logout["status"] == "ok"
    assert status_after_logout["authenticated"] is False


def test_runtime_login_token_refresh_flow(monkeypatch):
    provider_name = None
    login_tool_name = None
    login_api_tool_name = None

    if not provider_name:
        return

    runtime_token_store.clear_token(provider_name)

    tools = register_all_tools(monkeypatch)

    login_result = tools[login_tool_name](
        username="alok",
        password="secret",
    )

    assert login_result["status"] == "ok"

    runtime_token_store.force_expire(provider_name)

    api_result = tools[login_api_tool_name](post_id=8)

    assert api_result["status"] == "ok"

    refresh_call = None
    api_call = None

    for call in FakeApiClient.calls:
        if call["url"].endswith("/auth/refresh"):
            refresh_call = call

    api_call = FakeApiClient.calls[-1]

    assert refresh_call is not None
    assert refresh_call["method"] == "POST"
    assert refresh_call["json_body"] == {
        "refresh_token": "refresh-token-123",
    }

    assert api_call["headers"]["Authorization"] == "Bearer refreshed-token-456"
