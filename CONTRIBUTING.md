# 🤝 Contributing to RAG Code Search Pipeline

Thank you for your interest in contributing to the RAG Code Search Pipeline! This document provides guidelines and information for contributors.

---

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Issue Guidelines](#issue-guidelines)
- [Community](#community)

---

## 📜 Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inspiring community for all. By participating in this project, you agree to:

- **Be respectful** of differing viewpoints and experiences
- **Accept constructive criticism** gracefully
- **Focus on what is best** for the community
- **Show empathy** towards other community members

### Expected Behavior

- Use welcoming and inclusive language
- Be respectful of differing viewpoints
- Gracefully accept constructive criticism
- Focus on collaboration and learning
- Show empathy towards others

### Unacceptable Behavior

- Trolling, insulting/derogatory comments, and personal attacks
- Public or private harassment
- Publishing others' private information without permission
- Other conduct which could reasonably be considered inappropriate

### Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be reported to the project maintainers. All complaints will be reviewed and investigated promptly and fairly.

---

## 🚀 Getting Started

### Prerequisites

Before contributing, ensure you have:

- Python 3.9 or higher
- Git installed and configured
- GitHub account
- OpenAI API key (for testing)
- Familiarity with Python and vector databases

### First Steps

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/rag-code-search-pipeline.git
   cd rag-code-search-pipeline
   ```

3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/original-owner/rag-code-search-pipeline.git
   ```

4. **Set up development environment** (see below)

---

## 🛠️ Development Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Development Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt  # If available
```

Or install with development tools:
```bash
pip install -e ".[dev]"  # Editable install with dev dependencies
```

### 3. Install Pre-commit Hooks (Recommended)

```bash
pip install pre-commit
pre-commit install
```

This will automatically:
- Format code with Black
- Check code style with Flake8
- Sort imports with isort
- Run basic tests

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your OpenAI API key
```

### 5. Verify Setup

```bash
python -m pytest tests/  # Run tests
python examples/quick_start.py  # Run example
```

---

## 💡 How to Contribute

### Types of Contributions

We welcome various types of contributions:

#### 🐛 Bug Reports
- Found a bug? Open an issue with:
  - Clear description of the problem
  - Steps to reproduce
  - Expected vs actual behavior
  - System information
  - Error messages/logs

#### ✨ Feature Requests
- Have an idea? Open an issue describing:
  - The problem it solves
  - Proposed solution
  - Alternative solutions considered
  - Additional context

#### 📝 Documentation
- Improve README, docstrings, or guides
- Add examples or tutorials
- Fix typos or clarify instructions
- Translate documentation

#### 🔧 Code Contributions
- Fix bugs
- Implement new features
- Improve performance
- Refactor code
- Add tests

#### 🌐 Language Support
- Add parsers for new programming languages
- Improve existing language support
- Add language-specific examples

---

## 📝 Issue Guidelines

### Before Creating an Issue

1. **Search existing issues** to avoid duplicates
2. **Check TROUBLESHOOTING.md** for common problems
3. **Verify it's reproducible** on the latest version

### Creating a Good Issue

**Bug Report Template:**
```markdown
**Describe the bug**
A clear description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Run command '...'
2. See error

**Expected behavior**
What you expected to happen.

**Environment:**
- OS: [e.g., macOS 13.0, Ubuntu 22.04]
- Python version: [e.g., 3.10.5]
- Package version: [e.g., 1.0.0]

**Additional context**
Error messages, logs, screenshots, etc.
```

**Feature Request Template:**
```markdown
**Problem Statement**
What problem does this feature solve?

**Proposed Solution**
How should it work?

**Alternatives Considered**
What other solutions did you consider?

**Additional Context**
Examples, mockups, related issues, etc.
```

---

## 💻 Coding Standards

### Python Style Guide

We follow [PEP 8](https://pep8.org/) with some modifications:

- **Line length**: 100 characters (not 79)
- **Docstrings**: Google style
- **Type hints**: Required for public functions
- **Formatting**: Handled by Black

### Code Structure

```python
"""
Module docstring describing the module's purpose.

Example:
    from src.chunker import CodeChunker
    chunker = CodeChunker()
"""

import standard_library
import third_party
from src import local_modules


class MyClass:
    """Class docstring with description.
    
    Attributes:
        attr1: Description of attr1
        attr2: Description of attr2
    """
    
    def __init__(self, param1: str, param2: int = 10):
        """Initialize MyClass.
        
        Args:
            param1: Description of param1
            param2: Description of param2, defaults to 10
        """
        self.attr1 = param1
        self.attr2 = param2
    
    def public_method(self, arg: str) -> bool:
        """Public method with type hints and docstring.
        
        Args:
            arg: Description of the argument
            
        Returns:
            Boolean indicating success
            
        Raises:
            ValueError: If arg is empty
        """
        if not arg:
            raise ValueError("arg cannot be empty")
        
        return self._private_method(arg)
    
    def _private_method(self, arg: str) -> bool:
        """Private methods also need docstrings."""
        return len(arg) > 0
```

### Type Hints

Use type hints for all public APIs:

```python
from typing import List, Dict, Optional, Union

def process_chunks(
    chunks: List[Dict[str, str]], 
    max_size: Optional[int] = None
) -> List[str]:
    """Type hints help with IDE support and documentation."""
    pass
```

### Error Handling

```python
class ConfigurationError(Exception):
    """Custom exception for configuration errors."""
    pass

def load_config(path: str) -> dict:
    """Load configuration with proper error handling."""
    try:
        with open(path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        raise ConfigurationError(f"Config file not found: {path}")
    except yaml.YAMLError as e:
        raise ConfigurationError(f"Invalid YAML in config: {e}")
```

### Logging

Use the logging module (not print):

```python
import logging

logger = logging.getLogger(__name__)

def my_function():
    logger.debug("Detailed debug information")
    logger.info("General information")
    logger.warning("Warning message")
    logger.error("Error occurred")
```

---

## 🧪 Testing Guidelines

### Writing Tests

We use pytest for testing. Tests should be:

- **Fast**: Run quickly
- **Isolated**: Don't depend on external services
- **Repeatable**: Same results every time
- **Clear**: Easy to understand what's being tested

### Test Structure

```python
# tests/test_chunker.py
import pytest
from src.chunker import CodeChunker

class TestCodeChunker:
    """Test suite for CodeChunker class."""
    
    @pytest.fixture
    def chunker(self):
        """Fixture providing a CodeChunker instance."""
        return CodeChunker(context_lines=5)
    
    def test_chunk_simple_function(self, chunker):
        """Test chunking of a simple function."""
        # Arrange
        code = """
def hello():
    return "world"
"""
        
        # Act
        chunks = chunker.chunk_code(code)
        
        # Assert
        assert len(chunks) == 1
        assert chunks[0].function_name == "hello"
    
    def test_chunk_empty_file(self, chunker):
        """Test handling of empty files."""
        chunks = chunker.chunk_code("")
        assert len(chunks) == 0
    
    @pytest.mark.parametrize("context_lines,expected", [
        (0, 3),  # Just the function
        (5, 13), # Function + 5 lines context
        (10, 23) # Function + 10 lines context
    ])
    def test_context_lines(self, context_lines, expected):
        """Test different context line settings."""
        chunker = CodeChunker(context_lines=context_lines)
        # Test implementation
        pass
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_chunker.py

# Run specific test
pytest tests/test_chunker.py::TestCodeChunker::test_chunk_simple_function

# Run with coverage
pytest --cov=src tests/

# Run with verbose output
pytest -v
```

### Test Coverage

Aim for >80% code coverage:

```bash
# Generate coverage report
pytest --cov=src --cov-report=html tests/

# Open coverage report
open htmlcov/index.html
```

### Mocking External Services

Mock API calls to avoid costs and network dependencies:

```python
from unittest.mock import Mock, patch

def test_embedding_generation():
    """Test embedding generation with mocked OpenAI API."""
    with patch('openai.OpenAI') as mock_openai:
        # Setup mock
        mock_client = Mock()
        mock_openai.return_value = mock_client
        mock_client.embeddings.create.return_value = Mock(
            data=[Mock(embedding=[0.1, 0.2, 0.3])]
        )
        
        # Test
        embedder = CodeEmbedder()
        result = embedder.embed_query("test")
        
        # Verify
        assert result == [0.1, 0.2, 0.3]
        mock_client.embeddings.create.assert_called_once()
```

---

## 🔄 Pull Request Process

### Before Submitting

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/bug-description
   ```

2. **Make your changes**:
   - Follow coding standards
   - Add tests for new functionality
   - Update documentation
   - Run tests locally

3. **Commit your changes**:
   ```bash
   git add .
   git commit -m "feat: add support for JavaScript parsing"
   ```

### Commit Message Format

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(chunker): add support for JavaScript parsing

Implemented AST-based parsing for JavaScript files using esprima.
Supports ES6 syntax including classes and arrow functions.

Closes #123
```

```
fix(embedder): handle empty docstrings correctly

Fixed bug where empty docstrings caused embedding generation to fail.
Now treats empty strings as valid input.

Fixes #456
```

### Submitting Pull Request

1. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create pull request** on GitHub with:
   - Clear title describing the change
   - Detailed description of what and why
   - Reference to related issues
   - Screenshots/examples if applicable

3. **PR Description Template**:
   ```markdown
   ## Description
   Brief description of changes
   
   ## Motivation
   Why is this change needed?
   
   ## Changes Made
   - Added X
   - Modified Y
   - Fixed Z
   
   ## Testing
   How was this tested?
   
   ## Checklist
   - [ ] Tests pass locally
   - [ ] Added/updated tests
   - [ ] Updated documentation
   - [ ] Code follows style guidelines
   - [ ] No breaking changes (or documented)
   ```

4. **Respond to feedback**:
   - Address reviewer comments
   - Make requested changes
   - Push updates to the same branch

### PR Review Process

1. **Automated checks** must pass:
   - Tests
   - Code style (Black, Flake8)
   - Type checking (MyPy)

2. **Code review** by maintainers:
   - Code quality
   - Test coverage
   - Documentation
   - Performance implications

3. **Approval and merge**:
   - At least one approval required
   - All checks must pass
   - Squash and merge preferred

---

## 🎨 Areas Needing Contribution

### High Priority

- [ ] **Multi-language support**: JavaScript, Java, Go, TypeScript parsers
- [ ] **Alternative vector databases**: Pinecone, Weaviate, Qdrant adapters
- [ ] **Performance optimizations**: Caching, async processing
- [ ] **Web UI**: React/Vue frontend for code search
- [ ] **IDE integrations**: VS Code, IntelliJ plugins

### Medium Priority

- [ ] **Advanced search**: Regex support, fuzzy matching
- [ ] **Export formats**: Markdown, JSON, CSV export
- [ ] **Metrics dashboard**: Usage analytics, performance tracking
- [ ] **Multi-repo support**: Index multiple repositories
- [ ] **Custom embeddings**: Fine-tune models for specific domains

### Documentation

- [ ] **Video tutorials**: Setup and usage walkthroughs
- [ ] **Blog posts**: Deep dives on architecture
- [ ] **API documentation**: Complete API reference
- [ ] **Deployment guides**: Docker, Kubernetes, cloud platforms
- [ ] **Translations**: README in other languages

### Testing

- [ ] **Integration tests**: End-to-end workflows
- [ ] **Performance benchmarks**: Speed and accuracy metrics
- [ ] **Load testing**: Large codebase handling
- [ ] **Edge cases**: Error handling scenarios

---

## 🏗️ Architecture Guidelines

### Adding New Features

1. **Design first**: Open an issue to discuss the approach
2. **Modular design**: Keep components independent
3. **Backward compatibility**: Don't break existing APIs
4. **Configuration**: Make features configurable
5. **Documentation**: Update README and add examples

### Adding Language Support

To add support for a new programming language:

1. **Create parser** in `src/chunker.py`:
   ```python
   class JavaScriptChunker(BaseChunker):
       def chunk_file(self, file_path: Path) -> List[CodeChunk]:
           # Implement JavaScript-specific parsing
           pass
   ```

2. **Add tests** in `tests/test_chunker.py`:
   ```python
   def test_javascript_function_extraction():
       chunker = JavaScriptChunker()
       # Test implementation
   ```

3. **Update configuration** in `config/config.yaml`:
   ```yaml
   repository:
     file_extensions:
       - ".js"
       - ".jsx"
   ```

4. **Add example** in `examples/javascript_example.js`

5. **Update documentation** in README.md

---

## 📚 Resources

### Learning Resources

- **Vector Databases**: [Pinecone Learning Center](https://www.pinecone.io/learn/)
- **RAG**: [LangChain RAG Guide](https://python.langchain.com/docs/use_cases/question_answering/)
- **Embeddings**: [OpenAI Embeddings Guide](https://platform.openai.com/docs/guides/embeddings)
- **AST Parsing**: [Python AST Documentation](https://docs.python.org/3/library/ast.html)

### Tools

- **Code formatting**: [Black](https://black.readthedocs.io/)
- **Linting**: [Flake8](https://flake8.pycqa.org/)
- **Type checking**: [MyPy](https://mypy.readthedocs.io/)
- **Testing**: [Pytest](https://docs.pytest.org/)

---

## 🌟 Recognition

Contributors will be:

- Listed in README.md
- Mentioned in release notes
- Acknowledged in documentation
- Given credit in related articles/talks

Significant contributors may be invited to become maintainers.

---

## 📞 Getting Help

### Questions?

- **General questions**: Open a GitHub Discussion
- **Bug reports**: Open an Issue
- **Security issues**: Email maintainers directly
- **Feature ideas**: Open an Issue with [Feature Request] tag

### Communication Channels

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and ideas
- **Pull Requests**: Code contributions

---

## ✅ Contribution Checklist

Before submitting a contribution:

- [ ] Code follows style guidelines (Black formatted)
- [ ] Added tests for new functionality
- [ ] All tests pass locally
- [ ] Updated documentation
- [ ] Added docstrings to new functions
- [ ] Type hints added to public functions
- [ ] Commit messages follow convention
- [ ] No breaking changes (or documented)
- [ ] PR description is clear and complete

---

## 🙏 Thank You!

Thank you for contributing to the RAG Code Search Pipeline! Your efforts help make semantic code search accessible to developers everywhere.

Every contribution, no matter how small, is valued and appreciated. Whether you're fixing a typo, reporting a bug, or implementing a major feature, you're helping improve the project for everyone.

Happy coding! 🚀

---

## 📄 License

By contributing to this project, you agree that your contributions will be licensed under the MIT License.

---

*Last updated: November 2024*
