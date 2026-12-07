#!/usr/bin/env python3
"""Check whether generated speech fits the user-provided time slots."""

import argparse
import json
from pathlib import Path


def normalize_slot(value):
    if isinstance(value, dict):
        start = value.get("start")
        end = value.get("end")
    elif isinstance(value, (list, tuple)):
        start = value[0] if len(value) > 0 else None
        end = value[1] if len(value) > 1 else None
    else:
        start, end = value, None
    return float(start) if start is not None else None, float(end) if end is not None else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--durations", required=True)
    parser.add_argument("--slots", required=True)
    parser.add_argument("--video-duration", type=float)
    args = parser.parse_args()

    durations = json.loads(Path(args.durations).read_text(encoding="utf-8"))
    slots = json.loads(Path(args.slots).read_text(encoding="utf-8"))

    problems = []

    for clip_id, duration in durations.items():
        if clip_id not in slots:
            problems.append(f"{clip_id}: no slot defined")
            continue
        start, end = normalize_slot(slots[clip_id])
        if start is None:
            problems.append(f"{clip_id}: no start time")
            continue
        audio_end = start + duration
        if end is not None and audio_end > end:
            problems.append(
                f"{clip_id}: speech {duration:.2f}s from {start:.2f} ends at "
                f"{audio_end:.2f}, slot ends at {end:.2f}. "
                f"Move start to <= {end - duration:.2f} or shorten the line."
            )
        if args.video_duration and audio_end > args.video_duration - 0.3:
            problems.append(
                f"{clip_id}: ends at {audio_end:.2f}, video is {args.video_duration:.2f}s. "
                "Leave at least 0.3s tail."
            )

    if problems:
        print("TIMING WARNINGS:")
        for problem in problems:
            print(" - " + problem)
    else:
        print("TIMING OK")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
