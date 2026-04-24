# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install in editable mode with dev dependencies
pip install -e ".[dev]"

# Run tests (with coverage, verbose — configured in pyproject.toml)
pytest

# Run a single test
pytest tests/test_chunker.py::TestAudioChunker::test_chunk_by_duration

# Lint
ruff check src/ tests/

# Format
black src/ tests/
```

**External requirement:** `ffmpeg` must be installed on the system for audio format support beyond WAV.

## Architecture

The package is a thin wrapper around `pydub`. There are two layers:

- **`src/audio_parser/chunker.py`** — `AudioChunker` class. Loads the entire audio file into memory on construction via `pydub.AudioSegment.from_file()`. All three chunking strategies (`chunk_by_duration`, `chunk_by_count`, `chunk_by_silence`) slice this in-memory `AudioSegment` and export each slice to a WAV file. Silence splitting delegates to `pydub.silence.split_on_silence`.

- **`src/audio_parser/cli.py`** — `argparse`-based CLI. The three chunking flags (`-d`, `-n`, `--silence`) are mutually exclusive and validated at runtime (not via `argparse` mutex groups). Returns exit codes 0/1.

`__init__.py` exports only `AudioChunker`. `__main__.py` enables `python -m audio_parser`.

All chunk output files are always written as WAV regardless of the input format.

## Conventions

- Type hints required on all public functions.
- Docstrings use Google style.
- Line length: 88 (black/ruff).
- Coverage target: >80%.
