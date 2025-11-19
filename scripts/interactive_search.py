#!/usr/bin/env python3
"""
Interactive Code Search CLI

Provides an interactive command-line interface for searching and exploring code.
"""

import sys
import os
from pathlib import Path
import yaml

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.embedder import CodeEmbedder
from src.vector_store import CodeVectorStore
from src.rag_assistant import RAGCodeAssistant
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table


console = Console()


def load_config(config_path: str = "config/config.yaml") -> dict:
    """Load configuration from YAML file."""
    config_file = Path(__file__).parent.parent / config_path
    
    if config_file.exists():
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
    
    return {
        'embedding': {'model': 'text-embedding-3-large'},
        'vector_store': {
            'collection_name': 'code_search',
            'persist_directory': './chroma_db'
        },
        'llm': {
            'model': 'gpt-4-turbo',
            'temperature': 0.3,
            'max_tokens': 2000
        }
    }


def display_welcome():
    """Display welcome message."""
    console.print()
    console.print(Panel.fit(
        "[bold blue]RAG Code Search[/bold blue]\n"
        "Semantic search and documentation for your codebase",
        border_style="blue"
    ))
    console.print()
    console.print("Commands:")
    console.print("  [cyan]search[/cyan] <query>     - Search and explain code")
    console.print("  [cyan]find[/cyan] <query>       - Search without explanation")
    console.print("  [cyan]compare[/cyan] <query>    - Compare implementations")
    console.print("  [cyan]stats[/cyan]              - Show statistics")
    console.print("  [cyan]help[/cyan]               - Show this help")
    console.print("  [cyan]exit[/cyan]               - Exit")
    console.print()


def display_search_results(result: dict):
    """Display search results with explanation."""
    # Show explanation
    console.print("\n[bold]Explanation:[/bold]")
    console.print(Markdown(result['explanation']))
    
    # Show sources
    console.print(f"\n[bold]Sources ({result['num_sources']} found):[/bold]")
    
    for i, source in enumerate(result['sources'], 1):
        console.print(f"\n[cyan]{i}. {source['function_name']}[/cyan]")
        console.print(f"   File: {source['file_path']}")
        console.print(f"   Lines: {source['line_start']}-{source['line_end']}")
        
        if source.get('similarity_score'):
            console.print(f"   Relevance: {source['similarity_score']:.2%}")
        
        # Show code snippet (truncated)
        code = source['code']
        if len(code) > 500:
            code = code[:500] + "\n... (truncated)"
        
        syntax = Syntax(code, "python", theme="monokai", line_numbers=True)
        console.print(syntax)


def display_sources_only(sources: list):
    """Display search results without explanation."""
    console.print(f"\n[bold]Found {len(sources)} results:[/bold]")
    
    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Function", style="cyan")
    table.add_column("File", style="yellow")
    table.add_column("Lines", justify="right")
    table.add_column("Relevance", justify="right")
    
    for source in sources:
        relevance = f"{source.get('similarity_score', 0):.2%}" if source.get('similarity_score') else "N/A"
        table.add_row(
            source['function_name'],
            source['file_path'],
            f"{source['line_start']}-{source['line_end']}",
            relevance
        )
    
    console.print(table)


def display_stats(assistant: RAGCodeAssistant, vector_store: CodeVectorStore):
    """Display usage statistics."""
    assistant_stats = assistant.get_stats()
    store_stats = vector_store.get_collection_stats()
    
    console.print("\n[bold]Statistics:[/bold]")
    
    # Vector store stats
    console.print(f"\n[cyan]Vector Database:[/cyan]")
    console.print(f"  Collection: {store_stats['collection_name']}")
    console.print(f"  Total chunks: {store_stats['total_chunks']:,}")
    console.print(f"  Storage: {store_stats['persist_directory']}")
    
    # Assistant stats
    console.print(f"\n[cyan]RAG Assistant:[/cyan]")
    console.print(f"  Queries processed: {assistant_stats['queries_processed']}")
    console.print(f"  LLM calls: {assistant_stats['llm_calls']}")
    console.print(f"  Tokens used: {assistant_stats['tokens_used']:,}")


def handle_search(assistant: RAGCodeAssistant, query: str):
    """Handle search command."""
    console.print(f"\n[yellow]Searching for:[/yellow] {query}")
    console.print("[dim]Processing...[/dim]\n")
    
    try:
        result = assistant.search_and_explain(query, top_k=5, use_hybrid=True)
        display_search_results(result)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def handle_find(assistant: RAGCodeAssistant, query: str):
    """Handle find command (search without explanation)."""
    console.print(f"\n[yellow]Finding:[/yellow] {query}")
    console.print("[dim]Searching...[/dim]")
    
    try:
        sources = assistant.search_only(query, top_k=10)
        display_sources_only(sources)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def handle_compare(assistant: RAGCodeAssistant, query: str):
    """Handle compare command."""
    console.print(f"\n[yellow]Comparing implementations of:[/yellow] {query}")
    console.print("[dim]Analyzing...[/dim]\n")
    
    try:
        result = assistant.compare_implementations(query, top_k=5)
        
        console.print("[bold]Comparison:[/bold]")
        console.print(Markdown(result['comparison']))
        
        console.print(f"\n[bold]Implementations compared ({len(result['implementations'])}):[/bold]")
        display_sources_only(result['implementations'])
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def main():
    """Main entry point."""
    config = load_config()
    
    # Check if database exists
    db_path = Path(config['vector_store']['persist_directory'])
    if not db_path.exists():
        console.print("[red]Error: No indexed codebase found![/red]")
        console.print("Please run: [cyan]python scripts/index_codebase.py --repo-path /path/to/repo[/cyan]")
        sys.exit(1)
    
    # Initialize components
    console.print("[yellow]Initializing search engine...[/yellow]")
    
    embedder = CodeEmbedder(model=config['embedding']['model'])
    vector_store = CodeVectorStore(
        collection_name=config['vector_store']['collection_name'],
        persist_directory=config['vector_store']['persist_directory']
    )
    assistant = RAGCodeAssistant(
        vector_store=vector_store,
        embedder=embedder,
        llm_model=config['llm']['model'],
        temperature=config['llm']['temperature'],
        max_tokens=config['llm']['max_tokens']
    )
    
    display_welcome()
    
    # Interactive loop
    try:
        while True:
            try:
                user_input = console.input("\n[bold green]>[/bold green] ").strip()
                
                if not user_input:
                    continue
                
                parts = user_input.split(maxsplit=1)
                command = parts[0].lower()
                
                if command == 'exit' or command == 'quit':
                    console.print("\n[yellow]Goodbye![/yellow]")
                    break
                
                elif command == 'help':
                    display_welcome()
                
                elif command == 'stats':
                    display_stats(assistant, vector_store)
                
                elif command == 'search':
                    if len(parts) < 2:
                        console.print("[red]Usage: search <query>[/red]")
                    else:
                        handle_search(assistant, parts[1])
                
                elif command == 'find':
                    if len(parts) < 2:
                        console.print("[red]Usage: find <query>[/red]")
                    else:
                        handle_find(assistant, parts[1])
                
                elif command == 'compare':
                    if len(parts) < 2:
                        console.print("[red]Usage: compare <query>[/red]")
                    else:
                        handle_compare(assistant, parts[1])
                
                else:
                    # Default to search
                    handle_search(assistant, user_input)
            
            except KeyboardInterrupt:
                console.print("\n[yellow]Use 'exit' to quit[/yellow]")
                continue
    
    except Exception as e:
        console.print(f"\n[red]Fatal error: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
