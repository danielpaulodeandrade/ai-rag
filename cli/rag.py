#!/usr/bin/env python3
"""
rag.py

CLI Wrapper para o sistema AI-RAG.
Usa Typer para criar comandos amigáveis que orquestram os scripts de ingestão e consulta.
"""

import typer
import subprocess
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

# Configuração
app = typer.Typer(help="AI-RAG Local-First CLI", add_completion=False)
console = Console()

# Caminhos Absolutos (Para garantir que funcione de qualquer pasta)
BASE_DIR = Path(__file__).resolve().parents[1]
SCRIPT_INDEX = BASE_DIR / "scripts" / "create_embeddings.py"
SCRIPT_QUERY = BASE_DIR / "scripts" / "rag_query.py"

def run_script(script_path: Path, args: list = None):
    """Executa um script Python como um subprocesso para garantir isolamento de ambiente."""
    if not script_path.exists():
        console.print(f"[bold red]❌ Erro: Script não encontrado em {script_path}[/bold red]")
        raise typer.Exit(code=1)

    cmd = [sys.executable, str(script_path)]
    if args:
        cmd.extend(args)

    try:
        # Check=True faz o Python lançar erro se o script falhar
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        console.print("[bold red]💥 Ocorreu um erro na execução do script.[/bold red]")
        raise typer.Exit(code=1)
    except KeyboardInterrupt:
        console.print("\n[yellow]🛑 Operação cancelada pelo usuário.[/yellow]")
        raise typer.Exit(code=0)

@app.command()
def index():
    """
    [Ingestão] Lê docs, gera embeddings e salva no banco FAISS.
    """
    console.print(Panel.fit("🚀 Iniciando Pipeline de Ingestão...", style="bold blue"))
    run_script(SCRIPT_INDEX)

@app.command()
def query(
    pergunta: str = typer.Argument(..., help="A pergunta que você quer fazer aos documentos"),
    debug: bool = typer.Option(False, "--debug", "-d", help="Mostra detalhes técnicos")
):
    """
    [Consulta] Faz uma pergunta para a base de conhecimento local.
    """
    if debug:
        console.print(f"[dim]Executando query no diretório: {BASE_DIR}[/dim]")
    
    # Passamos a pergunta como argumento para o script
    run_script(SCRIPT_QUERY, args=[pergunta])

@app.command()
def info():
    """
    Exibe o status do sistema e configurações.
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