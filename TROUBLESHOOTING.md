# 🔧 Troubleshooting Guide

This guide covers common issues and their solutions when setting up and using the RAG Code Search Pipeline.

---

## 📋 Table of Contents

- [Installation Issues](#installation-issues)
- [API Key Problems](#api-key-problems)
- [Indexing Issues](#indexing-issues)
- [Search Problems](#search-problems)
- [Performance Issues](#performance-issues)
- [Database Problems](#database-problems)
- [Import Errors](#import-errors)
- [Platform-Specific Issues](#platform-specific-issues)

---

## 🔨 Installation Issues

### Issue: "pip install fails with dependency conflicts"

**Symptoms:**
```
ERROR: pip's dependency resolver does not currently take into account all the packages that are installed.
```

**Solutions:**

1. **Use a virtual environment** (recommended):
```bash
# Create fresh virtual environment
python -m venv venv

# Activate it
# Mac/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

2. **Try using conda instead**:
```bash
conda create -n rag-search python=3.10
conda activate rag-search
pip install -r requirements.txt
```

3. **Install dependencies one by one**:
```bash
pip install openai
pip install chromadb
pip install numpy
pip install python-dotenv
pip install click rich pyyaml
```

---

### Issue: "Python version incompatibility"

**Symptoms:**
```
ERROR: This package requires Python >=3.9
```

**Solutions:**

1. **Check your Python version**:
```bash
python --version
```

2. **Install Python 3.9 or higher**:
- **Mac**: `brew install python@3.10`
- **Ubuntu**: `sudo apt install python3.10`
- **Windows**: Download from [python.org](https://www.python.org/downloads/)

3. **Use specific Python version**:
```bash
python3.10 -m venv venv
```

---

### Issue: "ChromaDB installation fails"

**Symptoms:**
```
ERROR: Could not build wheels for hnswlib
```

**Solutions:**

1. **Install build tools**:

**Mac**:
```bash
xcode-select --install
brew install cmake
```

**Ubuntu/Debian**:
```bash
sudo apt-get update
sudo apt-get install build-essential cmake
```

**Windows**:
- Install [Visual Studio Build Tools](https://visualstudio.microsoft.com/downloads/)
- Or use conda: `conda install -c conda-forge chromadb`

2. **Use pre-built wheels**:
```bash
pip install --upgrade pip wheel setuptools
pip install chromadb
```

---

## 🔑 API Key Problems

### Issue: "OpenAI API key not found"

**Symptoms:**
```
openai.error.AuthenticationError: No API key provided
```

**Solutions:**

1. **Check .env file exists**:
```bash
ls -la .env
```

2. **Verify .env content**:
```bash
cat .env
# Should contain:
OPENAI_API_KEY=sk-your-actual-key-here
```

3. **Check .env is in correct location**:
```bash
pwd  # Should be in project root
ls .env  # Should exist here
```

4. **Try exporting directly** (temporary):
```bash
# Mac/Linux:
export OPENAI_API_KEY=sk-your-key-here

# Windows CMD:
set OPENAI_API_KEY=sk-your-key-here

# Windows PowerShell:
$env:OPENAI_API_KEY="sk-your-key-here"
```

5. **Verify API key is valid**:
```python
import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
# If this works without error, key is valid
```

---

### Issue: "Invalid API key format"

**Symptoms:**
```
openai.error.AuthenticationError: Incorrect API key provided
```

**Solutions:**

1. **Check key format**:
- Should start with `sk-`
- Should be 51 characters long
- No spaces or newlines

2. **Get new key from OpenAI**:
- Go to [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
- Create new secret key
- Copy and paste carefully

3. **Check for extra spaces**:
```bash
# Remove any trailing spaces/newlines
echo "OPENAI_API_KEY=sk-your-key" > .env
```

---

### Issue: "API quota exceeded"

**Symptoms:**
```
openai.error.RateLimitError: Rate limit reached
```

**Solutions:**

1. **Check your OpenAI usage**:
- Visit [platform.openai.com/usage](https://platform.openai.com/usage)
- Verify you have available credits

2. **Add billing method**:
- Go to [platform.openai.com/billing](https://platform.openai.com/billing)
- Add payment method
- Set usage limits

3. **Reduce batch size**:
```yaml
# In config/config.yaml
embedding:
  batch_size: 50  # Reduce from 100
```

4. **Add delays between calls**:
```python
import time
time.sleep(1)  # Wait 1 second between batches
```

---

## 📊 Indexing Issues

### Issue: "No code chunks found"

**Symptoms:**
```
No code chunks found. Exiting.
```

**Solutions:**

1. **Verify Python files exist**:
```bash
find /path/to/repo -name "*.py" | head -10
```

2. **Check exclude directories**:
```bash
python scripts/index_codebase.py \
  --repo-path /path/to/repo \
  --exclude venv env .git
```

3. **Check file permissions**:
```bash
ls -la /path/to/repo/*.py
# Should be readable (r--)
```

4. **Try with absolute path**:
```bash
python scripts/index_codebase.py \
  --repo-path /absolute/path/to/repo
```

---

### Issue: "Syntax errors in code files"

**Symptoms:**
```
Syntax error in /path/to/file.py: invalid syntax
```

**Solutions:**

1. **This is expected for some files**:
- Files with syntax errors are skipped automatically
- Check the "errors" count in output
- These don't affect other files

2. **To debug specific files**:
```python
import ast

with open('problematic_file.py', 'r') as f:
    try:
        ast.parse(f.read())
    except SyntaxError as e:
        print(f"Error at line {e.lineno}: {e.msg}")
```

3. **Exclude problematic directories**:
```bash
python scripts/index_codebase.py \
  --repo-path /path/to/repo \
  --exclude broken_code tests
```

---

### Issue: "Indexing is very slow"

**Symptoms:**
- Takes hours to index medium-sized codebase
- Progress bar barely moves

**Solutions:**

1. **Increase batch size**:
```yaml
# In config/config.yaml
embedding:
  batch_size: 200  # Increase from 100
```

2. **Use smaller embedding model**:
```yaml
embedding:
  model: "text-embedding-3-small"  # Cheaper and faster
```

3. **Exclude unnecessary directories**:
```bash
python scripts/index_codebase.py \
  --repo-path /path/to/repo \
  --exclude venv env node_modules tests docs build dist
```

4. **Check internet connection**:
```bash
ping api.openai.com
# Should have low latency (<100ms)
```

5. **Monitor API calls**:
```python
# Add to embedder.py temporarily
print(f"Embedding batch of {len(batch)} chunks...")
```

---

### Issue: "Out of memory during indexing"

**Symptoms:**
```
MemoryError: Unable to allocate array
```
or process crashes without error.

**Solutions:**

1. **Process in smaller batches**:
```yaml
# In config/config.yaml
embedding:
  batch_size: 50  # Reduce from 100
```

2. **Index incrementally**:
```bash
# Index one directory at a time
python scripts/index_codebase.py --repo-path /repo/dir1
python scripts/index_codebase.py --repo-path /repo/dir2
```

3. **Reduce context lines**:
```yaml
# In config/config.yaml
chunking:
  context_lines: 3  # Reduce from 5
```

4. **Close other applications**:
- Free up system memory
- Close browser tabs
- Stop unnecessary services

---

## 🔍 Search Problems

### Issue: "Search returns no results"

**Symptoms:**
```
Found 0 results
```

**Solutions:**

1. **Verify database has data**:
```python
from src.vector_store import CodeVectorStore

store = CodeVectorStore()
stats = store.get_collection_stats()
print(f"Total chunks: {stats['total_chunks']}")
```

2. **Check collection name**:
```yaml
# In config/config.yaml - must match what you indexed
vector_store:
  collection_name: "code_search"  # Default
```

3. **Try broader search terms**:
```
# Instead of: "JWT authentication middleware"
# Try: "authentication"
```

4. **Lower minimum similarity**:
```python
# In search code
results = vector_store.search(
    query_embedding,
    n_results=10  # Increase from 5
)
```

---

### Issue: "Search results are irrelevant"

**Symptoms:**
- Returns code unrelated to query
- Poor relevance scores

**Solutions:**

1. **Use hybrid search**:
```python
result = assistant.search_and_explain(
    query,
    use_hybrid=True  # Enable hybrid search
)
```

2. **Adjust semantic weight**:
```yaml
# In config/config.yaml
search:
  semantic_weight: 0.7  # More semantic (less keyword)
  # or
  semantic_weight: 0.4  # More keyword (less semantic)
```

3. **Use metadata filters**:
```python
results = assistant.search_only(
    "authentication",
    filter_dict={"file_path": {"$contains": "auth"}}
)
```

4. **Increase context_lines**:
```yaml
# In config/config.yaml
chunking:
  context_lines: 10  # More context per function
```

5. **Re-index with better chunking**:
```bash
# Clear old database
rm -rf ./chroma_db

# Re-index with updated config
python scripts/index_codebase.py --repo-path /path/to/repo
```

---

### Issue: "Interactive search crashes"

**Symptoms:**
```
KeyboardInterrupt
# or
Segmentation fault
```

**Solutions:**

1. **Check ChromaDB is initialized**:
```python
# Test separately
from src.vector_store import CodeVectorStore
store = CodeVectorStore()
print("Database OK")
```

2. **Verify collection exists**:
```python
store.get_collection_stats()
# Should not raise error
```

3. **Update ChromaDB**:
```bash
pip install --upgrade chromadb
```

4. **Run with debugging**:
```bash
python -u scripts/interactive_search.py
```

---

## ⚡ Performance Issues

### Issue: "Queries are slow (>10 seconds)"

**Symptoms:**
- Long wait times for search results
- Timeout errors

**Solutions:**

1. **Check database size**:
```python
from src.vector_store import CodeVectorStore
store = CodeVectorStore()
stats = store.get_collection_stats()
print(f"Chunks: {stats['total_chunks']}")
# If >100K chunks, consider optimizing
```

2. **Use SSD storage**:
```bash
# Move database to SSD location
mv ./chroma_db /path/to/ssd/chroma_db

# Update config
# persist_directory: "/path/to/ssd/chroma_db"
```

3. **Reduce n_results**:
```python
result = assistant.search_and_explain(
    query,
    top_k=3  # Reduce from 5
)
```

4. **Disable hybrid search**:
```python
result = assistant.search_and_explain(
    query,
    use_hybrid=False  # Faster, less accurate
)
```

5. **Consider upgrading database**:
- For large codebases (>1M LOC), consider Pinecone or Qdrant
- See migration guide in docs/

---

### Issue: "High memory usage"

**Symptoms:**
- System becomes slow
- Swap usage increases

**Solutions:**

1. **Close and restart**:
```python
# In your code
vector_store.client.persist()
del vector_store
# Recreate when needed
```

2. **Use persistent mode**:
```python
# Already enabled by default in our implementation
# ChromaDB persists to disk automatically
```

3. **Reduce cache size**:
```python
# In embedder
embedder.clear_cache()
```

4. **Process in batches**:
```python
# Don't load all results at once
for i in range(0, total, batch_size):
    batch_results = search_batch(i, batch_size)
    process_results(batch_results)
```

---

## 💾 Database Problems

### Issue: "ChromaDB persistence errors"

**Symptoms:**
```
sqlite3.DatabaseError: database disk image is malformed
```

**Solutions:**

1. **Delete and recreate database**:
```bash
rm -rf ./chroma_db
python scripts/index_codebase.py --repo-path /path/to/repo
```

2. **Check disk space**:
```bash
df -h .
# Ensure sufficient free space
```

3. **Check file permissions**:
```bash
ls -la ./chroma_db
# Should be writable by your user
```

4. **Move to different location**:
```yaml
# In config/config.yaml
vector_store:
  persist_directory: "/tmp/chroma_db"  # Temporary location
```

---

### Issue: "Database locked"

**Symptoms:**
```
sqlite3.OperationalError: database is locked
```

**Solutions:**

1. **Close other processes**:
```bash
# Check for other processes
ps aux | grep python

# Kill if necessary
kill <PID>
```

2. **Wait and retry**:
```python
import time
time.sleep(5)
# Then retry operation
```

3. **Use single connection**:
```python
# Don't create multiple CodeVectorStore instances
# Reuse the same instance
```

---

### Issue: "Collection not found"

**Symptoms:**
```
ValueError: Collection 'code_search' does not exist
```

**Solutions:**

1. **Verify collection name**:
```python
from src.vector_store import CodeVectorStore
store = CodeVectorStore()
collections = store.list_collections()
print(f"Available: {collections}")
```

2. **Create collection**:
```bash
# Run indexing to create collection
python scripts/index_codebase.py --repo-path /path/to/repo
```

3. **Check config matches**:
```yaml
# Config and code must use same name
vector_store:
  collection_name: "code_search"
```

---

## 📦 Import Errors

### Issue: "ModuleNotFoundError"

**Symptoms:**
```
ModuleNotFoundError: No module named 'src'
```

**Solutions:**

1. **Run from project root**:
```bash
cd /path/to/rag-code-search-pipeline
python scripts/index_codebase.py
```

2. **Add to Python path**:
```bash
export PYTHONPATH=/path/to/rag-code-search-pipeline:$PYTHONPATH
```

3. **Install as package** (optional):
```bash
pip install -e .
```

---

### Issue: "Cannot import from openai"

**Symptoms:**
```
ImportError: cannot import name 'OpenAI' from 'openai'
```

**Solutions:**

1. **Update openai package**:
```bash
pip install --upgrade openai
```

2. **Check version**:
```bash
pip show openai
# Should be >= 1.12.0
```

3. **Reinstall if necessary**:
```bash
pip uninstall openai
pip install openai>=1.12.0
```

---

## 🖥️ Platform-Specific Issues

### macOS Issues

**Issue: "SSL certificate verification failed"**

**Solution:**
```bash
# Install certificates
/Applications/Python\ 3.x/Install\ Certificates.command

# Or use certifi
pip install --upgrade certifi
```

**Issue: "Command line tools not found"**

**Solution:**
```bash
xcode-select --install
```

---

### Windows Issues

**Issue: "Scripts not found"**

**Solution:**
```bash
# Use python -m
python -m scripts.index_codebase

# Or activate venv first
venv\Scripts\activate
python scripts/index_codebase.py
```

**Issue: "File path too long"**

**Solution:**
```bash
# Enable long paths in Windows
# Run PowerShell as Administrator:
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" `
  -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
```

---

### Linux Issues

**Issue: "Permission denied"**

**Solution:**
```bash
# Make scripts executable
chmod +x scripts/*.py

# Or run with python
python scripts/index_codebase.py
```

**Issue: "Library not found"**

**Solution:**
```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install python3-dev build-essential
```

---

## 🆘 Still Having Issues?

### Getting Help

1. **Check documentation**:
   - README.md in repository
   - Configuration examples in config/
   - Code comments in src/

2. **Enable debug logging**:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

3. **Run minimal test**:
```python
# Test each component separately
from src.chunker import CodeChunker
chunker = CodeChunker()
print("Chunker OK")

from src.embedder import CodeEmbedder
embedder = CodeEmbedder()
print("Embedder OK")

from src.vector_store import CodeVectorStore
store = CodeVectorStore()
print("Vector Store OK")
```

4. **Check system resources**:
```bash
# Disk space
df -h

# Memory
free -h  # Linux
vm_stat  # Mac

# Python info
python --version
pip list
```

5. **Create minimal reproduction**:
```python
# Simplest possible test case
from src.rag_assistant import RAGCodeAssistant
from src.embedder import CodeEmbedder
from src.vector_store import CodeVectorStore

embedder = CodeEmbedder()
store = CodeVectorStore()
assistant = RAGCodeAssistant(store, embedder)

result = assistant.search_and_explain("test query", top_k=1)
print("Success!" if result else "Failed")
```

---

## 📝 Reporting Issues

When reporting issues, please include:

1. **System information**:
```bash
python --version
pip list
uname -a  # or systeminfo on Windows
```

2. **Complete error message**:
```
Full traceback from terminal
```

3. **Steps to reproduce**:
```
1. Run command X
2. See error Y
```

4. **Configuration**:
```yaml
# Your config/config.yaml settings
```

5. **What you've tried**:
- Solutions attempted
- Results of each attempt

---

## ✅ Quick Diagnostic Checklist

Run through this checklist when encountering issues:

- [ ] Python version >= 3.9
- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip list`)
- [ ] .env file exists with valid API key
- [ ] Running from project root directory
- [ ] ChromaDB directory exists and is writable
- [ ] Sufficient disk space available
- [ ] Internet connection working
- [ ] OpenAI API has available credits
- [ ] Config file has correct settings

---

**Most issues can be resolved by recreating the virtual environment and reinstalling dependencies:**

```bash
# Nuclear option - fresh start
rm -rf venv
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install --upgrade pip
pip install -r requirements.txt
```

Good luck! 🚀
