"""
CLI entry point. Uses Click for argument parsing and Rich for beautiful terminal output.
Run with: python -m src.cli generate --help
"""

import click
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown
from rich import box

from src.generator import TestCaseGenerator
from src.formatter import save_output, get_summary_stats

console = Console()

VALID_FORMATS = ["table", "gherkin", "json", "simple"]
VALID_TYPES = ["functional", "negative", "boundary", "security", "usability", "performance", "regression"]
VALID_PROVIDERS = ["openai", "anthropic", "gemini", "groq", "ollama"]


@click.group()
def cli():
    """
    \b
    ╔══════════════════════════════════════╗
    ║   AI Test Case Generator             ║
    ║   Built by: Abrar | github.com/...   ║
    ╚══════════════════════════════════════╝
    
    Generate professional test cases using AI in seconds.
    """
    pass


@cli.command()
@click.option("--feature", "-f", help="Feature description or user story text")
@click.option("--file", "-i", type=click.Path(exists=True), help="Path to a .txt file with the feature description")
@click.option("--format", "output_format", default="table", type=click.Choice(VALID_FORMATS), show_default=True, help="Output format")
@click.option("--types", "-t", default="functional,negative,boundary,security", show_default=True, help="Comma-separated test types")
@click.option("--provider", "-p", default="gemini", type=click.Choice(VALID_PROVIDERS), show_default=True, help="AI provider to use")
@click.option("--model", "-m", default=None, help="Model name (e.g. gpt-4o, claude-3-5-haiku-20241022)")
@click.option("--mode", default="feature", type=click.Choice(["feature", "api"]), show_default=True, help="'feature' for user stories, 'api' for API specs")
@click.option("--save/--no-save", default=True, show_default=True, help="Save output to file")
def generate(feature, file, output_format, types, provider, model, mode, save):
    """Generate test cases from a feature description or file."""
    
    # Get feature text from either --feature flag or --file
    if file:
        with open(file, "r", encoding="utf-8") as f:
            feature_text = f.read().strip()
        feature_name = Path(file).stem   # just "draft_feature", no directory, no extension
    elif feature:
        feature_text = feature
        feature_name = feature[:50]
    else:
        console.print("[red]Error:[/red] Provide either --feature 'text' or --file path/to/file.txt")
        raise click.Abort()

    test_types = [t.strip() for t in types.split(",")]

    # Show what we're about to do
    console.print()
    console.print(Panel.fit(
        f"[bold]Feature:[/bold] {feature_text[:120]}{'...' if len(feature_text) > 120 else ''}\n"
        f"[bold]Format:[/bold] {output_format}  |  "
        f"[bold]Types:[/bold] {', '.join(test_types)}  |  "
        f"[bold]Provider:[/bold] {provider}",
        title="[bold blue]AI Test Case Generator[/bold blue]",
        border_style="blue",
    ))
    console.print()

    # Call AI with a spinner so the user knows it's working
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task(f"Generating test cases via {provider}...", total=None)
        
        generator = TestCaseGenerator(provider=provider, model=model)
        result = generator.generate(
            feature=feature_text,
            output_format=output_format,
            test_types=test_types,
            mode=mode,
        )
        progress.update(task, completed=True)

    # Display results
    console.print()
    if output_format in ("table", "gherkin", "simple"):
        console.print(Markdown(result))
    else:
        console.print(result)
    console.print()

    # Show summary stats
    stats = get_summary_stats(result, output_format)
    if stats["total_cases"] > 0:
        summary = Table(box=box.SIMPLE, show_header=False, padding=(0, 2))
        summary.add_column(style="dim")
        summary.add_column(style="bold green")
        summary.add_row("Total test cases", str(stats["total_cases"]))
        if stats["high_priority"]:
            summary.add_row("High priority", str(stats["high_priority"]))
        if stats["medium_priority"]:
            summary.add_row("Medium priority", str(stats["medium_priority"]))
        if stats["low_priority"]:
            summary.add_row("Low priority", str(stats["low_priority"]))
        console.print(Panel(summary, title="Summary", border_style="green"))

    # Save file
    if save:
        filepath = save_output(result, feature_name, output_format)
        console.print(f"\n[dim]Saved to:[/dim] [bold]{filepath}[/bold]\n")


@cli.command()
def interactive():
    """Interactive mode — answer prompts to generate test cases."""
    console.print(Panel("[bold]Interactive Mode[/bold]\nAnswer the prompts below.", border_style="blue"))
    
    feature = click.prompt("\nDescribe the feature or paste a user story")
    output_format = click.prompt("Output format", type=click.Choice(VALID_FORMATS), default="table")
    provider = click.prompt("AI provider", type=click.Choice(VALID_PROVIDERS), default="gemini")

    console.print()
    generator = TestCaseGenerator(provider=provider)
    
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console, transient=True) as progress:
        progress.add_task("Generating...", total=None)
        result = generator.generate(feature=feature, output_format=output_format)
    
    console.print(Markdown(result) if output_format != "json" else result)
    
    if click.confirm("\nSave to file?", default=True):
        filepath = save_output(result, feature[:40], output_format)
        console.print(f"[bold green]Saved:[/bold green] {filepath}")


if __name__ == "__main__":
    cli()
