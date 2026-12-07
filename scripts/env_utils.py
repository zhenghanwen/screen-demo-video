#!/usr/bin/env python3
"""统一的 Python 环境探测。

背景：一台机器上可能有多个 Python（如 WorkBuddy 自带 3.13 + 用户装的 3.14）。
裸跑 `python` 可能落到内置那个，而依赖（edge-tts）装在系统那个，导致
"装到了 A、跑的是 B" 的错位。

本模块提供：
  - python_candidates(): 按"系统 Python 优先、内置 Python 兜底"列出候选
  - python_has_module(py, mod): 判断某解释器能否 import 某模块
  - pick_python(prefer_module=None): 挑最合适的解释器（优先含指定模块的）
  - python_version(py): 取版本号字符串

所有脚本共用，避免各自 shutil.which("python") 落到错误环境。
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path


def _norm(p):
    try:
        return str(Path(p).resolve()).lower()
    except Exception:  # noqa: BLE001
        return str(p).lower()


def python_candidates():
    """返回候选解释器绝对路径列表，系统 Python 在前、内置兜底在后。"""
    seen = set()
    out = []

    def add(p):
        if not p:
            return
        try:
            if not Path(p).exists():
                return
        except OSError:
            return
        key = _norm(p)
        if key in seen:
            return
        seen.add(key)
        out.append(str(Path(p)))

    # 1. 显式指定优先
    add(os.environ.get("SCREEN_DEMO_PYTHON"))

    # 2. 系统安装的 Python（Windows 常见目录，新版本在前）
    if os.name == "nt":
        local = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Python"
        for base in [local, Path("C:/Python313"), Path("C:/Python312"), Path("C:/Python314")]:
            if base.exists():
                for d in sorted(base.glob("Python3*"), reverse=True):
                    add(d / "python.exe")

    # 3. PATH 上的 python / python3
    add(shutil.which("python"))
    add(shutil.which("python3"))

    # 4. 当前解释器兜底（可能是内置）
    add(sys.executable)

    return out


def python_has_module(py, module):
    try:
        r = subprocess.run(
            [py, "-c", f"import {module}"],
            capture_output=True, text=True, timeout=20,
        )
        return r.returncode == 0
    except Exception:  # noqa: BLE001
        return False


def python_version(py):
    try:
        r = subprocess.run(
            [py, "-c", "import sys;print('%d.%d.%d'%sys.version_info[:3])"],
            capture_output=True, text=True, timeout=15,
        )
        if r.returncode == 0:
            return r.stdout.strip()
    except Exception:  # noqa: BLE001
        pass
    return None


def pick_python(prefer_module=None):
    """挑解释器：优先能 import prefer_module 的；否则系统 Python；最后内置。"""
    cands = python_candidates()
    if prefer_module:
        for c in cands:
            if python_has_module(c, prefer_module):
                return c
    return cands[0] if cands else None


def is_bundled(py):
    """判断是否是 WorkBuddy 内置 Python（路径含 .workbuddy/binaries）。"""
    return ".workbuddy" in _norm(py) and "binaries" in _norm(py)
