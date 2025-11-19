#!/usr/bin/env python3
"""
Code Indexing Script

Index a codebase for semantic search by extracting functions,
generating embeddings, and storing in vector database.
"""

import sys
import os
from pathlib import Path
import argparse
from datetime import datetime
import yaml

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.chunker import CodeChunker
from src.embedder import CodeEmbedder
from src.vector_store import CodeVectorStore
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn


console = Console()


def load_config(config_path: str = "config/config.yaml") -> dict:
    """Load configuration from YAML file."""
    config_file = Path(__file__).parent.parent / config_path
    
    if config_file.exists():
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
    
    # Default configuration
    return {
        'embedding': {
            'model': 'text-embedding-3-large',
            'batch_size': 100
        },
        'chunking': {
            'context_lines': 5,
            'min_function_length': 3
        },
        'vector_store': {
            'type': 'chroma',
            'collection_name': 'code_search',
            'persist_directory': './chroma_db'
        }
    }


def index_codebase(repo_path: Path, 
                   config: dict,
                   exclude_dirs: list = None):
    """
    Index a complete codebase.
    
    Args:
        repo_path: Path to repository root
        config: Configuration dictionary
        exclude_dirs: Directories to exclude
    """
    if not repo_path.exists():
        console.print(f"[red]Error: Repository path does not exist: {repo_path}[/red]")
        sys.exit(1)
    
    console.print(f"[bold blue]Indexing codebase:[/bold blue] {repo_path}")
    console.print()
    
    # Initialize components
    console.print("[yellow]Initializing components...[/yellow]")
    
    chunker = CodeChunker(
        context_lines=config['chunking']['context_lines'],
        min_function_length=config['chunking']['min_function_length']
    )
    
    embedder = CodeEmbedder(
        model=config['embedding']['model'],
        batch_size=config['embedding']['batch_size']
    )
    
    vector_store = CodeVectorStore(
        collection_name=config['vector_store']['collection_name'],
        persist_directory=config['vector_store']['persist_directory']
    )
    
    # Step 1: Extract code chunks
    console.print("\n[bold]Step 1: Extracting functions from code[/bold]")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        console=console
    ) as progress:
        task = progress.add_task("Chunking files...", total=None)
        
        chunks = chunker.chunk_repository(
            repo_path,
            exclude_dirs=exclude_dirs or ['venv', 'env', '__pycache__', '.git']
        )
        
        progress.update(task, completed=True)
    
    chunk_stats = chunker.get_stats()
    console.print(f"  ✓ Processed {chunk_stats['files_processed']} files")
    console.print(f"  ✓ Extracted {chunk_stats['functions_extracted']} functions")
    if chunk_stats['errors'] > 0:
        console.print(f"  ⚠ Encountered {chunk_stats['errors']} errors")
    
    if not chunks:
        console.print("[red]No code chunks found. Exiting.[/red]")
        sys.exit(1)
    
    # Step 2: Generate embeddings
    console.print("\n[bold]Step 2: Generating embeddings[/bold]")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        console=console
    ) as progress:
        task = progress.add_task("Creating embeddings...", total=len(chunks))
        
        embeddings = embedder.embed_chunks(chunks)
        
        progress.update(task, completed=len(chunks))
    
    embed_stats = embedder.get_stats()
    console.print(f"  ✓ Generated {len(embeddings)} embeddings")
    console.print(f"  ✓ API calls: {embed_stats['api_calls']}")
    console.print(f"  ✓ Total tokens: {embed_stats['total_tokens']:,}")
    console.print(f"  ✓ Estimated cost: ${embed_stats['estimated_cost']:.4f}")
    
    # Step 3: Index in vector database
    console.print("\n[bold]Step 3: Indexing in vector database[/bold]")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Storing vectors...", total=None)
        
        vector_store.index_code(chunks, embeddings)
        
        progress.update(task, completed=True)
    
    store_stats = vector_store.get_collection_stats()
    console.print(f"  ✓ Indexed {store_stats['total_chunks']} chunks")
    console.print(f"  ✓ Collection: {store_stats['collection_name']}")
    console.print(f"  ✓ Storage: {store_stats['persist_directory']}")
    
    # Summary
    console.print("\n[bold green]✓ Indexing complete![/bold green]")
    console.print(f"\nIndexing timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    console.print(f"Repository: {repo_path}")
    console.print(f"Total functions indexed: {len(chunks)}")
    
    return {
        'chunks': len(chunks),
        'embeddings': len(embeddings),
        'cost': embed_stats['estimated_cost']
    }


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Index a codebase for semantic search"
    )
    
    parser.add_argument(
        '--repo-path',
        type=str,
        required=True,
        help="Path to the repository to index"
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default='config/config.yaml',
        help="Path to configuration file"
    )
    
    parser.add_argument(
        '--exclude',
        type=str,
        nargs='+',
        help="Directories to exclude (e.g., venv tests)"
    )
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    
    # Index codebase
    try:
        results = index_codebase(
            Path(args.repo_path),
            config,
            exclude_dirs=args.exclude
        )
        
        console.print("\n[bold]Ready for search![/bold]")
        console.print("Run: [cyan]python scripts/interactive_search.py[/cyan]")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Indexing interrupted by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]Error during indexing: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
