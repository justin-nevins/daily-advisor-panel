#!/usr/bin/env python3
"""
CLI for testing the Daily Advisor Panel.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import typer
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table

from src.config import validate_config
from src.panel import get_panel
from src.advisors import ADVISOR_NAMES

app = typer.Typer(help="Daily Advisor Panel CLI")
console = Console()


@app.command()
def chat(
    voice: bool = typer.Option(False, "--voice", "-v", help="Enable voice output"),
    advisor: str = typer.Option(None, "--advisor", "-a", help="Force specific advisor"),
    secondary: bool = typer.Option(False, "--secondary", "-s", help="Include secondary advisor")
):
    """Start an interactive chat session with the advisory panel."""

    # Validate config
    errors = validate_config()
    if errors:
        console.print("[red]Configuration errors:[/red]")
        for error in errors:
            console.print(f"  - {error}")
        console.print("\nPlease set up your .env file. See .env.example")
        raise typer.Exit(1)

    panel = get_panel()

    console.print(Panel.fit(
        "[bold blue]Daily Advisor Panel[/bold blue]\n"
        "Your executive advisory council is ready.\n\n"
        "Type your question or situation. Type 'quit' to exit.\n"
        "Type 'clear' to reset conversation. Type 'advisors' to list all.",
        title="Welcome"
    ))

    while True:
        try:
            query = console.input("\n[bold green]You:[/bold green] ").strip()

            if not query:
                continue

            if query.lower() == "quit":
                console.print("[dim]Goodbye![/dim]")
                break

            if query.lower() == "clear":
                panel.clear_history()
                console.print("[dim]Conversation cleared.[/dim]")
                continue

            if query.lower() == "advisors":
                _show_advisors()
                continue

            # Get response
            with console.status("[bold blue]Consulting the panel..."):
                if advisor:
                    response = panel.consult_specific_advisor(
                        advisor_id=advisor,
                        user_query=query,
                        include_voice=voice
                    )
                    routing_info = f"[Direct: {ADVISOR_NAMES.get(advisor, advisor)}]"
                else:
                    result = panel.consult(
                        user_query=query,
                        include_voice=voice,
                        include_secondary=secondary
                    )
                    response = result.primary_response
                    routing_info = (
                        f"[Routed to: {response.advisor_name}] "
                        f"(confidence: {result.routing.confidence:.0%})"
                    )

            # Display response
            console.print(f"\n[dim]{routing_info}[/dim]")
            console.print(Panel(
                Markdown(response.content),
                title=f"[bold]{response.advisor_name}[/bold]",
                border_style="blue"
            ))

            if response.sources:
                console.print(f"[dim]Sources: {', '.join(response.sources)}[/dim]")

            # Play audio if generated
            if voice and hasattr(result, 'audio_bytes') and result.audio_bytes:
                console.print("[dim]Playing audio...[/dim]")
                _play_audio(result.audio_bytes)

        except KeyboardInterrupt:
            console.print("\n[dim]Goodbye![/dim]")
            break


@app.command()
def ask(
    query: str = typer.Argument(..., help="Your question or situation"),
    voice: bool = typer.Option(False, "--voice", "-v", help="Enable voice output"),
    advisor: str = typer.Option(None, "--advisor", "-a", help="Force specific advisor"),
    save_audio: str = typer.Option(None, "--save", help="Save audio to file")
):
    """Ask a single question to the advisory panel."""

    errors = validate_config()
    if errors:
        console.print("[red]Configuration errors. Run 'chat' for details.[/red]")
        raise typer.Exit(1)

    panel = get_panel()

    with console.status("[bold blue]Consulting the panel..."):
        if advisor:
            response = panel.consult_specific_advisor(advisor, query, include_voice=voice)
            console.print(f"\n[bold]{response.advisor_name}[/bold]:")
        else:
            result = panel.consult(query, include_voice=voice or bool(save_audio))
            response = result.primary_response
            console.print(f"\n[dim]Routed to: {response.advisor_name}[/dim]")

            if save_audio and result.audio_bytes:
                with open(save_audio, "wb") as f:
                    f.write(result.audio_bytes)
                console.print(f"[dim]Audio saved to: {save_audio}[/dim]")

    console.print(Panel(Markdown(response.content), border_style="blue"))


@app.command()
def advisors():
    """List all available advisors."""
    _show_advisors()


def _show_advisors():
    """Display advisor table."""
    table = Table(title="Available Advisors")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Type", style="yellow")

    council = ["stoic", "objectivist", "zen", "wartime", "galactic", "asymmetric"]
    experts = ["greechan", "montalban"]

    for aid in council:
        table.add_row(aid, ADVISOR_NAMES.get(aid, aid), "Council")

    for aid in experts:
        table.add_row(aid, ADVISOR_NAMES.get(aid, aid), "Domain Expert")

    console.print(table)


def _play_audio(audio_bytes: bytes):
    """Play audio bytes (requires sounddevice)."""
    try:
        import sounddevice as sd
        import soundfile as sf
        import io

        data, samplerate = sf.read(io.BytesIO(audio_bytes))
        sd.play(data, samplerate)
        sd.wait()
    except ImportError:
        console.print("[yellow]Install sounddevice and soundfile to play audio[/yellow]")
    except Exception as e:
        console.print(f"[red]Audio playback error: {e}[/red]")


if __name__ == "__main__":
    app()
