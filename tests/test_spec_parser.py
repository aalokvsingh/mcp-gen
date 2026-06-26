from pathlib import Path

from mcp_generator.generator_core.spec_parser import load_spec


def test_load_yaml_spec():
    raw = load_spec(Path("samples/minimal_valid.yaml"))
    assert raw["metadata"]["project_name"] == "sample_mcp_server"


def test_strip_json_comment_fields(tmp_path):
    spec_path = tmp_path / "sample.json"
    spec_path.write_text('{"_comment": "ignore", "schema_version": "1.0"}', encoding="utf-8")
    raw = load_spec(spec_path)
    assert "_comment" not in raw
    assert raw["schema_version"] == "1.0"
