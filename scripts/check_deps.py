#!/usr/bin/env python3
"""按档位检查 screen-demo-video 依赖，能自动装的自动装，装不了的给出目录/命令。

用法:
    python check_deps.py                 # 检查全部依赖，人读输出
    python check_deps.py --tier B        # 只检查 B 档需要的依赖
    python check_deps.py --tier B --json # 机器可读，供 Agent 判断
    python check_deps.py --tier B --ensure   # 缺的可自动装的直接装（edge-tts）

退出码:
    0  当前档位所需依赖齐全
    2  缺依赖，但可自动安装（加 --ensure 或手动 pip install）
    3  缺依赖，必须用户手动安装/提供目录
    4  档位参数错误

依赖与档位:
    A: ffmpeg, ffprobe
    B: A + edge-tts（需要 Python；缺了可自动 pip 安装）
    C: B + arkcli + 火山方舟凭证（需用户提供，无法自动装）
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

TIER_REQUIRES = {
    "A": ["ffmpeg", "ffprobe"],
    "B": ["ffmpeg", "ffprobe", "edge-tts"],
    "C": ["ffmpeg", "ffprobe", "edge-tts", "arkcli"],
}

# 每个依赖的说明：手动装时给用户看什么、给什么命令
TOOL_INFO = {
    "ffmpeg": {
        "kind": "binary",
        "auto_installable": False,
        "desc": "负责烧字幕、混音、拼片",
        "install": "下载 https://www.gyan.dev/ffmpeg/builds/ 解压，把 bin 目录告诉我（或加进 PATH）",
        "ask_dir": "ffmpeg.exe 所在目录（…\\ffmpeg\\bin）",
    },
    "ffprobe": {
        "kind": "binary",
        "auto_installable": False,
        "desc": "读取视频时长、分辨率",
        "install": "和 ffmpeg 同一个包，装了 ffmpeg 一般自带 ffprobe",
        "ask_dir": "ffprobe.exe 所在目录（通常与 ffmpeg 同目录）",
    },
    "edge-tts": {
        "kind": "python-pkg",
        "auto_installable": True,
        "desc": "免费文字转语音，B 档 AI 配音用",
        "install": "pip install edge-tts（需要先有 Python）",
        "ask_dir": "edge-tts 没有独立目录，它装在 Python 的 Scripts 里；告诉我 python.exe 路径即可",
        "pip_name": "edge-tts",
        "module": "edge_tts",
    },
    "arkcli": {
        "kind": "binary",
        "auto_installable": False,
        "desc": "火山方舟配音与生图通道，C 档固定男声用",
        "install": "按火山方舟 Agent Plan 指引安装 arkcli 并配置凭证",
        "ask_dir": "arkcli 可执行文件所在目录，或直接给 arkcli 的完整路径",
    },
    "faster-whisper": {
        "kind": "python-pkg",
        "auto_installable": True,
        "optional": True,
        "desc": "删语气词全自动模式（--auto）用；不装可用 --srt/--cut 替代",
        "install": "python -m pip install faster-whisper -i https://pypi.tuna.tsinghua.edu.cn/simple",
        "ask_dir": "faster-whisper 装在 Python 里，不需要目录；保证用的 Python 对即可",
        "pip_name": "faster-whisper",
        "module": "faster_whisper",
    },
}


def _run(cmd):
    try:
        out = subprocess.run(
            cmd, capture_output=True, text=True, timeout=15,
            encoding="utf-8", errors="replace",
        )
        return out.returncode, (out.stdout or "") + (out.stderr or "")
    except Exception as e:  # noqa: BLE001
        return -1, str(e)


def _version(name, path):
    if not path:
        return None
    tries = {
        "ffmpeg": [[path, "-version"]],
        "ffprobe": [[path, "-version"]],
        "edge-tts": [[path, "--version"]],
        "arkcli": [[path, "--version"], [path, "version"]],
    }.get(name, [[path, "--version"]])
    for cmd in tries:
        code, text = _run(cmd)
        if code == 0 and text.strip():
            first = text.strip().splitlines()[0].strip()
            return first[:80]
    return None


def _find_python(prefer_module=None):
    """挑解释器：优先系统 Python / 含指定模块的，内置兜底。见 env_utils。"""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from env_utils import pick_python
        return pick_python(prefer_module)
    except Exception:  # noqa: BLE001
        # 兜底：老逻辑
        cands = []
        if shutil.which("python"):
            cands.append(shutil.which("python"))
        if shutil.which("python3"):
            cands.append(shutil.which("python3"))
        cands.append(sys.executable)
        for c in cands:
            if c and Path(c).exists():
                return c
        return None


def _module_in_python(py, module):
    """用指定解释器检查模块是否可导入。"""
    if not py:
        return False
    code, _ = _run([py, "-c", f"import {module}"])
    return code == 0


def detect(name):
    """返回 dict: found, path, version, detail。"""
    info = TOOL_INFO.get(name, {})
    if info.get("kind") == "python-pkg":
        module = info["module"]
        # 用"统一 Python"检测，而不是当前解释器（可能是内置 3.13）
        py = _find_python(prefer_module=module) or _find_python()
        module_ok = _module_in_python(py, module)
        cli = None
        if info.get("pip_name") == "edge-tts":
            cli = shutil.which("edge-tts") or shutil.which("edge-tts.exe")
        if cli:
            return {
                "name": name, "found": True, "path": cli,
                "version": _version(name, cli), "how": "cli",
                "detail": "命令行可用",
            }
        if module_ok:
            return {
                "name": name, "found": True, "path": None,
                "version": None, "how": "module",
                "detail": f"模块在 {py}",
                "python": py,
            }
        return {
            "name": name, "found": False, "path": None,
            "version": None, "how": None,
            "detail": "未安装" + (f"（检查的 Python: {py}）" if py else ""),
        }

    path = shutil.which(name)
    if not path:
        # Windows 上补 .exe 再找一次
        if os.name == "nt":
            path = shutil.which(name + ".exe")
    return {
        "name": name, "found": bool(path), "path": path,
        "version": _version(name, path) if path else None,
        "how": "binary" if path else None,
        "detail": "已安装" if path else "未安装",
    }


def try_install_pkg(name):
    """用 pip 安装某个 python 包。返回 (ok, message)。"""
    info = TOOL_INFO.get(name, {})
    pkg = info.get("pip_name") or name
    prefer = info.get("module")
    py = _find_python(prefer_module=prefer) or _find_python()
    if not py:
        return False, f"没找到 Python，无法自动安装 {pkg}；请先安装 Python（勾选 Add to PATH）"
    # 用 python -m pip，保证装进"当前这个 python"，避免环境错位
    code, text = _run([py, "-m", "pip", "install", "--upgrade", pkg])
    if code == 0:
        return True, f"已用 {py} 安装 {pkg}"
    tail = (text or "").strip().splitlines()[-1:] or ["未知错误"]
    return False, f"自动安装 {pkg} 失败：{tail[0][:200]}"


def main():
    ap = argparse.ArgumentParser(description="按档位检查视频制作依赖")
    ap.add_argument("--tier", choices=["A", "B", "C"], default=None, help="依赖档位")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--ensure", action="store_true", help="缺的可自动装的直接安装")
    args = ap.parse_args()

    # 检查范围：指定档位只查该档所需；否则查全部
    if args.tier:
        names = TIER_REQUIRES[args.tier]
    else:
        names = ["ffmpeg", "ffprobe", "edge-tts", "arkcli", "faster-whisper"]

    results = [detect(n) for n in names]

    installed_notes = []
    if args.ensure:
        for r in results:
            if not r["found"] and TOOL_INFO.get(r["name"], {}).get("auto_installable"):
                ok, msg = try_install_pkg(r["name"])
                installed_notes.append(msg)
                if ok:
                    r.update(detect(r["name"]))
                    r["auto_installed"] = True

    # 计算结论（optional 的缺失不算阻塞）
    def is_optional(r):
        return TOOL_INFO.get(r["name"], {}).get("optional", False)

    missing = [r for r in results if not r["found"]]
    blocking = [r for r in missing if not is_optional(r)]
    optional_missing = [r for r in missing if is_optional(r)]
    auto_missing = [r for r in blocking if TOOL_INFO.get(r["name"], {}).get("auto_installable")]
    manual_missing = [r for r in blocking if not TOOL_INFO.get(r["name"], {}).get("auto_installable")]

    if not blocking:
        verdict, code = "ok", 0
    elif manual_missing:
        verdict, code = "manual_required", 3
    elif auto_missing:
        verdict, code = "auto_installable", 2
    else:
        verdict, code = "ok", 0

    payload = {
        "tier": args.tier,
        "verdict": verdict,
        "ok": verdict == "ok",
        "results": results,
        "missing": [r["name"] for r in missing],
        "auto_missing": [r["name"] for r in auto_missing],
        "manual_missing": [r["name"] for r in manual_missing],
        "optional_missing": [r["name"] for r in optional_missing],
        "notes": installed_notes,
        "python": _find_python(),
        "python_for_edge_tts": _find_python(prefer_module="edge_tts"),
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return code

    # 人读输出
    print(f"档位: {args.tier or '全部'}")
    py_used = _find_python(prefer_module="edge_tts")
    if py_used:
        print(f"Python（统一使用）: {py_used}")
    print("依赖检查:")
    for r in results:
        if r["found"]:
            loc = r["path"] or r["detail"]
            print(f"  [OK]   {r['name']:10s} {loc}")
            if r.get("version"):
                print(f"         {r['version']}")
        else:
            info = TOOL_INFO.get(r["name"], {})
            tag = "可自动装" if info.get("auto_installable") else "需手动装"
            print(f"  [缺]   {r['name']:10s} {info.get('desc', '')}（{tag}）")

    if installed_notes:
        print("\n自动安装:")
        for n in installed_notes:
            print(f"  - {n}")

    if blocking:
        print("\n需要处理:")
        for r in manual_missing:
            info = TOOL_INFO[r["name"]]
            print(f"  - {r['name']}：{info['install']}")
            print(f"    装好后告诉我目录：{info['ask_dir']}")
        for r in auto_missing:
            info = TOOL_INFO[r["name"]]
            print(f"  - {r['name']}：可自动安装，运行 python check_deps.py --tier {args.tier or 'B'} --ensure")
            print(f"    或手动：{info['install']}")
        print("\n结论: 环境不全，补齐后才能继续。")
    else:
        print("\n结论: 当前档位依赖齐全，可以继续。")

    if optional_missing:
        print("\n可选增强（缺了不影响主流程）:")
        for r in optional_missing:
            info = TOOL_INFO[r["name"]]
            print(f"  - {r['name']}：{info['desc']}")
            print(f"    装它：{info['install']}")

    return code


if __name__ == "__main__":
    sys.exit(main())
