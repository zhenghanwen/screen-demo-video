#!/usr/bin/env python3
"""通用后期处理：变速、音量归一、去首尾静音。

只做音画同步安全的操作：
  - 变速用 setpts + atempo，视频音频一起变，不会不同步
  - 音量归一变整体响度，不改时间轴
  - 去首尾静音用 silenceremove（只剪首尾，中间停顿请按时间轴切片段再拼）

用法:
    # 1.2 倍速
    python post_process.py --input in.mp4 --output out.mp4 --speed 1.2

    # 音量归一（目标 -16 LUFS）
    python post_process.py --input in.mp4 --output out.mp4 --normalize

    # 去首尾静音
    python post_process.py --input in.mp4 --output out.mp4 --trim-edges

    # 组合：去首尾静音 + 1.15 倍速 + 归一
    python post_process.py --input in.mp4 --output out.mp4 --trim-edges --speed 1.15 --normalize
"""

import argparse
import subprocess
import sys
from pathlib import Path


def build_speed_chain(speed):
    """atempo 只接受 0.5–2.0，超出要串联。返回 (video_filter, audio_filter)。"""
    if speed <= 0:
        raise SystemExit("--speed 必须大于 0")
    video = f"setpts=PTS/{speed}"
    parts = []
    remaining = speed
    while remaining > 2.0:
        parts.append("atempo=2.0")
        remaining /= 2.0
    while remaining < 0.5:
        parts.append("atempo=0.5")
        remaining /= 0.5
    parts.append(f"atempo={remaining:.6f}")
    return video, ",".join(parts)


def main():
    ap = argparse.ArgumentParser(description="变速 / 音量归一 / 去首尾静音")
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--speed", type=float, default=None, help="倍速，如 1.2 加速、0.9 放慢")
    ap.add_argument("--normalize", action="store_true", help="音量归一（loudnorm，-16 LUFS）")
    ap.add_argument("--trim-edges", action="store_true", help="去掉首尾静音")
    ap.add_argument("--crf", default="20")
    args = ap.parse_args()

    src = Path(args.input)
    if not src.exists():
        raise SystemExit(f"找不到输入文件：{src}")

    vfilters = []
    afilters = []

    if args.trim_edges:
        # 只剪首尾静音；中间停顿保留（中间停顿要按时间轴切）
        afilters.append(
            "silenceremove=start_periods=1:start_duration=0.1:start_threshold=-45dB:"
            "stop_periods=1:stop_duration=0.1:stop_threshold=-45dB"
        )

    if args.speed:
        v, a = build_speed_chain(args.speed)
        vfilters.append(v)
        afilters.append(a)

    if args.normalize:
        afilters.append("loudnorm=I=-16:TP=-1.5:LRA=11")

    if not vfilters and not afilters:
        raise SystemExit("至少要给一个处理：--speed / --normalize / --trim-edges")

    # 有去静音时，音频变短，视频要跟着对齐；否则只按滤镜处理
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src)]

    if args.trim_edges and not args.speed:
        # 去静音会改音频长度，用 -shortest 避免音画拖尾
        vchain = ",".join(vfilters) if vfilters else "null"
        achain = ",".join(afilters)
        cmd += [
            "-vf", vchain, "-af", achain,
            "-c:v", "libx264", "-crf", args.crf, "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-shortest", args.output,
        ]
    else:
        vchain = ",".join(vfilters) if vfilters else "null"
        achain = ",".join(afilters) if afilters else "anull"
        cmd += [
            "-vf", vchain, "-af", achain,
            "-c:v", "libx264", "-crf", args.crf, "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            args.output,
        ]

    print("执行：" + " ".join(cmd))
    subprocess.run(cmd, check=True)
    print(args.output)


if __name__ == "__main__":
    sys.exit(main())
