"""Audio chunking functionality for splitting audio files."""

import json
import re
import subprocess
from pathlib import Path


class AudioChunker:
    """A class for splitting audio files into smaller chunks."""

    def __init__(self, input_file: str | Path):
        self.input_file = Path(input_file)
        self._duration_ms: int | None = None

    def _probe_duration_ms(self) -> int:
        """Get audio duration via ffprobe without loading the file into memory."""
        result = subprocess.run(
            [
                "ffprobe", "-v", "quiet",
                "-print_format", "json",
                "-show_format", "-show_streams",
                str(self.input_file),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(result.stdout)
        for stream in data.get("streams", []):
            if stream.get("codec_type") == "audio" and "duration" in stream:
                return int(float(stream["duration"]) * 1000)
        fmt = data.get("format", {})
        if "duration" in fmt:
            return int(float(fmt["duration"]) * 1000)
        raise ValueError(f"Could not determine duration of {self.input_file}")

    def _segment(self, output_pattern: str, segment_times: list[float]) -> list[Path]:
        """
        Single-pass split via the ffmpeg segment muxer.
        Avoids seeking entirely — no timestamp issues, no hanging.
        """
        cmd = [
            "ffmpeg", "-y",
            "-i", str(self.input_file),
            "-f", "segment",
            "-c", "copy",
            "-reset_timestamps", "1",
        ]
        if segment_times:
            cmd += ["-segment_times", ",".join(f"{t:.3f}" for t in segment_times)]
        else:
            cmd += ["-segment_time", "999999999"]
        cmd.append(output_pattern)
        subprocess.run(cmd, capture_output=True, check=True)

        p = Path(output_pattern)
        prefix_part = p.stem.replace("%04d", "")
        return sorted(p.parent.glob(f"{prefix_part}????{p.suffix}"))

    def get_duration_ms(self) -> int:
        """Return the duration of the audio in milliseconds."""
        if self._duration_ms is None:
            self._duration_ms = self._probe_duration_ms()
        return self._duration_ms

    def get_duration_seconds(self) -> float:
        """Return the duration of the audio in seconds."""
        return self.get_duration_ms() / 1000.0

    def chunk_by_duration(
        self,
        chunk_duration_ms: int,
        output_dir: str | Path,
        prefix: str = "chunk",
        max_workers: int = 1,
    ) -> list[Path]:
        """
        Split the audio file into chunks of fixed duration.

        Args:
            chunk_duration_ms: Duration of each chunk in milliseconds.
            output_dir: Directory to save the output chunks.
            prefix: Prefix for output filenames.
            max_workers: Unused (single-pass muxer); kept for API compatibility.

        Returns:
            List of paths to the created chunk files.
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        total_ms = self.get_duration_ms()
        chunk_sec = chunk_duration_ms / 1000.0
        total_sec = total_ms / 1000.0
        segment_times = [
            chunk_sec * i
            for i in range(1, int(total_ms / chunk_duration_ms) + 1)
            if chunk_sec * i < total_sec
        ]

        ext = self.input_file.suffix
        return self._segment(str(output_dir / f"{prefix}_%04d{ext}"), segment_times)

    def chunk_by_count(
        self,
        num_chunks: int,
        output_dir: str | Path,
        prefix: str = "chunk",
        max_workers: int = 1,
    ) -> list[Path]:
        """
        Split the audio file into a specified number of equal chunks.

        Args:
            num_chunks: Number of chunks to create.
            output_dir: Directory to save the output chunks.
            prefix: Prefix for output filenames.
            max_workers: Unused (single-pass muxer); kept for API compatibility.

        Returns:
            List of paths to the created chunk files.
        """
        if num_chunks < 1:
            raise ValueError("Number of chunks must be at least 1")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        total_sec = self.get_duration_ms() / 1000.0
        chunk_sec = total_sec / num_chunks
        segment_times = [chunk_sec * i for i in range(1, num_chunks)]

        ext = self.input_file.suffix
        return self._segment(str(output_dir / f"{prefix}_%04d{ext}"), segment_times)

    def chunk_by_silence(
        self,
        output_dir: str | Path,
        min_silence_len: int = 500,
        silence_thresh: int = -40,
        prefix: str = "chunk",
        max_workers: int = 1,
    ) -> list[Path]:
        """
        Split the audio file at silence points.

        Args:
            output_dir: Directory to save the output chunks.
            min_silence_len: Minimum length of silence in milliseconds.
            silence_thresh: Silence threshold in dBFS.
            prefix: Prefix for output filenames.
            max_workers: Unused (single-pass muxer); kept for API compatibility.

        Returns:
            List of paths to the created chunk files.
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        result = subprocess.run(
            [
                "ffmpeg",
                "-i", str(self.input_file),
                "-af", (
                    f"silencedetect=noise={silence_thresh}dB"
                    f":d={min_silence_len / 1000:.3f}"
                ),
                "-f", "null", "-",
            ],
            capture_output=True,
            text=True,
        )

        silence_starts = [
            float(m) for m in re.findall(r"silence_start: (\S+)", result.stderr)
        ]
        silence_ends = [
            float(m) for m in re.findall(r"silence_end: (\S+)", result.stderr)
        ]

        total_sec = self.get_duration_ms() / 1000.0
        ext = self.input_file.suffix

        # Split at every silence boundary, then discard the silent segments.
        # This is a single pass — no seeking required.
        all_boundaries = sorted(set(silence_starts + silence_ends))
        all_boundaries = [t for t in all_boundaries if 0.0 < t < total_sec]

        tmp_prefix = f"_sil_{prefix}"
        all_files = self._segment(
            str(output_dir / f"{tmp_prefix}_%04d{ext}"), all_boundaries
        )

        seg_starts = [0.0] + all_boundaries
        seg_ends = all_boundaries + [total_sec]

        result_paths: list[Path] = []
        out_idx = 0
        for i, seg_file in enumerate(all_files):
            center = (seg_starts[i] + seg_ends[i]) / 2.0
            is_silent = any(
                s - 0.001 <= center <= e + 0.001
                for s, e in zip(silence_starts, silence_ends)
            )
            if is_silent:
                seg_file.unlink()
            else:
                final = output_dir / f"{prefix}_{out_idx:04d}{ext}"
                seg_file.rename(final)
                result_paths.append(final)
                out_idx += 1

        return result_paths
