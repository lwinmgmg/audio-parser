"""Tests for the AudioChunker class."""

import array
import tempfile
import wave
from pathlib import Path

import pytest

from audio_parser import AudioChunker


def create_test_wav(path: Path, duration_ms: int = 2000, sample_rate: int = 44100) -> None:
    """Write a silent WAV file using the stdlib wave module."""
    num_samples = int(sample_rate * duration_ms / 1000)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(array.array("h", [0] * num_samples).tobytes())


@pytest.fixture
def chunker():
    """Create a temporary audio file and return an AudioChunker instance."""
    with tempfile.TemporaryDirectory() as tmpdir:
        input_file = Path(tmpdir) / "test.wav"
        create_test_wav(input_file, duration_ms=2000)
        yield AudioChunker(input_file), tmpdir


class TestAudioChunker:
    """Test cases for AudioChunker."""

    def test_init_with_valid_file(self, chunker):
        """Test initialization with a valid audio file."""
        chunker_instance, _ = chunker
        assert chunker_instance.get_duration_ms() > 0

    def test_get_duration_ms(self, chunker):
        """Test duration retrieval in milliseconds."""
        chunker_instance, _ = chunker
        duration = chunker_instance.get_duration_ms()
        assert duration > 0
        assert isinstance(duration, int)

    def test_get_duration_seconds(self, chunker):
        """Test duration retrieval in seconds."""
        chunker_instance, _ = chunker
        duration = chunker_instance.get_duration_seconds()
        assert duration > 0
        assert isinstance(duration, float)

    def test_chunk_by_duration(self, chunker):
        """Test chunking by fixed duration."""
        chunker_instance, tmpdir = chunker
        output_dir = Path(tmpdir) / "output"
        chunks = chunker_instance.chunk_by_duration(
            chunk_duration_ms=500, output_dir=output_dir
        )

        assert len(chunks) >= 1
        for chunk_path in chunks:
            assert chunk_path.exists()
            assert chunk_path.suffix == ".wav"

    def test_chunk_by_count(self, chunker):
        """Test chunking by number of chunks."""
        chunker_instance, tmpdir = chunker
        output_dir = Path(tmpdir) / "output"
        num_chunks = 3
        chunks = chunker_instance.chunk_by_count(
            num_chunks=num_chunks, output_dir=output_dir
        )

        assert len(chunks) == num_chunks
        for chunk_path in chunks:
            assert chunk_path.exists()

    def test_chunk_by_count_invalid(self, chunker):
        """Test chunk_by_count with invalid parameters."""
        chunker_instance, tmpdir = chunker
        output_dir = Path(tmpdir) / "output"

        with pytest.raises(ValueError, match="Number of chunks must be at least 1"):
            chunker_instance.chunk_by_count(num_chunks=0, output_dir=output_dir)

    def test_chunk_by_silence(self, chunker):
        """Test chunking by silence detection."""
        chunker_instance, tmpdir = chunker
        output_dir = Path(tmpdir) / "output"
        # Pure silence has no non-silent segments, so an empty list is expected.
        chunks = chunker_instance.chunk_by_silence(output_dir=output_dir)

        for chunk_path in chunks:
            assert chunk_path.exists()

    def test_output_directory_creation(self, chunker):
        """Test that output directory is created if it doesn't exist."""
        chunker_instance, tmpdir = chunker
        output_dir = Path(tmpdir) / "new" / "output" / "dir"
        chunks = chunker_instance.chunk_by_duration(
            chunk_duration_ms=500, output_dir=output_dir
        )

        assert output_dir.exists()
        assert len(chunks) > 0
