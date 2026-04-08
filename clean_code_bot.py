"""Clean Code Bot — CLI tool that refactors code using LLM-powered analysis."""

import sys
from pathlib import Path

import click
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from sanitizer import sanitize_code_input
from prompts import SYSTEM_PROMPT, build_refactor_prompt
from llm_client import call_llm, get_provider, PROVIDER_CONFIG

console = Console()

# Map file extensions to language names
LANGUAGE_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "javascript",
    ".tsx": "typescript",
    ".java": "java",
    ".go": "go",
    ".rb": "ruby",
    ".rs": "rust",
    ".cpp": "cpp",
    ".c": "c",
    ".cs": "csharp",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
}


def detect_language(file_path: Path, language: str | None) -> str:
    """Detect the programming language from extension or use the override."""
    if language:
        return language
    ext = file_path.suffix.lower()
    detected = LANGUAGE_MAP.get(ext)
    if not detected:
        console.print(
            f"[yellow]Warning:[/yellow] Unknown extension '{ext}', defaulting to 'python'."
        )
        return "python"
    return detected


@click.command()
@click.argument("file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "-o", "--output",
    type=click.Path(path_type=Path),
    help="Write refactored code to this file instead of stdout.",
)
@click.option(
    "-l", "--language",
    type=str,
    default=None,
    help="Override auto-detected language (e.g. python, javascript).",
)
@click.option(
    "-m", "--model",
    type=str,
    default=None,
    help="Override the default LLM model.",
)
@click.option(
    "--raw",
    is_flag=True,
    help="Output raw markdown instead of rich-formatted text.",
)
def main(file: Path, output: Path | None, language: str | None, model: str | None, raw: bool):
    """Refactor and document a code file using AI.

    Accepts a path to a source code FILE and returns an optimized version
    that follows SOLID principles with comprehensive documentation.
    """
    # Read input
    try:
        code = file.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        console.print("[red]Error:[/red] File does not appear to be a text file.")
        sys.exit(1)

    if not code.strip():
        console.print("[red]Error:[/red] File is empty.")
        sys.exit(1)

    # Sanitize
    try:
        code = sanitize_code_input(code)
    except ValueError as exc:
        console.print(f"[red]Security Error:[/red] {exc}")
        sys.exit(1)

    lang = detect_language(file, language)
    provider = get_provider()
    model_name = model or PROVIDER_CONFIG[provider]["default_model"]

    console.print(
        Panel(
            f"Provider: [cyan]{provider}[/cyan]  |  Model: [cyan]{model_name}[/cyan]  |  Language: [cyan]{lang}[/cyan]",
            title="Clean Code Bot",
            border_style="green",
        )
    )
    console.print("[dim]Analyzing and refactoring...[/dim]\n")

    # Call LLM
    try:
        user_prompt = build_refactor_prompt(code, lang)
        result = call_llm(SYSTEM_PROMPT, user_prompt, model=model)
    except ValueError as exc:
        console.print(f"[red]Config Error:[/red] {exc}")
        sys.exit(1)
    except Exception as exc:
        console.print(f"[red]LLM Error:[/red] {exc}")
        sys.exit(1)

    # Output
    if output:
        output.write_text(result, encoding="utf-8")
        console.print(f"[green]Refactored output written to:[/green] {output}")
    elif raw:
        click.echo(result)
    else:
        console.print(Markdown(result))


if __name__ == "__main__":
    main()
