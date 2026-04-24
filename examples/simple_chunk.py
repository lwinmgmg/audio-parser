#!/usr/bin/env python3
"""Simple example showing how to use AudioChunker programmatically."""

from pathlib import Path

from audio_parser import AudioChunker


def main():
    """Example of using AudioChunker to split an audio file."""
    # Path to your input audio file
    input_file = Path("path/to/your/audio.wav")

    # Create chunker instance
    chunker = AudioChunker(input_file)

    # Print audio info
    print(f"Audio duration: {chunker.get_duration_seconds():.2f} seconds")

    # Example 1: Split by duration (500ms chunks)
    output_dir = Path("output_by_duration")
    chunks = chunker.chunk_by_duration(
        chunk_duration_ms=500,
        output_dir=output_dir,
        prefix="segment",
    )
    print(f"Created {len(chunks)} chunks by duration")

    # Example 2: Split into equal chunks
    output_dir2 = Path("output_by_count")
    chunks2 = chunker.chunk_by_count(
        num_chunks=5,
        output_dir=output_dir2,
        prefix="part",
    )
    print(f"Created {len(chunks2)} chunks by count")

    # Example 3: Split at silence points
    output_dir3 = Path("output_silence")
    chunks3 = chunker.chunk_by_silence(
        output_dir=output_dir3,
        min_silence_len=500,
        silence_thresh=-40,
        prefix="voice",
    )
    print(f"Created {len(chunks3)} chunks by silence detection")


if __name__ == "__main__":
    main()
