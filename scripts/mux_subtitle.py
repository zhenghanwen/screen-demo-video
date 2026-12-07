#!/usr/bin/env python3
"""Mix voice clips into a recording and burn subtitles.

Subtitle style is fixed to the validated house style: white text, black
outline, no background band.
"""

import argparse
import subprocess
from pathlib import Path


def escape_filter_path(path):
    text = str(Path(path).resolve()).replace("\\", "/")
    return text.replace(":", "\\:").replace("'", "\\'")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--audio-dir", required=True)
    parser.add_argument("--ids", required=True, help="comma-separated clip ids")
    parser.add_argument("--delays", required=True, help="comma-separated ms")
    parser.add_argument("--srt", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--font-size", type=int, default=13)
    parser.add_argument("--outline", type=int, default=2)
    parser.add_argument("--margin-v", type=int, default=38)
    args = parser.parse_args()

    clip_ids = [part.strip() for part in args.ids.split(",") if part.strip()]
    delays = [part.strip() for part in args.delays.split(",") if part.strip()]
    if len(clip_ids) != len(delays):
        raise SystemExit("--ids and --delays must have the same count")

    cmd = ["ffmpeg", "-y", "-i", args.video]
    audio_dir = Path(args.audio_dir)
    for clip_id in clip_ids:
        clip = audio_dir / f"{clip_id}.mp3"
        if not clip.exists():
            raise SystemExit(f"Missing audio clip: {clip}")
        cmd += ["-i", str(clip)]

    style = (
        "FontName=Microsoft YaHei,"
        f"FontSize={args.font_size},"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H90000000,"
        "BorderStyle=1,"
        f"Outline={args.outline},"
        "Shadow=0,Alignment=2,"
        f"MarginV={args.margin_v}"
    )
    srt_filter = f"subtitles={escape_filter_path(args.srt)}:force_style='{style}'"
    filters = [f"[0:v]{srt_filter}[v]"]

    labels = []
    for index, delay in enumerate(delays, start=1):
        label = f"a{index}"
        filters.append(f"[{index}:a]adelay={delay}:all=1[{label}]")
        labels.append(f"[{label}]")

    filters.append(
        "".join(labels)
        + f"amix=inputs={len(labels)}:normalize=0:duration=longest,apad[af]"
    )

    cmd += [
        "-filter_complex", ";".join(filters),
        "-map", "[v]", "-map", "[af]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        args.out,
    ]

    subprocess.run(cmd, check=True)
    print(args.out)


if __name__ == "__main__":
    main()
