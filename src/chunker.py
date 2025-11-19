"""
Code Chunker Module

Extracts functions and classes from Python source code using AST parsing,
with configurable context lines for better semantic understanding.
"""

import ast
import os
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class CodeChunk:
    """Represents a chunk of code with metadata."""
    function_name: str
    code: str
    file_path: str
    line_start: int
    line_end: int
    docstring: str
    class_name: Optional[str] = None
    is_async: bool = False
    decorators: List[str] = None
    
    def __post_init__(self):
        if self.decorators is None:
            self.decorators = []


class CodeChunker:
    """
    Extracts function-level code chunks from Python files using AST parsing.
    
    Features:
    - Preserves surrounding context (imports, class definitions)
    - Captures docstrings and decorators
    - Handles both sync and async functions
    - Configurable context window
    """
    
    def __init__(self, context_lines: int = 5, min_function_length: int = 3):
        """
        Initialize the chunker.
        
        Args:
            context_lines: Number of lines to include before/after function
            min_function_length: Minimum lines for a function to be indexed
        """
        self.context_lines = context_lines
        self.min_function_length = min_function_length
        self.stats = {
            'files_processed': 0,
            'functions_extracted': 0,
            'errors': 0
        }
    
    def chunk_file(self, file_path: Path) -> List[CodeChunk]:
        """
        Extract all functions from a single Python file.
        
        Args:
            file_path: Path to the Python file
            
        Returns:
            List of CodeChunk objects
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source = f.read()
            
            if not source.strip():
                return []
            
            tree = ast.parse(source)
            lines = source.split('\n')
            
            chunks = self._extract_chunks(tree, lines, str(file_path))
            
            self.stats['files_processed'] += 1
            self.stats['functions_extracted'] += len(chunks)
            
            return chunks
            
        except SyntaxError as e:
            self.stats['errors'] += 1
            print(f"Syntax error in {file_path}: {e}")
            return []
        except Exception as e:
            self.stats['errors'] += 1
            print(f"Error processing {file_path}: {e}")
            return []
    
    def chunk_repository(self, repo_path: Path, 
                        exclude_dirs: List[str] = None) -> List[CodeChunk]:
        """
        Extract functions from all Python files in a repository.
        
        Args:
            repo_path: Root path of the repository
            exclude_dirs: List of directory names to exclude (e.g., ['venv', 'tests'])
            
        Returns:
            List of all CodeChunk objects from the repository
        """
        if exclude_dirs is None:
            exclude_dirs = ['venv', 'env', '__pycache__', '.git', 'node_modules']
        
        all_chunks = []
        
        for root, dirs, files in os.walk(repo_path):
            # Filter out excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                if file.endswith('.py'):
                    file_path = Path(root) / file
                    chunks = self.chunk_file(file_path)
                    all_chunks.extend(chunks)
        
        return all_chunks
    
    def _extract_chunks(self, tree: ast.AST, lines: List[str], 
                       file_path: str) -> List[CodeChunk]:
        """Extract function chunks from AST with context."""
        chunks = []
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                chunk = self._create_chunk(node, lines, file_path, tree)
                
                # Filter out very small functions if configured
                function_length = chunk.line_end - chunk.line_start
                if function_length >= self.min_function_length:
                    chunks.append(chunk)
        
        return chunks
    
    def _create_chunk(self, node: ast.FunctionDef, lines: List[str], 
                     file_path: str, tree: ast.AST) -> CodeChunk:
        """Create a CodeChunk from an AST function node."""
        # Calculate line range with context
        start = max(0, node.lineno - 1 - self.context_lines)
        end = min(len(lines), node.end_lineno + self.context_lines)
        
        # Extract code with context
        code = '\n'.join(lines[start:end])
        
        # Get docstring
        docstring = ast.get_docstring(node) or ""
        
        # Get decorators
        decorators = [self._get_decorator_name(dec) for dec in node.decorator_list]
        
        # Find parent class if exists
        class_name = self._find_parent_class(node, tree)
        
        return CodeChunk(
            function_name=node.name,
            code=code,
            file_path=file_path,
            line_start=node.lineno,
            line_end=node.end_lineno,
            docstring=docstring,
            class_name=class_name,
            is_async=isinstance(node, ast.AsyncFunctionDef),
            decorators=decorators
        )
    
    def _get_decorator_name(self, decorator: ast.expr) -> str:
        """Extract decorator name from AST node."""
        if isinstance(decorator, ast.Name):
            return decorator.id
        elif isinstance(decorator, ast.Call):
            if isinstance(decorator.func, ast.Name):
                return decorator.func.id
        return "unknown"
    
    def _find_parent_class(self, function_node: ast.FunctionDef, 
                          tree: ast.AST) -> Optional[str]:
        """Find the parent class name if function is a method."""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if item == function_node:
                        return node.name
        return None
    
    def get_stats(self) -> Dict:
        """Return processing statistics."""
        return self.stats.copy()


class MultiLanguageChunker:
    """
    Extensible chunker that can handle multiple programming languages.
    Currently supports Python with plans for JavaScript, Java, Go, etc.
    """
    
    def __init__(self, context_lines: int = 5):
        self.context_lines = context_lines
        self.chunkers = {
            'python': CodeChunker(context_lines=context_lines)
        }
    
    def chunk_file(self, file_path: Path) -> List[CodeChunk]:
        """
        Chunk a file based on its extension.
        
        Args:
            file_path: Path to the source file
            
        Returns:
            List of CodeChunk objects
        """
        extension = file_path.suffix.lower()
        
        if extension == '.py':
            return self.chunkers['python'].chunk_file(file_path)
        else:
            # Placeholder for other languages
            print(f"Language not supported yet: {extension}")
            return []
    
    def add_language_support(self, extension: str, chunker):
        """Add support for a new programming language."""
        self.chunkers[extension] = chunker


# Example usage
if __name__ == "__main__":
    # Initialize chunker
    chunker = CodeChunker(context_lines=5)
    
    # Chunk a single file
    chunks = chunker.chunk_file(Path("example.py"))
    
    print(f"Extracted {len(chunks)} functions")
    for chunk in chunks[:3]:  # Show first 3
        print(f"\nFunction: {chunk.function_name}")
        print(f"File: {chunk.file_path}")
        print(f"Lines: {chunk.line_start}-{chunk.line_end}")
        print(f"Has docstring: {bool(chunk.docstring)}")
        if chunk.class_name:
            print(f"Class: {chunk.class_name}")
    
    # Show stats
    print(f"\nStats: {chunker.get_stats()}")
