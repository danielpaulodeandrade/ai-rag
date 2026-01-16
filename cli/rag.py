#!/usr/bin/env python3
"""
rag.py

CLI Wrapper for the AI-RAG system.
Uses Typer to create friendly commands that orchestrate the ingestion and query scripts.
"""

import typer
import subprocess
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

# Configuration
app = typer.Typer(help="AI-RAG Local-First CLI", add_completion=False)
console = Console()

# Absolute Paths (To ensure it works from any folder)
BASE_DIR = Path(__file__).resolve().parents[1]
SCRIPT_INDEX = BASE_DIR / "scripts" / "create_embeddings.py"
SCRIPT_QUERY = BASE_DIR / "scripts" / "rag_query.py"

def run_script(script_path: Path, args: list = None):
    """Executes a Python script as a subprocess to ensure environment isolation."""
    if not script_path.exists():
        console.print(f"[bold red]❌ Error: Script not found at {script_path}[/bold red]")
        raise typer.Exit(code=1)

    cmd = [sys.executable, str(script_path)]
    if args:
        cmd.extend(args)

    try:
        # Check=True makes Python raise an error if the script fails
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        console.print("[bold red]💥 An error occurred during script execution.[/bold red]")
        raise typer.Exit(code=1)
    except KeyboardInterrupt:
        console.print("\n[yellow]🛑 Operation cancelled by user.[/yellow]")
        raise typer.Exit(code=0)

@app.command()
def index():
    """
    [Ingestion] Reads docs, generates embeddings and saves to FAISS index.
    """
    console.print(Panel.fit("🚀 Starting Ingestion Pipeline...", style="bold blue"))
    run_script(SCRIPT_INDEX)

@app.command()
def query(
    question: str = typer.Argument(..., help="The question you want to ask the documents"),
    debug: bool = typer.Option(False, "--debug", "-d", help="Shows technical details")
):
    """
    [Query] Asks a question to the local knowledge base.
    """
    if debug:
        console.print(f"[dim]Running query in directory: {BASE_DIR}[/dim]")
    
    # Pass the question as an argument to the script
    run_script(SCRIPT_QUERY, args=[question])

@app.command()
def info():
    """
    Displays system status and configuration.
    """
    config_path = BASE_DIR / "rag_data" / "config" / "pipeline.yaml"
    console.print(Panel(f"""
    [bold green]AI-RAG System[/bold green]
    
    📂 Root: {BASE_DIR}
    ⚙️  Config: {config_path}
    
    [bold]Available commands:[/bold]
    1. [cyan]python cli/rag.py index[/cyan] -> Update database
    2. [cyan]python cli/rag.py query "Your Question"[/cyan] -> Query
    """, title="System Info", border_style="green"))

if __name__ == "__main__":
    app()