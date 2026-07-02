def test_server_import():
    import github_repo_mcp.server as server

    assert server.mcp is not None
