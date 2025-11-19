"""
Quick Start Example

This script demonstrates basic usage of the RAG code search pipeline.
"""

from pathlib import Path
from src.chunker import CodeChunker
from src.embedder import CodeEmbedder
from src.vector_store import CodeVectorStore
from src.rag_assistant import RAGCodeAssistant


def quick_start_demo():
    """
    Quick demonstration of the RAG pipeline.
    
    This example shows:
    1. Chunking code files
    2. Generating embeddings
    3. Indexing in vector database
    4. Semantic search with RAG
    """
    
    print("🚀 RAG Code Search - Quick Start Demo\n")
    
    # Step 1: Initialize components
    print("1. Initializing components...")
    chunker = CodeChunker(context_lines=5)
    embedder = CodeEmbedder(batch_size=10)
    vector_store = CodeVectorStore(collection_name="demo_search")
    
    # Step 2: Chunk your code
    print("2. Extracting functions from code...")
    repo_path = Path(".")  # Current directory
    chunks = chunker.chunk_repository(repo_path, exclude_dirs=['venv', '.git'])
    
    print(f"   ✓ Found {len(chunks)} code chunks")
    
    if not chunks:
        print("   ⚠ No Python files found. Please run from a Python project directory.")
        return
    
    # Step 3: Generate embeddings
    print("3. Generating embeddings...")
    embeddings = embedder.embed_chunks(chunks)
    
    embed_stats = embedder.get_stats()
    print(f"   ✓ Created {len(embeddings)} embeddings")
    print(f"   ✓ Cost: ${embed_stats['estimated_cost']:.4f}")
    
    # Step 4: Index in database
    print("4. Indexing in vector database...")
    vector_store.index_code(chunks, embeddings)
    print(f"   ✓ Indexed {len(chunks)} chunks")
    
    # Step 5: Initialize RAG assistant
    print("5. Initializing RAG assistant...")
    assistant = RAGCodeAssistant(vector_store, embedder)
    
    # Step 6: Try some searches
    print("\n" + "="*60)
    print("Demo Searches")
    print("="*60 + "\n")
    
    queries = [
        "functions that process data",
        "error handling",
        "file operations"
    ]
    
    for query in queries:
        print(f"Query: '{query}'")
        print("-" * 60)
        
        try:
            result = assistant.search_and_explain(query, top_k=3)
            
            print(f"\nExplanation:\n{result['explanation'][:300]}...")
            
            print(f"\nFound {result['num_sources']} relevant code snippets:")
            for i, source in enumerate(result['sources'], 1):
                print(f"  {i}. {source['function_name']} in {source['file_path']}")
            
            print("\n")
        
        except Exception as e:
            print(f"Error: {e}\n")
    
    print("="*60)
    print("✓ Demo complete!")
    print("\nNext steps:")
    print("  - Index your actual codebase: python scripts/index_codebase.py")
    print("  - Use interactive CLI: python scripts/interactive_search.py")
    print("  - Explore examples in the examples/ directory")


if __name__ == "__main__":
    import os
    
    # Check for API key
    if not os.getenv('OPENAI_API_KEY'):
        print("⚠ Warning: OPENAI_API_KEY not set in environment")
        print("Please set it in .env file or export it:")
        print("  export OPENAI_API_KEY='your-key-here'")
        exit(1)
    
    quick_start_demo()
