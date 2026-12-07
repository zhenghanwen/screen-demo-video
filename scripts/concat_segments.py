#!/usr/bin/env python3
"""Normalize segment audio then concatenate with ffmpeg concat demuxer."""

import argparse
import subprocess
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--segments", required=True, help="comma-separated mp4 paths")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    segments = [Path(part.strip()) for part in args.segments.split(",") if part.strip()]
    if len(segments) < 2:
        raise SystemExit("At least two segments are required")

    with tempfile.TemporaryDirectory(prefix="demo-concat-") as temp_name:
        temp_dir = Path(temp_name)
        normalized = []

        for index, segment in enumerate(segments):
            if not segment.exists():
                raise SystemExit(f"Missing segment: {segment}")
            target = temp_dir / f"{index:03d}.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", str(segment),
                    "-c:v", "copy",
                    "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                    str(target),
                ],
                check=True,
            )
            normalized.append(target)

        list_file = temp_dir / "list.txt"
        lines = []
        for path in normalized:
            posix = str(path.resolve()).replace("\\", "/")
            lines.append(f"file '{posix}'")
        list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "concat", "-safe", "0", "-i", str(list_file),
                "-c", "copy", args.out,
            ],
            check=True,
        )

    print(args.out)


if __name__ == "__main__":
    main()
