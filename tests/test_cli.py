"""Tests for the CLI module."""

import array
import tempfile
import wave
from pathlib import Path
from unittest import mock

import pytest

from audio_parser.cli import main


def create_test_wav(path: Path, duration_ms: int = 1000, sample_rate: int = 44100) -> None:
    """Write a silent WAV file using the stdlib wave module."""
    num_samples = int(sample_rate * duration_ms / 1000)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(array.array("h", [0] * num_samples).tobytes())


@pytest.fixture
def temp_audio_file():
    """Create a temporary audio file for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        input_file = Path(tmpdir) / "test.wav"
        create_test_wav(input_file, duration_ms=1000)
        yield input_file


def test_cli_info(temp_audio_file, capsys):
    """Test the --info flag."""
    with mock.patch("sys.argv", ["audio-parser", str(temp_audio_file), "--info"]):
        result = main()

    assert result == 0
    captured = capsys.readouterr()
    assert "Audio file:" in captured.out
    assert "Duration:" in captured.out


def test_cli_duration(temp_audio_file, capsys):
    """Test chunking by duration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_dir = Path(tmpdir) / "chunks"
        with mock.patch(
            "sys.argv",
            [
                "audio-parser",
                str(temp_audio_file),
                "-o",
                str(output_dir),
                "-d",
                "250",
            ],
        ):
            result = main()

        assert result == 0
        captured = capsys.readouterr()
        assert "Created" in captured.out
        assert "chunks" in captured.out.lower()

        assert output_dir.exists()
        chunk_files = list(output_dir.glob("chunk_*.wav"))
        assert len(chunk_files) >= 1


def test_cli_num_chunks(temp_audio_file, capsys):
    """Test chunking by number of chunks."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_dir = Path(tmpdir) / "chunks"
        with mock.patch(
            "sys.argv",
            [
                "audio-parser",
                str(temp_audio_file),
                "-o",
                str(output_dir),
                "-n",
                "4",
            ],
        ):
            result = main()

        assert result == 0
        captured = capsys.readouterr()
        assert "Created" in captured.out

        assert output_dir.exists()
        chunk_files = list(output_dir.glob("chunk_*.wav"))
        assert len(chunk_files) == 4


def test_cli_silence(temp_audio_file, capsys):
    """Test chunking by silence."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_dir = Path(tmpdir) / "chunks"
        with mock.patch(
            "sys.argv",
            [
                "audio-parser",
                str(temp_audio_file),
                "-o",
                str(output_dir),
                "--silence",
            ],
        ):
            result = main()

        assert result == 0
        captured = capsys.readouterr()
        assert "Created" in captured.out


def test_cli_missing_input_file(capsys):
    """Test with a non-existent input file."""
    with mock.patch(
        "sys.argv", ["audio-parser", "/nonexistent/file.wav", "-d", "1000"]
    ):
        result = main()

    assert result == 1
    captured = capsys.readouterr()
    assert "Error" in captured.err
    assert "not found" in captured.err


def test_cli_missing_option(temp_audio_file, capsys):
    """Test without specifying chunking method."""
    with mock.patch(
        "sys.argv", ["audio-parser", str(temp_audio_file), "-o", "/tmp"]
    ):
        result = main()

    assert result == 1
    captured = capsys.readouterr()
    assert "Error" in captured.err
    assert "--duration" in captured.err or "--num-chunks" in captured.err


def test_cli_mutually_exclusive_options(temp_audio_file, capsys):
    """Test with mutually exclusive options."""
    with mock.patch(
        "sys.argv",
        [
            "audio-parser",
            str(temp_audio_file),
            "-d",
            "1000",
            "-n",
            "5",
        ],
    ):
        result = main()

    assert result == 1
    captured = capsys.readouterr()
    assert "Error" in captured.err
    assert "mutually exclusive" in captured.err
