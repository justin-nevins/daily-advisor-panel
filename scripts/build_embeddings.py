#!/usr/bin/env python3
"""
Build embeddings for all advisor RAG content.
Run this script after adding or updating advisor content.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import typer
from rich.console import Console
from rich.table import Table

from src.config import validate_config
from src.rag_engine import get_rag_engine

app = typer.Typer(help="Build RAG embeddings for advisors")
console = Console()


@app.command()
def build(
    advisor: str = typer.Option(None, "--advisor", "-a", help="Build for specific advisor only")
):
    """Build embeddings from advisor RAG content."""

    # Validate config
    errors = validate_config()
    if errors:
        console.print("[red]Configuration errors:[/red]")
        for error in errors:
            console.print(f"  - {error}")
        raise typer.Exit(1)

    console.print("[bold blue]Building RAG embeddings...[/bold blue]\n")

    rag_engine = get_rag_engine()

    if advisor:
        # Build for specific advisor
        from src.config import COUNCIL_DIR, DOMAIN_EXPERTS_DIR

        advisor_path = COUNCIL_DIR / advisor
        if not advisor_path.exists():
            advisor_path = DOMAIN_EXPERTS_DIR / advisor

        if not advisor_path.exists():
            console.print(f"[red]Advisor '{advisor}' not found[/red]")
            raise typer.Exit(1)

        with console.status(f"Indexing {advisor}..."):
            count = rag_engine.index_advisor_content(advisor, advisor_path)

        console.print(f"[green]✓[/green] {advisor}: {count} documents indexed")

    else:
        # Build for all advisors
        with console.status("Indexing all advisors..."):
            results = rag_engine.index_all_advisors()

        # Display results
        table = Table(title="Indexing Results")
        table.add_column("Advisor", style="cyan")
        table.add_column("Documents", style="green", justify="right")

        total = 0
        for advisor_id, count in sorted(results.items()):
            table.add_row(advisor_id, str(count))
            total += count

        table.add_row("", "")
        table.add_row("[bold]Total[/bold]", f"[bold]{total}[/bold]")

        console.print(table)

    console.print("\n[green]Embeddings built successfully![/green]")


@app.command()
def test(
    advisor: str = typer.Argument(..., help="Advisor to test"),
    query: str = typer.Argument(..., help="Test query")
):
    """Test retrieval for an advisor."""

    errors = validate_config()
    if errors:
        console.print("[red]Configuration errors[/red]")
        raise typer.Exit(1)

    rag_engine = get_rag_engine()

    console.print(f"[bold]Testing retrieval for '{advisor}'[/bold]\n")
    console.print(f"Query: {query}\n")

    results = rag_engine.retrieve(advisor, query)

    if not results:
        console.print("[yellow]No results found. Have you run 'build' first?[/yellow]")
        return

    for i, result in enumerate(results, 1):
        console.print(f"[bold cyan]Result {i}[/bold cyan] (distance: {result['distance']:.4f})")
        console.print(f"Type: {result['metadata'].get('type', 'unknown')}")
        console.print(f"Content: {result['content'][:200]}...")
        console.print()


if __name__ == "__main__":
    app()
