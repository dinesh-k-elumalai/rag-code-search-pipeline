"""
Embedder Module

Generates embeddings for code chunks using OpenAI's embedding models
or other alternatives like CodeBERT.
"""

import os
from typing import List, Dict, Optional
import openai
from openai import OpenAI
import time
from dataclasses import asdict


class CodeEmbedder:
    """
    Generate embeddings for code chunks using OpenAI API.
    
    Features:
    - Batch processing for efficiency
    - Rate limiting and retry logic
    - Caching support
    - Multiple model support
    """
    
    def __init__(self, 
                 model: str = "text-embedding-3-large",
                 batch_size: int = 100,
                 api_key: Optional[str] = None):
        """
        Initialize the embedder.
        
        Args:
            model: OpenAI embedding model name
            batch_size: Number of texts to process per API call
            api_key: OpenAI API key (or use OPENAI_API_KEY env var)
        """
        self.model = model
        self.batch_size = batch_size
        self.client = OpenAI(api_key=api_key or os.getenv('OPENAI_API_KEY'))
        
        self.stats = {
            'chunks_embedded': 0,
            'api_calls': 0,
            'total_tokens': 0,
            'errors': 0
        }
        
        # Simple in-memory cache
        self._cache = {}
    
    def create_embedding_text(self, chunk) -> str:
        """
        Create optimized text representation for embedding.
        
        Structures the text to help the embedding model understand:
        - What the code does (function name, docstring)
        - Where it lives (file path, class)
        - The actual implementation
        
        Args:
            chunk: CodeChunk object or dict with chunk data
            
        Returns:
            Formatted text string for embedding
        """
        # Handle both CodeChunk objects and dicts
        if hasattr(chunk, '__dict__'):
            chunk = asdict(chunk)
        
        parts = []
        
        # Add function identifier
        if chunk.get('class_name'):
            parts.append(f"Class: {chunk['class_name']}")
        parts.append(f"Function: {chunk['function_name']}")
        
        # Add file context
        parts.append(f"File: {chunk['file_path']}")
        
        # Add docstring if available (high value for search)
        if chunk.get('docstring'):
            parts.append(f"Description: {chunk['docstring']}")
        
        # Add decorators for additional context
        if chunk.get('decorators') and chunk['decorators']:
            parts.append(f"Decorators: {', '.join(chunk['decorators'])}")
        
        # Add async indicator
        if chunk.get('is_async'):
            parts.append("Type: Async function")
        
        # Add the actual code
        parts.append(f"Code:\n{chunk['code']}")
        
        return "\n\n".join(parts)
    
    def embed_chunks(self, chunks: List, use_cache: bool = True) -> List[List[float]]:
        """
        Generate embeddings for a list of code chunks.
        
        Args:
            chunks: List of CodeChunk objects or dicts
            use_cache: Whether to use cached embeddings
            
        Returns:
            List of embedding vectors
        """
        all_embeddings = []
        
        # Process in batches
        for i in range(0, len(chunks), self.batch_size):
            batch = chunks[i:i + self.batch_size]
            batch_embeddings = self._embed_batch(batch, use_cache)
            all_embeddings.extend(batch_embeddings)
            
            # Be nice to the API
            if i + self.batch_size < len(chunks):
                time.sleep(0.1)
        
        return all_embeddings
    
    def _embed_batch(self, batch: List, use_cache: bool) -> List[List[float]]:
        """Process a single batch of chunks."""
        texts = []
        embeddings = []
        indices_to_fetch = []
        
        # Check cache first
        for idx, chunk in enumerate(batch):
            text = self.create_embedding_text(chunk)
            texts.append(text)
            
            if use_cache and text in self._cache:
                embeddings.append(self._cache[text])
            else:
                embeddings.append(None)
                indices_to_fetch.append(idx)
        
        # Fetch uncached embeddings
        if indices_to_fetch:
            texts_to_fetch = [texts[i] for i in indices_to_fetch]
            
            try:
                response = self.client.embeddings.create(
                    model=self.model,
                    input=texts_to_fetch
                )
                
                # Update stats
                self.stats['api_calls'] += 1
                self.stats['total_tokens'] += response.usage.total_tokens
                
                # Store results
                for idx, embedding_obj in zip(indices_to_fetch, response.data):
                    embedding = embedding_obj.embedding
                    embeddings[idx] = embedding
                    
                    # Cache it
                    if use_cache:
                        self._cache[texts[idx]] = embedding
                
                self.stats['chunks_embedded'] += len(indices_to_fetch)
                
            except Exception as e:
                self.stats['errors'] += 1
                print(f"Error generating embeddings: {e}")
                # Return zero vectors for failed embeddings
                for idx in indices_to_fetch:
                    embeddings[idx] = [0.0] * 1536  # Default dimension
        
        return embeddings
    
    def embed_query(self, query: str) -> List[float]:
        """
        Generate embedding for a search query.
        
        Args:
            query: Search query string
            
        Returns:
            Embedding vector
        """
        try:
            response = self.client.embeddings.create(
                model=self.model,
                input=query
            )
            
            self.stats['api_calls'] += 1
            self.stats['total_tokens'] += response.usage.total_tokens
            
            return response.data[0].embedding
            
        except Exception as e:
            print(f"Error embedding query: {e}")
            return [0.0] * 1536
    
    def clear_cache(self):
        """Clear the embedding cache."""
        self._cache.clear()
    
    def get_stats(self) -> Dict:
        """Return embedding statistics."""
        stats = self.stats.copy()
        stats['cache_size'] = len(self._cache)
        stats['estimated_cost'] = self._estimate_cost()
        return stats
    
    def _estimate_cost(self) -> float:
        """
        Estimate API cost based on token usage.
        
        Pricing as of 2024:
        - text-embedding-3-large: $0.13 per 1M tokens
        - text-embedding-3-small: $0.02 per 1M tokens
        """
        if 'large' in self.model:
            cost_per_1m = 0.13
        elif 'small' in self.model:
            cost_per_1m = 0.02
        else:
            cost_per_1m = 0.10  # Default estimate
        
        return (self.stats['total_tokens'] / 1_000_000) * cost_per_1m


class CodeBERTEmbedder:
    """
    Alternative embedder using CodeBERT model.
    Useful for offline/local deployments or cost optimization.
    
    Note: Requires transformers and torch libraries.
    """
    
    def __init__(self, model_name: str = "microsoft/codebert-base"):
        """
        Initialize CodeBERT embedder.
        
        Args:
            model_name: HuggingFace model name
        """
        try:
            from transformers import AutoTokenizer, AutoModel
            import torch
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModel.from_pretrained(model_name)
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.model.to(self.device)
            
            self.torch = torch
            
        except ImportError:
            raise ImportError(
                "CodeBERT embedder requires transformers and torch. "
                "Install with: pip install transformers torch"
            )
    
    def embed_chunks(self, chunks: List) -> List[List[float]]:
        """Generate embeddings using CodeBERT."""
        embeddings = []
        
        for chunk in chunks:
            # Create text representation
            if hasattr(chunk, '__dict__'):
                chunk = asdict(chunk)
            
            text = chunk.get('code', '')
            
            # Tokenize and encode
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                max_length=512,
                truncation=True,
                padding=True
            ).to(self.device)
            
            # Generate embedding
            with self.torch.no_grad():
                outputs = self.model(**inputs)
                # Use [CLS] token embedding
                embedding = outputs.last_hidden_state[:, 0, :].squeeze()
                embeddings.append(embedding.cpu().tolist())
        
        return embeddings
    
    def embed_query(self, query: str) -> List[float]:
        """Generate embedding for query."""
        inputs = self.tokenizer(
            query,
            return_tensors="pt",
            max_length=512,
            truncation=True,
            padding=True
        ).to(self.device)
        
        with self.torch.no_grad():
            outputs = self.model(**inputs)
            embedding = outputs.last_hidden_state[:, 0, :].squeeze()
            return embedding.cpu().tolist()


# Example usage
if __name__ == "__main__":
    from chunker import CodeChunker
    from pathlib import Path
    
    # Initialize
    chunker = CodeChunker()
    embedder = CodeEmbedder(batch_size=10)
    
    # Process a file
    chunks = chunker.chunk_file(Path("example.py"))
    
    print(f"Generating embeddings for {len(chunks)} chunks...")
    embeddings = embedder.embed_chunks(chunks)
    
    print(f"Generated {len(embeddings)} embeddings")
    print(f"Embedding dimension: {len(embeddings[0])}")
    
    # Show stats
    stats = embedder.get_stats()
    print(f"\nStats:")
    print(f"  API calls: {stats['api_calls']}")
    print(f"  Total tokens: {stats['total_tokens']:,}")
    print(f"  Estimated cost: ${stats['estimated_cost']:.4f}")
    print(f"  Cache size: {stats['cache_size']}")
