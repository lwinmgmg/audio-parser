#!/usr/bin/env python3
"""Batch process multiple audio files."""

import sys
from pathlib import Path

from audio_parser import AudioChunker


def process_audio_file(
    input_file: Path, output_base: Path, chunk_duration_ms: int = 500
) -> bool:
    """
    Process a single audio file.

    Args:
        input_file: Path to the input audio file.
        output_base: Base directory for output chunks.
        chunk_duration_ms: Duration of each chunk in milliseconds.

    Returns:
        True if successful, False otherwise.
    """
    try:
        print(f"Processing: {input_file.name}")
        chunker = AudioChunker(input_file)

        # Create output directory named after the input file
        output_dir = output_base / input_file.stem
        chunks = chunker.chunk_by_duration(
            chunk_duration_ms=chunk_duration_ms,
            output_dir=output_dir,
            prefix="chunk",
        )

        print(f"  -> Created {len(chunks)} chunks")
        return True

    except Exception as e:
        print(f"  -> Error: {e}", file=sys.stderr)
        return False


def main():
    """Batch process all audio files in a directory."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Batch process audio files by chunking"
    )
    parser.add_argument(
        "input_dir",
        type=str,
        help="Directory containing audio files to process",
    )
    parser.add_argument(
        "output_dir",
        type=str,
        help="Base directory for output chunks",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=500,
        help="Chunk duration in milliseconds (default: 500)",
    )

    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)

    if not input_dir.exists():
        print(f"Error: Input directory '{input_dir}' not found", file=sys.stderr)
        sys.exit(1)

    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    # Find audio files
    audio_extensions = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac"}
    audio_files = [
        f
        for f in input_dir.iterdir()
        if f.is_file() and f.suffix.lower() in audio_extensions
    ]

    if not audio_files:
        print("No audio files found in input directory")
        sys.exit(0)

    print(f"Found {len(audio_files)} audio file(s)")

    # Process each file
    success_count = 0
    fail_count = 0

    for audio_file in audio_files:
        if process_audio_file(audio_file, output_dir, args.duration):
            success_count += 1
        else:
            fail_count += 1

    print(f"\nSummary: {success_count} succeeded, {fail_count} failed")


if __name__ == "__main__":
    main()
