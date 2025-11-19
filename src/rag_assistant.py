"""
RAG Assistant Module

Orchestrates the complete RAG pipeline for code search and documentation generation.
Combines vector search with LLM generation for contextual code explanations.
"""

from typing import List, Dict, Optional
from openai import OpenAI
import os
from dataclasses import asdict


class RAGCodeAssistant:
    """
    Complete RAG pipeline for code search and documentation.
    
    Features:
    - Semantic code search
    - Context-aware documentation generation
    - Hybrid search with filtering
    - Customizable prompts
    """
    
    def __init__(self,
                 vector_store,
                 embedder,
                 llm_model: str = "gpt-4-turbo",
                 temperature: float = 0.3,
                 max_tokens: int = 2000):
        """
        Initialize the RAG assistant.
        
        Args:
            vector_store: CodeVectorStore instance
            embedder: CodeEmbedder instance
            llm_model: OpenAI model name
            temperature: LLM temperature (0.0-1.0)
            max_tokens: Maximum tokens for LLM response
        """
        self.vector_store = vector_store
        self.embedder = embedder
        self.llm_model = llm_model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        self.stats = {
            'queries_processed': 0,
            'llm_calls': 0,
            'tokens_used': 0
        }
    
    def search_and_explain(self,
                          query: str,
                          top_k: int = 5,
                          filter_dict: Optional[Dict] = None,
                          use_hybrid: bool = True) -> Dict:
        """
        Search for relevant code and generate explanation.
        
        Args:
            query: User's search query
            top_k: Number of code chunks to retrieve
            filter_dict: Optional metadata filter
            use_hybrid: Whether to use hybrid search
            
        Returns:
            Dict with explanation, sources, and metadata
        """
        # Generate query embedding
        query_embedding = self.embedder.embed_query(query)
        
        # Search for relevant code
        if use_hybrid:
            results = self.vector_store.hybrid_search(
                query_embedding=query_embedding,
                query_text=query,
                semantic_weight=0.6,
                n_results=top_k,
                filter_dict=filter_dict
            )
        else:
            results = self.vector_store.search(
                query_embedding=query_embedding,
                n_results=top_k,
                filter_dict=filter_dict
            )
        
        # Build context from search results
        context = self._build_context(results)
        
        # Generate explanation
        explanation = self._generate_response(query, context)
        
        # Update stats
        self.stats['queries_processed'] += 1
        
        # Prepare response
        response = {
            'query': query,
            'explanation': explanation,
            'sources': self._format_sources(results),
            'num_sources': len(results.get('ids', [[]])[0])
        }
        
        return response
    
    def search_only(self,
                   query: str,
                   top_k: int = 5,
                   filter_dict: Optional[Dict] = None) -> List[Dict]:
        """
        Search for code without generating explanation.
        
        Args:
            query: Search query
            top_k: Number of results
            filter_dict: Optional metadata filter
            
        Returns:
            List of matching code chunks with metadata
        """
        query_embedding = self.embedder.embed_query(query)
        
        results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=top_k,
            filter_dict=filter_dict
        )
        
        return self._format_sources(results)
    
    def explain_code(self, code: str, context: Optional[str] = None) -> str:
        """
        Generate explanation for specific code snippet.
        
        Args:
            code: Code snippet to explain
            context: Optional additional context
            
        Returns:
            Explanation text
        """
        prompt = self._create_explanation_prompt(code, context)
        
        response = self.client.chat.completions.create(
            model=self.llm_model,
            messages=[
                {"role": "system", "content": "You are a helpful code documentation assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        self.stats['llm_calls'] += 1
        self.stats['tokens_used'] += response.usage.total_tokens
        
        return response.choices[0].message.content
    
    def compare_implementations(self, query: str, top_k: int = 5) -> Dict:
        """
        Find and compare similar implementations.
        
        Args:
            query: Description of functionality
            top_k: Number of implementations to compare
            
        Returns:
            Comparison analysis
        """
        # Search for implementations
        query_embedding = self.embedder.embed_query(query)
        results = self.vector_store.search(query_embedding, n_results=top_k)
        
        # Build context
        context = self._build_context(results)
        
        # Generate comparison
        prompt = f"""Compare the following implementations of '{query}':

{context}

Provide a comparison that:
1. Highlights different approaches
2. Discusses trade-offs
3. Recommends when to use each approach
4. Notes any patterns or anti-patterns
"""
        
        response = self.client.chat.completions.create(
            model=self.llm_model,
            messages=[
                {"role": "system", "content": "You are a code review expert."},
                {"role": "user", "content": prompt}
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        self.stats['llm_calls'] += 1
        self.stats['tokens_used'] += response.usage.total_tokens
        
        return {
            'query': query,
            'comparison': response.choices[0].message.content,
            'implementations': self._format_sources(results)
        }
    
    def find_similar_code(self, code_snippet: str, top_k: int = 5) -> List[Dict]:
        """
        Find code similar to a given snippet.
        
        Args:
            code_snippet: Code to find similar examples of
            top_k: Number of similar examples to return
            
        Returns:
            List of similar code chunks
        """
        # Embed the code snippet
        embedding = self.embedder.embed_query(code_snippet)
        
        # Search
        results = self.vector_store.search(embedding, n_results=top_k)
        
        return self._format_sources(results)
    
    def _build_context(self, results: Dict) -> str:
        """Build formatted context from search results."""
        if not results.get('ids') or not results['ids'][0]:
            return "No relevant code found."
        
        context_parts = []
        
        ids = results.get('ids', [[]])[0]
        documents = results.get('documents', [[]])[0]
        metadatas = results.get('metadatas', [[]])[0]
        
        for idx, (id_, doc, metadata) in enumerate(zip(ids, documents, metadatas), 1):
            part = f"--- Code Snippet {idx} ---\n"
            part += f"File: {metadata.get('file_path', 'unknown')}\n"
            part += f"Function: {metadata.get('function_name', 'unknown')}\n"
            part += f"Line: {metadata.get('line_start', 0)}\n"
            
            if metadata.get('class_name'):
                part += f"Class: {metadata['class_name']}\n"
            
            part += f"\n{doc}\n"
            
            context_parts.append(part)
        
        return "\n".join(context_parts)
    
    def _generate_response(self, query: str, context: str) -> str:
        """Generate LLM response with context."""
        prompt = f"""You are a code documentation assistant helping developers understand their codebase.

Based on the following code snippets from the codebase, answer the user's question with clear explanations and specific references.

Context from codebase:
{context}

User Question: {query}

Provide a comprehensive answer that:
1. Directly addresses the question
2. References specific functions and files from the context
3. Includes relevant code examples where helpful
4. Explains the implementation approach and design decisions
5. Suggests improvements or alternatives if applicable

Be specific, accurate, and reference the actual code provided in the context.
"""
        
        response = self.client.chat.completions.create(
            model=self.llm_model,
            messages=[
                {"role": "system", "content": "You are a helpful coding assistant with deep knowledge of software architecture."},
                {"role": "user", "content": prompt}
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        self.stats['llm_calls'] += 1
        self.stats['tokens_used'] += response.usage.total_tokens
        
        return response.choices[0].message.content
    
    def _create_explanation_prompt(self, code: str, context: Optional[str]) -> str:
        """Create prompt for code explanation."""
        prompt = f"""Explain the following code in detail:

```
{code}
```
"""
        
        if context:
            prompt += f"\n\nAdditional context:\n{context}"
        
        prompt += """

Provide:
1. High-level overview of what the code does
2. Explanation of key components and logic
3. Any potential issues or improvements
4. Use cases and examples
"""
        
        return prompt
    
    def _format_sources(self, results: Dict) -> List[Dict]:
        """Format search results as source references."""
        if not results.get('ids') or not results['ids'][0]:
            return []
        
        sources = []
        
        ids = results.get('ids', [[]])[0]
        documents = results.get('documents', [[]])[0]
        metadatas = results.get('metadatas', [[]])[0]
        distances = results.get('distances', [[]])[0] if 'distances' in results else [None] * len(ids)
        
        for id_, doc, metadata, distance in zip(ids, documents, metadatas, distances):
            source = {
                'id': id_,
                'function_name': metadata.get('function_name'),
                'file_path': metadata.get('file_path'),
                'line_start': metadata.get('line_start'),
                'line_end': metadata.get('line_end'),
                'code': doc,
                'class_name': metadata.get('class_name'),
                'similarity_score': 1 / (1 + distance) if distance is not None else None
            }
            sources.append(source)
        
        return sources
    
    def get_stats(self) -> Dict:
        """Return usage statistics."""
        return self.stats.copy()


class CustomRAGAssistant(RAGCodeAssistant):
    """
    Extended RAG assistant with customizable prompts and behaviors.
    """
    
    def __init__(self, *args, system_prompt: Optional[str] = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.system_prompt = system_prompt or "You are a helpful coding assistant."
    
    def custom_query(self, query: str, custom_prompt: str, top_k: int = 5) -> str:
        """
        Execute query with custom prompt template.
        
        Args:
            query: User query
            custom_prompt: Custom prompt template (use {query} and {context})
            top_k: Number of results to retrieve
            
        Returns:
            LLM response
        """
        # Search for context
        query_embedding = self.embedder.embed_query(query)
        results = self.vector_store.search(query_embedding, n_results=top_k)
        context = self._build_context(results)
        
        # Format custom prompt
        formatted_prompt = custom_prompt.format(query=query, context=context)
        
        # Generate response
        response = self.client.chat.completions.create(
            model=self.llm_model,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": formatted_prompt}
            ],
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        self.stats['llm_calls'] += 1
        self.stats['tokens_used'] += response.usage.total_tokens
        
        return response.choices[0].message.content


# Example usage
if __name__ == "__main__":
    from chunker import CodeChunker
    from embedder import CodeEmbedder
    from vector_store import CodeVectorStore
    from pathlib import Path
    
    # Initialize components
    print("Initializing RAG pipeline...")
    chunker = CodeChunker()
    embedder = CodeEmbedder()
    vector_store = CodeVectorStore()
    assistant = RAGCodeAssistant(vector_store, embedder)
    
    # Example query
    query = "How do we handle user authentication?"
    
    print(f"\nQuery: {query}")
    print("-" * 50)
    
    result = assistant.search_and_explain(query, top_k=3)
    
    print("\nExplanation:")
    print(result['explanation'])
    
    print(f"\n\nBased on {result['num_sources']} code snippets:")
    for i, source in enumerate(result['sources'], 1):
        print(f"\n{i}. {source['function_name']} ({source['file_path']})")
        print(f"   Lines {source['line_start']}-{source['line_end']}")
