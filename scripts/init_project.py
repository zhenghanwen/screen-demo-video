#!/usr/bin/env python3
"""初始化视频项目目录。

用法:
    python init_project.py <项目根目录> [--tier A|B|C] [--aspect vertical|horizontal]

做三件事:
  1. 在 <项目根目录> 下建立标准目录（已存在的不覆盖）
  2. 写 .screen-demo-video/config.md 与 state.md（已存在的不覆盖）
  3. 把 skill 根目录的 AGENTS.md 复制到项目根目录（已存在的不覆盖）

只建目录、不删文件，可以重复运行。
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent

DIRS = [
    "01-素材/录屏",
    "01-素材/截图",
    "01-素材/文档",
    "01-素材/产出",
    "02-配音",
    "03-字幕",
    "04-成片",
    "05-封面",
    "06-归档",
    ".screen-demo-video",
]

CONFIG_TEMPLATE = """# 项目约定

- 项目：{project}
- 档位：{tier_label}
- 平台画幅：{aspect_label}
- 素材目录（用户领地）：<项目根目录>/01-素材/（录屏 / 截图 / 文档 / 产出）
- 定稿类产出：<项目根目录>/01-素材/产出/（定稿.md、口播稿.md、修改记录.md）
- 输出目录（AI 工作区）：<项目根目录>（绝对路径：{root}）
- 当前版本：v0（未开始）
- 状态：INIT DONE

## 依赖状态（真实检测）
{deps_block}

## 版本记录
| 版本 | 产出 | 用户反馈 | 状态 |
|---|---|---|---|
| v1 | | | 待确认 |

## 备注
- 初始化只问了档位和画幅；用户的一切（素材、定稿、口播稿、修改记录）都在 01-素材/。
- 下一步：用户放素材 → /brainstorming-with-docs 对齐定稿。
"""

STATE_TEMPLATE = """# 产品演示视频 状态

- 档位：{tier}
- 路线：{aspect_label}
- 当前步骤：0/6
- 状态：INIT DONE
- 当前版本：v0（未开始）
- 等待用户：把素材放进 01-素材/ 对应子目录
- 已产出：config.md、AGENTS.md
- 下一步：用户放素材 → /brainstorming-with-docs 对齐定稿
"""


def detect_deps_block(tier):
    """真实探测依赖，生成 config.md 的依赖状态段落。"""
    import shutil

    def where(name):
        return shutil.which(name) or (
            shutil.which(name + ".exe") if os.name == "nt" else None
        )

    # 统一 Python：优先系统里能 import edge_tts 的那个，避免"装 A 跑 B"
    py = None
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from env_utils import pick_python, python_version
        py = pick_python(prefer_module="edge_tts" if tier in ("B", "C") else None)
        py_ver = python_version(py) if py else None
    except Exception:  # noqa: BLE001
        py = shutil.which("python") or shutil.which("python3") or sys.executable
        py_ver = None

    lines = []
    need = {"A": ["ffmpeg", "ffprobe"], "B": ["ffmpeg", "ffprobe", "edge-tts"],
            "C": ["ffmpeg", "ffprobe", "edge-tts", "arkcli"]}[tier]

    ffmpeg_path = where("ffmpeg")
    ffprobe_path = where("ffprobe")
    edge_path = where("edge-tts")
    ark_path = where("arkcli")

    def line(label, path, applicable=True):
        if not applicable:
            return f"- {label}：不适用"
        if path:
            return f"- {label}：已装 @ {path}"
        return f"- {label}：缺"

    lines.append(line("ffmpeg", ffmpeg_path))
    lines.append(line("ffprobe", ffprobe_path))
    lines.append(line("edge-tts", edge_path, tier in ("B", "C")))
    lines.append(line("arkcli + 凭证", ark_path, tier == "C"))
    if py:
        ver = f"（{py_ver}）" if py_ver else ""
        lines.append(f"- Python（本项目统一使用，调用脚本请用这个绝对路径）：{py}{ver}")
    else:
        lines.append("- Python：缺")

    missing = [n for n in need if not where(n)]
    lines.append(f"- 环境自检：{'ok' if not missing else 'manual_required（缺 ' + ', '.join(missing) + '）'}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="初始化视频项目目录")
    parser.add_argument("root", help="项目根目录绝对路径")
    parser.add_argument("--tier", choices=["A", "B", "C"], default="A", help="依赖档位")
    parser.add_argument(
        "--aspect", choices=["vertical", "horizontal"], default="vertical", help="平台画幅"
    )
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)

    tier_labels = {
        "A": "A 只剪视频（ffmpeg）",
        "B": "B 剪视频 + 配音（ffmpeg + edge-tts）",
        "C": "C 更好配音（ffmpeg + arkcli + 火山方舟凭证）",
    }
    aspect_labels = {
        "vertical": "抖音/视频号 9:16 竖版",
        "horizontal": "公众号/B站 16:9 横版",
    }

    created, existed = [], []
    for rel in DIRS:
        d = root / rel
        (created if not d.exists() else existed).append(rel)
        d.mkdir(parents=True, exist_ok=True)

    files_written, files_kept = [], []
    config = root / ".screen-demo-video" / "config.md"
    if not config.exists():
        config.write_text(
            CONFIG_TEMPLATE.format(
                project=root.name,
                root=str(root),
                tier_label=tier_labels[args.tier],
                aspect_label=aspect_labels[args.aspect],
                deps_block=detect_deps_block(args.tier),
            ),
            encoding="utf-8",
        )
        files_written.append(str(config))
    else:
        files_kept.append(str(config))

    state = root / ".screen-demo-video" / "state.md"
    if not state.exists():
        state.write_text(
            STATE_TEMPLATE.format(
                tier=args.tier, aspect_label=aspect_labels[args.aspect]
            ),
            encoding="utf-8",
        )
        files_written.append(str(state))
    else:
        files_kept.append(str(state))

    agent_src = SKILL_ROOT / "AGENTS.md"
    agent_dst = root / "AGENTS.md"
    if agent_src.exists() and not agent_dst.exists():
        shutil.copy2(agent_src, agent_dst)
        files_written.append(str(agent_dst))
    else:
        files_kept.append(str(agent_dst))

    print(f"项目根目录: {root}")
    print(f"档位: {args.tier}  画幅: {aspect_labels[args.aspect]}")
    print(f"新建目录({len(created)}): " + ", ".join(created))
    print(f"已存在目录({len(existed)}): " + ", ".join(existed))
    print(f"新写文件: " + (", ".join(files_written) if files_written else "无"))
    print(f"保留文件: " + (", ".join(files_kept) if files_kept else "无"))
    print("下一步: 把素材放进 01-素材/ 对应子目录，然后输入 /brainstorming-with-docs 对齐定稿。")


if __name__ == "__main__":
    main()
