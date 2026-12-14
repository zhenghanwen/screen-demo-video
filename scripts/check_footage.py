#!/usr/bin/env python3
"""素材体检：逐条对照素材清单，判定能不能剪、要不要补录。

用法：
  python check_footage.py --dir "01-素材/录屏"
  python check_footage.py --dir "01-素材/录屏" --spec shotlist.json
  python check_footage.py --dir "01-素材/录屏" --spec shotlist.json --aspect 16:9 --json

shotlist.json 格式：
[
  {"id": "B", "file": "B.mp4", "use_seconds": 10, "min_duration": 15, "min_tail": 3}
]

判定（对应 references/shotlist.md 第四节）：
  ok    时长够、结果停留 >= min_tail
  warn  时长差 0~20%，或结果停留 1~min_tail 秒（可信定格救）
  fail  时长差 >20%，或结果停留 <1 秒，或分辨率过低
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration", "-show_entries",
             "stream=codec_type,width,height,r_frame_rate",
             "-of", "json", str(path)])
    if r.returncode != 0:
        return None
    try:
        data = json.loads(r.stdout)
    except json.JSONDecodeError:
        return None
    info = {"duration": None, "width": None, "height": None, "fps": None, "has_audio": False}
    try:
        info["duration"] = float(data.get("format", {}).get("duration"))
    except (TypeError, ValueError):
        pass
    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and info["width"] is None:
            info["width"] = s.get("width")
            info["height"] = s.get("height")
            fr = s.get("r_frame_rate") or "0/1"
            try:
                num, den = fr.split("/")
                info["fps"] = round(float(num) / float(den), 2) if float(den) else None
            except Exception:
                pass
        if s.get("codec_type") == "audio":
            info["has_audio"] = True
    return info


def last_change(path, threshold=0.06):
    """返回最后一次大幅画面变化的时间点（秒）。用于判断“结果停留了多久”。"""
    r = run(["ffmpeg", "-hide_banner", "-i", str(path),
             "-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"])
    times = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr or "")]
    return max(times) if times else 0.0


def parse_aspect(s):
    w, h = s.split(":")
    return float(w) / float(h)


def judge(info, item, target_aspect):
    notes, verdict = [], "ok"
    dur, tail = info["duration"] or 0, item.get("_tail", 0)

    min_dur = item.get("min_duration")
    if min_dur:
        if dur < min_dur * 0.8:
            verdict = "fail"
            notes.append(f"时长只有 {dur:.1f}s，要求 ≥{min_dur}s，差太多")
        elif dur < min_dur:
            verdict = "warn" if verdict == "ok" else verdict
            notes.append(f"时长 {dur:.1f}s 略短于要求 {min_dur}s")

    if item.get("min_tail") is not None:
        mt = item["min_tail"]
        if tail < 1.0:
            verdict = "fail"
            notes.append(f"关键画面只在最后 {tail:.1f}s 出现，几乎没法用")
        elif tail < mt:
            verdict = "warn" if verdict == "ok" else verdict
            notes.append(f"关键画面停留 {tail:.1f}s，建议 ≥{mt}s（可定格救）")

    if info["width"] and info["height"]:
        if info["width"] < 1280 or info["height"] < 720:
            verdict = "fail"
            notes.append(f"分辨率 {info['width']}×{info['height']} 偏低")
        cur = info["width"] / info["height"]
        if abs(cur - target_aspect) > 0.10:
            if verdict == "ok":
                verdict = "warn"
            notes.append(f"画幅 {cur:.2f} 与目标 {target_aspect:.2f} 差得多，注意裁切会切内容")

    if info["has_audio"]:
        notes.append("含原声，成片需静音另配口播")

    return verdict, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--spec")
    ap.add_argument("--aspect", default="16:9")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    d = Path(args.dir)
    if not d.exists():
        print(f"目录不存在：{d}", file=sys.stderr)
        return 2

    items = []
    if args.spec:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        for it in spec:
            f = d / it["file"]
            it["_exists"] = f.exists()
            items.append((it, f))
    else:
        for f in sorted(d.glob("*.mp4")):
            items.append(({"id": f.stem, "file": f.name}, f))

    target = parse_aspect(args.aspect)
    report = []
    for item, path in items:
        if not path.exists():
            report.append({"id": item.get("id"), "file": item.get("file"),
                           "verdict": "fail", "notes": ["文件不存在"]})
            continue
        info = probe(path)
        if not info:
            report.append({"id": item.get("id"), "file": item.get("file"),
                           "verdict": "fail", "notes": ["无法读取"]})
            continue
        item["_tail"] = round((info["duration"] or 0) - last_change(path), 2)
        verdict, notes = judge(info, item, target)
        report.append({
            "id": item.get("id"), "file": item.get("file"),
            "duration": round(info["duration"] or 0, 2),
            "size": f"{info['width']}×{info['height']}",
            "fps": info["fps"],
            "tail": item["_tail"],
            "verdict": verdict,
            "notes": notes,
        })

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        icon = {"ok": "OK  ", "warn": "WARN", "fail": "FAIL"}
        print(f"{'判定':6} {'文件':18} {'时长':>7} {'关键画面后停留':>12}  说明")
        print("-" * 78)
        for r in report:
            print(f"{icon[r['verdict']]:6} {r['file']:18} {r.get('duration',0):>7.1f} "
                  f"{r.get('tail',0):>12.1f}  {'；'.join(r['notes'])}")
        bad = [r for r in report if r["verdict"] == "fail"]
        warn = [r for r in report if r["verdict"] == "warn"]
        print()
        if bad:
            print(f"要补录 {len(bad)} 段：" + "、".join(r["file"] for r in bad))
        if warn:
            print(f"可定格救 {len(warn)} 段：" + "、".join(r["file"] for r in warn))
        if not bad and not warn:
            print("全部合格，可以进 /edit。")

    return 1 if any(r["verdict"] == "fail" for r in report) else 0


if __name__ == "__main__":
    sys.exit(main())
