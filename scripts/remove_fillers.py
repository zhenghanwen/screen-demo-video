#!/usr/bin/env python3
"""删除语气词 / 静音段，并保持音画同步。

三种用法（从省事到精准）：

  1. 全自动（需要 faster-whisper，词级时间戳，最准）
     python remove_fillers.py --input in.mp4 --output out.mp4 --auto

  2. 手动时间段（你已知要删哪几段）
     python remove_fillers.py --input in.mp4 --output out.mp4 --cut "1.2-1.8,5.0-5.4"

  3. 从 SRT 删（只删"整行都是语气词"的行，保守安全）
     python remove_fillers.py --input in.mp4 --output out.mp4 --srt subs.srt

原理：把要删的时间段求并集 → 得到保留区间 → ffmpeg 对每段 trim 视频+音频
→ setpts/asetpts 重置时间 → concat 拼接。视频音频一起切，所以不会不同步。

默认语气词表偏保守（纯语气词），"那个/这个"这类可能当实词的默认不删，
要删用 --words 追加。
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_FILLERS = ["嗯", "啊", "呃", "额", "哦", "噢", "唉", "诶", "呀", "嘛", "唔", "那个那个"]
# 只含这些字符（+标点空白）的行，视为纯语气词行
PUNCT = "，。！？、；：,.!?;: \t\n\r…—~～"

MERGE_GAP = 0.08      # 两段删除间隔小于此值则合并
SHRINK = 0.04         # 每段删除两端各收缩，避免切到字
MIN_CUT = 0.10        # 短于此的删除段跳过
MIN_KEEP = 0.15       # 保留段短于此则一并删掉（避免碎帧）


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def has_audio(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "a",
             "-show_entries", "stream=index", "-of", "csv=p=0", str(path)])
    return bool(r.stdout.strip())


def duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)])
    try:
        return float(r.stdout.strip().splitlines()[0])
    except (ValueError, IndexError):
        return None


def normalize_fillers(words):
    out = []
    for w in words:
        w = w.strip()
        if w:
            out.append(w)
    return out


def is_filler_line(text, fillers):
    """整行只由语气词 + 标点空白组成，才算纯语气词行。"""
    core = "".join(ch for ch in text if ch not in PUNCT)
    if not core:
        return False
    # 去掉所有语气词后应为空
    rest = core
    for f in sorted(fillers, key=len, reverse=True):
        rest = rest.replace(f, "")
    return rest == ""


def parse_srt(path):
    """返回 [(start, end, text)]，秒为单位。"""
    text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    blocks = re.split(r"\n\s*\n", text.strip())
    items = []
    for block in blocks:
        lines = [ln for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        # 找时间行
        tline = next((ln for ln in lines if "-->" in ln), None)
        if not tline:
            continue
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", tline)
        if not m:
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = map(int, m.groups())
        start = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000
        end = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000
        idx = lines.index(tline)
        content = " ".join(lines[idx + 1:]).strip()
        items.append((start, end, content))
    return items


def _decode_audio_16k(path):
    """用 ffmpeg 解码成 16kHz 单声道 float32 numpy 数组。

    绕开 faster-whisper 内部用 av 解码——某些 av 版本（如 19.x）改了 API，
    会让 faster-whisper 的 decode_audio 报 metadata_errors 错误。
    """
    import numpy as np
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(path),
        "-f", "f32le", "-ac", "1", "-ar", "16000", "-",
    ]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        raise SystemExit("ffmpeg 解码音频失败：" + r.stderr.decode("utf-8", "replace")[:200])
    return np.frombuffer(r.stdout, dtype=np.float32)


def transcribe_words(path, model_size, fillers, device="cpu"):
    """用 faster-whisper 拿词级时间戳，返回要删的区间。"""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit(
            "未安装 faster-whisper。装它：python -m pip install faster-whisper\n"
            "或改用 --cut / --srt 方式。"
        )
    print(f"加载模型 {model_size}（device={device}，首次会下载）...", file=sys.stderr)
    try:
        model = WhisperModel(model_size, device=device, compute_type="int8")
    except Exception as e:  # noqa: BLE001
        # 没装 CUDA 时会报 cublas 缺失，自动退回 CPU
        if device != "cpu":
            print(f"  {device} 不可用（{e}），改用 cpu", file=sys.stderr)
            model = WhisperModel(model_size, device="cpu", compute_type="int8")
        else:
            raise

    # 自己解码，避免 av 版本不兼容
    audio = _decode_audio_16k(path)
    segments, _ = model.transcribe(audio, language="zh", word_timestamps=True)

    cuts = []
    for seg in segments:
        for w in (seg.words or []):
            token = w.word.strip()
            core = "".join(ch for ch in token if ch not in PUNCT)
            if not core:
                continue
            if core in fillers:
                cuts.append((w.start, w.end))
    return cuts


def merge_and_fix(cuts, total):
    """合并重叠、收缩两端、过滤太短。"""
    if not cuts:
        return []
    cuts = sorted((max(0.0, s), min(total, e)) for s, e in cuts if e > s)
    merged = []
    for s, e in cuts:
        if merged and s <= merged[-1][1] + MERGE_GAP:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    fixed = []
    for s, e in merged:
        if e - s < MIN_CUT:
            continue
        fixed.append((s + SHRINK, e - SHRINK))
    return [(max(0.0, s), min(total, e)) for s, e in fixed if e > s]


def keep_intervals(cuts, total):
    """由删除区间推出保留区间，并清掉过短的保留段。"""
    keeps = []
    cursor = 0.0
    for s, e in cuts:
        if s - cursor >= MIN_KEEP:
            keeps.append((cursor, s))
        cursor = max(cursor, e)
    if total - cursor >= MIN_KEEP:
        keeps.append((cursor, total))
    # 兜底：如果全被删了，保留全片
    return keeps or [(0.0, total)]


def build_filter(keeps, audio):
    parts = []
    for i, (s, e) in enumerate(keeps):
        parts.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS[v{i}]")
        if audio:
            parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS[a{i}]")
    if audio:
        stream = "".join(f"[v{i}][a{i}]" for i in range(len(keeps)))
        parts.append(f"{stream}concat=n={len(keeps)}:v=1:a=1[vout][aout]")
    else:
        stream = "".join(f"[v{i}]" for i in range(len(keeps)))
        parts.append(f"{stream}concat=n={len(keeps)}:v=1:a=0[vout]")
    return ";\n".join(parts)


def main():
    ap = argparse.ArgumentParser(description="删除语气词/静音段，保持音画同步")
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--auto", action="store_true", help="用 faster-whisper 自动识别语气词")
    ap.add_argument("--model", default="small", help="whisper 模型，默认 small")
    ap.add_argument("--device", default="cpu", choices=["cpu", "cuda", "auto"],
                    help="推理设备，默认 cpu（没装 CUDA 时别用 cuda）")
    ap.add_argument("--cut", default=None, help='手动时间段，如 "1.2-1.8,5.0-5.4"')
    ap.add_argument("--srt", default=None, help="从 SRT 删纯语气词行")
    ap.add_argument("--words", default=None, help="追加语气词，逗号分隔")
    ap.add_argument("--crf", default="20")
    args = ap.parse_args()

    src = Path(args.input)
    if not src.exists():
        raise SystemExit(f"找不到输入：{src}")

    total = duration(src)
    if not total:
        raise SystemExit("读不到视频时长")

    fillers = DEFAULT_FILLERS + (normalize_fillers(args.words.split(",")) if args.words else [])

    cuts = []
    if args.cut:
        for part in args.cut.split(","):
            part = part.strip()
            if not part:
                continue
            m = re.match(r"([\d.]+)\s*-\s*([\d.]+)", part)
            if not m:
                raise SystemExit(f"时间段格式不对：{part}")
            cuts.append((float(m.group(1)), float(m.group(2))))
    elif args.srt:
        items = parse_srt(args.srt)
        cuts = [(s, e) for s, e, txt in items if is_filler_line(txt, fillers)]
        print(f"SRT 共 {len(items)} 行，其中纯语气词行 {len(cuts)} 行", file=sys.stderr)
    elif args.auto:
        cuts = transcribe_words(src, args.model, fillers, args.device)
        print(f"识别到语气词 {len(cuts)} 处", file=sys.stderr)
    else:
        raise SystemExit("请指定 --auto / --cut / --srt 之一")

    cuts = merge_and_fix(cuts, total)
    if not cuts:
        print("没有需要删除的片段，原样输出。")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
                        "-c", "copy", args.output], check=True)
        return 0

    keeps = keep_intervals(cuts, total)
    audio = has_audio(src)
    filter_text = build_filter(keeps, audio)

    removed = sum(e - s for s, e in cuts)
    print(f"删除 {len(cuts)} 段，共 {removed:.2f}s；保留 {len(keeps)} 段。", file=sys.stderr)

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src),
           "-filter_complex", filter_text,
           "-map", "[vout]"]
    if audio:
        cmd += ["-map", "[aout]"]
    cmd += ["-c:v", "libx264", "-crf", args.crf, "-pix_fmt", "yuv420p"]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    cmd.append(args.output)
    subprocess.run(cmd, check=True)

    new_total = duration(args.output)
    print(f"完成：{total:.2f}s → {new_total:.2f}s，输出 {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
