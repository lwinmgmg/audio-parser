"""Allow running the package as a module."""

from audio_parser.cli import main

if __name__ == "__main__":
    import sys

    sys.exit(main())
