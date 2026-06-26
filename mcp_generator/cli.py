from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from mcp_generator.generator_core.project_generator import generate_empty_server
from mcp_generator.generator_core.spec_parser import load_spec
from mcp_generator.generator_core.spec_validator import validate_spec

app = typer.Typer(help="MCP server generator CLI")
console = Console()


@app.command()
def validate(spec_path: Path):
    """Validate MCP project YAML/JSON specification."""
    try:
        raw = load_spec(spec_path)
        spec = validate_spec(raw)
    except Exception as exc:
        console.print(f"[red]Specification validation failed:[/red] {exc}")
        raise typer.Exit(code=1)

    console.print("[green]Specification is valid.[/green]")
    console.print(f"Project: [bold]{spec.metadata.project_name}[/bold]")
    console.print(f"Server:  [bold]{spec.server.name}[/bold]")
    console.print(f"Package: [bold]{spec.server.package_name}[/bold]")
    console.print(f"Tools:   [bold]{len(spec.tools)}[/bold]")
    console.print(f"Token providers: [bold]{len(spec.auth.token_providers)}[/bold]")


@app.command()
def inspect(spec_path: Path):
    """Inspect parsed MCP project specification summary."""
    raw = load_spec(spec_path)
    spec = validate_spec(raw)

    table = Table(title=f"MCP Spec: {spec.metadata.project_name}")
    table.add_column("Tool")
    table.add_column("Type")
    table.add_column("Method")
    table.add_column("Auth Type")
    table.add_column("Token Provider")

    for tool in spec.tools:
        table.add_row(
            tool.name,
            tool.type,
            tool.api.method if tool.api else "-",
            tool.auth.type,
            tool.auth.token_provider or "-",
        )

    console.print(table)

@app.command()
def generate(
    spec_path: Path,
    output: Path = typer.Option(
        Path("generated_servers"),
        "--output",
        "-o",
        help="Output directory.",
    ),
):
    """
    Generate an empty MCP server skeleton from specification.
    Milestone 2.
    """
    try:
        raw = load_spec(spec_path)
        spec = validate_spec(raw)
        created_files = generate_empty_server(spec, output)
    except Exception as exc:
        console.print(f"[red]Generation failed:[/red] {exc}")
        raise typer.Exit(code=1)

    console.print("[green]MCP server skeleton generated.[/green]")
    console.print(f"Project root: [bold]{output / spec.server.name}[/bold]")
    console.print(f"Files generated: [bold]{len(created_files)}[/bold]")

    table = Table(title="Generated files")
    table.add_column("Path")

    for file_path in created_files:
        table.add_row(str(file_path))

    console.print(table)

    
@app.command()
def planned():
    """Show planned generator milestones."""
    milestones = [
        "M0 Project Bootstrap",
        "M1 Spec Parser and Validator",
        "M2 Empty MCP Server Generator",
        "M3 No-Auth API Tool Generator",
        "M4 All API Method Generator",
        "M5 Safety Layer",
        "M6 Env Token Providers",
        "M7 Runtime Auth Tools",
        "M8 Refresh Token and Expiry",
        "M9 Test Generator",
        "M10 Docker Multi-Server Runtime",
        "M11 LangGraph / SLIM Client Config Generator",
        "M12 Generator FastAPI Service",
        "M13 Production Hardening",
    ]
    for item in milestones:
        console.print(f"- {item}")
