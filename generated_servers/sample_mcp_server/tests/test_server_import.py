def test_server_import():
    import sample_mcp.server as server

    assert server.mcp is not None
