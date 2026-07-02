from github_repo_mcp.tools import api_tools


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

    expected_tool_names = ['get_github_repository', 'list_github_branches', 'get_github_file_content', 'list_github_issues', 'create_github_issue']

    for tool_name in expected_tool_names:
        assert tool_name in dummy_mcp.registered_tools
