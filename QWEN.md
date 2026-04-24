# Audio Parser Project

## Project Overview

This is a **Python-based audio processing tool** designed for **audio chunking** - splitting audio files into smaller segments. The project uses `pydub` for audio manipulation and provides both a CLI and programmatic API.

**Technology Stack:**
- **Language:** Python 3.9+
- **Core Library:** pydub
- **Testing:** pytest
- **Build System:** setuptools (pyproject.toml)

**Main Features:**
- Split audio by fixed duration
- Split into equal number of chunks
- Split at silence points (voice activity detection)
- Batch processing support
- CLI and Python API

## Project Structure

```
audio-parser/
├── src/audio_parser/          # Main source code
│   ├── __init__.py           # Package initialization
│   ├── chunker.py            # Core AudioChunker class
│   ├── cli.py                # Command-line interface
│   └── __main__.py           # Module entry point
├── tests/                     # Unit tests
│   ├── __init__.py
│   ├── test_chunker.py       # Tests for AudioChunker
│   └── test_cli.py           # Tests for CLI
├── examples/                  # Example scripts
│   ├── simple_chunk.py       # Basic usage example
│   └── batch_process.py      # Batch processing script
├── pyproject.toml            # Project configuration
├── requirements.txt          # Runtime dependencies
├── requirements-dev.txt      # Development dependencies
└── README.md                 # User documentation
```

## Building and Running

### Installation

```bash
# Install runtime dependencies
pip install -r requirements.txt

# Or install in editable mode with dev dependencies
pip install -e ".[dev]"
```

### Running the CLI

```bash
# Show help
python -m audio_parser --help

# Show audio info
python -m audio_parser path/to/audio.wav --info

# Split by duration (500ms chunks)
python -m audio_parser input.wav -o output/ -d 500

# Split into 5 equal chunks
python -m audio_parser input.wav -o output/ -n 5

# Split at silence points
python -m audio_parser input.wav -o output/ --silence
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=audio_parser --cov-report=term-missing

# Run linter
ruff check src/ tests/

# Format code
black src/ tests/
```

### Using as a Library

```python
from audio_parser import AudioChunker

chunker = AudioChunker("path/to/audio.wav")
print(f"Duration: {chunker.get_duration_seconds():.2f}s")

# Split into 500ms chunks
chunks = chunker.chunk_by_duration(
    chunk_duration_ms=500,
    output_dir="output/",
    prefix="chunk"
)
```

## Development Conventions

- **Style:** PEP 8 compliant (configured with black and ruff)
- **Type Hints:** Required for all public functions
- **Testing:** pytest with coverage target >80%
- **Documentation:** Docstrings for all public APIs (Google style)
- **Error Handling:** Clear error messages, appropriate exceptions

## Key Files

| File | Purpose |
|------|---------|
| `src/audio_parser/chunker.py` | Core AudioChunker class with chunking algorithms |
| `src/audio_parser/cli.py` | CLI argument parsing and main entry point |
| `tests/test_chunker.py` | Unit tests for chunking functionality |
| `tests/test_cli.py` | Unit tests for CLI commands |
| `pyproject.toml` | Project metadata, dependencies, and tool configs |
