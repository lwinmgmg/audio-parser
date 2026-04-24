# Audio Parser

A Python tool for splitting audio files into smaller chunks. Supports chunking by duration, by count, or by silence detection.

## Features

- **Chunk by duration**: Split audio into fixed-size segments
- **Chunk by count**: Divide audio into equal parts
- **Chunk by silence**: Split at silence points (useful for voice recording separation)
- **CLI interface**: Easy command-line usage
- **Programmatic API**: Use as a Python library

## Supported Formats

Based on ffmpeg support:
- **MP4/M4A/AAC**: `.mp4`, `.m4a`, `.aac`
- **MP3**: `.mp3`
- **WAV**: `.wav`
- **FLAC**: `.flac`
- **OGG**: `.ogg`, `.opus`
- **WMA**: `.wma`
- And more...

## Installation

```bash
# Using pip
pip install audio-parser

# Or from source
git clone https://github.com/yourusername/audio-parser.git
cd audio-parser
pip install -e .
```

### Dependencies

- Python 3.9+
- pydub
- **ffmpeg** (required for audio format support - must be installed separately)

### Format Support

The tool supports any format that ffmpeg can decode. Common formats include:
- MP4/M4A/AAC (`.mp4`, `.m4a`, `.aac`)
- MP3 (`.mp3`)
- WAV (`.wav`)
- FLAC (`.flac`)
- OGG (`.ogg`, `.opus`)

To check if your audio file is supported, run: `ffmpeg -i your_file.ext`

## Usage

### Command-Line Interface

```bash
# Show help
audio-parser --help

# Show audio file info
audio-parser path/to/audio.wav --info

# Split into 500ms chunks
audio-parser input.wav -o output/ -d 500

# Split into 5 equal chunks
audio-parser input.wav -o output/ -n 5

# Split at silence points
audio-parser input.wav -o output/ --silence
```

### Python API

```python
from audio_parser import AudioChunker

# Create chunker instance
chunker = AudioChunker("path/to/audio.wav")

# Get duration
print(f"Duration: {chunker.get_duration_seconds():.2f}s")

# Chunk by duration (500ms)
chunks = chunker.chunk_by_duration(
    chunk_duration_ms=500,
    output_dir="output/",
    prefix="chunk"
)

# Chunk by count (5 chunks)
chunks = chunker.chunk_by_count(
    num_chunks=5,
    output_dir="output/",
    prefix="part"
)

# Chunk by silence
chunks = chunker.chunk_by_silence(
    output_dir="output/",
    min_silence_len=500,
    silence_thresh=-40
)
```

## Examples

See the `examples/` directory for sample scripts:

- `simple_chunk.py` - Basic usage example
- `batch_process.py` - Process multiple files

## Development

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest

# Run linter
ruff check src/

# Format code
black src/ tests/
```

## Project Structure

```
audio-parser/
├── src/audio_parser/
│   ├── __init__.py      # Package initialization
│   ├── chunker.py       # Core chunking logic
│   ├── cli.py           # Command-line interface
│   └── __main__.py      # Module entry point
├── tests/
│   ├── __init__.py
│   ├── test_chunker.py  # Unit tests for chunker
│   └── test_cli.py      # Unit tests for CLI
├── examples/
│   ├── simple_chunk.py
│   └── batch_process.py
├── pyproject.toml       # Project configuration
├── requirements.txt     # Runtime dependencies
├── requirements-dev.txt # Development dependencies
└── README.md
```

## License

MIT License
