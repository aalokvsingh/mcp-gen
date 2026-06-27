from sample_mcp.tools import api_tools


class DummyMcp:
    def __init__(self):
        self.registered_tools = {}

    def tool(self):
        def decorator(func):
            self.registered_tools[func.__name__] = func
            return func

        return decorator


def test_generated_api_tools_are_registered():
    dummy_mcp = DummyMcp()

    api_tools.register_api_tools(dummy_mcp)

    expected_tool_names = ['public_health_check', 'search_items', 'get_post_by_id', 'search_posts_by_user', 'create_post', 'secure_get_post_by_id', 'api_key_get_post_by_id', 'api_key_query_get_post_by_id', 'runtime_secure_get_post_by_id']

    for tool_name in expected_tool_names:
        assert tool_name in dummy_mcp.registered_tools
