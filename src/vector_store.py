"""
Vector Store Module

Manages vector database operations using ChromaDB.
Supports indexing, searching, and metadata filtering.
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional, Any
from pathlib import Path
import json
from dataclasses import asdict


class CodeVectorStore:
    """
    Vector database for code search using ChromaDB.
    
    Features:
    - Persistent storage
    - Metadata filtering
    - Hybrid search (semantic + keyword)
    - Efficient batch operations
    """
    
    def __init__(self, 
                 collection_name: str = "code_search",
                 persist_directory: str = "./chroma_db",
                 distance_metric: str = "cosine"):
        """
        Initialize the vector store.
        
        Args:
            collection_name: Name of the collection
            persist_directory: Directory for persistent storage
            distance_metric: Distance metric (cosine, l2, ip)
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        
        # Initialize ChromaDB client
        self.client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=persist_directory
        ))
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": distance_metric}
        )
        
        self.stats = {
            'total_chunks': 0,
            'last_indexed': None
        }
    
    def index_code(self, chunks: List, embeddings: List[List[float]], 
                   batch_size: int = 100):
        """
        Index code chunks with their embeddings.
        
        Args:
            chunks: List of CodeChunk objects or dicts
            embeddings: List of embedding vectors
            batch_size: Batch size for adding to database
        """
        if len(chunks) != len(embeddings):
            raise ValueError("Number of chunks must match number of embeddings")
        
        # Process in batches
        for i in range(0, len(chunks), batch_size):
            batch_chunks = chunks[i:i + batch_size]
            batch_embeddings = embeddings[i:i + batch_size]
            
            # Prepare data
            ids = self._generate_ids(batch_chunks)
            metadatas = self._prepare_metadata(batch_chunks)
            documents = self._prepare_documents(batch_chunks)
            
            # Add to collection
            self.collection.add(
                ids=ids,
                embeddings=batch_embeddings,
                metadatas=metadatas,
                documents=documents
            )
            
            self.stats['total_chunks'] += len(batch_chunks)
        
        # Persist changes
        self.client.persist()
        
        print(f"Indexed {len(chunks)} code chunks")
    
    def search(self, 
               query_embedding: List[float],
               n_results: int = 5,
               filter_dict: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Semantic search using vector similarity.
        
        Args:
            query_embedding: Query vector
            n_results: Number of results to return
            filter_dict: Optional metadata filter
            
        Returns:
            Search results with documents, metadata, and distances
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_dict
        )
        
        return results
    
    def keyword_search(self,
                       query: str,
                       n_results: int = 10) -> Dict[str, Any]:
        """
        Keyword-based search using document text.
        
        Args:
            query: Search query string
            n_results: Number of results to return
            
        Returns:
            Search results
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        return results
    
    def hybrid_search(self,
                      query_embedding: List[float],
                      query_text: str,
                      semantic_weight: float = 0.6,
                      n_results: int = 5,
                      filter_dict: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Hybrid search combining semantic and keyword matching.
        
        Args:
            query_embedding: Query vector for semantic search
            query_text: Query text for keyword search
            semantic_weight: Weight for semantic vs keyword (0-1)
            n_results: Number of results to return
            filter_dict: Optional metadata filter
            
        Returns:
            Combined search results
        """
        # Get more results than needed for combining
        fetch_count = n_results * 3
        
        # Semantic search
        semantic_results = self.search(
            query_embedding,
            n_results=fetch_count,
            filter_dict=filter_dict
        )
        
        # Keyword search
        keyword_results = self.keyword_search(
            query_text,
            n_results=fetch_count
        )
        
        # Combine and re-rank results
        combined = self._combine_results(
            semantic_results,
            keyword_results,
            semantic_weight,
            n_results
        )
        
        return combined
    
    def update_chunk(self, chunk_id: str, chunk, embedding: List[float]):
        """
        Update an existing chunk.
        
        Args:
            chunk_id: Chunk identifier
            chunk: Updated CodeChunk
            embedding: Updated embedding
        """
        metadata = self._prepare_metadata([chunk])[0]
        document = self._prepare_documents([chunk])[0]
        
        self.collection.update(
            ids=[chunk_id],
            embeddings=[embedding],
            metadatas=[metadata],
            documents=[document]
        )
        
        self.client.persist()
    
    def delete_chunk(self, chunk_id: str):
        """
        Delete a chunk from the database.
        
        Args:
            chunk_id: Chunk identifier
        """
        self.collection.delete(ids=[chunk_id])
        self.client.persist()
    
    def delete_by_filter(self, filter_dict: Dict):
        """
        Delete chunks matching filter criteria.
        
        Args:
            filter_dict: Metadata filter
        """
        self.collection.delete(where=filter_dict)
        self.client.persist()
    
    def get_by_id(self, chunk_id: str) -> Optional[Dict]:
        """
        Retrieve a specific chunk by ID.
        
        Args:
            chunk_id: Chunk identifier
            
        Returns:
            Chunk data or None if not found
        """
        results = self.collection.get(ids=[chunk_id])
        
        if results['ids']:
            return {
                'id': results['ids'][0],
                'document': results['documents'][0],
                'metadata': results['metadatas'][0]
            }
        return None
    
    def list_collections(self) -> List[str]:
        """List all collections in the database."""
        collections = self.client.list_collections()
        return [c.name for c in collections]
    
    def get_collection_stats(self) -> Dict:
        """Get statistics about the current collection."""
        count = self.collection.count()
        
        return {
            'collection_name': self.collection_name,
            'total_chunks': count,
            'persist_directory': self.persist_directory
        }
    
    def _generate_ids(self, chunks: List) -> List[str]:
        """Generate unique IDs for chunks."""
        ids = []
        for chunk in chunks:
            if hasattr(chunk, '__dict__'):
                chunk = asdict(chunk)
            
            # Create unique ID from file path and line number
            file_path = chunk.get('file_path', 'unknown')
            line_start = chunk.get('line_start', 0)
            ids.append(f"{file_path}:{line_start}")
        
        return ids
    
    def _prepare_metadata(self, chunks: List) -> List[Dict]:
        """Prepare metadata for storage."""
        metadatas = []
        
        for chunk in chunks:
            if hasattr(chunk, '__dict__'):
                chunk = asdict(chunk)
            
            # ChromaDB metadata must be simple types
            metadata = {
                'function_name': chunk.get('function_name', ''),
                'file_path': chunk.get('file_path', ''),
                'line_start': chunk.get('line_start', 0),
                'line_end': chunk.get('line_end', 0),
                'has_docstring': bool(chunk.get('docstring', '')),
                'is_async': chunk.get('is_async', False)
            }
            
            # Add class name if present
            if chunk.get('class_name'):
                metadata['class_name'] = chunk['class_name']
            
            # Add decorators as JSON string
            if chunk.get('decorators'):
                metadata['decorators'] = json.dumps(chunk['decorators'])
            
            metadatas.append(metadata)
        
        return metadatas
    
    def _prepare_documents(self, chunks: List) -> List[str]:
        """Prepare document text for storage."""
        documents = []
        
        for chunk in chunks:
            if hasattr(chunk, '__dict__'):
                chunk = asdict(chunk)
            
            # Store the code as the document
            documents.append(chunk.get('code', ''))
        
        return documents
    
    def _combine_results(self,
                        semantic_results: Dict,
                        keyword_results: Dict,
                        semantic_weight: float,
                        n_results: int) -> Dict:
        """Combine and re-rank semantic and keyword search results."""
        # Extract results
        sem_ids = semantic_results['ids'][0]
        sem_distances = semantic_results['distances'][0]
        
        key_ids = keyword_results['ids'][0]
        key_distances = keyword_results['distances'][0]
        
        # Score dictionary
        scores = {}
        
        # Add semantic scores
        for idx, (id_, dist) in enumerate(zip(sem_ids, sem_distances)):
            # Convert distance to similarity score (inverse)
            score = 1 / (1 + dist)
            scores[id_] = semantic_weight * score
        
        # Add keyword scores
        keyword_weight = 1 - semantic_weight
        for idx, (id_, dist) in enumerate(zip(key_ids, key_distances)):
            score = 1 / (1 + dist)
            if id_ in scores:
                scores[id_] += keyword_weight * score
            else:
                scores[id_] = keyword_weight * score
        
        # Sort by combined score
        sorted_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
        top_ids = sorted_ids[:n_results]
        
        # Fetch full results for top IDs
        final_results = self.collection.get(ids=top_ids)
        
        return final_results


# Example usage
if __name__ == "__main__":
    from chunker import CodeChunker
    from embedder import CodeEmbedder
    from pathlib import Path
    
    # Initialize components
    chunker = CodeChunker()
    embedder = CodeEmbedder()
    vector_store = CodeVectorStore()
    
    # Process and index code
    print("Chunking code...")
    chunks = chunker.chunk_file(Path("example.py"))
    
    print("Generating embeddings...")
    embeddings = embedder.embed_chunks(chunks)
    
    print("Indexing in vector database...")
    vector_store.index_code(chunks, embeddings)
    
    # Search example
    query = "authentication function"
    print(f"\nSearching for: '{query}'")
    
    query_embedding = embedder.embed_query(query)
    results = vector_store.search(query_embedding, n_results=3)
    
    print(f"Found {len(results['ids'][0])} results")
    for i, (id_, metadata) in enumerate(zip(results['ids'][0], results['metadatas'][0]), 1):
        print(f"\n{i}. {metadata['function_name']} in {metadata['file_path']}")
