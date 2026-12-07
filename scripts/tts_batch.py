#!/usr/bin/env python3
"""Batch-generate TTS clips with arkcli and write durations.json.

Always removes ARK_API_KEY from the environment, otherwise the dedicated
Agent Plan key can be overridden.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def parse_first_json(text):
    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            obj, _ = decoder.raw_decode(text[index:])
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            pass
    return None


def probe_duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        return None
    try:
        return float(result.stdout.strip().splitlines()[0])
    except (ValueError, IndexError):
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--items", required=True, help="JSON list of {id,text}")
    parser.add_argument("--out", required=True, help="output directory")
    parser.add_argument("--speaker", default="zh_male_shaonianzixin_uranus_bigtts")
    parser.add_argument("--timeout", default="120s")
    args = parser.parse_args()

    items = json.loads(Path(args.items).read_text(encoding="utf-8"))
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env.pop("ARK_API_KEY", None)

    durations = {}
    failed = []

    for item in items:
        item_id = item["id"]
        text = item["text"]
        cmd = [
            "arkcli", "+gen", text,
            "--modality", "audio",
            "--speaker", args.speaker,
            "--save-to", str(out_dir),
            "--timeout", args.timeout,
        ]
        print(f"Generating {item_id} ...", file=sys.stderr)
        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        data = parse_first_json(result.stdout) or {}
        local_path = data.get("local_path")
        if not local_path or not Path(local_path).exists():
            failed.append(item_id)
            print(f"  FAILED {item_id}", file=sys.stderr)
            continue

        target = out_dir / f"{item_id}.mp3"
        if Path(local_path).resolve() != target.resolve():
            shutil.move(local_path, target)

        duration = probe_duration(target)
        if duration is None:
            failed.append(item_id)
            print(f"  NO DURATION {item_id}", file=sys.stderr)
            continue
        durations[item_id] = round(duration, 3)
        print(f"  OK {item_id} {duration:.3f}s", file=sys.stderr)

    (out_dir / "durations.json").write_text(
        json.dumps(durations, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(durations, ensure_ascii=False, indent=2))

    if failed:
        print("\nFailed: " + ", ".join(failed), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
