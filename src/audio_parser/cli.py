"""Command-line interface for the audio parser."""

import argparse
import sys
from pathlib import Path

from audio_parser import AudioChunker


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="audio-parser",
        description="Split audio files into smaller chunks",
    )
    parser.add_argument(
        "input_file",
        type=str,
        help="Path to the input audio file",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=str,
        default="chunks",
        help="Output directory for chunks (default: chunks)",
    )
    parser.add_argument(
        "-p",
        "--prefix",
        type=str,
        default="chunk",
        help="Prefix for output filenames (default: chunk)",
    )
    parser.add_argument(
        "-d",
        "--duration",
        type=int,
        help="Chunk duration in milliseconds (mutually exclusive with -n)",
    )
    parser.add_argument(
        "-n",
        "--num-chunks",
        type=int,
        help="Number of chunks to create (mutually exclusive with -d)",
    )
    parser.add_argument(
        "--silence",
        action="store_true",
        help="Split at silence points (mutually exclusive with -d and -n)",
    )
    parser.add_argument(
        "--min-silence-len",
        type=int,
        default=500,
        help="Minimum silence length in ms (default: 500)",
    )
    parser.add_argument(
        "--silence-thresh",
        type=int,
        default=-40,
        help="Silence threshold in dBFS (default: -40)",
    )
    parser.add_argument(
        "--info",
        action="store_true",
        help="Show audio file information and exit",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of parallel ffmpeg extractions (default: 1)",
    )

    return parser.parse_args()


def main() -> int:
    """Main entry point for the CLI."""
    args = parse_args()

    input_file = Path(args.input_file)
    if not input_file.exists():
        print(f"Error: Input file '{input_file}' not found", file=sys.stderr)
        return 1

    try:
        chunker = AudioChunker(input_file)

        if args.info:
            duration_ms = chunker.get_duration_ms()
            duration_sec = chunker.get_duration_seconds()
            print(f"Audio file: {input_file}")
            print(f"Duration: {duration_ms}ms ({duration_sec:.2f}s)")
            return 0

        if args.duration:
            if args.num_chunks or args.silence:
                print(
                    "Error: --duration is mutually exclusive with --num-chunks and --silence",
                    file=sys.stderr,
                )
                return 1
            chunks = chunker.chunk_by_duration(
                chunk_duration_ms=args.duration,
                output_dir=args.output_dir,
                prefix=args.prefix,
                max_workers=args.workers,
            )
            print(f"Created {len(chunks)} chunks of {args.duration}ms each")

        elif args.num_chunks:
            if args.silence:
                print(
                    "Error: --num-chunks is mutually exclusive with --silence",
                    file=sys.stderr,
                )
                return 1
            chunks = chunker.chunk_by_count(
                num_chunks=args.num_chunks,
                output_dir=args.output_dir,
                prefix=args.prefix,
                max_workers=args.workers,
            )
            print(f"Created {len(chunks)} chunks")

        elif args.silence:
            chunks = chunker.chunk_by_silence(
                output_dir=args.output_dir,
                min_silence_len=args.min_silence_len,
                silence_thresh=args.silence_thresh,
                prefix=args.prefix,
                max_workers=args.workers,
            )
            print(f"Created {len(chunks)} chunks based on silence detection")

        else:
            print(
                "Error: Must specify --duration, --num-chunks, or --silence",
                file=sys.stderr,
            )
            return 1

        print(f"Output directory: {args.output_dir}")
        for chunk in chunks:
            print(f"  - {chunk.name}")

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
